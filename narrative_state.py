from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Any


@dataclass
class NarrativeState:
    """
    Standard representation of story understanding for a single
    narrative segment.

    This object is the shared representation that future engines
    (Composer Strategy, Soundtrack Blueprint, Music Generation)
    are meant to consume, replacing loosely passed variables with
    one clean data model.
    """

    segment_index: int
    text: str

    emotion: str
    confidence: float
    emotion_vector: Dict[str, float]

    scene: str
    arc: str
    atmosphere: str

    characters: List[str] = field(default_factory=list)
    importance: Dict[str, float] = field(default_factory=dict)

    memory: Dict[str, Any] = field(default_factory=dict)

    is_climax: bool = False
    is_release: bool = False

    timestamp: str = field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializes the NarrativeState to a plain, JSON-friendly
        dictionary.
        """

        return asdict(self)
