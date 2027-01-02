"""Scale-normalized landmark features and a deterministic template matcher."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, sqrt

from itsgiving.core.models import GestureCandidate, HandObservation

FEATURE_COUNT = 21 * 3


def extract_hand_features(observation: HandObservation) -> tuple[float, ...]:
    """Return wrist-relative XYZ landmarks normalized by hand span.

    Translation and uniform scale are removed. Hand orientation is deliberately
    preserved, so mirrored or rotated poses remain distinguishable templates.
    """
    wrist = observation.landmarks[0]
    relative = tuple(
        (point.x - wrist.x, point.y - wrist.y, point.z - wrist.z)
        for point in observation.landmarks
    )
    scale = max(sqrt(x * x + y * y) for x, y, _ in relative)
    if scale <= 1e-9:
        raise ValueError("hand landmarks have no measurable span")
    features = tuple(value / scale for point in relative for value in point)
    if len(features) != FEATURE_COUNT or not all(isfinite(value) for value in features):
        raise ValueError("invalid hand feature vector")
    return features


@dataclass(frozen=True, slots=True)
class GestureTemplate:
    gesture_id: str
    features: tuple[float, ...]

    def __post_init__(self) -> None:
        if not self.gesture_id.strip():
            raise ValueError("gesture_id cannot be empty")
        if len(self.features) != FEATURE_COUNT:
            raise ValueError(f"features must contain {FEATURE_COUNT} values")
        if not all(isfinite(value) for value in self.features):
            raise ValueError("features must be finite")


class LandmarkTemplateClassifier:
    """Nearest-template classifier for calibrated custom hand gestures."""

    def __init__(self, max_distance: float = 0.28) -> None:
        if not isfinite(max_distance) or max_distance <= 0:
            raise ValueError("max_distance must be positive and finite")
        self.max_distance = max_distance
        self._templates: dict[str, GestureTemplate] = {}

    def register(self, gesture_id: str, observation: HandObservation) -> GestureTemplate:
        template = GestureTemplate(gesture_id.strip(), extract_hand_features(observation))
        self._templates[template.gesture_id] = template
        return template

    def remove(self, gesture_id: str) -> bool:
        return self._templates.pop(gesture_id, None) is not None

    def classify(self, observation: HandObservation) -> GestureCandidate | None:
        if not self._templates:
            return None
        features = extract_hand_features(observation)
        ranked = []
        for gesture_id, template in self._templates.items():
            distance = sqrt(
                sum((left - right) ** 2 for left, right in zip(features, template.features, strict=True))
                / FEATURE_COUNT
            )
            ranked.append((distance, gesture_id))
        distance, gesture_id = min(ranked, key=lambda item: (item[0], item[1]))
        if distance > self.max_distance:
            return None
        confidence = max(0.0, min(1.0, 1.0 - distance / self.max_distance))
        return GestureCandidate(
            gesture_id=gesture_id,
            confidence=confidence,
            timestamp_ms=observation.timestamp_ms,
            track_id=observation.track_id,
        )
