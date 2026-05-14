"""HR Talent Studio — Streamlit demo.

Run from project root:
    uv run streamlit run streamlit_app.py
"""

from __future__ import annotations

import csv
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import streamlit as st

SCREENING_PARALLELISM = 6

# Ensure local imports work when launched via `streamlit run`.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.data_loader import load_candidates, load_jds
from app.hiring_decision import synthesise_decision
from app.interview_kit import generate_interview_kit
from app.jd_optimiser import optimise_jd
from app.onboarding_plan import build_onboarding_plan, load_team_roster
from app.pdf_export import markdown_to_pdf_bytes, text_to_pdf_bytes
from app.resume_screener import review_shortlist_bias, screen_candidate
from app.timing import timed

DATA_DIR = Path(__file__).resolve().parent / "data"
ROUGH_JD_PATH = DATA_DIR / "jds" / "rough_draft_restaurant_success_manager.md"
PANEL_NOTES_PATH = DATA_DIR / "interview_notes" / "sarah_chen_panel_notes.md"


st.set_page_config(
    page_title="HR Talent Studio",
    page_icon="🍴",
    layout="wide",
)

# ----- HR-Talent-branded styling -----
st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=DM+Serif+Display&display=swap" rel="stylesheet">

    <style>
      html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"] {
          font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
          color: #1A1A1A;
      }

      /* Headings — serif display for a warmer HR-Talent feel */
      h1, h2, h3 {
          font-family: 'DM Serif Display', Georgia, serif !important;
          font-weight: 400 !important;
          letter-spacing: -0.01em;
      }
      h1 { font-size: 2.4rem !important; }
      h2 { font-size: 1.7rem !important; }
      h3 { font-size: 1.25rem !important; }

      /* Brand header bar */
      .hr-talent-header {
          background: linear-gradient(135deg, #EBC832 0%, #E8E99D 100%);
          padding: 18px 24px;
          border-radius: 16px;
          margin-bottom: 8px;
          box-shadow: 0 1px 0 rgba(0,0,0,0.04);
          display: flex;
          align-items: center;
          gap: 14px;
      }
      .hr-talent-header .logo {
          font-size: 28px;
          line-height: 1;
      }
      .hr-talent-header .title {
          font-family: 'DM Serif Display', Georgia, serif;
          font-size: 26px;
          line-height: 1.1;
          color: #1A1A1A;
      }
      .hr-talent-header .subtitle {
          font-family: 'Inter', sans-serif;
          font-size: 13px;
          color: #4a4a4a;
          margin-top: 2px;
      }

      /* Buttons — softer, rounded, HR-Talent feel */
      .stButton > button {
          border-radius: 12px !important;
          border: 1px solid rgba(0,0,0,0.08) !important;
          font-weight: 500 !important;
          padding: 8px 18px !important;
          transition: all 0.15s ease !important;
      }
      .stButton > button:hover {
          transform: translateY(-1px);
          box-shadow: 0 3px 10px rgba(0,0,0,0.08);
      }
      .stButton > button[kind="primary"] {
          background-color: #1A1A1A !important;
          color: #EBC832 !important;
          border: none !important;
      }
      .stButton > button[kind="primary"]:hover {
          background-color: #333 !important;
          color: #EBC832 !important;
      }

      /* Containers / expanders / inputs — soft white cards on cream */
      [data-testid="stExpander"] {
          background: #FFFFFF !important;
          border-radius: 14px !important;
          border: 1px solid rgba(0,0,0,0.06) !important;
          box-shadow: 0 1px 3px rgba(0,0,0,0.03);
      }
      [data-testid="stTextArea"] textarea,
      [data-testid="stTextInput"] input {
          border-radius: 12px !important;
          border: 1px solid rgba(0,0,0,0.12) !important;
          font-family: 'Inter', sans-serif !important;
      }

      /* Tabs — pill-style with mustard active */
      [data-testid="stTabs"] [role="tablist"] {
          gap: 6px;
          background: rgba(255,255,255,0.5);
          padding: 6px;
          border-radius: 14px;
      }
      [data-testid="stTabs"] [role="tab"] {
          background: transparent !important;
          border-radius: 10px !important;
          font-weight: 500 !important;
          padding: 10px 18px !important;
      }
      [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
          background: #1A1A1A !important;
          color: #EBC832 !important;
      }

      /* Alerts / info / success / warning */
      [data-testid="stAlert"] {
          border-radius: 12px !important;
          border: none !important;
      }

      /* DataFrame */
      [data-testid="stDataFrame"] {
          border-radius: 12px;
          overflow: hidden;
      }

      /* Smaller default caption */
      .stCaption, [data-testid="stCaptionContainer"] {
          color: #5a5a5a !important;
      }

      /* Hide the default Streamlit chrome at top */
      #MainMenu { visibility: hidden; }
      footer { visibility: hidden; }
      header[data-testid="stHeader"] { background: transparent; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----- Branded header -----
st.markdown(
    """
    <div class="hr-talent-header">
      <div class="logo">🍴</div>
      <div>
        <div class="title">HR Talent Studio</div>
        <div class="subtitle">AI-assisted recruitment workbench · built for the People Experience &amp; Talent Lead role</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(
    "Three tools that walk through the recruitment funnel: optimise the JD, "
    "screen candidates fairly, generate tailored interview kits."
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "1️⃣  JD Optimiser",
        "2️⃣  Resume Screener",
        "3️⃣  Interview Kit",
        "4️⃣  Hiring Decision",
        "5️⃣  Onboarding Plan",
    ]
)


# =====================================================================
# Tab 1 — JD Optimiser
# =====================================================================
with tab1:
    st.header("JD Optimiser")
    st.markdown(
        "**The problem:** hiring managers write rough drafts under time pressure. "
        "Subtle bias language slips in, requirements stay vague, and the recruiter "
        "ends up rewriting from scratch. This tool does the first pass in 10 seconds — "
        "and produces a structured scorecard the recruiter can use to screen fairly."
    )

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Rough draft")
        if st.button("📂 Load demo draft (Sunday-night Slack dump from a hiring manager)"):
            st.session_state["rough_jd_input"] = ROUGH_JD_PATH.read_text(encoding="utf-8")
            st.rerun()

        rough_jd = st.text_area(
            "Paste the hiring manager's rough draft",
            height=420,
            key="rough_jd_input",
            label_visibility="collapsed",
        )

        run = st.button("✨ Optimise this JD", type="primary", use_container_width=True)

    with col_right:
        st.subheader("Polished output")
        if run:
            if not rough_jd.strip():
                st.warning("Paste a draft (or click 'Load demo draft') first.")
            else:
                with st.spinner("Reading the draft, checking for bias, building the scorecard..."):
                    try:
                        result = optimise_jd(rough_jd)
                        st.session_state["jd_result"] = result
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Something went wrong: {exc}")
                        st.session_state.pop("jd_result", None)

        result = st.session_state.get("jd_result")
        if result:
            st.success(result.get("summary_of_changes", "Done."))
            polished_md = result.get("polished_jd_markdown", "")

            preview_tab, share_tab = st.tabs(["📖 Preview", "📤 Share / Download"])
            with preview_tab:
                st.markdown(polished_md)
            with share_tab:
                st.caption(
                    "Click the copy icon at the top-right to copy the JD as plain text "
                    "(paste straight into an email or careers site), or download as PDF "
                    "to share with the hiring panel."
                )
                st.code(polished_md, language="text")

                st.download_button(
                    "⬇️  Download polished JD as PDF",
                    data=markdown_to_pdf_bytes(polished_md, title="Polished Job Description"),
                    file_name="polished_jd.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

    if result := st.session_state.get("jd_result"):
        st.divider()

        st.subheader("🚩 Bias & clarity flags")
        bias_flags = result.get("bias_flags", [])
        if not bias_flags:
            st.info("No issues flagged.")
        else:
            for flag in bias_flags:
                with st.expander(
                    f"**{flag.get('category', 'Issue')}** — \"{flag.get('original_phrase', '')}\""
                ):
                    st.markdown(f"**Why it's a problem:** {flag.get('issue', '')}")
                    st.markdown(f"**Rewrite:** {flag.get('rewrite', '')}")

        st.divider()

        st.subheader("📋 Recruiter scorecard")
        scorecard = result.get("scorecard", {}) or {}

        col_must, col_nice = st.columns(2)
        with col_must:
            st.markdown("#### Must-haves")
            for item in scorecard.get("must_haves", []) or []:
                st.markdown(f"**{item.get('criterion', '')}**")
                st.markdown(f"_{item.get('why_it_matters', '')}_")
                st.markdown(f"🔍 {item.get('evidence_signal', '')}")
                st.markdown("")

        with col_nice:
            st.markdown("#### Nice-to-haves")
            for item in scorecard.get("nice_to_haves", []) or []:
                st.markdown(f"**{item.get('criterion', '')}**")
                st.markdown(f"_{item.get('why_it_matters', '')}_")
                st.markdown(f"🔍 {item.get('evidence_signal', '')}")
                st.markdown("")

        st.info(
            "👉 The polished JD and scorecard are now available in **Tab 2 (Resume Screener)**. "
            "Move there to score candidates against this role."
        )


# =====================================================================
# Tab 2 — Resume Screener
# =====================================================================
with tab2:
    st.header("Resume Screener")
    st.markdown(
        "**The problem:** screening 50+ resumes consistently is slow, and humans drift "
        "(we tire, we get distracted, we anchor on the first strong candidate). This tool "
        "scores every candidate against the **same scorecard**, surfaces evidence from each "
        "CV, and runs a separate audit pass to flag systemic bias in the shortlist."
    )

    # ---- Pick the JD source ----
    st.subheader("1. Choose the role to screen against")

    jd_source = st.radio(
        "JD source",
        options=[
            "Use polished JD from Tab 1",
            "Pick a sample JD from HR-Talent's pipeline",
            "Paste my own",
        ],
        horizontal=True,
        key="jd_source_radio",
    )

    jd_text = ""
    scorecard_for_screen: dict | None = None

    if jd_source == "Use polished JD from Tab 1":
        prior = st.session_state.get("jd_result")
        if prior:
            jd_text = prior.get("polished_jd_markdown", "")
            scorecard_for_screen = prior.get("scorecard")
            st.success("Using polished JD + scorecard from Tab 1.")
            with st.expander("Preview the JD"):
                st.markdown(jd_text)
        else:
            st.warning("No polished JD yet. Run Tab 1 first or pick another source.")

    elif jd_source == "Pick a sample JD from HR-Talent's pipeline":
        sample_jds = load_jds()
        chosen = st.selectbox(
            "Sample roles",
            options=sample_jds,
            format_func=lambda j: j.display_name,
            key="sample_jd_choice",
        )
        if chosen:
            jd_text = chosen.text
            with st.expander("Preview the JD"):
                st.markdown(jd_text)

    else:
        jd_text = st.text_area("Paste a JD", height=300, key="custom_jd_input")

    # ---- Pick candidates ----
    st.subheader("2. Choose candidates")
    all_candidates = load_candidates()
    selected_names = st.multiselect(
        "Candidates to screen",
        options=[c.display_name for c in all_candidates],
        default=[c.display_name for c in all_candidates],
        key="selected_candidates",
    )
    selected = [c for c in all_candidates if c.display_name in selected_names]

    # ---- Run ----
    if st.button("🔍 Screen all selected", type="primary", use_container_width=True, key="screen_btn"):
        if not jd_text.strip():
            st.warning("Provide a JD first.")
        elif not selected:
            st.warning("Select at least one candidate.")
        else:
            assessments = []
            total = len(selected)
            progress = st.progress(
                0.0,
                text=f"Screening {total} candidates in parallel "
                     f"(up to {SCREENING_PARALLELISM} at a time)...",
            )

            def _screen_one(cand):
                a = screen_candidate(jd_text, scorecard_for_screen, cand.cv_text)
                a["_file_name"] = cand.file_name
                if not a.get("candidate_name"):
                    a["candidate_name"] = cand.display_name
                return cand, a

            done = 0
            with timed(
                "Tab2: parallel_screening_total",
                candidates=total,
                workers=SCREENING_PARALLELISM,
            ):
                with ThreadPoolExecutor(max_workers=SCREENING_PARALLELISM) as pool:
                    futures = {pool.submit(_screen_one, c): c for c in selected}
                    for future in as_completed(futures):
                        cand = futures[future]
                        try:
                            _, a = future.result()
                            assessments.append(a)
                        except Exception as exc:  # noqa: BLE001
                            st.error(f"Failed for {cand.display_name}: {exc}")
                        done += 1
                        progress.progress(
                            done / total,
                            text=f"Screened {done}/{total} candidates...",
                        )

            progress.progress(1.0, text="Running aggregate bias review...")

            # Aggregate bias review
            try:
                bias_review = review_shortlist_bias(scorecard_for_screen, assessments)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Bias review failed: {exc}")
                bias_review = None

            progress.empty()

            assessments.sort(key=lambda a: a.get("overall_fit_score", 0), reverse=True)
            st.session_state["screening_results"] = assessments
            st.session_state["bias_review"] = bias_review
            st.session_state["screening_jd"] = jd_text
            st.session_state["screening_scorecard"] = scorecard_for_screen

    # ---- Display ----
    results = st.session_state.get("screening_results")
    if results:
        st.divider()
        st.subheader("Ranked shortlist")

        # Quick summary table
        summary_rows = [
            {
                "Rank": i + 1,
                "Candidate": a.get("candidate_name", "?"),
                "Score": a.get("overall_fit_score", 0),
                "Recommendation": a.get("recommendation", "?").upper(),
                "Summary": a.get("one_line_summary", ""),
            }
            for i, a in enumerate(results)
        ]
        st.dataframe(summary_rows, use_container_width=True, hide_index=True)

        # Export shortlist
        csv_buf = io.StringIO()
        writer = csv.DictWriter(csv_buf, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

        # Build a printable PDF report
        bias_review_for_pdf = st.session_state.get("bias_review") or {}
        report_lines: list[str] = ["# Candidate shortlist report", ""]
        report_lines += ["## Summary", ""]
        for row in summary_rows:
            report_lines.append(
                f"- **#{row['Rank']} — {row['Candidate']}** "
                f"({row['Score']}/100, {row['Recommendation']}): {row['Summary']}"
            )
        if bias_review_for_pdf:
            report_lines += ["", "## Shortlist bias self-check", "",
                             bias_review_for_pdf.get("overall_assessment", "")]
            for pat in bias_review_for_pdf.get("patterns_observed", []) or []:
                report_lines += [
                    "",
                    f"### {pat.get('pattern', '')} "
                    f"({pat.get('concern_level', 'low')} concern)",
                    f"**Evidence:** {pat.get('evidence', '')}",
                    f"**Suggested action:** {pat.get('suggested_action', '')}",
                ]
        report_lines += ["", "## Detailed assessments", ""]
        for a in results:
            report_lines += [
                f"### {a.get('candidate_name', '?')} "
                f"({a.get('overall_fit_score', 0)}/100, "
                f"{(a.get('recommendation') or '').upper()})",
                f"_{a.get('one_line_summary', '')}_",
                "",
                "**Strengths**",
            ]
            for s in a.get("strengths", []) or []:
                report_lines.append(
                    f"- **{s.get('criterion', '')}** — {s.get('comment', '')}"
                )
            report_lines.append("")
            report_lines.append("**Gaps**")
            for g in a.get("gaps", []) or []:
                report_lines.append(
                    f"- **{g.get('criterion', '')}** "
                    f"({g.get('severity', '?')}): {g.get('mitigation', '')}"
                )
            report_lines.append("")
            report_lines.append("**Risks / context**")
            for r in a.get("risks_or_context", []) or []:
                report_lines.append(
                    f"- **{r.get('label', '')}** — {r.get('how_to_explore', '')}"
                )
            bias_note = a.get("bias_self_check", "")
            if bias_note:
                report_lines += ["", f"> Bias self-check: {bias_note}"]
            report_lines.append("")

        report_md = "\n".join(report_lines)

        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                "⬇️  Download shortlist as Excel/CSV",
                data=csv_buf.getvalue().encode("utf-8"),
                file_name="shortlist.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with col_dl2:
            st.download_button(
                "⬇️  Download full report as PDF",
                data=markdown_to_pdf_bytes(report_md, title="Candidate shortlist report"),
                file_name="shortlist_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        # Aggregate bias review
        bias_review = st.session_state.get("bias_review")
        if bias_review:
            st.divider()
            st.subheader("🛡️ Shortlist bias self-check")
            st.info(bias_review.get("overall_assessment", ""))
            for pat in bias_review.get("patterns_observed", []) or []:
                concern = pat.get("concern_level", "low")
                emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(concern, "⚪")
                with st.expander(f"{emoji} **{pat.get('pattern', '')}** ({concern} concern)"):
                    st.markdown(f"**Evidence:** {pat.get('evidence', '')}")
                    st.markdown(f"**Suggested action:** {pat.get('suggested_action', '')}")

        # Per-candidate detail
        st.divider()
        st.subheader("Detailed assessments")
        for a in results:
            score = a.get("overall_fit_score", 0)
            rec = a.get("recommendation", "?")
            badge = {"advance": "✅", "hold": "⏸️", "decline": "❌"}.get(rec, "•")
            with st.expander(
                f"{badge} **{a.get('candidate_name', '?')}** — {score}/100 — {a.get('one_line_summary', '')}"
            ):
                cols = st.columns(3)
                with cols[0]:
                    st.markdown("##### ✅ Strengths")
                    for s in a.get("strengths", []) or []:
                        st.markdown(f"**{s.get('criterion', '')}**")
                        st.markdown(f"> {s.get('evidence', '')}")
                        st.markdown(f"_{s.get('comment', '')}_")
                        st.markdown("")
                with cols[1]:
                    st.markdown("##### ⚠️ Gaps")
                    for g in a.get("gaps", []) or []:
                        sev = g.get("severity", "?")
                        sev_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(sev, "⚪")
                        st.markdown(f"{sev_emoji} **{g.get('criterion', '')}**")
                        st.markdown(f"> {g.get('evidence', '')}")
                        st.markdown(f"_{g.get('mitigation', '')}_")
                        st.markdown("")
                with cols[2]:
                    st.markdown("##### 🔎 Risks / context")
                    for r in a.get("risks_or_context", []) or []:
                        st.markdown(f"**{r.get('label', '')}**")
                        st.markdown(f"_{r.get('context', '')}_")
                        st.markdown(f"💬 {r.get('how_to_explore', '')}")
                        st.markdown("")
                st.caption(f"🛡️ Bias self-check: {a.get('bias_self_check', '')}")

        st.info(
            "👉 To generate a tailored interview kit for one of these candidates, "
            "head to **Tab 3 (Interview Kit)**."
        )


# =====================================================================
# Tab 3 — Interview Kit Generator
# =====================================================================
with tab3:
    st.header("Interview Kit Generator")
    st.markdown(
        "**The problem:** hiring managers run unstructured interviews. They ask the "
        "questions they always ask, score on gut feel, and miss the actual gaps the "
        "screening surfaced. This tool generates 5-6 behavioural questions tied to "
        "**this specific candidate's gaps**, plus a scoring rubric, a personalised "
        "candidate email, and a bias-prevention brief for the hiring manager."
    )

    results = st.session_state.get("screening_results")
    if not results:
        st.warning(
            "Run Tab 2 (Resume Screener) first — this tab uses those assessments to "
            "generate kits tailored to specific candidates' gaps."
        )
    else:
        names = [a.get("candidate_name", "?") for a in results]
        chosen_name = st.selectbox(
            "Which shortlisted candidate?",
            options=names,
            key="kit_candidate_choice",
        )
        chosen = next((a for a in results if a.get("candidate_name") == chosen_name), None)

        if chosen and st.button(
            "📝 Generate interview kit", type="primary", use_container_width=True, key="kit_btn"
        ):
            file_name = chosen.get("_file_name")
            cv_text = ""
            if file_name:
                cv_text = (DATA_DIR / "candidates" / file_name).read_text(encoding="utf-8")

            with st.spinner(f"Building interview kit for {chosen_name}..."):
                try:
                    kit = generate_interview_kit(
                        jd=st.session_state.get("screening_jd", ""),
                        scorecard=st.session_state.get("screening_scorecard"),
                        cv=cv_text,
                        assessment=chosen,
                    )
                    st.session_state["interview_kit"] = kit
                    st.session_state["interview_kit_for"] = chosen_name
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Failed: {exc}")

        kit = st.session_state.get("interview_kit")
        kit_for = st.session_state.get("interview_kit_for")
        if kit and kit_for:
            st.success(f"Interview kit ready for **{kit_for}**")

            st.divider()
            st.subheader("📩 Candidate invite email")
            email = kit.get("candidate_email", {}) or {}
            email_subject = email.get("subject", "")
            email_body = email.get("body", "")

            email_preview, email_copy = st.tabs(["📖 Preview", "📤 Share / Download"])
            with email_preview:
                st.markdown(f"**Subject:** {email_subject}")
                st.markdown(email_body.replace("\n", "  \n"))
            with email_copy:
                st.caption("Click the copy icon at the top-right to copy the email "
                           "(paste straight into Gmail / Outlook), or download as PDF.")
                full_email_text = f"Subject: {email_subject}\n\n{email_body}"
                st.code(full_email_text, language="text")
                st.download_button(
                    "⬇️  Download email as PDF",
                    data=text_to_pdf_bytes(full_email_text, title="Candidate invite email"),
                    file_name=f"invite_email_{kit_for.replace(' ', '_').lower()}.pdf",
                    mime="application/pdf",
                )

            st.divider()
            st.subheader("🧭 Hiring manager brief")
            for bullet in kit.get("hiring_manager_brief", []) or []:
                st.markdown(f"- {bullet}")

            st.divider()
            st.subheader("❓ Behavioural questions + rubrics")
            for i, q in enumerate(kit.get("questions", []) or [], start=1):
                with st.expander(f"**Q{i}.** {q.get('question', '')}"):
                    st.markdown(f"**Targets:** {q.get('targets', '')}")
                    st.markdown("**Scoring rubric:**")
                    rubric = q.get("rubric", {}) or {}
                    st.markdown(f"- 🟢 **Strong (4)** — {rubric.get('strong_4', '')}")
                    st.markdown(f"- 🟢 **Solid (3)** — {rubric.get('solid_3', '')}")
                    st.markdown(f"- 🟡 **Developing (2)** — {rubric.get('developing_2', '')}")
                    st.markdown(f"- 🔴 **Concerning (1)** — {rubric.get('concerning_1', '')}")

            # ---- Full kit export ----
            st.divider()
            st.subheader("📦 Download the full interview kit")

            kit_md_lines = [
                f"# Interview Kit — {kit_for}",
                "",
                "## Candidate invite email",
                "",
                f"**Subject:** {email_subject}",
                "",
                email_body,
                "",
                "## Hiring manager brief",
                "",
            ]
            for bullet in kit.get("hiring_manager_brief", []) or []:
                kit_md_lines.append(f"- {bullet}")
            kit_md_lines += ["", "## Behavioural questions + scoring rubrics", ""]
            for i, q in enumerate(kit.get("questions", []) or [], start=1):
                rubric = q.get("rubric", {}) or {}
                kit_md_lines += [
                    f"### Q{i}. {q.get('question', '')}",
                    "",
                    f"**Targets:** {q.get('targets', '')}",
                    "",
                    "**Scoring rubric:**",
                    f"- **Strong (4)** — {rubric.get('strong_4', '')}",
                    f"- **Solid (3)** — {rubric.get('solid_3', '')}",
                    f"- **Developing (2)** — {rubric.get('developing_2', '')}",
                    f"- **Concerning (1)** — {rubric.get('concerning_1', '')}",
                    "",
                ]
            kit_md = "\n".join(kit_md_lines)

            slug = kit_for.replace(" ", "_").lower()
            st.download_button(
                "⬇️  Download full interview kit as PDF",
                data=markdown_to_pdf_bytes(kit_md, title=f"Interview kit — {kit_for}"),
                file_name=f"interview_kit_{slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )


# =====================================================================
# Tab 4 — Hiring Decision & Offer
# =====================================================================
with tab4:
    st.header("Hiring Decision & Offer")
    st.markdown(
        "**The problem:** after the interview, panel notes are scattered across Slack, "
        "email, and post-its. Decisions get made on whoever speaks loudest, bias slips "
        "in unchallenged, and the outbound email is generic. This tool reads all the "
        "panel notes, scores them against the rubric, flags bias, and drafts the right "
        "email — offer or decline."
    )

    results = st.session_state.get("screening_results")
    if not results:
        st.warning(
            "Run Tab 2 (Resume Screener) first — this tab uses those assessments to "
            "frame the decision."
        )
    else:
        names = [a.get("candidate_name", "?") for a in results]
        chosen_name = st.selectbox(
            "Which interviewed candidate?",
            options=names,
            key="decision_candidate_choice",
        )
        chosen_assessment = next(
            (a for a in results if a.get("candidate_name") == chosen_name), None
        )

        st.subheader("Paste the panel's interview notes")
        st.caption(
            "Combine notes from all panelists (hiring manager, peer interviewer, "
            "people partner). Messy is fine — that's the point."
        )

        col_load, col_clear = st.columns([1, 1])
        with col_load:
            if st.button("📂 Load demo notes (Sarah Chen panel)"):
                st.session_state["panel_notes_input"] = PANEL_NOTES_PATH.read_text(
                    encoding="utf-8"
                )
                st.rerun()
        with col_clear:
            if st.button("🧹 Clear notes"):
                st.session_state["panel_notes_input"] = ""
                st.rerun()

        panel_notes = st.text_area(
            "Panel notes",
            height=320,
            key="panel_notes_input",
            label_visibility="collapsed",
        )

        if st.button(
            "⚖️  Synthesise decision + draft email",
            type="primary",
            use_container_width=True,
            key="decision_btn",
        ):
            if not panel_notes.strip():
                st.warning("Paste interview notes (or click 'Load demo notes').")
            elif not chosen_assessment:
                st.warning("Pick a candidate first.")
            else:
                file_name = chosen_assessment.get("_file_name")
                cv_text = ""
                if file_name:
                    cv_text = (DATA_DIR / "candidates" / file_name).read_text(
                        encoding="utf-8"
                    )
                with st.spinner("Reading panel notes, scoring against rubric, flagging bias..."):
                    try:
                        decision = synthesise_decision(
                            jd=st.session_state.get("screening_jd", ""),
                            scorecard=st.session_state.get("screening_scorecard"),
                            cv=cv_text,
                            screening_assessment=chosen_assessment,
                            panel_notes=panel_notes,
                        )
                        st.session_state["hiring_decision"] = decision
                        st.session_state["hiring_decision_for"] = chosen_name
                        st.session_state["hiring_decision_cv"] = cv_text
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Failed: {exc}")

        decision = st.session_state.get("hiring_decision")
        decision_for = st.session_state.get("hiring_decision_for")
        if decision and decision_for:
            verdict = decision.get("decision", "?")
            verdict_label = {
                "hire": "✅ HIRE",
                "hire_with_conditions": "⚠️ HIRE WITH CONDITIONS",
                "no_hire": "❌ NO HIRE",
            }.get(verdict, verdict.upper())

            st.divider()
            st.subheader(f"Decision: {verdict_label}")
            st.success(decision.get("decision_summary", ""))

            # Reasoning against scorecard
            st.markdown("##### Evidence vs scorecard")
            for r in decision.get("reasoning", []) or []:
                v = r.get("verdict", "")
                v_emoji = {
                    "strong": "🟢",
                    "met": "🟢",
                    "partially met": "🟡",
                    "not met": "🔴",
                }.get(v, "⚪")
                with st.expander(
                    f"{v_emoji} **{r.get('scorecard_criterion', '')}** — {v}"
                ):
                    st.markdown(r.get("evidence_from_panel", ""))

            # Conditions if any
            conditions = decision.get("conditions_if_any", []) or []
            if conditions:
                st.markdown("##### Conditions attached to the offer")
                for c in conditions:
                    st.markdown(f"- {c}")

            # Bias flags from panel
            bias_flags = decision.get("bias_flags", []) or []
            if bias_flags:
                st.divider()
                st.subheader("🛡️ Panel bias flags")
                st.caption(
                    "Coaching opportunities for the recruiter — what to gently raise "
                    "with each panelist before the next interview."
                )
                for f in bias_flags:
                    with st.expander(
                        f"**{f.get('panelist', '')}** — \"{f.get('quote', '')}\""
                    ):
                        st.markdown(f"**Issue:** {f.get('issue', '')}")
                        st.markdown(f"**Coach the panelist:** {f.get('coaching_note', '')}")

            # Outbound email
            st.divider()
            email = decision.get("decision_email", {}) or {}
            email_subject = email.get("subject", "")
            email_body = email.get("body", "")
            label = "📩 Offer email" if verdict == "hire" else (
                "📩 Conditional offer email" if verdict == "hire_with_conditions"
                else "📩 Decline email"
            )
            st.subheader(label)

            email_preview, email_share = st.tabs(["📖 Preview", "📤 Share / Download"])
            with email_preview:
                st.markdown(f"**Subject:** {email_subject}")
                st.markdown(email_body.replace("\n", "  \n"))
            with email_share:
                st.caption(
                    "Click the copy icon to copy the email body, or download as PDF."
                )
                full_email = f"Subject: {email_subject}\n\n{email_body}"
                st.code(full_email, language="text")
                slug = decision_for.replace(" ", "_").lower()
                st.download_button(
                    "⬇️  Download email as PDF",
                    data=text_to_pdf_bytes(full_email, title=f"{label} — {decision_for}"),
                    file_name=f"decision_email_{slug}.pdf",
                    mime="application/pdf",
                )

            # Reference check questions
            ref_qs = decision.get("reference_check_questions", []) or []
            if ref_qs:
                st.divider()
                st.subheader("📞 Reference-check questions")
                st.caption("Targeted at gaps the interview did not fully close.")
                for i, q in enumerate(ref_qs, start=1):
                    st.markdown(f"**Q{i}.** {q}")

            if verdict in {"hire", "hire_with_conditions"}:
                st.info(
                    "👉 Move to **Tab 5 (Onboarding Plan)** to build a personalised "
                    f"30/60/90 plan for {decision_for}."
                )


# =====================================================================
# Tab 5 — Personalised Onboarding Plan
# =====================================================================
with tab5:
    st.header("Personalised Onboarding Plan")
    st.markdown(
        "**The problem:** generic onboarding wastes the new hire's first two weeks. "
        "This tool turns everything we already know about the candidate — their gaps, "
        "their strengths, the role's must-haves — into a personalised first 30/60/90 "
        "with a buddy-match, welcome email, and Day 1 schedule."
    )

    decision = st.session_state.get("hiring_decision")
    decision_for = st.session_state.get("hiring_decision_for")
    cv_text = st.session_state.get("hiring_decision_cv", "")

    if not decision or decision.get("decision") not in {"hire", "hire_with_conditions"}:
        st.warning(
            "Run Tab 4 (Hiring Decision) and reach a hire decision first. "
            "This tab plans onboarding for confirmed hires."
        )
    else:
        screening_results = st.session_state.get("screening_results", []) or []
        screening_assessment = next(
            (a for a in screening_results if a.get("candidate_name") == decision_for),
            None,
        )

        st.subheader(f"Building the plan for: **{decision_for}**")

        col_d1, col_d2 = st.columns([1, 1])
        with col_d1:
            from datetime import date, timedelta
            start_date = st.date_input(
                "Start date",
                value=date.today() + timedelta(days=14),
                key="onboarding_start_date",
            )
        with col_d2:
            with st.expander("Preview the team roster used for buddy-match"):
                st.markdown(load_team_roster())

        if st.button(
            "🌱 Generate onboarding plan",
            type="primary",
            use_container_width=True,
            key="onboarding_btn",
        ):
            with st.spinner("Designing the first 90 days, matching a buddy, drafting comms..."):
                try:
                    plan = build_onboarding_plan(
                        jd=st.session_state.get("screening_jd", ""),
                        scorecard=st.session_state.get("screening_scorecard"),
                        cv=cv_text,
                        screening_assessment=screening_assessment or {},
                        hiring_decision=decision,
                        start_date=start_date.isoformat(),
                        team_roster=load_team_roster(),
                    )
                    st.session_state["onboarding_plan"] = plan
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Failed: {exc}")

        plan = st.session_state.get("onboarding_plan")
        if plan:
            st.success(
                f"Onboarding plan ready for **{decision_for}** — "
                f"start date {plan.get('start_date', '?')}"
            )

            # Buddy match
            st.divider()
            st.subheader("🤝 Buddy match")
            buddy = plan.get("buddy_match", {}) or {}
            st.markdown(f"**Primary buddy:** {buddy.get('primary_buddy', '?')}")
            st.markdown(f"_{buddy.get('primary_reasoning', '')}_")
            if buddy.get("backup_buddy"):
                st.markdown(f"**Backup buddy:** {buddy.get('backup_buddy')}")
                st.markdown(f"_{buddy.get('backup_reasoning', '')}_")
            if buddy.get("caveats"):
                st.caption(f"⚠️ Caveats: {buddy.get('caveats')}")

            # Welcome email
            st.divider()
            st.subheader("📩 Welcome email (Day 0)")
            welcome = plan.get("welcome_email", {}) or {}
            w_subject = welcome.get("subject", "")
            w_body = welcome.get("body", "")
            w_preview, w_share = st.tabs(["📖 Preview", "📤 Share / Download"])
            with w_preview:
                st.markdown(f"**Subject:** {w_subject}")
                st.markdown(w_body.replace("\n", "  \n"))
            with w_share:
                st.caption("Copy or download the welcome email.")
                full_welcome = f"Subject: {w_subject}\n\n{w_body}"
                st.code(full_welcome, language="text")
                slug = decision_for.replace(" ", "_").lower()
                st.download_button(
                    "⬇️  Download welcome email as PDF",
                    data=text_to_pdf_bytes(full_welcome, title=f"Welcome — {decision_for}"),
                    file_name=f"welcome_email_{slug}.pdf",
                    mime="application/pdf",
                )

            # 30 / 60 / 90 plan
            st.divider()
            st.subheader("📅 First 30 / 60 / 90 days")
            phases = plan.get("thirty_sixty_ninety_plan", {}) or {}

            phase_30, phase_60, phase_90 = st.tabs(
                ["First 30 days", "Days 31-60", "Days 61-90"]
            )

            def _render_phase(phase_key: str) -> None:
                items = phases.get(phase_key, []) or []
                if not items:
                    st.info("No objectives in this phase.")
                    return
                for item in items:
                    with st.expander(f"**{item.get('objective', '')}**"):
                        st.markdown(f"**Why:** {item.get('why', '')}")
                        st.markdown(f"**Success signal:** {item.get('success_signal', '')}")

            with phase_30:
                _render_phase("first_30_days")
            with phase_60:
                _render_phase("days_31_to_60")
            with phase_90:
                _render_phase("days_61_to_90")

            # Day 1 schedule
            st.divider()
            st.subheader("🗓️ Day 1 schedule")
            day1 = plan.get("day_one_schedule", []) or []
            for slot in day1:
                cols = st.columns([1, 3, 1])
                with cols[0]:
                    st.markdown(f"**{slot.get('time', '')}**")
                with cols[1]:
                    st.markdown(f"**{slot.get('activity', '')}**")
                    if slot.get("notes"):
                        st.caption(slot.get("notes"))
                with cols[2]:
                    st.caption(slot.get("who", ""))

            # L&D recommendations
            st.divider()
            st.subheader("📚 L&D recommendations")
            for rec in plan.get("ld_recommendations", []) or []:
                with st.expander(f"**{rec.get('resource', '')}** ({rec.get('type', '')})"):
                    st.markdown(f"**Closes gap:** {rec.get('addresses_gap', '')}")
                    if rec.get("first_60_days"):
                        st.caption("📌 Recommended within first 60 days")

            # Full plan PDF export
            st.divider()
            st.subheader("📦 Download the full onboarding plan")

            plan_md_lines = [
                f"# Onboarding Plan — {decision_for}",
                f"**Start date:** {plan.get('start_date', '?')}",
                "",
                "## Buddy match",
                f"**Primary:** {buddy.get('primary_buddy', '?')}",
                buddy.get("primary_reasoning", ""),
            ]
            if buddy.get("backup_buddy"):
                plan_md_lines += [
                    "",
                    f"**Backup:** {buddy.get('backup_buddy')}",
                    buddy.get("backup_reasoning", ""),
                ]
            if buddy.get("caveats"):
                plan_md_lines.append(f"_Caveats: {buddy.get('caveats')}_")

            plan_md_lines += ["", "## Welcome email (Day 0)", "",
                              f"**Subject:** {w_subject}", "", w_body, ""]

            for label, key in [
                ("First 30 days", "first_30_days"),
                ("Days 31-60", "days_31_to_60"),
                ("Days 61-90", "days_61_to_90"),
            ]:
                plan_md_lines += ["", f"## {label}", ""]
                for item in phases.get(key, []) or []:
                    plan_md_lines += [
                        f"### {item.get('objective', '')}",
                        f"**Why:** {item.get('why', '')}",
                        f"**Success signal:** {item.get('success_signal', '')}",
                        "",
                    ]

            plan_md_lines += ["", "## Day 1 schedule", ""]
            for slot in day1:
                plan_md_lines.append(
                    f"- **{slot.get('time', '')}** — {slot.get('activity', '')} "
                    f"({slot.get('who', '')})"
                )

            plan_md_lines += ["", "## L&D recommendations", ""]
            for rec in plan.get("ld_recommendations", []) or []:
                plan_md_lines.append(
                    f"- **{rec.get('resource', '')}** ({rec.get('type', '')}) — "
                    f"closes: {rec.get('addresses_gap', '')}"
                )

            plan_md = "\n".join(plan_md_lines)
            slug = decision_for.replace(" ", "_").lower()
            st.download_button(
                "⬇️  Download full onboarding plan as PDF",
                data=markdown_to_pdf_bytes(plan_md, title=f"Onboarding — {decision_for}"),
                file_name=f"onboarding_plan_{slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
