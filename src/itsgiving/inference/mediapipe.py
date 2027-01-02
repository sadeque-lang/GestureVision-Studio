"""MediaPipe Tasks VIDEO-mode hand landmark detector adapter."""
from __future__ import annotations

from math import isfinite
from pathlib import Path
from typing import Any

from itsgiving.core.models import Handedness, HandObservation, Landmark
from itsgiving.core.pipeline import FramePacket


class MediaPipeHandDetector:
    """Produce validated 21-point observations using MediaPipe Tasks.

    The model file is supplied by the user/application model manager and is
    deliberately not bundled in this package. Frames must be RGB24 and their
    monotonic nanosecond timestamps are converted to strictly increasing ms.
    """

    def __init__(
        self,
        model_path: str | Path,
        max_hands: int = 2,
        min_detection_confidence: float = 0.5,
        min_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        if not 1 <= max_hands <= 4:
            raise ValueError("max_hands must be between 1 and 4")
        for name, value in (
            ("min_detection_confidence", min_detection_confidence),
            ("min_presence_confidence", min_presence_confidence),
            ("min_tracking_confidence", min_tracking_confidence),
        ):
            if not isfinite(value) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")
        self.model_path = Path(model_path).expanduser()
        self.max_hands = max_hands
        self.min_detection_confidence = min_detection_confidence
        self.min_presence_confidence = min_presence_confidence
        self.min_tracking_confidence = min_tracking_confidence
        self._mediapipe: Any | None = None
        self._landmarker: Any | None = None
        self._last_timestamp_ms = -1

    def start(self) -> None:
        if self._landmarker is not None:
            return
        if not self.model_path.is_file():
            raise FileNotFoundError(self.model_path)
        try:
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
        except ImportError as exc:
            raise RuntimeError("Install GestureVision Studio with the 'inference' extra") from exc

        base_options = python.BaseOptions(model_asset_path=str(self.model_path))
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.min_detection_confidence,
            min_hand_presence_confidence=self.min_presence_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._mediapipe = mp
        self._last_timestamp_ms = -1

    def detect(self, frame: FramePacket) -> tuple[HandObservation, ...]:
        if self._landmarker is None or self._mediapipe is None:
            raise RuntimeError("MediaPipe hand detector is not started")
        if frame.pixel_format != "RGB24":
            raise ValueError("MediaPipe hand detector requires RGB24 frames")
        if len(frame.payload) != frame.width * frame.height * 3:
            raise ValueError("RGB24 frame payload length does not match dimensions")
        try:
            import numpy as np
        except ImportError as exc:
            raise RuntimeError("MediaPipe inference requires NumPy") from exc

        timestamp_ms = max(frame.timestamp_ns // 1_000_000, self._last_timestamp_ms + 1)
        self._last_timestamp_ms = timestamp_ms
        pixels = np.frombuffer(frame.payload, dtype=np.uint8).reshape(
            frame.height, frame.width, 3
        )
        image = self._mediapipe.Image(
            image_format=self._mediapipe.ImageFormat.SRGB,
            data=pixels,
        )
        result = self._landmarker.detect_for_video(image, timestamp_ms)
        return self.convert_result(result, timestamp_ms)

    @staticmethod
    def convert_result(result: Any, timestamp_ms: int) -> tuple[HandObservation, ...]:
        """Convert MediaPipe result objects into the stable core contract."""
        observations: list[HandObservation] = []
        hands = getattr(result, "hand_landmarks", ()) or ()
        handedness_groups = getattr(result, "handedness", ()) or ()
        for index, points in enumerate(hands):
            if len(points) != 21:
                raise ValueError("MediaPipe returned a hand without 21 landmarks")
            categories = handedness_groups[index] if index < len(handedness_groups) else ()
            category = categories[0] if categories else None
            name = str(getattr(category, "category_name", "unknown")).lower()
            handedness = (
                Handedness.LEFT if name == "left" else
                Handedness.RIGHT if name == "right" else Handedness.UNKNOWN
            )
            score = float(getattr(category, "score", 0.0)) if category else 0.0
            landmarks = tuple(Landmark(point.x, point.y, point.z) for point in points)
            track_id = f"hand:{handedness.value}" if handedness is not Handedness.UNKNOWN else f"hand:{index}"
            observations.append(
                HandObservation(
                    timestamp_ms=timestamp_ms,
                    landmarks=landmarks,
                    handedness=handedness,
                    handedness_score=score,
                    track_id=track_id,
                )
            )
        return tuple(observations)

    def stop(self) -> None:
        landmarker, self._landmarker = self._landmarker, None
        self._mediapipe = None
        self._last_timestamp_ms = -1
        if landmarker is not None:
            landmarker.close()

    close = stop
