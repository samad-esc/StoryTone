class AtmosphereEngine:

    def __init__(self):

        self.atmosphere_keywords = {

            "wonder": [
                "beautiful",
                "sky",
                "stars",
                "dream",
                "light"
            ],

            "awe": [
                "massive",
                "giant",
                "endless",
                "vast",
                "towering"
            ],

            "mysticism": [
                "temple",
                "prophecy",
                "ancient",
                "ritual",
                "sacred"
            ],

            "isolation": [
                "alone",
                "empty",
                "desert",
                "lonely",
                "silent"
            ],

            "dread": [
                "shadow",
                "dark",
                "fear",
                "unknown",
                "beneath"
            ],

            "suspense": [
                "waiting",
                "approaching",
                "movement",
                "something",
                "watching"
            ],

            "chaos": [
                "battle",
                "explosion",
                "war",
                "panic",
                "attack"
            ],

            "hope": [
                "future",
                "promise",
                "chance",
                "believe",
                "begin"
            ],

            "tranquility": [
                "peace",
                "calm",
                "gentle",
                "quiet",
                "rest"
            ],

            "majesty": [
                "kingdom",
                "empire",
                "mountain",
                "throne",
                "grand"
            ]
        }

    def detect_atmosphere(self, text):

        text = text.lower()

        scores = {}

        for atmosphere, keywords in self.atmosphere_keywords.items():

            score = sum(
                text.count(word)
                for word in keywords
            )

            scores[atmosphere] = score

        best = max(
            scores,
            key=scores.get
        )

        if scores[best] == 0:
            return "neutral"

        return best