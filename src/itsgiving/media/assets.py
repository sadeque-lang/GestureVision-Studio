"""Safe local reaction asset catalog and animated image decoder."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SUPPORTED_SUFFIXES = frozenset({
    ".apng", ".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp",
})


@dataclass(frozen=True, slots=True)
class DecodedFrame:
    """One normalized RGBA animation frame."""

    width: int
    height: int
    rgba: bytes
    duration_ms: int


@dataclass(frozen=True, slots=True)
class ReactionAsset:
    gesture_id: str
    path: Path


class AssetCatalog:
    """Map gesture IDs to user-owned files under a single assets directory.

    Paths are resolved before use and may not escape the configured root.
    The catalog does not copy or bundle user media into application packages.
    """

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).expanduser().resolve()
        self._assets: dict[str, ReactionAsset] = {}

    def register(self, gesture_id: str, relative_path: str | Path) -> ReactionAsset:
        key = gesture_id.strip()
        if not key:
            raise ValueError("gesture_id cannot be empty")
        candidate = (self.root / relative_path).resolve()
        if not candidate.is_relative_to(self.root):
            raise ValueError("asset path must remain inside the configured assets directory")
        if candidate.suffix.lower() not in SUPPORTED_SUFFIXES:
            raise ValueError(f"unsupported image format: {candidate.suffix}")
        if not candidate.is_file():
            raise FileNotFoundError(candidate)
        asset = ReactionAsset(key, candidate)
        self._assets[key] = asset
        return asset

    def get(self, gesture_id: str) -> ReactionAsset | None:
        return self._assets.get(gesture_id)

    def remove(self, gesture_id: str) -> bool:
        return self._assets.pop(gesture_id, None) is not None

    def load(self, gesture_id: str) -> tuple[DecodedFrame, ...]:
        asset = self.get(gesture_id)
        if asset is None:
            raise KeyError(gesture_id)
        try:
            from PIL import Image, ImageSequence
        except ImportError as exc:
            raise RuntimeError("Install GestureVision Studio with the 'media' extra") from exc

        decoded: list[DecodedFrame] = []
        with Image.open(asset.path) as image:
            for frame in ImageSequence.Iterator(image):
                rgba = frame.convert("RGBA")
                duration = frame.info.get("duration", image.info.get("duration", 100))
                decoded.append(
                    DecodedFrame(
                        width=rgba.width,
                        height=rgba.height,
                        rgba=rgba.tobytes(),
                        duration_ms=max(10, int(duration or 100)),
                    )
                )
        if not decoded:
            raise ValueError(f"Image contains no decodable frames: {asset.path}")
        return tuple(decoded)
