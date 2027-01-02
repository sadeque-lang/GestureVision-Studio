from pathlib import Path
from types import SimpleNamespace

import pytest

from itsgiving.core.models import Handedness
from itsgiving.inference.mediapipe import MediaPipeHandDetector


def points():
    return tuple(
        SimpleNamespace(x=index / 21, y=index / 42, z=index / 84)
        for index in range(21)
    )


def test_converter_maps_landmarks_and_left_handedness():
    category = SimpleNamespace(category_name="Left", score=0.93)
    result = SimpleNamespace(hand_landmarks=[points()], handedness=[[category]])
    observations = MediaPipeHandDetector.convert_result(result, 123)
    assert len(observations) == 1
    observation = observations[0]
    assert observation.timestamp_ms == 123
    assert observation.handedness is Handedness.LEFT
    assert observation.handedness_score == pytest.approx(0.93)
    assert observation.track_id == "hand:left"
    assert len(observation.landmarks) == 21
    assert observation.landmarks[20].x == pytest.approx(20 / 21)


def test_converter_handles_unknown_handedness():
    result = SimpleNamespace(hand_landmarks=[points()], handedness=[])
    observation = MediaPipeHandDetector.convert_result(result, 7)[0]
    assert observation.handedness is Handedness.UNKNOWN
    assert observation.track_id == "hand:0"


def test_converter_rejects_invalid_landmark_count():
    result = SimpleNamespace(hand_landmarks=[points()[:20]], handedness=[])
    with pytest.raises(ValueError, match="21 landmarks"):
        MediaPipeHandDetector.convert_result(result, 7)


def test_detector_validates_configuration_and_model_path(tmp_path: Path):
    with pytest.raises(ValueError, match="max_hands"):
        MediaPipeHandDetector(tmp_path / "hand.task", max_hands=0)
    with pytest.raises(ValueError, match="confidence"):
        MediaPipeHandDetector(tmp_path / "hand.task", min_tracking_confidence=1.5)
    detector = MediaPipeHandDetector(tmp_path / "missing.task")
    with pytest.raises(FileNotFoundError):
        detector.start()
    detector.stop()
    detector.stop()


def test_detector_requires_start_before_detect():
    detector = MediaPipeHandDetector("hand.task")
    with pytest.raises(RuntimeError, match="not started"):
        detector.detect(SimpleNamespace())
