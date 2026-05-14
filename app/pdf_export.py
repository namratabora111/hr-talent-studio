"""Render simple markdown-style content to a branded HR-Talent PDF.

Pure-Python (fpdf2) — no system dependencies. Handles headings (#, ##, ###),
bullet lists (- or *), bold (**text**), italics (*text*), blockquotes (>),
and plain paragraphs. Good enough for JDs, shortlists, and interview kits.
"""

from __future__ import annotations

import re
from io import BytesIO

from fpdf import FPDF

# HR-Talent palette
CREAM = (241, 236, 218)       # #F1ECDA — page background
MUSTARD = (235, 200, 50)      # #EBC832 — accent line
INK = (26, 26, 26)            # #1A1A1A — body text
MUTED = (90, 90, 90)          # secondary text


class _HR-TalentPDF(FPDF):
    def __init__(self, title: str) -> None:
        super().__init__(format="A4", unit="mm")
        self.title_text = _normalise_for_pdf(title)
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(left=18, top=22, right=18)
        self.add_page()

    def header(self) -> None:  # called automatically on each page
        self.set_fill_color(*CREAM)
        self.rect(0, 0, 210, 14, "F")
        self.set_fill_color(*MUSTARD)
        self.rect(0, 14, 210, 1.5, "F")

        self.set_xy(18, 4)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*INK)
        self.cell(0, 6, "HR Talent Studio", new_x="LMARGIN", new_y="NEXT")

        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 4, self.title_text, new_x="LMARGIN", new_y="NEXT")

        self.ln(6)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"Page {self.page_no()}", align="C")


_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")


def _write_inline(pdf: FPDF, text: str) -> None:
    """Write a paragraph supporting **bold** and *italic*."""
    if not text:
        pdf.ln(3)
        return

    tokens: list[tuple[str, str]] = []  # (style, text)
    pos = 0
    pattern = re.compile(r"(\*\*.+?\*\*|(?<!\*)\*(?!\*).+?(?<!\*)\*(?!\*))")
    for match in pattern.finditer(text):
        if match.start() > pos:
            tokens.append(("", text[pos : match.start()]))
        chunk = match.group(0)
        if chunk.startswith("**"):
            tokens.append(("B", chunk[2:-2]))
        else:
            tokens.append(("I", chunk[1:-1]))
        pos = match.end()
    if pos < len(text):
        tokens.append(("", text[pos:]))

    for style, chunk in tokens:
        pdf.set_font("Helvetica", style, 10)
        pdf.write(5, chunk)
    pdf.ln(6)


_REPLACEMENTS = {
    "—": "-",
    "–": "-",
    "•": "-",
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "…": "...",
    "→": "->",
    "✓": "[x]",
    "✗": "[x]",
    "🟢": "",
    "🟡": "",
    "🔴": "",
    "⚪": "",
}


def _normalise_for_pdf(text: str) -> str:
    """Helvetica only supports latin-1. Strip emoji and normalise typographic punctuation."""
    for src, dst in _REPLACEMENTS.items():
        text = text.replace(src, dst)
    text = re.sub(r"[\U00010000-\U0010ffff]", "", text)
    return text.encode("latin-1", "replace").decode("latin-1")


def markdown_to_pdf_bytes(markdown_text: str, title: str = "Document") -> bytes:
    pdf = _HR-TalentPDF(title=title)
    pdf.set_text_color(*INK)

    for raw_line in markdown_text.splitlines():
        line = _normalise_for_pdf(raw_line).rstrip()

        if not line.strip():
            pdf.ln(2)
            continue

        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 18)
            pdf.set_text_color(*INK)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(w=pdf.epw, h=8, text=line[2:].strip(),
                           new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 14)
            pdf.set_text_color(*INK)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(w=pdf.epw, h=7, text=line[3:].strip(),
                           new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)

        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(*INK)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(w=pdf.epw, h=6, text=line[4:].strip(),
                           new_x="LMARGIN", new_y="NEXT")
            pdf.ln(0.5)

        elif line.startswith(("- ", "* ")):
            bullet_body = line[2:].strip()
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(*INK)
            pdf.cell(5, 5, "")
            pdf.cell(3, 5, "-")
            _write_inline(pdf, bullet_body)

        elif line.startswith("> "):
            pdf.set_font("Helvetica", "I", 10)
            pdf.set_text_color(*MUTED)
            pdf.set_x(pdf.l_margin + 4)
            pdf.multi_cell(w=pdf.epw - 4, h=5, text=line[2:].strip(),
                           new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(*INK)
            pdf.ln(1)

        else:
            pdf.set_text_color(*INK)
            _write_inline(pdf, line)

    out = pdf.output(dest="S")
    if isinstance(out, str):
        return out.encode("latin-1")
    return bytes(out)


def text_to_pdf_bytes(plain_text: str, title: str = "Document") -> bytes:
    """Render plain text (e.g. an email) without markdown parsing."""
    pdf = _HR-TalentPDF(title=title)
    pdf.set_text_color(*INK)
    pdf.set_font("Helvetica", "", 10)
    width = pdf.epw  # effective page width (page width minus left+right margins)
    for raw_line in plain_text.splitlines() or [""]:
        line = _normalise_for_pdf(raw_line)
        if not line.strip():
            pdf.ln(3)
        else:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(w=width, h=5, text=line, new_x="LMARGIN", new_y="NEXT")
    out = pdf.output(dest="S")
    if isinstance(out, str):
        return out.encode("latin-1")
    return bytes(out)
