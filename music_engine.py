import numpy as np
from scipy.io.wavfile import write


class MusicEngine:
    """
    MusicEngine generates adaptive ambient soundscapes
    based on blended emotional context.
    """

    def __init__(self, sample_rate=44100):

        self.sample_rate = sample_rate

        # ----------------------
        # EMOTION MUSIC PROFILES
        # ----------------------
        self.emotion_music_profile = {

            "joy": {
                "base_freq": 600,
                "tempo": 1.2,
                "intensity": 1.0,
                "texture": "bright"
            },

            "sadness": {
                "base_freq": 220,
                "tempo": 0.7,
                "intensity": 0.6,
                "texture": "soft"
            },

            "anger": {
                "base_freq": 800,
                "tempo": 1.5,
                "intensity": 1.3,
                "texture": "aggressive"
            },

            "fear": {
                "base_freq": 300,
                "tempo": 0.8,
                "intensity": 0.9,
                "texture": "dissonant"
            },

            "love": {
                "base_freq": 440,
                "tempo": 0.9,
                "intensity": 0.7,
                "texture": "warm"
            },

            "surprise": {
                "base_freq": 700,
                "tempo": 1.3,
                "intensity": 1.1,
                "texture": "sharp"
            },

            "neutral": {
                "base_freq": 350,
                "tempo": 1.0,
                "intensity": 0.8,
                "texture": "balanced"
            }
        }

        self.scene_profiles = {

            "romance": {
                "tempo_mult": 0.9,
                "intensity_mult": 0.8,
                "pulse_mult": 0.5
            },

            "drama": {
                "tempo_mult": 0.8,
                "intensity_mult": 1.0,
                "pulse_mult": 0.7
            },

            "action": {
                "tempo_mult": 1.4,
                "intensity_mult": 1.3,
                "pulse_mult": 1.6
            },

            "horror": {
                "tempo_mult": 0.9,
                "intensity_mult": 1.2,
                "pulse_mult": 1.3
            },

            "mystery": {
                "tempo_mult": 0.7,
                "intensity_mult": 0.9,
                "pulse_mult": 0.4
            },

            "general": {
                "tempo_mult": 1.0,
                "intensity_mult": 1.0,
                "pulse_mult": 1.0
            }
        }
        
        self.atmosphere_profiles = {

            "wonder": 1.1,
            "awe": 1.25,
            "mysticism": 0.9,
            "isolation": 0.75,
            "dread": 1.3,
            "suspense": 1.2,
            "chaos": 1.4,
            "hope": 1.05,
            "tranquility": 0.7,
            "majesty": 1.15,
            "neutral": 1.0
        }



    def generate_music(
        self,
        emotion_vector,
        scene_type="general",
        atmosphere="neutral",
        arc_stage="setup",
        duration=4,
        is_climax=False,
        is_release=False,
        ambient_memory=None,
        previous_music_state=None
    ):
    
            
        # BLENDED EMOTION PROFILE
        blended_frequency = 0
        blended_intensity = 0
        blended_tempo = 0
        for emotion, weight in emotion_vector.items():
        
            profile = self.emotion_music_profile.get(
                emotion,
                self.emotion_music_profile["neutral"]
            )
            blended_frequency += (
                profile["base_freq"] * weight
            )
            blended_intensity += (
                profile["intensity"] * weight
            )
            blended_tempo += (
                profile["tempo"] * weight
            )
        # ----------------------
        # SCENE INTELLIGENCE
        # ----------------------
        scene_profile = self.scene_profiles.get(
            scene_type,
            self.scene_profiles["general"]
        )
        blended_tempo *= scene_profile["tempo_mult"]
        blended_intensity *= scene_profile["intensity_mult"]
        # ----------------------
        # ATMOSPHERE INTELLIGENCE
        # ----------------------
        atmosphere_mult = (
            self.atmosphere_profiles.get(
                atmosphere,
                1.0
            )
        )
        blended_intensity *= atmosphere_mult
        # ----------------------
        # ARC STAGE INTELLIGENCE
        # ----------------------
        arc_profiles = {
        
            "setup": 0.8,
            "inciting_incident": 1.0,
            "rising_action": 1.15,
            "climax": 1.4,
            "resolution": 0.75
        }
        blended_intensity *= (
            arc_profiles.get(
                arc_stage,
                1.0
            )
        )
        # ----------------------
        # AMBIENT MEMORY
        # ----------------------
        if ambient_memory:
        
            blended_intensity = (
                blended_intensity * 0.7
                + ambient_memory["intensity"] * 0.3
            )
            blended_tempo = (
                blended_tempo * 0.8
                + ambient_memory["tempo"] * 0.2
            )
        # ----------------------
        # INTERPOLATION
        # ----------------------
        if previous_music_state:
        
            blended_intensity = (
                blended_intensity * 0.6
                + previous_music_state["intensity"] * 0.4
            )
            blended_tempo = (
                blended_tempo * 0.7
                + previous_music_state["tempo"] * 0.3
            )
        # ----------------------
        # CLIMAX
        # ----------------------
        if is_climax:
        
            blended_intensity *= 1.4
            blended_tempo *= 1.2
        # ----------------------
        # RELEASE
        # ----------------------
        if is_release:
        
            blended_intensity *= 0.75
            blended_tempo *= 0.85
        # ----------------------
        # GENERATE AUDIO
        # ----------------------
        dominant_emotion = max(
            emotion_vector,
            key=emotion_vector.get
        )
        
        tone = self._generate_chord(
            blended_frequency,
            duration,
            dominant_emotion,
            blended_intensity,
            blended_tempo
        )
        tone = self._apply_scene_texture(
            tone,
            scene_type,
            atmosphere,
            blended_intensity,
            blended_tempo
        )
        tone = self._apply_fade(tone)
        filename = "blended_storytone.wav"
        max_amp = np.max(np.abs(tone))
        if max_amp > 0:
            tone = tone / max_amp
        write(
            filename,
            self.sample_rate,
            tone.astype(np.float32)
        )
        return filename

    def _generate_chord(
        self,
        base_freq,
        duration,
        emotion,
        intensity,
        tempo
    ):

        t = np.linspace(
            0,
            duration,
            int(self.sample_rate * duration),
            False
        )

        # ----------------------
        # HARMONIC STRUCTURES
        # ----------------------
        if emotion in ["joy", "surprise"]:

            # Major chord
            freq1 = base_freq
            freq2 = base_freq * 1.25
            freq3 = base_freq * 1.5

        elif emotion == "sadness":

            # Minor chord
            freq1 = base_freq
            freq2 = base_freq * 1.2
            freq3 = base_freq * 1.5

        elif emotion == "fear":

            # Dissonant chord
            freq1 = base_freq
            freq2 = base_freq * 1.1
            freq3 = base_freq * 1.6

        elif emotion == "anger":

            # Aggressive harmonic spacing
            freq1 = base_freq
            freq2 = base_freq * 1.3
            freq3 = base_freq * 1.7

        elif emotion == "love":

            # Warm harmonic spacing
            freq1 = base_freq
            freq2 = base_freq * 1.25
            freq3 = base_freq * 1.4

        else:

            # Neutral ambient chord
            freq1 = base_freq
            freq2 = base_freq * 1.2
            freq3 = base_freq * 1.4

        # ----------------------
        # GENERATE WAVES
        # ----------------------
        wave1 = np.sin(2 * np.pi * freq1 * t)
        wave2 = np.sin(2 * np.pi * freq2 * t)
        wave3 = np.sin(2 * np.pi * freq3 * t)

        # Ambient background layer
        ambient_freq = base_freq * 0.5

        ambient = 0.3 * np.sin(
            2 * np.pi * ambient_freq * t
        )

        # ----------------------
        # COMBINE WAVES
        # ----------------------
        chord = (wave1 + wave2 + wave3 + ambient) / 4

        # ----------------------
        # APPLY INTENSITY
        # ----------------------
        # Dynamic emotional energy
        energy_curve = 0.7 + (intensity * 0.6)

        chord = chord * energy_curve

        # ----------------------
        # APPLY TEMPO MODULATION
        # ----------------------
        # Dynamic modulation depth
        mod_depth = 0.3 + (intensity * 0.4)

        modulator = (
            1 - mod_depth
        ) + mod_depth * np.sin(
            2 * np.pi * (0.3 * blended_safe(tempo)) * t
        )

        chord = chord * modulator

        # Narrative tension pulse
        pulse_freq = 2 + (tempo * 2)

        pulse = 0.05 * np.sin(
            2 * np.pi * pulse_freq * t
        )

        chord = chord + pulse

        # Soft atmospheric texture
        atmosphere = 0.01 * np.random.randn(len(chord))

        chord = chord + atmosphere

        # ----------------------
        # TEXTURE EFFECTS
        # ----------------------
        if emotion == "sadness":

            chord = chord * 0.6

        elif emotion == "anger":

            chord = chord * 1.2

        elif emotion == "fear":

            noise_strength = 0.01 + (intensity * 0.03)

            noise = noise_strength * np.random.randn(len(chord))
            
            chord = chord + noise

        elif emotion == "love":

            chord = chord * 0.8

        return chord
    
    def _apply_scene_texture(
        self,
        chord,
        scene_type,
        atmosphere,
        intensity,
        tempo
    ):

        # Horror
        if scene_type == "horror":

            noise_strength = (
                0.02 + intensity * 0.04
            )

            noise = (
                noise_strength *
                np.random.randn(len(chord))
            )

            chord += noise

        # Action
        elif scene_type == "action":

            t = np.linspace(
                0,
                len(chord) / self.sample_rate,
                len(chord),
                False
            )

            pulse_freq = 4 + tempo * 3

            pulse = (
                0.08 *
                np.sin(
                    2 * np.pi *
                    pulse_freq *
                    t
                )
            )

            chord += pulse

        # Romance
        elif scene_type == "romance":

            chord *= 0.85

        # Mystery
        elif scene_type == "mystery":

            t = np.linspace(
                0,
                len(chord) / self.sample_rate,
                len(chord),
                False
            )

            drone = (
                0.15 *
                np.sin(
                    2 * np.pi *
                    40 *
                    t
                )
            )

            chord += drone

        # Drama
        elif scene_type == "drama":

            chord *= 0.75

        # Atmosphere Enhancements

        t = np.linspace(
            0,
            len(chord) / self.sample_rate,
            len(chord),
            False
        )
        
        # ----------------------
        # WONDER
        # ----------------------
        if atmosphere == "wonder":
        
            shimmer = (
                0.08 *
                np.sin(
                    2 * np.pi *
                    1200 *
                    t
                )
            )
        
            chord += shimmer
        
        # ----------------------
        # AWE
        # ----------------------
        elif atmosphere == "awe":
        
            chord *= 1.15
        
            low_pad = (
                0.12 *
                np.sin(
                    2 * np.pi *
                    80 *
                    t
                )
            )
        
            chord += low_pad
        
        # ----------------------
        # MAJESTY
        # ----------------------
        elif atmosphere == "majesty":
        
            chord *= 1.25
        
            grand_layer = (
                0.15 *
                np.sin(
                    2 * np.pi *
                    60 *
                    t
                )
            )
        
            chord += grand_layer
        
        # ----------------------
        # ISOLATION
        # ----------------------
        elif atmosphere == "isolation":
        
            chord *= 0.65
        
        # ----------------------
        # DREAD
        # ----------------------
        elif atmosphere == "dread":
        
            drone = (
                0.15 *
                np.sin(
                    2 * np.pi *
                    35 *
                    t
                )
            )
        
            noise = (
                0.02 *
                np.random.randn(len(chord))
            )
        
            chord += drone + noise
        
        # ----------------------
        # CHAOS
        # ----------------------
        elif atmosphere == "chaos":
        
            distortion = (
                1 +
                0.25 *
                np.sin(
                    2 * np.pi *
                    8 *
                    t
                )
            )
        
            chord *= distortion
        
        # ----------------------
        # TRANQUILITY
        # ----------------------
        elif atmosphere == "tranquility":
        
            chord *= 0.6
        
        # ----------------------
        # HOPE
        # ----------------------
        elif atmosphere == "hope":
        
            chord *= 1.05

        return chord

    def _apply_fade(self, wave):

        fade_length = int(0.1 * len(wave))

        fade_in = np.linspace(0, 1, fade_length)
        fade_out = np.linspace(1, 0, fade_length)

        wave[:fade_length] *= fade_in
        wave[-fade_length:] *= fade_out

        return wave


def blended_safe(value):
    """
    Prevents invalid or extremely tiny blended values.
    """

    return max(value, 0.01)