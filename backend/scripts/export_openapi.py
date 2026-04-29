"""Dump the live OpenAPI spec as YAML to backend/openapi.yaml.

Run with: `uv run python -m backend.scripts.export_openapi`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

# Allow running as a script from the backend dir.
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.main import app  # noqa: E402

OUT_PATH = Path(__file__).resolve().parents[1] / "openapi.yaml"


def main() -> None:
    spec = app.openapi()
    OUT_PATH.write_text(
        "# Generated from FastAPI app. Do not edit by hand — run scripts/export_openapi.py.\n"
        + yaml.safe_dump(spec, sort_keys=False, width=120),
        encoding="utf-8",
    )
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")
    # Also dump JSON next to it for tooling that prefers JSON.
    json_path = OUT_PATH.with_suffix(".json")
    json_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"Wrote {json_path} ({json_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
