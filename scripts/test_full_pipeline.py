"""End-to-end test: optimise JD, screen, audit, kit, decide, onboard."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.data_loader import load_candidates
from app.hiring_decision import synthesise_decision
from app.interview_kit import generate_interview_kit
from app.jd_optimiser import optimise_jd
from app.onboarding_plan import build_onboarding_plan, load_team_roster
from app.resume_screener import review_shortlist_bias, screen_candidate

ROOT = Path(__file__).resolve().parent.parent
ROUGH_JD = (ROOT / "data" / "jds" / "rough_draft_restaurant_success_manager.md").read_text()
PANEL_NOTES = (ROOT / "data" / "interview_notes" / "sarah_chen_panel_notes.md").read_text()


def main() -> None:
    print("[1/6] Optimising JD...")
    jd_result = optimise_jd(ROUGH_JD)
    polished_jd = jd_result["polished_jd_markdown"]
    scorecard = jd_result["scorecard"]
    print(f"      OK — {len(jd_result['bias_flags'])} bias flags")

    candidates = load_candidates()[:3]
    print(f"\n[2/6] Screening {len(candidates)} candidates...")
    assessments = []
    for cand in candidates:
        a = screen_candidate(polished_jd, scorecard, cand.cv_text)
        a["_file_name"] = cand.file_name
        assessments.append(a)
        print(f"      {a['candidate_name']:25s} score={a['overall_fit_score']}  "
              f"rec={a['recommendation']}")
    assessments.sort(key=lambda a: a.get("overall_fit_score", 0), reverse=True)

    print("\n[3/6] Aggregate bias review...")
    review_shortlist_bias(scorecard, assessments)
    print("      OK")

    top = assessments[0]
    print(f"\n[4/6] Interview kit for {top['candidate_name']}...")
    cv_text = (ROOT / "data" / "candidates" / top["_file_name"]).read_text()
    generate_interview_kit(polished_jd, scorecard, cv_text, top)
    print("      OK")

    print(f"\n[5/6] Hiring decision for {top['candidate_name']}...")
    decision = synthesise_decision(
        polished_jd, scorecard, cv_text, top, PANEL_NOTES
    )
    print(f"      Decision: {decision['decision']}")
    print(f"      Bias flags from panel: {len(decision.get('bias_flags', []))}")
    print(f"      Reference Qs: {len(decision.get('reference_check_questions', []))}")

    if decision["decision"] in {"hire", "hire_with_conditions"}:
        print(f"\n[6/6] Onboarding plan for {top['candidate_name']}...")
        plan = build_onboarding_plan(
            jd=polished_jd,
            scorecard=scorecard,
            cv=cv_text,
            screening_assessment=top,
            hiring_decision=decision,
            start_date="2026-05-13",
            team_roster=load_team_roster(),
        )
        buddy = plan.get("buddy_match", {})
        phases = plan.get("thirty_sixty_ninety_plan", {})
        print(f"      Buddy match: {buddy.get('primary_buddy')}")
        print(f"      Plan phases: {len(phases.get('first_30_days', []))} / "
              f"{len(phases.get('days_31_to_60', []))} / "
              f"{len(phases.get('days_61_to_90', []))} objectives")
        print(f"      Day 1 schedule slots: {len(plan.get('day_one_schedule', []))}")
        print(f"      L&D recommendations: {len(plan.get('ld_recommendations', []))}")

    print("\n[OK] Full 5-stage pipeline works end-to-end.")


if __name__ == "__main__":
    main()
