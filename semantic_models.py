"""
Semantic Models

Canonical data models for the StoryTone Phase 3 Semantic
Intelligence layer, per StoryTone Phase 3 SDS Section 6.

This file mirrors the precedent set by narrative_state.py in
Phase 2: one canonical file for the layer's core data shapes.
Each model is a plain @dataclass with a to_dict() method for JSON
serialization, following the existing NarrativeState convention.

Milestone 3.1 adds only StoryAnalysis. Later milestones (3.2-3.6)
add their own data models to this same file incrementally, per
SDS Section 7.1.
"""

from dataclasses import dataclass, asdict
from typing import Any, Dict


@dataclass
class StoryAnalysis:
    """
    Whole-story semantic summary produced by the Narrative
    Understanding Engine (Milestone 3.1), per SDS Section 6.2.

    Any field may legitimately hold the literal string "unknown"
    (or 0.0 for confidence) when the semantic model provider could
    not determine it after retry (SDS Section 5.1.7). Downstream
    Semantic Intelligence engines must treat "unknown" as a valid,
    if uninformative, value - never assume every field is
    meaningfully populated.
    """

    summary: str
    genre: str
    tone: str
    story_type: str
    setting: str
    conflict: str
    stakes: str
    protagonist: str
    antagonist: str
    confidence: float

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializes the StoryAnalysis to a plain, JSON-friendly
        dictionary.
        """

        return asdict(self)

    @staticmethod
    def unknown() -> "StoryAnalysis":
        """
        Returns a StoryAnalysis with every field set to the
        "unknown" sentinel (0.0 for confidence). Used as the
        Milestone 3.1 failure fallback per SDS Section 5.1.7.
        """

        return StoryAnalysis(
            summary="unknown",
            genre="unknown",
            tone="unknown",
            story_type="unknown",
            setting="unknown",
            conflict="unknown",
            stakes="unknown",
            protagonist="unknown",
            antagonist="unknown",
            confidence=0.0
        )
