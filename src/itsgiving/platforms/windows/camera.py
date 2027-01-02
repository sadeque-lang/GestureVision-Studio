"""OpenCV camera source adapter (optional Windows extra)."""
from __future__ import annotations

from time import monotonic_ns
from typing import Any

from itsgiving.core.pipeline import FramePacket


class OpenCVCameraSource:
    """Capture RGB24 frames from a camera using OpenCV.

    OpenCV is imported lazily so the platform-neutral core stays dependency-free.
    The adapter owns the VideoCapture handle and always releases it on stop.
    """

    def __init__(self, camera_index: int = 0, width: int = 1280, height: int = 720, fps: int = 30) -> None:
        if camera_index < 0 or width < 1 or height < 1 or fps < 1:
            raise ValueError("camera index, dimensions and fps must be positive")
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self._capture: Any | None = None
        self._sequence = 0

    def start(self) -> None:
        if self._capture is not None:
            return
        try:
            import cv2
        except ImportError as exc:
            raise RuntimeError("Install GestureVision Studio with the 'windows' extra") from exc
        capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not capture.isOpened():
            capture.release()
            raise RuntimeError(f"Could not open camera index {self.camera_index}")
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        capture.set(cv2.CAP_PROP_FPS, self.fps)
        self._capture = capture
        self._sequence = 0

    def read(self, timeout_ms: int = 1000) -> FramePacket | None:
        del timeout_ms  # OpenCV read is blocking; caller should isolate it on a capture thread.
        if self._capture is None:
            raise RuntimeError("Camera source is not started")
        ok, bgr = self._capture.read()
        if not ok or bgr is None:
            return None
        import cv2
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        height, width = rgb.shape[:2]
        packet = FramePacket(
            sequence=self._sequence,
            timestamp_ns=monotonic_ns(),
            width=width,
            height=height,
            pixel_format="RGB24",
            payload=rgb.tobytes(),
        )
        self._sequence += 1
        return packet

    def stop(self) -> None:
        capture, self._capture = self._capture, None
        if capture is not None:
            capture.release()
