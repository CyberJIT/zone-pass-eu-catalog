#!/usr/bin/env python3
"""Validates all LEZ package JSONs in packages/ and builds catalog_index.json with SHA-256 digests."""

from __future__ import annotations

import base64
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES_DIR = ROOT / "packages"
INDEX_PATH = ROOT / "catalog_index.json"
INDEX_SIG_PATH = ROOT / "catalog_index.json.sig"
PRIVATE_KEY_PATH = Path.home() / ".config" / "antigravity-crypto" / "zonepass_catalog_ed25519.pem"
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

    seen_ids: set[str] = set()
    for z in data["zones"]:
        z_missing = REQUIRED_ZONE_KEYS - set(z.keys())
        if z_missing:
            raise ValueError(f"{path.name}/{z.get('zone_id')}: missing zone keys {z_missing}")
        zid = z["zone_id"]
        if zid in seen_ids:
            raise ValueError(f"{path.name}: duplicate zone_id {zid}")
        seen_ids.add(zid)

        ring = z["polygon"]
        if len(ring) < 4 or ring[0] != ring[-1]:
            raise ValueError(f"{path.name}/{zid}: polygon ring not closed or < 4 points")
        for pt in ring:
            if not (-15.0 <= pt[0] <= 35.0 and 34.0 <= pt[1] <= 72.0):
                raise ValueError(f"{path.name}/{zid}: polygon point {pt} out of EU bounds")

        if not z["cameras"]:
            raise ValueError(f"{path.name}/{zid}: cameras must not be empty")
        for cam in z["cameras"]:
            if not {"name", "lat", "lng"}.issubset(cam.keys()):
                raise ValueError(f"{path.name}/{zid}: camera missing required keys")
            if not (-15.0 <= cam["lng"] <= 35.0 and 34.0 <= cam["lat"] <= 72.0):
                raise ValueError(f"{path.name}/{zid}: camera {cam} out of EU bounds")

        if not z["parkings"]:
            raise ValueError(f"{path.name}/{zid}: parkings must not be empty")
        for pk in z["parkings"]:
            if not {"name", "type", "lat", "lng", "note"}.issubset(pk.keys()):
                raise ValueError(f"{path.name}/{zid}: parking missing required keys")
            if not (-15.0 <= pk["lng"] <= 35.0 and 34.0 <= pk["lat"] <= 72.0):
                raise ValueError(f"{path.name}/{zid}: parking {pk} out of EU bounds")
    return data


def sign_bytes_ed25519(payload: bytes) -> str | None:
    """Sign raw bytes with Ed25519 private key if present, returning base64 signature."""
    if not PRIVATE_KEY_PATH.exists():
        return None
    import tempfile
    with tempfile.NamedTemporaryFile() as tmp:
        tmp.write(payload)
        tmp.flush()
        proc = subprocess.run(
            ["openssl", "pkeyutl", "-sign", "-inkey", str(PRIVATE_KEY_PATH), "-rawin", "-in", tmp.name],
            capture_output=True,
            check=True,
        )
    return base64.b64encode(proc.stdout).decode("ascii")


def main() -> int:
    """Build and write catalog_index.json from all validated packages."""
    entries = []
    for pkg_path in sorted(PACKAGES_DIR.glob("*.json")):
        data = validate_package(pkg_path)
        raw_bytes = pkg_path.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        sig = sign_bytes_ed25519(raw_bytes)
        entry = {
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
        }
        if sig:
            entry["ed25519_sig"] = sig
        entries.append(entry)

    index = {
        "schema_version": "1.0.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": BASE_URL,
        "packages": entries,
    }
    index_bytes = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    INDEX_PATH.write_bytes(index_bytes)
    index_sig = sign_bytes_ed25519(index_bytes)
    if index_sig:
        INDEX_SIG_PATH.write_text(index_sig + "\n", encoding="ascii")
    print(f"Built {INDEX_PATH.name} with {len(entries)} validated packages (signed={index_sig is not None}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
