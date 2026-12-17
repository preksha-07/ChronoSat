"""
Generate formatted Word Document (.docx) of the 24-section Project Report
with embedded generated diagrams in docs/Satellite_Panel_Digital_Twin_Report.docx.
"""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS = ROOT / "docs"
MD_PATH = DOCS / "03_complete_project_report.md"
OUT_DOCX = DOCS / "Satellite_Panel_Digital_Twin_Report.docx"


def main():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    lines = MD_PATH.read_text(encoding="utf-8").splitlines()
    table_buffer = []

    def flush_table():
        nonlocal table_buffer
        if not table_buffer:
            return
        rows = [
            [cell.strip() for cell in row.strip("|").split("|")]
            for row in table_buffer
            if not set(row.replace("|", "").replace("-", "").replace(":", "").strip()) == set()
        ]
        if rows:
            t = doc.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Table Grid"
            for r_i, row in enumerate(rows):
                for c_i, val in enumerate(row):
                    if c_i < len(t.rows[r_i].cells):
                        cell = t.rows[r_i].cells[c_i]
                        cell.text = val.replace("`", "")
                        if r_i == 0:
                            for p in cell.paragraphs:
                                for run in p.runs:
                                    run.bold = True
        table_buffer = []

    for line in lines:
        s = line.strip()
        if s.startswith("|"):
            table_buffer.append(s)
            continue
        flush_table()

        if s.startswith("![") and "](" in s:
            alt = s[2:s.index("](")]
            rel = s[s.index("](") + 2:-1]
            img_path = DOCS / rel
            if img_path.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(img_path), width=Inches(6.2))
                cap = doc.add_paragraph(alt)
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap.runs[0].italic = True
                cap.runs[0].font.size = Pt(9.5)
            continue

        if s == "---":
            continue
        if s.startswith("# "):
            h = doc.add_heading(s[2:], level=0)
            h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif s.startswith("## "):
            h = doc.add_heading(s[3:], level=1)
            for run in h.runs:
                run.font.color.rgb = RGBColor(15, 23, 42)
        elif s.startswith("- "):
            doc.add_paragraph(s[2:].replace("**", "").replace("`", ""), style="List Bullet")
        elif len(s) > 2 and s[0].isdigit() and s[1:3] in (". ", ") "):
            doc.add_paragraph(s.replace("**", "").replace("`", ""))
        elif s:
            doc.add_paragraph(s.replace("**", "").replace("`", ""))

    flush_table()
    doc.save(OUT_DOCX)
    print(f"Saved Word report -> {OUT_DOCX}")


if __name__ == "__main__":
    main()
