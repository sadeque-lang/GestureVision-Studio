from threading import Event

import pytest

from itsgiving.core.pipeline import FramePacket
from itsgiving.runtime.pipeline import CameraPipelineRuntime


class FakeSource:
    def __init__(self):
        self.stopped = Event()
        self.sequence = 0

    def start(self):
        self.stopped.clear()

    def read(self, timeout_ms=1000):
        del timeout_ms
        if self.stopped.is_set():
            return None
        self.sequence += 1
        return FramePacket(self.sequence, self.sequence, 2, 2, "RGB24", b"x" * 12)

    def stop(self):
        self.stopped.set()


class FakeSink:
    def __init__(self):
        self.frames = []
        self.started = False
        self.stopped = False
        self.received = Event()

    def start(self, width, height, fps):
        self.started = True

    def write(self, frame):
        self.frames.append(frame)
        self.received.set()

    def stop(self):
        self.stopped = True


def test_runtime_starts_captures_and_stops_cleanly():
    source, sink = FakeSource(), FakeSink()
    runtime = CameraPipelineRuntime(source, sink, 2, 2, 30)
    runtime.start()
    assert sink.received.wait(1)
    runtime.stop()
    assert sink.started and sink.stopped
    assert not runtime.running


def test_runtime_transform_can_drop_frames():
    source, sink = FakeSource(), FakeSink()
    runtime = CameraPipelineRuntime(source, sink, 2, 2, 30, transform=lambda frame: None)
    runtime.start()
    Event().wait(0.05)
    runtime.stop()
    assert sink.frames == []


def test_runtime_propagates_transform_failure():
    source, sink = FakeSource(), FakeSink()

    def fail(_frame):
        raise ValueError("transform failed")

    runtime = CameraPipelineRuntime(source, sink, 2, 2, 30, transform=fail)
    runtime.start()
    Event().wait(0.02)
    with pytest.raises(RuntimeError, match="worker failed"):
        runtime.stop()
    assert isinstance(runtime.failure, ValueError)
    assert sink.stopped


def test_runtime_rejects_invalid_dimensions():
    with pytest.raises(ValueError, match="positive"):
        CameraPipelineRuntime(FakeSource(), FakeSink(), 0, 2, 30)


class LifecycleTransform:
    def __init__(self):
        self.started = False
        self.stopped = False

    def start(self):
        self.started = True

    def __call__(self, frame):
        return frame

    def stop(self):
        self.stopped = True


def test_runtime_manages_transform_lifecycle():
    source, sink = FakeSource(), FakeSink()
    transform = LifecycleTransform()
    runtime = CameraPipelineRuntime(source, sink, 2, 2, 30, transform=transform)
    runtime.start()
    assert sink.received.wait(1)
    runtime.stop()
    assert transform.started and transform.stopped
