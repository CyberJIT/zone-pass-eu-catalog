#!/usr/bin/env python3
"""Validates all LEZ package JSONs in packages/ and builds catalog_index.json with SHA-256 digests."""

from __future__ import annotations

import datetime
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES_DIR = ROOT / "packages"
INDEX_PATH = ROOT / "catalog_index.json"
BASE_URL = "https://raw.githubusercontent.com/CyberJIT/zone-pass-eu-catalog/main/"

REQUIRED_PKG_KEYS = {
    "schema_version", "package_id", "version", "group",
    "country_codes", "title", "description", "updated_at", "zones",
}
REQUIRED_ZONE_KEYS = {
    "zone_id", "country", "city", "zone_name", "schedule",
    "min_allowed_tags", "conditional_tags", "fine_eur_range",
    "polygon", "cameras", "parkings",
}


def validate_package(path: Path) -> dict:
    """Validate structural integrity and GeoJSON ring closure for a single package."""
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = REQUIRED_PKG_KEYS - set(data.keys())
    if missing:
        raise ValueError(f"{path.name}: missing package keys {missing}")
    if data["group"] not in {"country", "corridor"}:
        raise ValueError(f"{path.name}: invalid group {data['group']}")
    if not data["zones"]:
        raise ValueError(f"{path.name}: zones list must not be empty")

    for z in data["zones"]:
        z_missing = REQUIRED_ZONE_KEYS - set(z.keys())
        if z_missing:
            raise ValueError(f"{path.name}/{z.get('zone_id')}: missing zone keys {z_missing}")
        ring = z["polygon"]
        if len(ring) < 4 or ring[0] != ring[-1]:
            raise ValueError(f"{path.name}/{z['zone_id']}: polygon ring not closed or < 4 points")
    return data


def main() -> int:
    """Build and write catalog_index.json from all validated packages."""
    entries = []
    for pkg_path in sorted(PACKAGES_DIR.glob("*.json")):
        data = validate_package(pkg_path)
        raw_bytes = pkg_path.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        entries.append({
            "package_id": data["package_id"],
            "version": data["version"],
            "group": data["group"],
            "country_codes": data["country_codes"],
            "title": data["title"],
            "description": data["description"],
            "file": f"packages/{pkg_path.name}",
            "zone_count": len(data["zones"]),
            "size_bytes": len(raw_bytes),
            "sha256": sha256,
            "updated_at": data["updated_at"],
        })

    index = {
        "schema_version": "1.0.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": BASE_URL,
        "packages": entries,
    }
    INDEX_PATH.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Built {INDEX_PATH.name} with {len(entries)} validated packages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
