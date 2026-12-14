"""Offline validation tests for ZonePass EU cloud catalog."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = ROOT / "catalog_index.json"


def test_catalog_index_and_hashes() -> None:
    """Verify catalog_index.json has >=15 packages and matching SHA-256 digests."""
    assert INDEX_PATH.exists(), "catalog_index.json missing"
    index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    packages = index["packages"]
    assert len(packages) >= 15, f"Expected >= 15 packages, got {len(packages)}"

    for entry in packages:
        pkg_path = ROOT / entry["file"]
        assert pkg_path.exists(), f"Missing package file {entry['file']}"
        raw = pkg_path.read_bytes()
        assert len(raw) == entry["size_bytes"]
        assert hashlib.sha256(raw).hexdigest() == entry["sha256"]


def test_zones_completeness_and_madrid_precision() -> None:
    """Verify >=120 unique zones, >=2 cameras, >=1 parking, and Madrid 409-vertex polygon."""
    unique_zones: set[str] = set()
    madrid_found = False

    for pkg_path in sorted((ROOT / "packages").glob("country_*.json")):
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        for z in pkg["zones"]:
            zid = z["zone_id"]
            unique_zones.add(zid)
            ring = z["polygon"]
            assert len(ring) >= 8 and ring[0] == ring[-1], f"{zid}: invalid polygon"
            assert len(z["cameras"]) >= 2, f"{zid}: expected >= 2 cameras"
            assert len(z["parkings"]) >= 1, f"{zid}: expected >= 1 parking"
            for pt in ring:
                assert -15.0 <= pt[0] <= 35.0 and 34.0 <= pt[1] <= 72.0
            if zid == "ES_MAD_ZBEDE_CENTRO":
                madrid_found = True
                assert len(ring) >= 400, f"Madrid polygon downgraded: {len(ring)} vertices"

    assert madrid_found, "ES_MAD_ZBEDE_CENTRO missing"
    assert len(unique_zones) >= 120, f"Expected >= 120 unique zones, got {len(unique_zones)}"
