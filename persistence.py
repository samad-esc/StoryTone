import json
from typing import Any, Dict

from narrative_state import NarrativeState
from timeline_engine import StoryTimeline


def save_project(
    filepath: str,
    story_text: str,
    timeline: StoryTimeline,
    character_memory: Dict[str, Any],
    co_occurrence: Dict[str, int],
    story_memory: Dict[str, Any]
) -> None:
    """
    Saves a full StoryTone analysis to a JSON project file.

    Persists the timeline (as NarrativeState dictionaries),
    character memory, character co-occurrence graph, story
    memory, and story metadata.
    """

    project_data = {
        "story_text": story_text,
        "timeline": timeline.export(),
        "characters": {
            "memory": character_memory,
            "co_occurrence": co_occurrence
        },
        "story_memory": story_memory
    }

    with open(filepath, "w", encoding="utf-8") as f:

        json.dump(project_data, f, indent=2)


def load_project(filepath: str) -> Dict[str, Any]:
    """
    Loads a StoryTone project JSON file, rebuilding a StoryTimeline
    of NarrativeState objects from the stored data.

    Returns a dictionary with:
    - story_text
    - timeline (StoryTimeline)
    - characters (dict with memory and co_occurrence)
    - story_memory
    """

    with open(filepath, "r", encoding="utf-8") as f:

        project_data = json.load(f)

    timeline = StoryTimeline()

    for state_dict in project_data.get("timeline", []):

        timeline.add_state(NarrativeState(**state_dict))

    return {
        "story_text": project_data.get("story_text", ""),
        "timeline": timeline,
        "characters": project_data.get("characters", {}),
        "story_memory": project_data.get("story_memory", {})
    }
