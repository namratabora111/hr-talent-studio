"""Build HR-Talent-Studio.pptx — 13 slides in HR-Talent colours.

Each slide has speaker notes baked in (visible in PowerPoint's presenter view).
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

# ----- HR-Talent palette -----
CREAM = RGBColor(0xF1, 0xEC, 0xDA)
MUSTARD = RGBColor(0xEB, 0xC8, 0x32)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x5A, 0x5A, 0x5A)
LILAC = RGBColor(0xC7, 0xC1, 0xE3)
PERIWINKLE = RGBColor(0x96, 0xAB, 0xE2)
SOFT_GREEN = RGBColor(0xE8, 0xE9, 0x9D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_BORDER = RGBColor(0xDD, 0xD8, 0xC4)

# Fonts (these will fall back gracefully if not installed)
HEADING_FONT = "Georgia"  # serif, broadly available, magazine-y
BODY_FONT = "Helvetica Neue"

OUT_PATH = Path(__file__).resolve().parent.parent / "HR-Talent-Studio.pptx"


def _new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    return prs


def _add_blank_slide(prs: Presentation):
    blank_layout = prs.slide_layouts[6]
    return prs.slides.add_slide(blank_layout)


def _bg_and_accent(slide, *, cream: bool = True, accent: bool = True):
    """Add cream background and mustard accent line at top."""
    if cream:
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.33), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = CREAM
        bg.line.fill.background()

    if accent:
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.33), Inches(0.18)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = MUSTARD
        line.line.fill.background()


def _add_text(
    slide,
    text: str,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    font_name: str = BODY_FONT,
    font_size: int = 18,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = INK,
    align: int = PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)

    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def _bullets(
    slide,
    items: list[str],
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    font_size: int = 18,
    color: RGBColor = INK,
    spacing: int = 12,
):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_top = Emu(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(spacing)
        run = p.add_run()
        run.text = item
        run.font.name = BODY_FONT
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
    return box


def _set_notes(slide, notes: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes


def _add_card(
    slide,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    fill: RGBColor = WHITE,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = SOFT_BORDER
    card.line.width = Pt(0.5)
    card.shadow.inherit = False
    return card


# ============================================================
# SLIDE 1 — Title
# ============================================================
def slide_title(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s, accent=False)

    # mustard band on the side
    band = s.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.6), Inches(7.5)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = MUSTARD
    band.line.fill.background()

    _add_text(
        s, "HR Talent Studio",
        left=1.5, top=2.0, width=11, height=1.5,
        font_name=HEADING_FONT, font_size=58, bold=True, color=INK,
    )
    _add_text(
        s, "An AI-assisted recruitment workbench",
        left=1.5, top=3.4, width=11, height=0.8,
        font_size=24, color=MUTED,
    )
    _add_text(
        s,
        "A People & Culture leader with a tech mindset.\nNow bringing AI into the room.",
        left=1.5, top=4.7, width=11, height=1.5,
        font_size=20, italic=True, color=INK,
    )
    _add_text(
        s, "Prepared for the People Experience & Talent Lead role",
        left=1.5, top=6.6, width=11, height=0.4,
        font_size=12, color=MUTED,
    )

    _set_notes(
        s,
        "30-second open. Don't read the slide. Look at them.\n\n"
        "Say: 'Thanks for having me. I'm <name>. I've spent the last decade in People functions across two very different worlds — the NHS in London and a from-scratch HR build at Right at Home Australia — and did my MBA at Macquarie along the way. What I want to spend the next ten minutes on is something I've been thinking about for a while: how the People function changes when AI becomes a tool in your kit. Then I'll show you a working prototype I built this week to make that concrete.'",
    )


# ============================================================
# SLIDE 2 — Hook: People function at an inflection point
# ============================================================
def slide_hook(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "People & Culture is at an inflection point",
        left=1.0, top=2.2, width=11.5, height=1.5,
        font_name=HEADING_FONT, font_size=44, bold=True, color=INK,
    )
    _add_text(
        s, "50+ CVs per role  ·  bias hidden at every step  ·  onboarding still feels like a checklist",
        left=1.0, top=4.0, width=11.5, height=0.8,
        font_size=22, color=MUTED,
    )
    _add_text(
        s, "Most teams know this. Few have a thoughtful answer.",
        left=1.0, top=5.5, width=11.5, height=0.8,
        font_size=22, italic=True, bold=True, color=INK,
    )

    _set_notes(
        s,
        "Open with the problem, not yourself. HR-Talent values 'Customer-first / understand the problem before you build'.\n\n"
        "Say (~30s): 'I want to start with a conviction, not a CV. The People function is doing more work than ever — more candidates, more compliance, more rituals — and doing it with the same number of hands. Most People teams I respect know this. Very few have a thoughtful answer for what to do about it. I think AI is part of that answer — but only if it's used carefully. That's what I want to talk about in the next ten minutes.'",
    )


# ============================================================
# SLIDE 3 — The 4 pains
# ============================================================
def slide_four_pains(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "Four pains every People team carries",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    pains = [
        ("01  Bias slips in everywhere",
         "JDs, screening, interview notes, decisions"),
        ("02  Recruiters tire by candidate 30",
         "Drift is unavoidable. Fairness suffers."),
        ("03  Hiring managers run unstructured interviews",
         "Gut-feel wins. Evidence loses."),
        ("04  Onboarding is generic",
         "Wastes the new hire's first two weeks."),
    ]

    cols, rows = 2, 2
    card_w, card_h = 5.4, 2.3
    x_start, y_start = 1.0, 2.0
    x_gap, y_gap = 0.4, 0.4

    for i, (title, sub) in enumerate(pains):
        row = i // cols
        col = i % cols
        left = x_start + col * (card_w + x_gap)
        top = y_start + row * (card_h + y_gap)
        _add_card(s, left=left, top=top, width=card_w, height=card_h)
        _add_text(
            s, title,
            left=left + 0.35, top=top + 0.4, width=card_w - 0.7, height=0.6,
            font_name=HEADING_FONT, font_size=20, bold=True, color=INK,
        )
        _add_text(
            s, sub,
            left=left + 0.35, top=top + 1.2, width=card_w - 0.7, height=0.8,
            font_size=15, color=MUTED, italic=True,
        )

    _set_notes(
        s,
        "Each pain maps directly to a tab in the prototype:\n"
        "• Bias → Tab 1, 2, 4\n"
        "• Volume → Tab 2 (parallel screening)\n"
        "• Interview quality → Tab 3\n"
        "• Onboarding → Tab 5\n\n"
        "Say (~60s): 'There are four pains I've watched every People team carry. The first is bias — and not just in JDs, but in screening, interview notes, the offer-stage decision. The second is volume — when recruiters screen 50 CVs, the 30th is read by a tired version of the person who read the first. The third is interview quality — most hiring managers run interviews on instinct because they've never been trained to do otherwise. And the fourth is onboarding — the most magical moment in a new hire's relationship with you, and most companies hand them a generic checklist.'",
    )


# ============================================================
# SLIDE 4 — Landscape table
# ============================================================
def slide_landscape(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "What's available today — and the gaps",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    rows = [
        ("Solution", "What it does", "What's missing"),
        ("ATS (Greenhouse, Lever)", "Pipeline + workflow", "No bias detection, generic comms"),
        ("AI screening (HireVue, etc.)", "Resume / video parsing", "Black box, contested fairness"),
        ("ChatGPT informally", "Quick rewrites", "Privacy risk, unreliable, off-brand"),
        ("Generic LLM tools", "Drafts content", "No HR-specific guardrails"),
    ]

    table_left, table_top = 1.0, 2.0
    col_widths = [3.5, 3.7, 4.5]
    row_h = 0.7

    table = s.shapes.add_table(
        rows=len(rows),
        cols=3,
        left=Inches(table_left),
        top=Inches(table_top),
        width=Inches(sum(col_widths)),
        height=Inches(row_h * len(rows)),
    ).table

    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    for r, row_data in enumerate(rows):
        for c, cell_text in enumerate(row_data):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = MUSTARD if r == 0 else WHITE
            tf = cell.text_frame
            tf.margin_left = Inches(0.15)
            tf.margin_right = Inches(0.1)
            tf.text = cell_text
            for p in tf.paragraphs:
                for run in p.runs:
                    run.font.name = BODY_FONT
                    run.font.size = Pt(14 if r > 0 else 14)
                    run.font.bold = (r == 0)
                    run.font.color.rgb = INK

    _add_text(
        s,
        "Nothing on this list is bias-aware, privacy-safe, and built on the recruiter's terms.",
        left=1.0, top=6.0, width=11.5, height=0.6,
        font_size=18, italic=True, bold=True, color=INK,
    )

    _set_notes(
        s,
        "This is your competitive moat slide. Shows category awareness.\n\n"
        "Key facts to know cold:\n"
        "• Greenhouse / Lever = ATS (applicant tracking systems). Pipeline-focused.\n"
        "• HireVue = AI video interview tool. Faced lawsuits in NY/EU over algorithmic personality scoring.\n"
        "• ChatGPT = consumer product. Inputs may be used for training. Privacy issue when pasting CVs.\n"
        "• Generic LLM tools = startups bolting UI onto ChatGPT. No HR-specific bias checks.\n\n"
        "Say (~75s): 'Here's the landscape today. ATS systems like Greenhouse and Lever are great pipelines but they don't help you write a fair JD or screen with rigour. Dedicated AI screening tools like HireVue do parsing, but they're black boxes — which is why they've faced fairness lawsuits. ChatGPT is what most recruiters quietly use for drafting — but pasting candidate data into a public chat tool is a real privacy issue. Generic LLM wrappers don't have HR-specific guardrails. What's missing is a tool that's bias-aware by design, privacy-safe by architecture, and stays on the recruiter's terms.'",
    )


# ============================================================
# SLIDE 5 — AI as fairness amplifier
# ============================================================
def slide_fairness(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "AI used thoughtfully isn't a shortcut.",
        left=1.0, top=1.0, width=11.5, height=0.9,
        font_name=HEADING_FONT, font_size=34, bold=True, color=INK,
    )
    _add_text(
        s, "It's a fairness amplifier.",
        left=1.0, top=1.9, width=11.5, height=0.9,
        font_name=HEADING_FONT, font_size=34, bold=True, color=MUSTARD,
    )

    bullets = [
        "✓  Catches bias the human is too tired to see",
        "✓  Scores every CV against the same rubric",
        "✓  Audits its own output for systemic bias",
        "✓  Frees the recruiter for the conversations that need a human",
    ]
    _bullets(s, bullets, left=1.0, top=3.5, width=11.5, height=2.5, font_size=20, spacing=14)

    _add_text(
        s,
        "The recruiter still owns every decision.\nThe AI does the work that doesn't need a human.",
        left=1.0, top=6.0, width=11.5, height=1.0,
        font_size=18, italic=True, color=MUTED,
    )

    _set_notes(
        s,
        "Pre-empts the 'AI = replacement' anxiety.\n\n"
        "Say (~60s): 'I want to be specific about what AI is good at here. The conversation often goes one of two extremes — AI will replace recruiters (wrong), or AI is too risky for HR (also wrong, but understandable). The thoughtful version is: AI is a fairness amplifier. It catches bias a tired human can't always see. It scores every CV against the same rubric — humans drift, models don't. It audits its own output. And critically, it gives the recruiter back the hours they were spending on drafting and screening — so they can spend more time on the parts that need a human, like conversations with candidates and hiring managers.'",
    )


# ============================================================
# SLIDE 6 — Bridge story
# ============================================================
def slide_bridge(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "From code to people, and back together",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    steps = [
        ("CS undergrad", "Engineering mindset"),
        ("NHS London", "International recruitment at scale"),
        ("Right at Home Australia", "Built HR from zero"),
        ("MBA · Macquarie", "Strategic + commercial"),
        ("Now", "Applied AI as the natural next layer"),
    ]

    card_w, card_h = 2.25, 2.4
    gap = 0.15
    total_w = card_w * 5 + gap * 4
    x_start = (13.33 - total_w) / 2
    y = 2.4

    for i, (title, sub) in enumerate(steps):
        left = x_start + i * (card_w + gap)
        fill = MUSTARD if i == 4 else WHITE
        text_color = INK
        _add_card(s, left=left, top=y, width=card_w, height=card_h, fill=fill)
        _add_text(
            s, str(i + 1).zfill(2),
            left=left + 0.2, top=y + 0.25, width=card_w - 0.4, height=0.5,
            font_name=HEADING_FONT, font_size=18, bold=True, color=MUTED,
        )
        _add_text(
            s, title,
            left=left + 0.2, top=y + 0.85, width=card_w - 0.4, height=0.7,
            font_name=HEADING_FONT, font_size=16, bold=True, color=text_color,
        )
        _add_text(
            s, sub,
            left=left + 0.2, top=y + 1.55, width=card_w - 0.4, height=0.8,
            font_size=12, color=text_color,
        )

    _add_text(
        s,
        "I've always wanted People work to feel less like firefighting and more like leverage.",
        left=1.0, top=5.5, width=11.5, height=0.8,
        font_size=20, italic=True, bold=True, color=INK, align=PP_ALIGN.CENTER,
    )

    _set_notes(
        s,
        "After you've shown you understand the problem, you've earned the right to talk about yourself.\n\n"
        "Say (~60s): 'My career has had what looks like a few pivots, but there's a single thread underneath. I started in computer science. I moved into People work because I wanted to be closer to humans. The NHS gave me my education in scale and regulation — the international programme became the blueprint for similar future ones. Right at Home gave me my education in scrappy startups — building HR from nothing, time-to-hire down 30%. The MBA gave me the commercial vocabulary. What's been consistent is this: I've always wanted People work to feel less like firefighting and more like leverage. Generative AI is the most exciting tool I've seen for that in years.'",
    )


# ============================================================
# SLIDE 7 — What I built (overview)
# ============================================================
def slide_overview(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "HR Talent Studio — built in 3 days",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )
    _add_text(
        s, "5 tools across the candidate-to-employee journey",
        left=1.0, top=1.5, width=11.5, height=0.5,
        font_size=18, color=MUTED,
    )

    tools = [
        ("01", "JD Optimiser", "Catches bias before the role goes out"),
        ("02", "Resume Screener", "Ranks with evidence + bias self-audit"),
        ("03", "Interview Kit", "Gap-targeted questions + scoring rubric"),
        ("04", "Hiring Decision", "Synthesises panel notes, drafts the email"),
        ("05", "Onboarding Plan", "Buddy match + 30/60/90 + Day 1"),
    ]

    y = 2.5
    for i, (num, title, sub) in enumerate(tools):
        top = y + i * 0.85
        _add_card(s, left=1.0, top=top, width=11.3, height=0.75)
        _add_text(
            s, num,
            left=1.2, top=top + 0.15, width=0.8, height=0.5,
            font_name=HEADING_FONT, font_size=22, bold=True, color=MUSTARD,
        )
        _add_text(
            s, title,
            left=2.0, top=top + 0.18, width=3.5, height=0.5,
            font_name=HEADING_FONT, font_size=18, bold=True, color=INK,
        )
        _add_text(
            s, sub,
            left=5.5, top=top + 0.2, width=6.5, height=0.5,
            font_size=14, color=MUTED, italic=True,
        )

    _set_notes(
        s,
        "Transition slide — moving from concept to artifact.\n\n"
        "Each tab uses the same architectural pattern:\n"
        "1. Inputs (JD, CV, panel notes)\n"
        "2. System prompt (markdown file in plain English)\n"
        "3. GPT-4o via Azure OpenAI\n"
        "4. Structured JSON output\n"
        "5. PDF / CSV / plain-text export\n\n"
        "Say (~60s): 'This is what \"thoughtfully\" looks like in practice. I built this prototype this week — partly to prove the conviction isn't theoretical, partly because the strongest way to interview for a role like this is to show, not tell. Five tools across the full candidate journey. Bias checks at every step. The recruiter owns every output. And it's privacy-safe by architecture — I'll come back to that.'",
    )


# ============================================================
# SLIDE 8 — Bias-aware design table
# ============================================================
def slide_bias_table(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "Bias-aware design — at every layer",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    rows = [
        ("Tab", "Input", "What the AI does", "Bias check"),
        ("1. JD Optimiser", "Rough draft", "Rewrite + structure", "Flags 8 bias categories"),
        ("2. Screener", "JD + CVs", "Score with evidence", "Self-audit of shortlist"),
        ("3. Interview Kit", "Candidate gaps", "Targeted Qs + rubric", "Anti 'culture fit' by design"),
        ("4. Decision", "Panel notes", "Synthesise + recommend", "Flags panelist bias slips"),
        ("5. Onboarding", "Hire profile", "30/60/90 + buddy", "Personalised, not generic"),
    ]

    col_widths = [2.5, 2.5, 3.3, 3.0]
    row_h = 0.65

    table = s.shapes.add_table(
        rows=len(rows), cols=4,
        left=Inches(1.0), top=Inches(2.0),
        width=Inches(sum(col_widths)),
        height=Inches(row_h * len(rows)),
    ).table

    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    for r, row_data in enumerate(rows):
        for c, cell_text in enumerate(row_data):
            cell = table.cell(r, c)
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = MUSTARD
            elif c == 3 and r == 2:
                cell.fill.solid()
                cell.fill.fore_color.rgb = MUSTARD
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
            tf = cell.text_frame
            tf.margin_left = Inches(0.12)
            tf.margin_right = Inches(0.08)
            tf.text = cell_text
            for p in tf.paragraphs:
                for run in p.runs:
                    run.font.name = BODY_FONT
                    run.font.size = Pt(13)
                    run.font.bold = (r == 0)
                    run.font.color.rgb = INK

    _add_text(
        s, "Bias isn't a feature toggle. It's woven into every layer.",
        left=1.0, top=6.4, width=11.5, height=0.6,
        font_size=18, italic=True, bold=True, color=INK,
    )

    _set_notes(
        s,
        "Each tab's bias check is implemented via the system prompt — a markdown file telling the AI which bias categories to flag, what evidence to cite, what language to avoid.\n\n"
        "Output is structured JSON with explicit bias_flags and bias_self_check fields.\n\n"
        "Tab 2's self-audit is a SECOND AI call — different prompt — that asks 'is this shortlist systematically biased?'. AI checking AI.\n\n"
        "Say (~75s): 'Here's where bias gets caught at every step. Tab 1 flags eight categories — age, gender, caregiving, national origin, class, education, and so on — in the JD itself, before it goes out. Tab 2 not only screens with evidence quotes from each CV, it then runs a second AI pass that audits its own shortlist — that's the self-audit highlighted. Tab 3's interview questions probe specific behavioural gaps, not culture fit. Tab 4 reads panel notes and flags when a panelist slipped into personality language instead of capability. Tab 5 makes onboarding feel personal because it actually is — built from this candidate's specific gaps.'",
    )


# ============================================================
# SLIDE 9 — Privacy & compliance
# ============================================================
def slide_privacy(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "Privacy and compliance — by architecture, not by promise",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=28, bold=True, color=INK,
    )

    points = [
        ("Enterprise AI, not consumer ChatGPT",
         "Azure OpenAI tenant — data stays in HR-Talent's environment"),
        ("No training on company data",
         "Microsoft contractual guarantee. SOC 2, ISO 27001."),
        ("No keys, no secrets",
         "Auth via Microsoft single sign-on. Short-lived tokens."),
        ("Open-source ready",
         "Same architecture works with on-premise models tomorrow"),
        ("Auditable",
         "Every AI call logged — timestamp, input size, elapsed time"),
    ]

    y = 2.1
    for i, (title, sub) in enumerate(points):
        top = y + i * 0.85
        _add_card(s, left=1.0, top=top, width=11.3, height=0.75)
        _add_text(
            s, "🔒",
            left=1.2, top=top + 0.15, width=0.6, height=0.5,
            font_size=22,
        )
        _add_text(
            s, title,
            left=1.9, top=top + 0.12, width=4.8, height=0.5,
            font_name=BODY_FONT, font_size=15, bold=True, color=INK,
        )
        _add_text(
            s, sub,
            left=6.7, top=top + 0.18, width=5.4, height=0.5,
            font_size=13, color=MUTED, italic=True,
        )

    _set_notes(
        s,
        "THIS IS THE SLIDE THAT WINS HR AUDIENCES.\n\n"
        "Three concepts to know cold:\n\n"
        "1. Azure OpenAI vs ChatGPT:\n"
        "   • ChatGPT = consumer. Inputs MAY be used for training. Logged for OpenAI.\n"
        "   • Azure OpenAI = Microsoft enterprise. Same GPT-4. NOT used for training. Stays in customer's tenant. SOC 2, ISO 27001, EU residency.\n\n"
        "2. AAD (Azure Active Directory) auth:\n"
        "   • Old way: API keys in code/env files (risky)\n"
        "   • This: short-lived bearer tokens via az login. No long-lived secrets.\n\n"
        "3. Vendor neutrality:\n"
        "   • Architecture: prompts → LLM → JSON\n"
        "   • LLM is one component. Today GPT-4o; tomorrow could be Llama 3 / Mistral / Phi-3.\n"
        "   • Switching = changing one function. Prompts and bias logic stay the same.\n\n"
        "Say (~90s): 'This is the slide that matters most for HR specifically — because everything we do touches sensitive personal data. My architecture choice was deliberate. I'm not using consumer ChatGPT — I'm using Microsoft's Azure OpenAI, which is the same model with enterprise compliance: data stays in your tenant, Microsoft contractually guarantees they don't train on it, you get SOC 2, ISO 27001, EU data residency. There are no API keys saved on this laptop. And critically — the same architecture works with open-source models tomorrow. If HR-Talent wanted to run this on Llama or Mistral on their own servers, that's a one-line change. No vendor lock-in. Every AI call is logged so if a candidate ever asked why they were declined, the People team can show the evidence trail.'",
    )


# ============================================================
# SLIDE 10 — Architecture
# ============================================================
def slide_architecture(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "What's actually under the hood",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    nodes = [
        ("Recruiter input", "JD, CV, panel notes", PERIWINKLE),
        ("System prompt", "Plain-English instructions in markdown", LILAC),
        ("Azure OpenAI", "GPT-4o, enterprise tenant", MUSTARD),
        ("Structured JSON", "Reliable, typed outputs", SOFT_GREEN),
        ("Recruiter share", "PDF · CSV · plain text", WHITE),
    ]

    node_w, node_h = 2.25, 1.4
    arrow_w = 0.25
    total_w = node_w * 5 + arrow_w * 4
    x_start = (13.33 - total_w) / 2
    y = 2.8

    for i, (title, sub, color) in enumerate(nodes):
        left = x_start + i * (node_w + arrow_w)
        _add_card(s, left=left, top=y, width=node_w, height=node_h, fill=color)
        _add_text(
            s, title,
            left=left + 0.15, top=y + 0.2, width=node_w - 0.3, height=0.6,
            font_name=HEADING_FONT, font_size=14, bold=True, color=INK,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            s, sub,
            left=left + 0.15, top=y + 0.75, width=node_w - 0.3, height=0.6,
            font_size=10, color=INK, italic=True, align=PP_ALIGN.CENTER,
        )
        if i < len(nodes) - 1:
            arrow_left = left + node_w
            arrow = s.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(arrow_left), Inches(y + 0.55),
                Inches(arrow_w), Inches(0.3),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = MUTED
            arrow.line.fill.background()

    _add_text(
        s,
        "The clever part is the instructions, not the model — and they're written in plain English.",
        left=1.0, top=5.0, width=11.5, height=0.6,
        font_size=18, italic=True, bold=True, color=INK, align=PP_ALIGN.CENTER,
    )

    _add_text(
        s, "Anyone in the People team can edit the prompts.\nThe model is interchangeable.",
        left=1.0, top=5.9, width=11.5, height=0.9,
        font_size=15, color=MUTED, align=PP_ALIGN.CENTER,
    )

    _set_notes(
        s,
        "Critical to understand if asked technical questions.\n\n"
        "The system prompt is the secret sauce. It's just a paragraph of instructions to the AI like:\n"
        "'You are an HR partner reviewing JDs. Flag bias in these categories: age, gender, caregiving... For each, cite the original phrase, explain why, rewrite. Return JSON with this exact structure...'\n\n"
        "Five prompt files exist: jd_optimiser, resume_screener, screening_bias_review, interview_kit, hiring_decision, onboarding_plan.\n\n"
        "Structured JSON output = telling the AI 'respond in this exact form' so we get reliable fields like polished_jd_markdown, bias_flags, scorecard. Makes outputs predictable.\n\n"
        "Say (~75s): 'For anyone curious — here's what's under the hood in plain English. Recruiter gives an input. That goes alongside a system prompt — a markdown file written in plain English telling the AI how to think. Things like \"flag these eight bias categories\", \"cite specific evidence from the CV\", \"never use the phrase culture fit\". Anyone in the People team can edit those — they're not buried in code. The combined input goes to Azure OpenAI's GPT-4o. The model returns structured JSON — a fillable form, not free-form prose. That's deliberate — makes outputs reliable and exportable. And finally, every output gets converted into something the recruiter can use — PDF for sharing, CSV for spreadsheets, plain text for emails.'",
    )


# ============================================================
# SLIDE 11 — Rollout plan
# ============================================================
def slide_rollout(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "If I joined HR-Talent — how this becomes real",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=30, bold=True, color=INK,
    )

    months = [
        ("Month 1",
         "Validate against your real (anonymised) data\nRefine bias categories with the team",
         LILAC),
        ("Month 2",
         "Run on a live recruitment campaign\nMeasure time saved, bias caught, candidate experience",
         PERIWINKLE),
        ("Month 3",
         "Decide: keep, integrate with HiBob/your ATS,\nor rebuild on open-source for full sovereignty",
         SOFT_GREEN),
        ("Month 6+",
         "Extend to performance reviews, internal mobility,\nexit interviews — same bias-aware foundation",
         MUSTARD),
    ]

    card_w, card_h = 2.85, 3.0
    gap = 0.18
    x_start = (13.33 - (card_w * 4 + gap * 3)) / 2
    y = 2.0

    for i, (label, body, color) in enumerate(months):
        left = x_start + i * (card_w + gap)
        _add_card(s, left=left, top=y, width=card_w, height=card_h, fill=color)
        _add_text(
            s, label,
            left=left + 0.25, top=y + 0.3, width=card_w - 0.5, height=0.6,
            font_name=HEADING_FONT, font_size=20, bold=True, color=INK,
        )
        _add_text(
            s, body,
            left=left + 0.25, top=y + 1.0, width=card_w - 0.5, height=2.0,
            font_size=13, color=INK,
        )

    _add_text(
        s, "Not a Big Bang. A working pilot, measured every step.",
        left=1.0, top=5.6, width=11.5, height=0.6,
        font_size=18, italic=True, bold=True, color=INK, align=PP_ALIGN.CENTER,
    )

    _set_notes(
        s,
        "Closes the 'is this a toy or could you actually use it?' loop. Shows you've thought past the demo.\n\n"
        "Say (~75s): 'I want to be specific about how I'd actually roll this out — because nobody wants \"I built a thing, now use it\" from a new hire. Month 1, validate against your real anonymised data — does the bias detection catch what your team would catch? Refine bias categories with the team. Month 2, run on a live campaign — measure time saved, bias caught, candidate experience. Real data, not vibes. Month 3, decision time — does this earn its keep? If yes, integrate with HiBob, rebuild on open-source for full sovereignty, or keep it standalone. Longer term — same foundation extends to performance reviews, internal mobility, exit interviews.'",
    )


# ============================================================
# SLIDE 12 — Why HR-Talent
# ============================================================
def slide_why_hr-talent(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s)

    _add_text(
        s, "Why HR-Talent. Why this role.",
        left=1.0, top=0.7, width=11.5, height=0.8,
        font_name=HEADING_FONT, font_size=32, bold=True, color=INK,
    )

    reasons = [
        ("Recruitment-heavy first 90 days",
         "Exactly where I'm strongest — NHS programme, Right at Home funnel, both at scale"),
        ("All four pillars match my interest",
         "Not just hiring — partnering, programs, community. The whole People function."),
        ("Right scale",
         "220 people, growing fast, rituals that mean something. Big enough to matter. Small enough to shape."),
    ]

    y = 2.2
    for i, (title, sub) in enumerate(reasons):
        top = y + i * 1.15
        _add_card(s, left=1.0, top=top, width=11.3, height=1.0)
        _add_text(
            s, str(i + 1).zfill(2),
            left=1.2, top=top + 0.2, width=0.7, height=0.6,
            font_name=HEADING_FONT, font_size=22, bold=True, color=MUSTARD,
        )
        _add_text(
            s, title,
            left=2.0, top=top + 0.2, width=10, height=0.5,
            font_name=HEADING_FONT, font_size=18, bold=True, color=INK,
        )
        _add_text(
            s, sub,
            left=2.0, top=top + 0.6, width=10, height=0.4,
            font_size=13, color=MUTED, italic=True,
        )

    _add_card(s, left=1.0, top=5.9, width=11.3, height=1.0, fill=MUSTARD)
    _add_text(
        s, "🦩  Flamingo.",
        left=1.3, top=6.05, width=2.5, height=0.6,
        font_name=HEADING_FONT, font_size=22, bold=True, color=INK,
    )
    _add_text(
        s, "I noticed the prompt and want to flag it now since I missed it in my written.",
        left=4.0, top=6.2, width=8.0, height=0.5,
        font_size=14, italic=True, color=INK,
    )

    _set_notes(
        s,
        "The closer. Three substantive reasons + the flamingo nod.\n\n"
        "Smile when you say the flamingo line — make it playful, not anxious.\n\n"
        "Say (~60s): 'To close — three reasons this role specifically, and a small fourth. First, the JD says recruitment is the focus for the first 3-4 months. That's where I do my best work — NHS international programme, Right at Home funnel. Second, the four pillars — recruitment, partnering, programs, community — that's the whole People function, not a sliver. The breadth I want. Third, HR-Talent's stage. 220 people, growing fast, rituals that mean something. Big enough that the work matters, small enough I can shape it. [smile] And the flamingo — I want to flag it now since I missed it in my written. It actually made me smile. It's exactly the kind of detail that tells you a company pays attention to its people. That's the company I'd want to work for.'",
    )


# ============================================================
# SLIDE 13 — Thank you
# ============================================================
def slide_thank_you(prs: Presentation) -> None:
    s = _add_blank_slide(prs)
    _bg_and_accent(s, accent=False)

    band = s.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.6), Inches(7.5)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = MUSTARD
    band.line.fill.background()

    _add_text(
        s, "Thank you.",
        left=1.5, top=2.5, width=11, height=1.5,
        font_name=HEADING_FONT, font_size=72, bold=True, color=INK,
    )
    _add_text(
        s, "Excited to walk through the demo, and to take any questions.",
        left=1.5, top=4.5, width=11, height=0.8,
        font_size=22, italic=True, color=MUTED,
    )

    _set_notes(
        s,
        "Restrained close. Don't read it. Smile.\n\n"
        "Say (~15s): 'Thank you for the time. I'd love to walk through the demo if helpful, and I'm very happy to take any questions.'\n\n"
        "Then PAUSE. Don't fill the silence. Let them ask.",
    )


# ============================================================
# Build
# ============================================================
def main() -> None:
    prs = _new_prs()
    slide_title(prs)
    slide_hook(prs)
    slide_four_pains(prs)
    slide_landscape(prs)
    slide_fairness(prs)
    slide_bridge(prs)
    slide_overview(prs)
    slide_bias_table(prs)
    slide_privacy(prs)
    slide_architecture(prs)
    slide_rollout(prs)
    slide_why_hr-talent(prs)
    slide_thank_you(prs)

    prs.save(str(OUT_PATH))
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
