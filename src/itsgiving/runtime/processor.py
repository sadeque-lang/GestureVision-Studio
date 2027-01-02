"""End-to-end inference, reaction scheduling and frame compositing stage."""
from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol

from itsgiving.core.engine import GestureReactionEngine
from itsgiving.core.models import HandObservation
from itsgiving.core.pipeline import FramePacket
from itsgiving.media.assets import AssetCatalog, DecodedFrame
from itsgiving.media.compositor import OverlayPlacement, ReactionCompositor


class HandDetector(Protocol):
    """Adapter contract for a hand-landmark inference backend."""

    def detect(self, frame: FramePacket) -> Iterable[HandObservation]: ...


class ReactionFrameProcessor:
    """Process camera frames and composite due user reaction assets.

    Detector timestamps must share the monotonic millisecond timebase with
    ``FramePacket.timestamp_ns``. Detection can be disabled independently of
    camera/output operation; pending scheduled reactions still become visible.
    """

    def __init__(
        self,
        detector: HandDetector,
        engine: GestureReactionEngine,
        assets: AssetCatalog,
        compositor: ReactionCompositor | None = None,
        placement: OverlayPlacement | None = None,
        loop_animations: bool = True,
    ) -> None:
        self.detector = detector
        self.engine = engine
        self.assets = assets
        self.compositor = compositor or ReactionCompositor()
        self.placement = placement or OverlayPlacement()
        self.loop_animations = loop_animations
        self.detection_enabled = True
        self._active_frames: tuple[DecodedFrame, ...] = ()
        self._active_started_ms = 0

    def start(self) -> None:
        """Start the detector when this processor is attached to the runtime."""
        start = getattr(self.detector, "start", None)
        if callable(start):
            start()

    def stop(self) -> None:
        """Release detector resources after the runtime worker has stopped."""
        stop = getattr(self.detector, "stop", None)
        if callable(stop):
            stop()

    def set_detection_enabled(self, enabled: bool) -> None:
        self.detection_enabled = bool(enabled)
        if not self.detection_enabled:
            self.engine.process(())

    def reset(self) -> None:
        self.engine.reset()
        self._active_frames = ()
        self._active_started_ms = 0

    def __call__(self, frame: FramePacket) -> FramePacket:
        now_ms = frame.timestamp_ns // 1_000_000
        observations = tuple(self.detector.detect(frame)) if self.detection_enabled else ()
        self.engine.process(observations)
        due = self.engine.pop_due(now_ms)
        if due:
            selected = max(
                due,
                key=lambda reaction: (
                    reaction.priority,
                    reaction.due_timestamp_ms,
                    reaction.gesture_id,
                ),
            )
            try:
                self._active_frames = self.assets.load(selected.asset_id)
            except (KeyError, OSError, RuntimeError, ValueError) as exc:
                raise RuntimeError(
                    f"Could not load reaction asset {selected.asset_id!r}"
                ) from exc
            self._active_started_ms = now_ms

        overlay = self._current_frame(now_ms)
        if overlay is None:
            return frame
        return self.compositor.compose(frame, overlay, self.placement)

    def _current_frame(self, now_ms: int) -> DecodedFrame | None:
        if not self._active_frames:
            return None
        durations = tuple(max(10, frame.duration_ms) for frame in self._active_frames)
        total_duration = sum(durations)
        elapsed = max(0, now_ms - self._active_started_ms)
        if self.loop_animations:
            elapsed %= total_duration
        elif elapsed >= total_duration:
            return self._active_frames[-1]
        for decoded, duration in zip(self._active_frames, durations, strict=True):
            if elapsed < duration:
                return decoded
            elapsed -= duration
        return self._active_frames[-1]
