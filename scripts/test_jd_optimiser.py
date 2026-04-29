"""Sanity-check Tab 1 logic without launching Streamlit."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.jd_optimiser import optimise_jd

ROOT = Path(__file__).resolve().parent.parent
ROUGH = (ROOT / "data" / "jds" / "rough_draft_restaurant_success_manager.md").read_text()

if __name__ == "__main__":
    result = optimise_jd(ROUGH)

    print("\n=== SUMMARY OF CHANGES ===")
    print(result.get("summary_of_changes"))

    print("\n=== BIAS FLAGS ===")
    for flag in result.get("bias_flags", []):
        print(f"  [{flag.get('category')}] \"{flag.get('original_phrase')}\"")
        print(f"     → {flag.get('rewrite')}")

    print("\n=== MUST-HAVES ===")
    for item in result.get("scorecard", {}).get("must_haves", []):
        print(f"  • {item.get('criterion')}")

    print("\n=== POLISHED JD (first 800 chars) ===")
    print(result.get("polished_jd_markdown", "")[:800])
    print("...")

    print(f"\n[OK] Got valid JSON with {len(result.get('bias_flags', []))} bias flags "
          f"and {len(result.get('scorecard', {}).get('must_haves', []))} must-haves.")
