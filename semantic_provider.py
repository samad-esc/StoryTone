"""
Semantic Model Provider

Defines the provider-agnostic abstraction that every Semantic
Intelligence engine depends on for LLM-backed reasoning, per
StoryTone Phase 3 SDS Section 8.5.

No Semantic Intelligence engine communicates with a specific model
or API directly. Every engine is constructed with a
SemanticModelProvider instance and calls only generate_structured().

Two concrete providers are defined:

- LocalTransformersProvider (default): runs a small local
  sequence-to-sequence model from the existing transformers/torch
  dependency stack. No new project dependency is introduced.

- ExternalAPIProvider (optional, opt-in): calls an external HTTP
  LLM API for higher-quality semantic understanding. Not used by
  default. Uses only the Python standard library (urllib), so no
  new project dependency is introduced either.
"""

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class SemanticProviderError(Exception):
    """
    Raised when a SemanticModelProvider cannot produce a
    syntactically valid structured response after its own
    internal parsing retries.
    """
    pass


class SemanticModelProvider(ABC):
    """
    Provider-agnostic interface for structured LLM generation.

    Every Semantic Intelligence engine (3.1-3.6) depends only on
    this interface, never on a specific model or API, per SDS
    Section 8.5.
    """

    @abstractmethod
    def generate_structured(
        self,
        prompt: str,
        schema_hint: str
    ) -> Dict[str, Any]:
        """
        Sends `prompt` to the underlying model, instructing it
        (via `schema_hint`) to respond with a single JSON object,
        and returns that object as a parsed dict.

        Raises SemanticProviderError if no syntactically valid
        JSON object can be produced after the provider's own
        internal parsing retries.

        This method owns prompt execution, raw output parsing, and
        low-level retry of malformed (non-JSON) output. It does
        NOT validate that the parsed dict satisfies any particular
        engine's required field set, and it does NOT perform
        domain-level corrective retries (e.g., re-prompting because
        a required field was semantically missing) - those belong
        to the calling engine, since only the engine knows its own
        required fields and fallback policy.
        """

        raise NotImplementedError


class LocalTransformersProvider(SemanticModelProvider):
    """
    Default SemanticModelProvider. Runs a small, locally-hosted
    instruction-tuned sequence-to-sequence model via the project's
    existing transformers/torch dependency stack.

    The model is loaded lazily, on first use - never at import
    time or at construction time - so constructing this class (or
    any engine that depends on it) never triggers a network call
    or a slow model load by itself.

    Trade-off (documented in SDS Section 8.5): a small local model
    produces lower-quality genre/theme/relationship judgments than
    a large hosted model would. This is accepted so that Phase 3
    has zero hard external-service dependency by default,
    consistent with the project-wide rule already established in
    Phase 2.
    """

    DEFAULT_MODEL_NAME = "google/flan-t5-base"

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL_NAME,
        max_new_tokens: int = 512,
        max_parse_retries: int = 1
    ):

        self.model_name = model_name
        self.max_new_tokens = max_new_tokens
        self.max_parse_retries = max_parse_retries

        self._generator = None

    def _load_generator(self):
        """
        Lazily constructs the underlying transformers
        text2text-generation pipeline on first use.
        """

        if self._generator is None:

            from transformers import pipeline

            self._generator = pipeline(
                "text2text-generation",
                model=self.model_name
            )

        return self._generator

    def generate_structured(
        self,
        prompt: str,
        schema_hint: str
    ) -> Dict[str, Any]:

        generator = self._load_generator()

        full_prompt = self._compose_prompt(prompt, schema_hint)

        attempts = self.max_parse_retries + 1

        last_raw_output = ""

        for _ in range(attempts):

            result = generator(
                full_prompt,
                max_new_tokens=self.max_new_tokens
            )

            raw_output = result[0]["generated_text"]
            last_raw_output = raw_output

            parsed = self._extract_json(raw_output)

            if parsed is not None:
                return parsed

        raise SemanticProviderError(
            "LocalTransformersProvider could not extract a valid "
            f"JSON object from the model output: {last_raw_output!r}"
        )

    @staticmethod
    def _compose_prompt(prompt: str, schema_hint: str) -> str:
        """
        Appends the schema instruction to the caller's prompt.
        Shared by both concrete providers so the instruction
        wording stays consistent regardless of which provider is
        active.
        """

        return (
            f"{prompt}\n\n"
            f"Respond with a single JSON object only, matching "
            f"this schema exactly: {schema_hint}\n"
            f"Do not include any text before or after the JSON "
            f"object."
        )

    @staticmethod
    def _extract_json(raw_output: str) -> Optional[Dict[str, Any]]:
        """
        Attempts to locate and parse a single JSON object inside
        raw model output, tolerating surrounding prose or markdown
        code fences.
        """

        candidate = raw_output.strip()

        candidate = re.sub(
            r"^```(?:json)?|```$",
            "",
            candidate,
            flags=re.MULTILINE
        ).strip()

        start = candidate.find("{")
        end = candidate.rfind("}")

        if start == -1 or end == -1 or end < start:
            return None

        json_slice = candidate[start:end + 1]

        try:
            parsed = json.loads(json_slice)

        except json.JSONDecodeError:
            return None

        if not isinstance(parsed, dict):
            return None

        return parsed


class ExternalAPIProvider(SemanticModelProvider):
    """
    Optional, opt-in SemanticModelProvider that calls an external
    HTTP LLM API for materially higher-quality semantic
    understanding, per SDS Section 8.5.

    Not used by default. Never constructed by any Semantic
    Intelligence engine unless explicitly injected by the caller.

    Uses only the Python standard library (urllib), so selecting
    this provider never adds a new project dependency.
    """

    def __init__(
        self,
        endpoint_url: str,
        api_key: str,
        model_name: str,
        timeout_seconds: int = 30,
        max_parse_retries: int = 1
    ):

        self.endpoint_url = endpoint_url
        self.api_key = api_key
        self.model_name = model_name
        self.timeout_seconds = timeout_seconds
        self.max_parse_retries = max_parse_retries

    def generate_structured(
        self,
        prompt: str,
        schema_hint: str
    ) -> Dict[str, Any]:

        full_prompt = LocalTransformersProvider._compose_prompt(
            prompt,
            schema_hint
        )

        attempts = self.max_parse_retries + 1

        last_raw_output = ""

        for _ in range(attempts):

            raw_output = self._call_api(full_prompt)
            last_raw_output = raw_output

            parsed = LocalTransformersProvider._extract_json(
                raw_output
            )

            if parsed is not None:
                return parsed

        raise SemanticProviderError(
            "ExternalAPIProvider could not extract a valid JSON "
            f"object from the API response: {last_raw_output!r}"
        )

    def _call_api(self, full_prompt: str) -> str:
        """
        Issues the HTTP request to the configured external LLM API
        and returns the raw text response.
        """

        import urllib.request

        payload = json.dumps({
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": full_prompt}
            ]
        }).encode("utf-8")

        request = urllib.request.Request(
            self.endpoint_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            },
            method="POST"
        )

        with urllib.request.urlopen(
            request,
            timeout=self.timeout_seconds
        ) as response:

            response_body = json.loads(
                response.read().decode("utf-8")
            )

        return self._extract_message_text(response_body)

    @staticmethod
    def _extract_message_text(response_body: Dict[str, Any]) -> str:
        """
        Extracts the model's raw text reply from a standard
        chat-completion-shaped API response.
        """

        choices = response_body.get("choices")

        if choices:
            message = choices[0].get("message", {})
            return message.get("content", "")

        content = response_body.get("content")

        if isinstance(content, list) and content:
            return content[0].get("text", "")

        return ""
