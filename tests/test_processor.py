from pathlib import Path

from PIL import Image

from itsgiving.core.engine import GestureReactionEngine
from itsgiving.core.gestures import LandmarkTemplateClassifier
from itsgiving.core.models import HandObservation, Landmark
from itsgiving.core.pipeline import FramePacket
from itsgiving.core.reactions import ReactionBinding, ReactionScheduler
from itsgiving.media.assets import AssetCatalog
from itsgiving.runtime.processor import ReactionFrameProcessor


class FakeDetector:
    def __init__(self, observations):
        self.observations = tuple(observations)
        self.calls = 0

    def detect(self, frame):
        del frame
        self.calls += 1
        return self.observations


def hand(timestamp=100):
    points = tuple(
        Landmark((index % 5) * 0.1, (index // 5) * 0.1, (index % 3) * 0.02)
        for index in range(21)
    )
    return HandObservation(timestamp, points, track_id="hand-1")


def camera_frame(timestamp_ms):
    return FramePacket(
        sequence=timestamp_ms,
        timestamp_ns=timestamp_ms * 1_000_000,
        width=10,
        height=10,
        pixel_format="RGB24",
        payload=bytes(10 * 10 * 3),
    )


def processor_for(tmp_path: Path, delay_ms=0, image_path="reaction.png", frames=None):
    if frames is None:
        Image.new("RGBA", (2, 2), (255, 0, 0, 255)).save(tmp_path / image_path)
    else:
        frames[0].save(
            tmp_path / image_path,
            save_all=True,
            append_images=frames[1:],
            duration=[70, 130],
            loop=0,
        )
    assets = AssetCatalog(tmp_path)
    assets.register("reaction", image_path)
    observation = hand()
    classifier = LandmarkTemplateClassifier()
    classifier.register("wave", observation)
    engine = GestureReactionEngine(
        classifier,
        [ReactionBinding("wave", "reaction")],
        ReactionScheduler(delay_ms),
        required_frames=1,
        minimum_confidence=0.7,
        cooldown_ms=0,
    )
    detector = FakeDetector([observation])
    return ReactionFrameProcessor(detector, engine, assets), detector


def pixel(frame, x, y):
    offset = (y * frame.width + x) * 3
    return tuple(frame.payload[offset : offset + 3])


def test_processor_schedules_and_composites_a_static_reaction(tmp_path: Path):
    processor, detector = processor_for(tmp_path)
    result = processor(camera_frame(100))
    assert detector.calls == 1
    assert pixel(result, 7, 1)[0] > 240
    assert pixel(result, 0, 0) == (0, 0, 0)


def test_processor_respects_delay_and_detection_toggle(tmp_path: Path):
    processor, detector = processor_for(tmp_path, delay_ms=50)
    first = processor(camera_frame(100))
    assert pixel(first, 7, 1) == (0, 0, 0)
    processor.set_detection_enabled(False)
    second = processor(camera_frame(149))
    assert pixel(second, 7, 1) == (0, 0, 0)
    third = processor(camera_frame(150))
    assert pixel(third, 7, 1)[0] > 240
    assert detector.calls == 1


def test_processor_advances_animated_reaction_using_frame_durations(tmp_path: Path):
    frames = [
        Image.new("RGBA", (2, 2), (255, 0, 0, 255)),
        Image.new("RGBA", (2, 2), (0, 0, 255, 255)),
    ]
    processor, _ = processor_for(tmp_path, image_path="reaction.gif", frames=frames)
    first = processor(camera_frame(100))
    second = processor(camera_frame(170))
    assert pixel(first, 7, 1)[0] > 240
    assert pixel(second, 7, 1)[2] > 240


def test_processor_reset_clears_active_overlay(tmp_path: Path):
    processor, _ = processor_for(tmp_path)
    assert pixel(processor(camera_frame(100)), 7, 1)[0] > 240
    processor.set_detection_enabled(False)
    processor.reset()
    assert pixel(processor(camera_frame(101)), 7, 1) == (0, 0, 0)


class LifecycleDetector(FakeDetector):
    def __init__(self, observations):
        super().__init__(observations)
        self.started = False
        self.stopped = False

    def start(self):
        self.started = True

    def stop(self):
        self.stopped = True


def test_processor_lifecycle_starts_and_stops_detector(tmp_path: Path):
    processor, _ = processor_for(tmp_path)
    detector = LifecycleDetector([hand()])
    processor.detector = detector
    processor.start()
    processor.stop()
    assert detector.started and detector.stopped
