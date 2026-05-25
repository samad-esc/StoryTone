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

    def generate_music(
            self,
            emotion_vector,
            duration=4,
            is_climax=False,
            is_release=False,
            ambient_memory=None,
            previous_music_state=None
        ):

        # ----------------------
        # BLENDED MUSIC PARAMETERS
        # ----------------------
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

            # Apply ambient continuity memory
            if ambient_memory:

                blended_intensity = (
                    blended_intensity * 0.7
                    + ambient_memory["intensity"] * 0.3
                )

                blended_tempo = (
                    blended_tempo * 0.8
                    + ambient_memory["tempo"] * 0.2
                )

            # Smooth cinematic interpolation
            if previous_music_state:

                blended_intensity = (
                    blended_intensity * 0.6
                    + previous_music_state["intensity"] * 0.4
                )

                blended_tempo = (
                    blended_tempo * 0.7
                    + previous_music_state["tempo"] * 0.3
                )

            # Cinematic climax amplification
            if is_climax:

                blended_intensity *= 1.4
                blended_tempo *= 1.2

            # Emotional release softening
            if is_release:

                blended_intensity *= 0.75
                blended_tempo *= 0.85

        # ----------------------
        # GENERATE ADAPTIVE CHORD
        # ----------------------
        tone = self._generate_chord(
            blended_frequency,
            duration,
            "neutral",
            blended_intensity,
            blended_tempo
        )

        # ----------------------
        # APPLY FADE
        # ----------------------
        tone = self._apply_fade(tone)

        # ----------------------
        # EXPORT AUDIO
        # ----------------------
        filename = "blended_storytone.wav"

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