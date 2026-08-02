from itertools import combinations


class CharacterIntelligence:
    """
    Character Intelligence V2.

    Wraps the existing CharacterEngine to add narrative-level
    character understanding without changing its detection logic:

    - Character Memory (appearance count, first/latest appearance)
    - Character Importance (frequency + narrative persistence)
    - Character Co-occurrence (which characters appear together)
    - Character Timeline (which characters are present per segment)

    No ML. No LLM. Lightweight logic only.
    """

    def __init__(self, character_engine):

        self.character_engine = character_engine

        self.character_memory = {}

        self.co_occurrence = {}

        self.character_timeline = []

    def process_segment(self, text, segment_index):
        """
        Detects characters in a segment using the existing
        CharacterEngine, then updates memory, co-occurrence,
        and the character timeline.

        Returns the list of characters present in this segment.
        """

        detected = self.character_engine.detect_characters(text)

        present = sorted(set(detected))

        for name in present:

            if name not in self.character_memory:

                self.character_memory[name] = {
                    "appearance_count": 0,
                    "first_appearance": segment_index,
                    "latest_appearance": segment_index
                }

            self.character_memory[name]["appearance_count"] += 1
            self.character_memory[name]["latest_appearance"] = segment_index

        for name_a, name_b in combinations(present, 2):

            pair = tuple(sorted((name_a, name_b)))

            self.co_occurrence[pair] = (
                self.co_occurrence.get(pair, 0) + 1
            )

        self.character_timeline.append({
            "segment_index": segment_index,
            "characters": present
        })

        return present

    def get_importance(self, name):
        """
        Computes an importance score for a character using
        appearance frequency and narrative persistence.
        """

        if name not in self.character_memory:
            return 0.0

        data = self.character_memory[name]

        total_segments = len(self.character_timeline) or 1

        frequency = data["appearance_count"] / total_segments

        persistence = (
            data["latest_appearance"] - data["first_appearance"] + 1
        ) / total_segments

        importance = (frequency * 0.6) + (persistence * 0.4)

        return round(importance, 4)

    def get_all_importance(self):
        """
        Returns importance scores for every tracked character.
        """

        return {
            name: self.get_importance(name)
            for name in self.character_memory
        }

    def get_co_occurrence(self):
        """
        Returns the character interaction graph as
        {"NameA-NameB": count} pairs.
        """

        return {
            f"{name_a}-{name_b}": count
            for (name_a, name_b), count in self.co_occurrence.items()
        }

    def get_character_memory(self):
        """
        Returns the full character memory dictionary.
        """

        return self.character_memory

    def get_timeline(self):
        """
        Returns the ordered per-segment character timeline.
        """

        return self.character_timeline
