import pytest

from itsgiving.core.engine import GestureReactionEngine
from itsgiving.core.gestures import LandmarkTemplateClassifier
from itsgiving.core.models import HandObservation, Landmark
from itsgiving.core.reactions import ReactionBinding, ReactionScheduler


def pose(offset=0.0):
    return tuple(
        Landmark((index % 5) * 0.1 + offset, (index // 5) * 0.1, (index % 3) * 0.02)
        for index in range(21)
    )


def hand(points=None, timestamp=100, track_id="hand-1"):
    return HandObservation(timestamp, tuple(points or pose()), track_id=track_id)


def test_engine_gates_and_schedules_a_stable_custom_gesture():
    classifier = LandmarkTemplateClassifier()
    classifier.register("wave", hand())
    engine = GestureReactionEngine(
        classifier,
        [ReactionBinding("wave", "wave.webp", priority=2)],
        ReactionScheduler(delay_ms=250),
        required_frames=2,
        minimum_confidence=0.8,
        cooldown_ms=0,
    )
    assert engine.process([hand(timestamp=100)]) is None
    scheduled = engine.process([hand(timestamp=200)])
    assert scheduled is not None
    assert scheduled.asset_id == "wave.webp"
    assert scheduled.due_timestamp_ms == 450
    assert engine.pop_due(449) == ()
    assert engine.pop_due(450) == (scheduled,)
    assert engine.process([hand(timestamp=300)]) is None


def test_engine_resets_missing_tracks_and_can_trigger_again():
    classifier = LandmarkTemplateClassifier()
    classifier.register("wave", hand())
    engine = GestureReactionEngine(
        classifier,
        [ReactionBinding("wave", "wave.webp")],
        required_frames=2,
        minimum_confidence=0.8,
        cooldown_ms=0,
    )
    assert engine.process([hand(timestamp=100)]) is None
    assert engine.process([]) is None
    assert engine.process([hand(timestamp=200)]) is None
    assert engine.process([hand(timestamp=300)]) is not None


def test_engine_routes_simultaneous_hands_by_manual_priority():
    classifier = LandmarkTemplateClassifier(max_distance=0.4)
    open_hand = hand(track_id="left")
    fist_points = list(pose())
    fist_points[20] = Landmark(fist_points[20].x + 2, fist_points[20].y, fist_points[20].z)
    fist = hand(fist_points, track_id="right")
    classifier.register("open", open_hand)
    classifier.register("fist", fist)
    engine = GestureReactionEngine(
        classifier,
        [
            ReactionBinding("open", "open.png", priority=1),
            ReactionBinding("fist", "fist.png", priority=5),
        ],
        required_frames=1,
        minimum_confidence=0.0,
        cooldown_ms=0,
    )
    result = engine.process([open_hand, fist])
    assert result is not None
    assert result.asset_id == "fist.png"


def test_engine_reset_clears_per_hand_gate_state():
    classifier = LandmarkTemplateClassifier()
    classifier.register("wave", hand())
    engine = GestureReactionEngine(
        classifier,
        [ReactionBinding("wave", "wave.png")],
        required_frames=2,
        minimum_confidence=0.8,
        cooldown_ms=0,
    )
    assert engine.process([hand(timestamp=100)]) is None
    engine.reset()
    assert engine.process([hand(timestamp=200)]) is None


def test_engine_rejects_invalid_gate_settings():
    classifier = LandmarkTemplateClassifier()
    with pytest.raises(ValueError, match="required_frames"):
        GestureReactionEngine(classifier, [], required_frames=0)
