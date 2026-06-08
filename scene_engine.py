class SceneEngine:

    def __init__(self):

        self.scene_keywords = {

            "romance": [
                "love",
                "kiss",
                "embrace",
                "heart",
                "romantic"
            ],

            "action": [
                "fight",
                "battle",
                "attack",
                "run",
                "explosion"
            ],

            "mystery": [
                "unknown",
                "secret",
                "clue",
                "mysterious"
            ],

            "horror": [
                "blood",
                "scream",
                "shadow",
                "dark",
                "fear"
            ],

            "drama": [
                "cry",
                "loss",
                "goodbye",
                "alone",
                "pain"
            ]
        }

    def detect_scene(
        self,
        text,
        emotion=None
    ):

        text = text.lower()

        scores = {}

        for scene, keywords in self.scene_keywords.items():

            score = sum(
                keyword in text
                for keyword in keywords
            )

            scores[scene] = score

        best_scene = max(scores, key=scores.get)

        if scores[best_scene] == 0:

            emotion_scene_map = {
            
                "love": "romance",
    
                "sadness": "drama",
    
                "fear": "horror",
    
                "anger": "action",
    
                "joy": "general",
    
                "neutral": "general",
    
                "surprise": "mystery"
            }

            return emotion_scene_map.get(
                emotion,
                "general"
            )

        return best_scene