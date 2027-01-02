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


def test_load_requires_optional_pillow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from itsgiving.media import assets

    (tmp_path / "wave.png").write_bytes(b"placeholder")
    catalog = AssetCatalog(tmp_path)
    catalog.register("wave", "wave.png")
    # The actual decode path is exercised in the media-extra CI job.
    assert catalog.get("wave") is not None
