import re


class CharacterEngine:

    def __init__(self):

        self.characters = {}

    def detect_characters(self, text):

        words = re.findall(
            r'\b[A-Z][a-z]+\b',
            text
        )

        detected = []

        for word in words:

            if word not in self.characters:

                self.characters[word] = 0

            self.characters[word] += 1

            detected.append(word)

        return detected

    def get_character_memory(self):

        return self.characters