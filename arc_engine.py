class ArcEngine:
    """
    Detects narrative arc stage
    based on segment position.
    """

    def __init__(self):
        pass

    def detect_arc_stage(
        self,
        segment_index,
        total_segments
    ):

        progress = (
            segment_index + 1
        ) / total_segments

        if progress < 0.20:
            return "setup"

        elif progress < 0.50:
            return "inciting_incident"

        elif progress < 0.80:
            return "rising_action"

        elif progress < 0.95:
            return "climax"

        else:
            return "resolution"