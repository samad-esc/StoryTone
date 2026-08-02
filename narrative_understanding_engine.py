"""
Narrative Understanding Engine

Milestone 3.1 of the StoryTone Phase 3 Semantic Intelligence
layer, per StoryTone Phase 3 SDS Section 5.1.

Converts a complete StoryTimeline into a single, whole-story
StoryAnalysis: genre, tone, setting, story type, central conflict,
and stakes. This is the entry point into Semantic Intelligence and
the first module to invoke a SemanticModelProvider.

Scope boundary (per SDS Section 5.1 and the Milestone 3.1
definition): this engine performs whole-story understanding only.
It does not generate music and does not build a StoryGraph -
those are later milestones (3.2+).
"""

from collections import OrderedDict
from dataclasses import fields
from typing import Any, Dict, Optional
import hashlib

from timeline_engine import StoryTimeline
from semantic_models import StoryAnalysis
from semantic_provider import SemanticModelProvider, SemanticProviderError


class NarrativeUnderstandingEngine:
    """
    Produces a whole-story StoryAnalysis from a completed
    StoryTimeline, per SDS Section 5.1.
    """

    _REQUIRED_FIELDS = [f.name for f in fields(StoryAnalysis)]

    _SPARSE_SEGMENT_THRESHOLD = 3

    _DEFAULT_CACHE_MAX_SIZE = 16

    def __init__(
        self,
        provider: SemanticModelProvider,
        cache_max_size: int = _DEFAULT_CACHE_MAX_SIZE
    ):
        """
        `provider` is injected, never constructed internally, per
        SDS Section 5.1.5, so it can be swapped or mocked in tests.
        """

        self.provider = provider
        self.cache_max_size = cache_max_size

        self._response_cache: "OrderedDict[str, StoryAnalysis]" = (
            OrderedDict()
        )

    def analyze_story(
        self,
        timeline: StoryTimeline,
        story_text: Optional[str] = None
    ) -> StoryAnalysis:
        """
        Primary entry point. Assembles a whole-story prompt from
        the timeline, issues one whole-story LLM call, validates
        the response, and returns a fully-typed StoryAnalysis.

        Applies the retry-then-"unknown" fallback described in
        SDS Section 5.1.7 if the provider's response is malformed
        or incomplete. Never raises - a provider failure degrades
        to an "unknown"-filled StoryAnalysis rather than crashing
        the caller.
        """

        prompt = self._build_prompt(timeline, story_text)
        cache_key = self._cache_key(prompt)

        if cache_key in self._response_cache:
            self._response_cache.move_to_end(cache_key)
            return self._response_cache[cache_key]

        schema_hint = self._schema_hint()

        parsed = self._attempt_generate(prompt, schema_hint)

        if not self._is_complete(parsed):

            corrective_prompt = self._corrective_prompt(prompt)
            retried = self._attempt_generate(
                corrective_prompt,
                schema_hint
            )

            parsed = self._merge_parsed(parsed, retried)

        story_analysis = self._coerce_to_story_analysis(parsed)

        self._store_in_cache(cache_key, story_analysis)

        return story_analysis

    def summarize_story(self, timeline: StoryTimeline) -> str:
        """
        Returns only the free-text summary, for callers that
        don't need the full structured breakdown.
        """

        return self.analyze_story(timeline).summary

    def detect_genre(self, timeline: StoryTimeline) -> str:
        """
        Convenience accessor for StoryAnalysis.genre. Uses the
        response cache, so this is cheap if analyze_story() was
        already called for this timeline.
        """

        return self.analyze_story(timeline).genre

    def detect_conflict(self, timeline: StoryTimeline) -> str:
        """
        Convenience accessor for StoryAnalysis.conflict.
        """

        return self.analyze_story(timeline).conflict

    def detect_setting(self, timeline: StoryTimeline) -> str:
        """
        Convenience accessor for StoryAnalysis.setting.
        """

        return self.analyze_story(timeline).setting

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _attempt_generate(
        self,
        prompt: str,
        schema_hint: str
    ) -> Optional[Dict[str, Any]]:
        """
        Issues one provider call and returns the parsed dict, or
        None if the provider could not produce valid output. Never
        raises - a SemanticProviderError is treated as a signal to
        fall back, not as a pipeline-crashing error.
        """

        try:
            return self.provider.generate_structured(
                prompt,
                schema_hint
            )

        except SemanticProviderError:
            return None

    def _is_complete(self, parsed: Optional[Dict[str, Any]]) -> bool:
        """
        Returns True only if every required StoryAnalysis field is
        present in `parsed` as a non-empty string (confidence is
        checked separately since it is numeric).
        """

        if parsed is None:
            return False

        for field_name in self._REQUIRED_FIELDS:

            if field_name == "confidence":
                continue

            value = parsed.get(field_name)

            if not isinstance(value, str) or not value.strip():
                return False

        return True

    @staticmethod
    def _merge_parsed(
        first: Optional[Dict[str, Any]],
        second: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Merges the first (incomplete) attempt with the corrective
        retry, preferring the retry's value for any field it
        supplied and falling back to the first attempt's value
        otherwise. This ensures a field correctly extracted on the
        first attempt is not discarded just because the retry was
        also imperfect.
        """

        merged: Dict[str, Any] = dict(first or {})
        merged.update(second or {})

        return merged

    def _coerce_to_story_analysis(
        self,
        parsed: Optional[Dict[str, Any]]
    ) -> StoryAnalysis:
        """
        Builds a fully-typed StoryAnalysis from whatever fields
        were successfully parsed, filling any field still missing
        or invalid with the "unknown" sentinel (0.0 for
        confidence), per SDS Section 5.1.7.
        """

        parsed = parsed or {}

        values: Dict[str, Any] = {}

        for field_name in self._REQUIRED_FIELDS:

            if field_name == "confidence":
                values[field_name] = self._coerce_confidence(
                    parsed.get(field_name)
                )
                continue

            value = parsed.get(field_name)

            if isinstance(value, str) and value.strip():
                values[field_name] = value.strip()
            else:
                values[field_name] = "unknown"

        return StoryAnalysis(**values)

    @staticmethod
    def _coerce_confidence(value: Any) -> float:
        """
        Coerces a provider-supplied confidence value to a float in
        [0, 1], defaulting to 0.0 if missing or invalid.
        """

        try:
            confidence = float(value)

        except (TypeError, ValueError):
            return 0.0

        return max(0.0, min(1.0, confidence))

    def _build_prompt(
        self,
        timeline: StoryTimeline,
        story_text: Optional[str]
    ) -> str:
        """
        Assembles a compact, information-dense textual
        representation of the full timeline, reusing the
        per-segment scene/arc/atmosphere/emotion/character signal
        Phase 2 already computed rather than re-deriving it from
        raw text, per SDS Section 5.1.2.
        """

        segment_lines = []

        for state in timeline.states:

            segment_lines.append(
                f"[{state.segment_index}] "
                f"scene={state.scene}, "
                f"arc={state.arc}, "
                f"atmosphere={state.atmosphere}, "
                f"emotion={state.emotion}, "
                f"characters={state.characters}, "
                f"is_climax={state.is_climax}, "
                f"is_release={state.is_release}: "
                f"{state.text}"
            )

        assembled = "\n".join(segment_lines)

        prompt = (
            "You are analyzing a story that has already been "
            "broken into segments, each already tagged with its "
            "detected scene type, narrative arc stage, atmosphere, "
            "dominant emotion, and present characters. Read the "
            "full sequence below and produce a whole-story semantic "
            "analysis.\n\n"
            f"{assembled}"
        )

        if (
            len(timeline) < self._SPARSE_SEGMENT_THRESHOLD
            and story_text
        ):

            prompt += (
                "\n\nThe segment signal above is sparse. Here is "
                "the original story text for additional context:\n"
                f"{story_text}"
            )

        return prompt

    @staticmethod
    def _corrective_prompt(original_prompt: str) -> str:
        """
        Builds the corrective follow-up prompt used for the single
        retry described in SDS Section 5.1.7.
        """

        return (
            "Your previous response was not valid JSON matching "
            "the requested schema, or was missing required fields. "
            "Read the story context below again and respond with "
            "ONLY a single valid JSON object matching the schema "
            "exactly, with every field populated and no surrounding "
            "text or formatting.\n\n"
            f"{original_prompt}"
        )

    @staticmethod
    def _schema_hint() -> str:
        """
        Builds the schema hint string describing StoryAnalysis's
        exact field set, sent to the provider alongside every
        prompt.
        """

        field_descriptions = {
            "summary": (
                "string, 2-4 sentence plain-language synopsis"
            ),
            "genre": "string",
            "tone": "string",
            "story_type": (
                "string, one of: linear, nonlinear, vignette, "
                "episodic"
            ),
            "setting": "string",
            "conflict": "string",
            "stakes": "string",
            "protagonist": (
                "string, a character name, or \"unknown\""
            ),
            "antagonist": (
                "string, a character name, or \"unknown\""
            ),
            "confidence": "float between 0 and 1"
        }

        schema_parts = [
            f'"{name}": {description}'
            for name, description in field_descriptions.items()
        ]

        return "{ " + ", ".join(schema_parts) + " }"

    @staticmethod
    def _cache_key(prompt: str) -> str:
        """
        Computes a stable hash of the assembled prompt payload,
        used as the in-process response cache key per SDS
        Section 5.1.5.
        """

        return hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    def _store_in_cache(
        self,
        cache_key: str,
        story_analysis: StoryAnalysis
    ) -> None:
        """
        Stores a StoryAnalysis in the bounded, process-local
        response cache, evicting the oldest entry if the cache is
        full.
        """

        self._response_cache[cache_key] = story_analysis
        self._response_cache.move_to_end(cache_key)

        if len(self._response_cache) > self.cache_max_size:
            self._response_cache.popitem(last=False)
