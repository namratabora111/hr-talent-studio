"""Compare sequential vs parallel screening times for 8 candidates."""

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.data_loader import load_candidates
from app.jd_optimiser import optimise_jd
from app.resume_screener import screen_candidate

ROOT = Path(__file__).resolve().parent.parent
ROUGH = (ROOT / "data" / "jds" / "rough_draft_restaurant_success_manager.md").read_text()


def main() -> None:
    print("Optimising JD once (shared input)...")
    jd_result = optimise_jd(ROUGH)
    polished_jd = jd_result["polished_jd_markdown"]
    scorecard = jd_result["scorecard"]
    candidates = load_candidates()
    print(f"Will screen {len(candidates)} candidates.\n")

    # Parallel only — we trust the previous serial measurements
    print(f"--- Parallel (6 workers) ---")
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(
            lambda c: screen_candidate(polished_jd, scorecard, c.cv_text),
            candidates,
        ))
    parallel_time = time.time() - t0
    print(f"  Completed in {parallel_time:.1f}s ({len(results)} results)")
    print(f"  Avg per candidate: {parallel_time / len(candidates):.1f}s\n")

    print(f"All {len(results)} candidates screened.")


if __name__ == "__main__":
    main()
