import pytest

from itsgiving.core.gestures import LandmarkTemplateClassifier, extract_hand_features
from itsgiving.core.models import HandObservation, Landmark


def observation(points=None, timestamp=100, track_id="hand-1"):
    if points is None:
        points = tuple(
            Landmark((index % 5) * 0.1, (index // 5) * 0.1, (index % 3) * 0.02)
            for index in range(21)
        )
    return HandObservation(timestamp, tuple(points), track_id=track_id)


def test_features_are_translation_and_uniform_scale_invariant():
    base = observation()
    transformed = tuple(
        Landmark(point.x * 2.5 + 7, point.y * 2.5 - 3, point.z * 2.5 + 1)
        for point in base.landmarks
    )
    assert extract_hand_features(base) == pytest.approx(
        extract_hand_features(observation(transformed))
    )


def test_classifier_recognizes_registered_pose():
    classifier = LandmarkTemplateClassifier()
    classifier.register("open-hand", observation())
    result = classifier.classify(observation(timestamp=250, track_id="left-hand"))
    assert result is not None
    assert result.gesture_id == "open-hand"
    assert result.confidence == pytest.approx(1.0)
    assert result.timestamp_ms == 250
    assert result.track_id == "left-hand"


def test_classifier_rejects_pose_outside_threshold():
    classifier = LandmarkTemplateClassifier(max_distance=0.05)
    classifier.register("open-hand", observation())
    points = list(observation().landmarks)
    points[20] = Landmark(points[20].x + 2, points[20].y, points[20].z)
    assert classifier.classify(observation(points)) is None


def test_classifier_uses_stable_id_tiebreak_and_supports_removal():
    classifier = LandmarkTemplateClassifier()
    classifier.register("zeta", observation())
    classifier.register("alpha", observation())
    assert classifier.classify(observation()).gesture_id == "alpha"
    assert classifier.remove("alpha")
    assert classifier.classify(observation()).gesture_id == "zeta"
    assert classifier.remove("zeta")
    assert classifier.classify(observation()) is None


def test_feature_extractor_rejects_zero_span_hand():
    points = tuple(Landmark(0, 0, 0) for _ in range(21))
    with pytest.raises(ValueError, match="span"):
        extract_hand_features(observation(points))
