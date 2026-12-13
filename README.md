# ZonePass EU — Open-Data LEZ Cloud Package Catalog

Public read-only cloud catalog of downloadable Low-Emission Zone (LEZ / ZBE / Crit'Air / ZTL / Umweltzone) city and corridor packages for **ZonePass EU**.

- **Maintainer:** CyberJIT (write-protected; only repository owner can update)
- **Raw HTTPS Base URL:** `https://raw.githubusercontent.com/CyberJIT/zone-pass-eu-catalog/main/`
- **Catalog Index:** [`catalog_index.json`](catalog_index.json)
- **Disclaimer:** Independent reference open-data catalog — not affiliated with any government entity or municipal authority.

## Structure
- `catalog_index.json` — Master index with package metadata, versions, byte sizes, and SHA-256 checksums.
- `packages/` — Downloadable JSON bundles grouped by country (`country_*.json`) and popular road-trip corridors (`corridor_*.json`).
- `schemas/` — JSON Schema definitions for `catalog_index.json` and package bundles.
- `scripts/build_catalog.py` — Validates all packages and regenerates `catalog_index.json` with exact SHA-256 digests.
