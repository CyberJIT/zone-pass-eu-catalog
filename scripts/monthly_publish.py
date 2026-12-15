#!/usr/bin/env python3
"""Monthly EU LEZ catalog refresh, validation, and GitHub publish script."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    """Run a subprocess command and raise on non-zero exit."""
    print(f"+ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> int:
    """Regenerate, validate, test, and optionally commit & push catalog updates."""
    parser = argparse.ArgumentParser(description="Monthly EU LEZ catalog maintenance")
    parser.add_argument("--dry-run", action="store_true", help="Validate without git commit/push")
    args = parser.parse_args()

    run([sys.executable, "scripts/generate_eu_catalog.py"])
    run([sys.executable, "scripts/build_catalog.py"])
    run([
        sys.executable, "-c",
        "from tests.test_catalog import test_catalog_index_and_hashes, test_zones_completeness_and_madrid_precision; "
        "test_catalog_index_and_hashes(); test_zones_completeness_and_madrid_precision(); print('VALIDATION_PASSED')",
    ])

    if args.dry_run:
        print("Dry-run complete. Skipping git commit & push.")
        return 0

    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    if not status:
        print("No catalog changes to publish.")
        return 0

    run(["git", "add", "-A"])
    run(["git", "commit", "-m", "chore(catalog): monthly EU LEZ package refresh"])
    run(["git", "push", "origin", "main"])
    print("Published updated EU LEZ catalog to CyberJIT/zone-pass-eu-catalog.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
