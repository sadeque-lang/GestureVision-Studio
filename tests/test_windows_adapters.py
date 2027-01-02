from types import SimpleNamespace

import pytest

from itsgiving.core.pipeline import FramePacket
from itsgiving.platforms.windows.obs_sink import OBSVirtualCameraSink


def test_obs_sink_rejects_write_before_start():
    with pytest.raises(RuntimeError, match="not started"):
        OBSVirtualCameraSink().write(FramePacket(0, 1, 2, 2, "RGB24", b"x" * 12))


def test_obs_sink_rejects_wrong_pixel_format():
    sink = OBSVirtualCameraSink()
    sink._camera = SimpleNamespace()
    sink._width, sink._height = 2, 2
    with pytest.raises(ValueError, match="RGB24"):
        sink.write(FramePacket(0, 1, 2, 2, "BGR24", b"x" * 12))


def test_obs_sink_rejects_mismatched_output_dimensions():
    sink = OBSVirtualCameraSink()
    sink._camera = SimpleNamespace()
    sink._width, sink._height = 2, 2
    with pytest.raises(ValueError, match="dimensions"):
        sink.write(FramePacket(0, 1, 3, 2, "RGB24", b"x" * 18))


def test_obs_sink_close_is_idempotent():
    sink = OBSVirtualCameraSink()
    sink.stop()
    sink.stop()
