class StoryMemory:

    def __init__(self):

        self.memory = {

            "emotion_history": [],
            "scene_history": [],
            "atmosphere_history": []
        }

    def update(
        self,
        emotion,
        scene,
        atmosphere
    ):

        self.memory[
            "emotion_history"
        ].append(emotion)

        self.memory[
            "scene_history"
        ].append(scene)

        self.memory[
            "atmosphere_history"
        ].append(atmosphere)

    def get_memory(self):

        return self.memory