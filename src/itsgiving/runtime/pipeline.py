"""Threaded capture-to-output runtime with bounded latest-frame buffering."""
from __future__ import annotations

from collections.abc import Callable
from threading import Event, RLock, Thread

from itsgiving.core.pipeline import FramePacket, FrameSink, FrameSource, LatestFrameBuffer

FrameTransform = Callable[[FramePacket], FramePacket | None]


class CameraPipelineRuntime:
    """Coordinate a capture source, optional transform and output sink.

    Capture and output run on separate daemon threads. The one-slot buffer
    discards stale frames under load so latency does not grow without bound.
    Worker failures stop both loops and are exposed through ``failure``.
    """

    def __init__(self, source: FrameSource, sink: FrameSink, width: int, height: int, fps: int, transform: FrameTransform | None = None) -> None:
        if min(width, height, fps) < 1:
            raise ValueError("width, height and fps must be positive")
        self.source = source
        self.sink = sink
        self.width = width
        self.height = height
        self.fps = fps
        self.transform = transform
        self._lock = RLock()
        self._stop = Event()
        self._buffer = LatestFrameBuffer()
        self._capture_thread: Thread | None = None
        self._output_thread: Thread | None = None
        self._started = False
        self._failure: Exception | None = None

    @property
    def running(self) -> bool:
        with self._lock:
            return self._started and not self._stop.is_set()

    @property
    def failure(self) -> Exception | None:
        with self._lock:
            return self._failure

    def start(self) -> None:
        with self._lock:
            if self._started:
                return
            self._stop = Event()
            self._buffer = LatestFrameBuffer()
            self._failure = None
            self.source.start()
            sink_started = False
            try:
                self.sink.start(self.width, self.height, self.fps)
                sink_started = True
                transform_start = getattr(self.transform, "start", None)
                if callable(transform_start):
                    transform_start()
            except Exception:
                try:
                    if sink_started:
                        self.sink.stop()
                finally:
                    self.source.stop()
                raise
            self._started = True
            self._capture_thread = Thread(target=self._capture_loop, name="gesturevision-capture", daemon=True)
            self._output_thread = Thread(target=self._output_loop, name="gesturevision-output", daemon=True)
            self._output_thread.start()
            self._capture_thread.start()

    def _fail(self, error: Exception) -> None:
        with self._lock:
            if self._failure is None:
                self._failure = error
            self._stop.set()
            self._buffer.close()

    def _capture_loop(self) -> None:
        try:
            while not self._stop.is_set():
                frame = self.source.read(timeout_ms=100)
                if frame is not None:
                    self._buffer.publish(frame)
        except (RuntimeError, ValueError, OSError) as exc:
            self._fail(exc)
        finally:
            self._buffer.close()

    def _output_loop(self) -> None:
        try:
            while True:
                frame = self._buffer.take(timeout=0.1)
                if frame is None:
                    if self._stop.is_set():
                        break
                    continue
                output = self.transform(frame) if self.transform else frame
                if output is not None:
                    self.sink.write(output)
        except (RuntimeError, ValueError, OSError) as exc:
            self._fail(exc)

    def stop(self, timeout: float = 2.0) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        with self._lock:
            if not self._started:
                return
            self._stop.set()
            self._buffer.close()
            capture_thread = self._capture_thread
            output_thread = self._output_thread
        self.source.stop()
        for thread in (capture_thread, output_thread):
            if thread is not None:
                thread.join(timeout=timeout)
                if thread.is_alive():
                    raise TimeoutError(f"Pipeline worker did not stop: {thread.name}")
        try:
            transform_stop = getattr(self.transform, "stop", None)
            if callable(transform_stop):
                transform_stop()
        finally:
            try:
                self.sink.stop()
            finally:
                with self._lock:
                    self._started = False
                    self._capture_thread = None
                    self._output_thread = None
        if self.failure is not None:
            raise RuntimeError("Camera pipeline worker failed") from self.failure

    def close(self) -> None:
        self.stop()
