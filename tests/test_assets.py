from pathlib import Path

import pytest

from itsgiving.media.assets import AssetCatalog


def test_catalog_rejects_empty_ids_and_unsupported_extensions(tmp_path: Path):
    catalog = AssetCatalog(tmp_path)
    with pytest.raises(ValueError, match="gesture_id"):
        catalog.register(" ", "reaction.png")
    (tmp_path / "bad.exe").write_bytes(b"x")
    with pytest.raises(ValueError, match="unsupported"):
        catalog.register("wave", "bad.exe")


def test_catalog_rejects_path_traversal(tmp_path: Path):
    outside = tmp_path.parent / "outside.png"
    outside.write_bytes(b"not-an-image")
    catalog = AssetCatalog(tmp_path / "assets")
    with pytest.raises(ValueError, match="inside"):
        catalog.register("wave", "../outside.png")


def test_catalog_register_get_and_remove(tmp_path: Path):
    (tmp_path / "wave.png").write_bytes(b"placeholder")
    catalog = AssetCatalog(tmp_path)
    asset = catalog.register("wave", "wave.png")
    assert catalog.get("wave") == asset
    assert catalog.remove("wave")
    assert not catalog.remove("wave")


def test_catalog_decodes_gif_frames_and_preserves_timing(tmp_path: Path):
    from PIL import Image

    first = Image.new("RGBA", (3, 2), (255, 0, 0, 255))
    second = Image.new("RGBA", (3, 2), (0, 0, 255, 255))
    path = tmp_path / "reaction.gif"
    first.save(path, save_all=True, append_images=[second], duration=[70, 130], loop=0)

    catalog = AssetCatalog(tmp_path)
    catalog.register("celebrate", path.name)
    frames = catalog.load("celebrate")

    assert len(frames) == 2
    assert [frame.duration_ms for frame in frames] == [70, 130]
    assert all(frame.width == 3 and frame.height == 2 for frame in frames)
    assert all(len(frame.rgba) == 3 * 2 * 4 for frame in frames)
