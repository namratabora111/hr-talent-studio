"""Convert INTERVIEW-SCRIPT.md to a styled HTML for printing to PDF in Safari."""

import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC_FILES = [
    ("INTERVIEW-SCRIPT.md", "INTERVIEW-SCRIPT.html"),
    ("SCRIPTS.md", "SCRIPTS.html"),
    ("DEMO-NOTES.md", "DEMO-NOTES.html"),
]

CSS = """
<style>
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: #F1ECDA;
    color: #1A1A1A;
    max-width: 780px;
    margin: 0 auto;
    padding: 32px 28px 60px;
    line-height: 1.55;
    font-size: 15px;
  }
  h1, h2, h3, h4 {
    font-family: Georgia, serif;
    color: #1A1A1A;
    line-height: 1.25;
    margin-top: 1.2em;
  }
  h1 { font-size: 28px; border-bottom: 3px solid #EBC832; padding-bottom: 6px; }
  h2 { font-size: 22px; margin-top: 1.6em; color: #1A1A1A; }
  h3 { font-size: 18px; }
  h4 { font-size: 16px; color: #4a4a4a; }
  blockquote {
    border-left: 4px solid #EBC832;
    margin: 1em 0;
    padding: 0.6em 1em;
    background: #FFFFFF;
    border-radius: 6px;
    color: #1A1A1A;
  }
  table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    background: #FFFFFF;
    border-radius: 6px;
    overflow: hidden;
    font-size: 13px;
  }
  th {
    background: #EBC832;
    color: #1A1A1A;
    padding: 8px 10px;
    text-align: left;
  }
  td {
    padding: 8px 10px;
    border-top: 1px solid #eadfb8;
    vertical-align: top;
  }
  code, pre {
    background: #fffaee;
    border: 1px solid #eadfb8;
    border-radius: 4px;
    padding: 2px 5px;
    font-family: 'Menlo', 'Monaco', monospace;
    font-size: 13px;
  }
  pre {
    padding: 10px;
    overflow-x: auto;
  }
  ul, ol { padding-left: 22px; }
  li { margin-bottom: 4px; }
  hr { border: 0; border-top: 1px solid #d8d2bf; margin: 1.6em 0; }
  strong { color: #1A1A1A; }
  em { color: #4a4a4a; }
  @media print {
    body { background: #ffffff; max-width: none; padding: 16px 20px; }
    h2 { page-break-before: auto; }
    h2, h3 { page-break-after: avoid; }
    blockquote, table { page-break-inside: avoid; }
  }
</style>
"""


def convert(src: Path, dst: Path) -> None:
    md_text = src.read_text(encoding="utf-8")
    html_body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
    )
    full = (
        "<!DOCTYPE html>\n"
        "<html lang='en'>\n"
        "<head>\n"
        "  <meta charset='utf-8'>\n"
        f"  <title>{src.stem}</title>\n"
        f"  {CSS}\n"
        "</head>\n"
        f"<body>\n{html_body}\n</body>\n"
        "</html>\n"
    )
    dst.write_text(full, encoding="utf-8")
    print(f"  {src.name}  →  {dst.name}")


def main() -> None:
    print("Converting markdown → HTML:")
    for src_name, dst_name in SRC_FILES:
        src = ROOT / src_name
        if src.exists():
            convert(src, ROOT / dst_name)
    print("\nDone.")


if __name__ == "__main__":
    main()
