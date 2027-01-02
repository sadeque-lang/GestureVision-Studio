import pytest

from itsgiving.core.pipeline import FramePacket
from itsgiving.media.assets import DecodedFrame
from itsgiving.media.compositor import OverlayPlacement, ReactionCompositor


def test_compositor_blends_overlay_and_preserves_frame_metadata():
    base = FramePacket(7, 1234, 10, 10, "RGB24", bytes(10 * 10 * 3))
    overlay = DecodedFrame(2, 2, bytes((255, 0, 0, 255)) * 4, 100)
    placement = OverlayPlacement(x=0.5, y=0.5, width=0.2, height=0.2, opacity=0.5)

    result = ReactionCompositor().compose(base, overlay, placement)

    assert (result.sequence, result.timestamp_ns) == (7, 1234)
    assert (result.width, result.height, result.pixel_format) == (10, 10, "RGB24")
    pixel = result.payload[(5 * 10 + 5) * 3 : (5 * 10 + 5) * 3 + 3]
    assert pixel[0] in range(126, 130)
    assert pixel[1:] == b"\x00\x00"
    assert result.payload[:3] == b"\x00\x00\x00"


def test_compositor_rejects_invalid_frame_and_overlay_payloads():
    compositor = ReactionCompositor()
    overlay = DecodedFrame(1, 1, b"\xff\x00\x00\xff", 100)
    bad_frame = FramePacket(0, 1, 2, 2, "RGB24", b"short")
    with pytest.raises(ValueError, match="payload length"):
        compositor.compose(bad_frame, overlay)

    frame = FramePacket(0, 1, 2, 2, "RGB24", bytes(12))
    bad_overlay = DecodedFrame(2, 2, b"short", 100)
    with pytest.raises(ValueError, match="overlay payload"):
        compositor.compose(frame, bad_overlay)


def test_compositor_requires_rgb24():
    frame = FramePacket(0, 1, 1, 1, "BGR24", b"\x00\x00\x00")
    overlay = DecodedFrame(1, 1, b"\xff\xff\xff\xff", 100)
    with pytest.raises(ValueError, match="RGB24"):
        ReactionCompositor().compose(frame, overlay)


def test_overlay_placement_rejects_out_of_bounds_and_invalid_opacity():
    with pytest.raises(ValueError, match="fit inside"):
        OverlayPlacement(x=0.9, y=0.0, width=0.2, height=0.2)
    with pytest.raises(ValueError, match="opacity"):
        OverlayPlacement(opacity=1.2)
