from narrative_state import NarrativeState
from timeline_engine import StoryTimeline
from narrative_understanding_engine import NarrativeUnderstandingEngine
from semantic_provider import SemanticModelProvider, SemanticProviderError


def build_fixture_timeline():

    timeline = StoryTimeline()

    fixture_segments = [
        ("Paul arrived in the quiet village at dawn.", "drama", "setup", "tranquility", "neutral", ["Paul"]),
        ("Jessica warned him the village hid a dark secret.", "mystery", "rising_action", "suspense", "fear", ["Paul", "Jessica"]),
        ("Paul confronted Marcus in the old chapel.", "action", "climax", "chaos", "anger", ["Paul", "Marcus"]),
        ("The village was finally at peace.", "drama", "resolution", "hope", "joy", ["Paul", "Jessica"]),
    ]

    for idx, (text, scene, arc, atmosphere, emotion, characters) in enumerate(fixture_segments):

        state = NarrativeState(
            segment_index=idx,
            text=text,
            emotion=emotion,
            confidence=0.8,
            emotion_vector={emotion: 0.8},
            scene=scene,
            arc=arc,
            atmosphere=atmosphere,
            characters=characters,
            importance={name: 0.5 for name in characters},
            memory={},
            is_climax=(arc == "climax"),
            is_release=(arc == "resolution")
        )

        timeline.add_state(state)

    return timeline


class MockCompleteProvider(SemanticModelProvider):
    """
    Always returns a complete, schema-conformant response. Used to
    verify the success path and the response cache.
    """

    def __init__(self):
        self.call_count = 0

    def generate_structured(self, prompt, schema_hint):

        self.call_count += 1

        return {
            "summary": "Paul uncovers and resolves a village secret.",
            "genre": "mystery",
            "tone": "tense",
            "story_type": "linear",
            "setting": "a quiet village",
            "conflict": "Paul versus Marcus over the village's secret",
            "stakes": "the safety of the village",
            "protagonist": "Paul",
            "antagonist": "Marcus",
            "confidence": 0.9
        }


class MockMalformedProvider(SemanticModelProvider):
    """
    Always fails to produce valid structured output, on every
    call. Used to verify the retry-then-"unknown" fallback path
    never raises an exception.
    """

    def __init__(self):
        self.call_count = 0

    def generate_structured(self, prompt, schema_hint):

        self.call_count += 1

        raise SemanticProviderError("mock malformed output")


class MockPartialThenCompleteProvider(SemanticModelProvider):
    """
    Returns an incomplete response on the first call (missing
    'antagonist') and a complete response on the corrective retry.
    Used to verify the merge-then-complete path.
    """

    def __init__(self):
        self.call_count = 0

    def generate_structured(self, prompt, schema_hint):

        self.call_count += 1

        if self.call_count == 1:

            return {
                "summary": "Paul uncovers a village secret.",
                "genre": "mystery",
                "tone": "tense",
                "story_type": "linear",
                "setting": "a quiet village",
                "conflict": "Paul versus the village's secret",
                "stakes": "the safety of the village",
                "protagonist": "Paul",
                "confidence": 0.85
                # "antagonist" intentionally omitted
            }

        return {
            "antagonist": "Marcus"
        }


def test_success_path_and_cache():

    timeline = build_fixture_timeline()
    provider = MockCompleteProvider()
    engine = NarrativeUnderstandingEngine(provider)

    analysis = engine.analyze_story(timeline)

    assert analysis.genre == "mystery"
    assert analysis.protagonist == "Paul"
    assert analysis.antagonist == "Marcus"
    assert analysis.confidence == 0.9
    assert provider.call_count == 1

    # Second call against the same timeline must hit the cache,
    # not the provider again.
    engine.analyze_story(timeline)
    assert provider.call_count == 1

    print("test_success_path_and_cache passed")


def test_malformed_provider_falls_back_to_unknown():

    timeline = build_fixture_timeline()
    provider = MockMalformedProvider()
    engine = NarrativeUnderstandingEngine(provider)

    # Must not raise, even though the provider always fails.
    analysis = engine.analyze_story(timeline)

    assert analysis.genre == "unknown"
    assert analysis.protagonist == "unknown"
    assert analysis.antagonist == "unknown"
    assert analysis.confidence == 0.0

    # One initial attempt + one corrective retry, per SDS 5.1.7.
    assert provider.call_count == 2

    print("test_malformed_provider_falls_back_to_unknown passed")


def test_partial_response_is_merged_with_retry():

    timeline = build_fixture_timeline()
    provider = MockPartialThenCompleteProvider()
    engine = NarrativeUnderstandingEngine(provider)

    analysis = engine.analyze_story(timeline)

    assert analysis.protagonist == "Paul"
    assert analysis.antagonist == "Marcus"
    assert analysis.genre == "mystery"
    assert provider.call_count == 2

    print("test_partial_response_is_merged_with_retry passed")


def test_convenience_accessors():

    timeline = build_fixture_timeline()
    provider = MockCompleteProvider()
    engine = NarrativeUnderstandingEngine(provider)

    assert engine.detect_genre(timeline) == "mystery"
    assert engine.detect_setting(timeline) == "a quiet village"
    assert "Marcus" in engine.detect_conflict(timeline)
    assert "village secret" in engine.summarize_story(timeline).lower() or \
        "village" in engine.summarize_story(timeline).lower()

    print("test_convenience_accessors passed")


if __name__ == "__main__":

    test_success_path_and_cache()
    test_malformed_provider_falls_back_to_unknown()
    test_partial_response_is_merged_with_retry()
    test_convenience_accessors()

    print("All Milestone 3.1 tests passed")
