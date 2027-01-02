"""Pillow-backed RGBA reaction overlay compositing."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from itsgiving.core.pipeline import FramePacket
from itsgiving.media.assets import DecodedFrame


@dataclass(frozen=True, slots=True)
class OverlayPlacement:
    """Normalized overlay bounds and opacity within the output frame."""

    x: float = 0.68
    y: float = 0.08
    width: float = 0.24
    height: float = 0.24
    opacity: float = 1.0

    def __post_init__(self) -> None:
        values = (self.x, self.y, self.width, self.height, self.opacity)
        if not all(isfinite(value) for value in values):
            raise ValueError("placement values must be finite")
        if not 0.0 <= self.x <= 1.0 or not 0.0 <= self.y <= 1.0:
            raise ValueError("placement origin must be normalized between 0 and 1")
        if not 0.0 < self.width <= 1.0 or not 0.0 < self.height <= 1.0:
            raise ValueError("placement size must be greater than 0 and at most 1")
        if self.x + self.width > 1.0 or self.y + self.height > 1.0:
            raise ValueError("overlay must fit inside the output frame")
        if not 0.0 <= self.opacity <= 1.0:
            raise ValueError("opacity must be between 0 and 1")


class ReactionCompositor:
    """Composite a decoded RGBA reaction over an RGB24 camera frame."""

    def compose(
        self,
        frame: FramePacket,
        overlay: DecodedFrame,
        placement: OverlayPlacement = OverlayPlacement(),
    ) -> FramePacket:
        if frame.pixel_format != "RGB24":
            raise ValueError("compositor requires an RGB24 camera frame")
        if len(frame.payload) != frame.width * frame.height * 3:
            raise ValueError("camera frame payload length does not match its dimensions")
        if len(overlay.rgba) != overlay.width * overlay.height * 4:
            raise ValueError("overlay payload length does not match its dimensions")
        try:
            from PIL import Image
        except ImportError as exc:
            raise RuntimeError("Install GestureVision Studio with the 'media' extra") from exc

        base = Image.frombytes("RGB", (frame.width, frame.height), frame.payload)
        image = Image.frombytes("RGBA", (overlay.width, overlay.height), overlay.rgba)
        target_width = max(1, round(frame.width * placement.width))
        target_height = max(1, round(frame.height * placement.height))
        image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
        if placement.opacity < 1.0:
            alpha = image.getchannel("A").point(lambda value: round(value * placement.opacity))
            image.putalpha(alpha)
        x = round(frame.width * placement.x)
        y = round(frame.height * placement.y)
        base.paste(image, (x, y), image)
        return FramePacket(
            sequence=frame.sequence,
            timestamp_ns=frame.timestamp_ns,
            width=frame.width,
            height=frame.height,
            pixel_format="RGB24",
            payload=base.tobytes(),
        )
