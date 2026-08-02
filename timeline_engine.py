from typing import List, Optional, Dict, Any

from narrative_state import NarrativeState


class StoryTimeline:
    """
    Stores the ordered sequence of NarrativeState objects produced
    while processing a story, and provides simple access to them.
    """

    def __init__(self):

        self.states: List[NarrativeState] = []

    def add_state(self, state: NarrativeState) -> None:
        """
        Appends a new NarrativeState to the timeline.
        """

        self.states.append(state)

    def get_state(self, segment_index: int) -> Optional[NarrativeState]:
        """
        Returns the NarrativeState for a given segment index,
        or None if it isn't present.
        """

        for state in self.states:

            if state.segment_index == segment_index:
                return state

        return None

    def previous_state(
        self,
        segment_index: int
    ) -> Optional[NarrativeState]:
        """
        Returns the NarrativeState immediately before the given
        segment index, or None if it doesn't exist.
        """

        return self.get_state(segment_index - 1)

    def next_state(
        self,
        segment_index: int
    ) -> Optional[NarrativeState]:
        """
        Returns the NarrativeState immediately after the given
        segment index, or None if it doesn't exist.
        """

        return self.get_state(segment_index + 1)

    def export(self) -> List[Dict[str, Any]]:
        """
        Exports the entire timeline as a list of plain dictionaries,
        suitable for JSON persistence.
        """

        return [state.to_dict() for state in self.states]

    def __len__(self):

        return len(self.states)
