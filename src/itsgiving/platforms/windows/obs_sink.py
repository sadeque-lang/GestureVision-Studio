"""OBS Virtual Camera sink using the optional pyvirtualcam bridge."""
from __future__ import annotations

from typing import Any

from itsgiving.core.pipeline import FramePacket


class OBSVirtualCameraSink:
    """Send RGB24 frames to the OBS Virtual Camera device.

    Requires OBS Studio with its Virtual Camera installed and pyvirtualcam.
    The optional dependency is GPL-2.0; distributions including this adapter
    must ship the matching license and corresponding source obligations.
    """

    def __init__(self, device: str = "OBS Virtual Camera") -> None:
        self.device = device
        self._camera: Any | None = None
        self._width = 0
        self._height = 0
        self._fps = 0

    def start(self, width: int, height: int, fps: int) -> None:
        if self._camera is not None:
            return
        if width < 1 or height < 1 or fps < 1:
            raise ValueError("width, height and fps must be positive")
        try:
            import pyvirtualcam
        except ImportError as exc:
            raise RuntimeError("Install GestureVision Studio with the 'windows' extra") from exc
        self._camera = pyvirtualcam.Camera(
            width=width, height=height, fps=fps, fmt=pyvirtualcam.PixelFormat.RGB,
            device=self.device,
        )
        self._width, self._height, self._fps = width, height, fps

    def write(self, frame: FramePacket) -> None:
        if self._camera is None:
            raise RuntimeError("OBS virtual camera is not started")
        if frame.pixel_format != "RGB24":
            raise ValueError("OBS sink requires RGB24 frames")
        if (frame.width, frame.height) != (self._width, self._height):
            raise ValueError("Frame dimensions must match the configured virtual output")
        expected = self._width * self._height * 3
        if len(frame.payload) != expected:
            raise ValueError(f"RGB24 payload must contain {expected} bytes")
        import numpy as np
        pixels = np.frombuffer(frame.payload, dtype=np.uint8).reshape(self._height, self._width, 3)
        self._camera.send(pixels)
        self._camera.sleep_until_next_frame()

    def stop(self) -> None:
        camera, self._camera = self._camera, None
        if camera is not None:
            camera.close()
