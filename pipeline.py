from emotion_engine import EmotionEngine
from music_engine import MusicEngine
from pydub import AudioSegment
from nltk.tokenize import sent_tokenize
from scene_engine import SceneEngine
from arc_engine import ArcEngine
from atmosphere_engine import AtmosphereEngine
from memory_engine import StoryMemory
from character_engine import CharacterEngine
from character_intelligence import CharacterIntelligence
from narrative_state import NarrativeState
from timeline_engine import StoryTimeline
import copy
import nltk
import os

nltk.download('punkt')
nltk.download('punkt_tab')


class StoryPipeline:
    """
    Orchestrates the full flow:
    Story -> Emotion detection -> Music generation -> Audio stitching
    """

    def __init__(self):
        self.emotion_engine = EmotionEngine()
        self.music_engine = MusicEngine()
        self.scene_engine = SceneEngine()
        self.arc_engine = ArcEngine()
        self.atmosphere_engine = AtmosphereEngine()
        self.memory_engine = StoryMemory()
        self.character_engine = CharacterEngine()
        self.character_intelligence = CharacterIntelligence(
            self.character_engine
        )
        self.timeline = StoryTimeline()

    def process_story(self, story_text):
        """
        Takes full story text and returns:
        - final audio file
        - emotion timeline
        """

        # 1. Split story into segments
        parts = self._split_story(story_text)

        # 2. Create timeline memory
        emotion_timeline = []

        final_audio = AudioSegment.silent(duration=0)

        previous_intensity = 0

        ambient_memory = {
            "intensity": 0.0,
            "tempo": 1.0
        }

        previous_music_state = {
            "intensity": 0.5,
            "tempo": 1.0
        }

        for idx, part in enumerate(parts):

            if not part.strip():
                continue

            

            # 3. Rich emotion analysis
            analysis = self.emotion_engine.analyze_emotion(part)

            dominant_emotion = analysis["dominant_emotion"]

            scene_type = self.scene_engine.detect_scene(
                part,
                dominant_emotion
            )
            
            arc_stage = (
                self.arc_engine.detect_arc_stage(
                    idx,
                    len(parts)
                )
            )

            atmosphere = (
               self.atmosphere_engine
               .detect_atmosphere(part)
            )

            characters = (
                self.character_intelligence
                .process_segment(part, idx)
            )

            self.memory_engine.update(
                dominant_emotion,
                scene_type,
                atmosphere
            )

            emotion_vector = analysis["emotion_vector"]

            confidence = analysis["confidence"]

            current_intensity = confidence

            tension_delta = current_intensity - previous_intensity

            # Detect emotional climax
            is_climax = tension_delta > 0.25

            # Detect emotional release
            is_release = tension_delta < -0.2

            print(
                f"[Pipeline] Segment {idx+1}: "
                f"{arc_stage} | "
                f"{scene_type} | "
                f"{atmosphere} | "
                f"{dominant_emotion}"
                f"{characters}"
            )

            # 4. Store emotional state
            emotion_timeline.append({
                "segment_id": idx + 1,
                "text": part.strip(),
                "analysis": analysis,
                "tension_delta": round(tension_delta, 4),
                "is_climax": is_climax,
                "is_release": is_release,
                "scene_type": scene_type,
                "arc_stage": arc_stage,
                "atmosphere": atmosphere,
                "memory_depth": len(
                    self.memory_engine.memory[
                        "emotion_history"
                    ]
                ),
                "characters": characters,
                
           })

            # 4b. Build the standard NarrativeState representation
            character_importance = {
                name: self.character_intelligence.get_importance(name)
                for name in characters
            }

            narrative_state = NarrativeState(
                segment_index=idx,
                text=part.strip(),
                emotion=dominant_emotion,
                confidence=confidence,
                emotion_vector=emotion_vector,
                scene=scene_type,
                arc=arc_stage,
                atmosphere=atmosphere,
                characters=characters,
                importance=character_importance,
                memory=copy.deepcopy(self.memory_engine.get_memory()),
                is_climax=is_climax,
                is_release=is_release
            )

            self.timeline.add_state(narrative_state)

            # 5. Generate music
            # Adaptive duration based on narrative weight
            word_count = len(part.split())

            duration = max(
                2,
                min(
                    8,
                    word_count / 4
                )
            )

            # Emotional amplification
            duration += confidence * 2

            audio_file = self.music_engine.generate_music(
                emotion_vector=emotion_vector,
                scene_type=scene_type,
                atmosphere=atmosphere,
                arc_stage=arc_stage,
                duration=duration,
                is_climax=is_climax,
                is_release=is_release,
                ambient_memory=ambient_memory,
                previous_music_state=previous_music_state
            )

            # 6. Load audio
            segment = AudioSegment.from_wav(audio_file)

            # 7. Smooth transition using crossfade
            if len(final_audio) == 0:
                final_audio = segment
            else:
                final_audio = final_audio.append(
                    segment,
                    crossfade=800
                )
            # UPDATE PREVIOUS INTENSITY
            previous_intensity = current_intensity

            # Update transition interpolation state
            previous_music_state["intensity"] = current_intensity
            previous_music_state["tempo"] = confidence

            # Update ambient continuity memory
            ambient_memory["intensity"] = (
                ambient_memory["intensity"] * 0.6
                + current_intensity * 0.4
            )

            ambient_memory["tempo"] = (
                ambient_memory["tempo"] * 0.7
                + confidence * 0.3
            )

        # 8. Export final soundtrack
        output_file = "final_storytone.wav"

        final_audio.export(
            output_file,
            format="wav"
        )

        # DEBUG: Print emotional timeline
        print("\n========== EMOTION TIMELINE ==========")

        for item in emotion_timeline:
            print(item)

        print("======================================\n")

        print("\n========== STORY MEMORY ==========")

        print(
            self.memory_engine.get_memory()
        )

        print("==================================\n")
        
        print(
            self.character_engine
            .get_character_memory()
        )

        return output_file, emotion_timeline

    def _split_story(self, story_text):
        """
        Splits story into proper sentences.
        """

        return sent_tokenize(story_text)
    