from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = str(Path(__file__).resolve().parents[1])
FIG_DIR = os.path.join(ROOT, "experiment", "figures")
MD_PATH = os.path.join(ROOT, "report", "final_report_solar_pro4.md")
DOCX_PATH = os.path.join(ROOT, "report", "final.docx")
PDF_PATH = os.path.join(ROOT, "report", "final.pdf")

# Datamining report/build_report.py exact academic palette & geometry
HEADER_BG = "E8EAED"
BODY_BG = "FFFFFF"
BORDER_COLOR = "D1D5DB"
HEADER_BOTTOM_BORDER = "9CA3AF"
TEXT_DARK = RGBColor(0x1A, 0x1A, 0x1A)
H2_COLOR = RGBColor(0x2D, 0x37, 0x48)
MUTED_GRAY = RGBColor(0x4B, 0x55, 0x63)

PAGE_MARGIN = Inches(0.65)
# Per-figure legibility-aware widths (all >= 4.2pt effective in-figure font floor per docs/08)
FIG_WIDTH = Inches(6.22)
FONT_KO = "Malgun Gothic"


def set_run_font(run, size_pt=11.0, bold=False, italic=False, color=TEXT_DARK, font_name=FONT_KO):
    run.font.name = font_name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def set_cell_bg(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders_booktabs(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side, val, sz, col in (
        ("top", "single", "6", HEADER_BOTTOM_BORDER),
        ("bottom", "single", "6", HEADER_BOTTOM_BORDER),
        ("insideH", "single", "4", BORDER_COLOR),
        ("left", "none", "0", "auto"),
        ("right", "none", "0", "auto"),
        ("insideV", "none", "0", "auto"),
    ):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), col)
        borders.append(el)
    tblPr.append(borders)


def set_cell_bottom_border(cell, color_hex=HEADER_BOTTOM_BORDER, sz="8"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "0")
    bottom.set(qn("w:color"), color_hex)
    tcBorders.append(bottom)
    tcPr.append(tcBorders)


def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_page_number_footer(section):
    section.footer_distance = Inches(0.35)
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    r1 = p.add_run("PPARG Multi-Stage Virtual Screening & Chemical Space Expansion  |  Page ")
    set_run_font(r1, size_pt=8.2, color=MUTED_GRAY)

    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_formatted_runs(p, text, size_pt=11.0, color=TEXT_DARK):
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_run_font(r, size_pt=size_pt, bold=True, color=color)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            r = p.add_run(tok[1:-1])
            set_run_font(r, size_pt=size_pt, italic=True, color=color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, size_pt=size_pt - 0.5, color=color)
        else:
            r = p.add_run(tok)
            set_run_font(r, size_pt=size_pt, color=color)


def add_booktabs_table(doc, tbl_lines):
    rows = []
    for tl in tbl_lines:
        cells = [c.strip() for c in tl.strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return

    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_booktabs(table)

    def est_width(c_idx):
        best = 7
        for r in rows:
            txt = (r[c_idx] if c_idx < len(r) else "").replace("**", "").replace("`", "")
            # Numeric / percentage columns need enough single-line width so numbers never wrap mid-digit
            if re.match(r"^[\d,.\-+%()/\s~]+$", txt) and len(txt) >= 4:
                best = max(best, min(len(txt) + 5, 18))
            else:
                # CJK characters are ~1.6x wider than ASCII; cap very long prose columns so short columns stay readable
                w_eff = sum(1.6 if ord(ch) > 127 else 1.0 for ch in txt)
                best = max(best, min(w_eff, 36))
        return best

    col_weights = [est_width(c) for c in range(ncols)]
    total_w = sum(col_weights)
    col_widths = [Inches(7.20 * (w / total_w)) for w in col_weights]
    # Keep the generated-molecule IDs intact at the existing table font size.
    if ncols == 6 and rows[0][0].strip() == "신규 생성 ID":
        remaining = sum(col_weights[1:])
        col_widths = [Inches(.92)] + [Inches((7.20 - .92) * w / remaining) for w in col_weights[1:]]
        for column, width in zip(table.columns, col_widths):
            column.width = width

    table.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table._tbl.tblPr.append(layout)

    keep_all = len(rows) <= 8
    for r_idx, r_data in enumerate(rows):
        row = table.rows[r_idx]
        set_row_cant_split(row)
        if r_idx == 0:
            set_row_header(row)
        for c_idx in range(ncols):
            val = r_data[c_idx] if c_idx < len(r_data) else ""
            clean_val = val.replace("**", "").replace("`", "")
            cell = row.cells[c_idx]
            cell.width = col_widths[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if r_idx == 0:
                set_cell_bg(cell, HEADER_BG)
                set_cell_margins(cell, top=46, bottom=46, left=65, right=65)
                set_cell_bottom_border(cell)
            else:
                set_cell_bg(cell, BODY_BG)
                set_cell_margins(cell, top=34, bottom=34, left=65, right=65)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.06
            if r_idx == 0 or (keep_all and r_idx < len(rows) - 1):
                p.paragraph_format.keep_with_next = True
            r = p.add_run(clean_val)
            set_run_font(r, size_pt=8.5, bold=(r_idx == 0 or c_idx == 0), color=TEXT_DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_bottom_border(p, color_hex=BORDER_COLOR, sz="6"):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def build_docx(md_path=MD_PATH, docx_path=DOCX_PATH):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = PAGE_MARGIN
        sec.bottom_margin = PAGE_MARGIN
        sec.left_margin = PAGE_MARGIN
        sec.right_margin = PAGE_MARGIN
        add_page_number_footer(sec)

    style = doc.styles["Normal"]
    style.font.name = FONT_KO
    style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_KO)
    style.font.size = Pt(11)
    style.font.color.rgb = TEXT_DARK

    lines = open(md_path, "r", encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1
            continue

        # Strip accidental bold/backtick wrappers around marker lines
        clean_marker = line.strip("*` ")

        # Table Title marker: [TABLE_TITLE: 표 1. ...]
        m_tt = re.match(r"^\[TABLE_TITLE:\s*(.+)\]$", clean_marker)
        if m_tt:
            p_tt = doc.add_paragraph()
            p_tt.paragraph_format.space_before = Pt(5)
            p_tt.paragraph_format.space_after = Pt(2)
            p_tt.paragraph_format.keep_with_next = True
            r_tt = p_tt.add_run(m_tt.group(1).strip())
            set_run_font(r_tt, size_pt=9.2, bold=True, color=H2_COLOR)
            i += 1
            continue

        # Figure marker
        m_fig = re.match(r"^\[FIGURE:\s*([^|\]]+)(?:\|\s*(.+))?\]$", clean_marker)
        if m_fig:
            fname = m_fig.group(1).strip()
            caption = (m_fig.group(2) or fname).strip()
            fpath = os.path.join(FIG_DIR, fname)
            if os.path.exists(fpath):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(4)
                p_img.paragraph_format.space_after = Pt(0)
                p_img.paragraph_format.keep_with_next = True
                w_img = Inches(6.10) if "fig4_3d_docking_poses" in fname else FIG_WIDTH
                p_img.add_run().add_picture(fpath, width=w_img)

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(2)
                p_cap.paragraph_format.space_after = Pt(5)
                p_cap.paragraph_format.keep_together = True
                r_cap = p_cap.add_run(caption)
                set_run_font(r_cap, size_pt=8.6, italic=True, color=MUTED_GRAY)
            i += 1
            continue

        # Table
        if line.startswith("|") and line.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            add_booktabs_table(doc, tbl_lines)
            continue

        # Centered Report Title (# ) & Subtitle
        if line.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[2:].strip())
            set_run_font(r, size_pt=15.5, bold=True, color=TEXT_DARK)

            p_sub = doc.add_paragraph()
            p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_sub.paragraph_format.space_before = Pt(0)
            p_sub.paragraph_format.space_after = Pt(8)
            r_sub = p_sub.add_run("Type 2 Diabetes Mellitus (MONDO_0005148)  |  Target: PPARG (P37231, PDB 5Y2O / 2XKW)  |  ChEMBL & REINVENT4")
            set_run_font(r_sub, size_pt=9.8, italic=True, color=H2_COLOR)
        # H1 (## )
        elif line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[3:].strip())
            set_run_font(r, size_pt=13.5, bold=True, color=TEXT_DARK)
            add_bottom_border(p, color_hex=BORDER_COLOR, sz="6")
        # H2 (### )
        elif line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[4:].strip())
            set_run_font(r, size_pt=10.8, bold=True, color=H2_COLOR)
        # Candidate card / bullet (- ): flush left_indent=0 per docs/08 & datamining card standard
        elif line.startswith(("- ", "* ")):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0)
            p.paragraph_format.line_spacing = 1.10
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_together = True
            add_formatted_runs(p, line[2:].strip(), size_pt=11.0)
        # Numbered references (1. ...): 0.20" hanging indent, 8.4pt per datamining Section 5.2
        elif re.match(r"^\d+\.\s+", line):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.20)
            p.paragraph_format.first_line_indent = Inches(-0.20)
            p.paragraph_format.line_spacing = 1.05
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2)
            add_formatted_runs(p, line, size_pt=8.4, color=TEXT_DARK)
        # Body paragraph (11pt fixed)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_together = True
            add_formatted_runs(p, line, size_pt=11.0)
        i += 1

    doc.save(docx_path)
    print(f"Saved refined academic DOCX -> {docx_path}")


def export_pdf_via_word_com(docx_path: str = DOCX_PATH, pdf_path: str = PDF_PATH) -> bool:
    src = Path(docx_path).resolve()
    dst = Path(pdf_path).resolve()
    code = (
        "import pathlib, shutil, tempfile, win32com.client as w; "
        f"src=pathlib.Path(r'{src}'); dst=pathlib.Path(r'{dst}'); "
        "tmp=pathlib.Path(tempfile.gettempdir())/'dl_pdf_export_clean.docx'; shutil.copy2(src, tmp); "
        "app=w.DispatchEx('Word.Application'); app.Visible=False; app.DisplayAlerts=0;\n"
        "try:\n"
        "    d=app.Documents.Open(str(tmp), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False, NoEncodingDialog=True)\n"
        "    d.ExportAsFixedFormat(str(dst), 17); d.Close(False)\n"
        "finally:\n"
        "    app.Quit(); tmp.unlink(missing_ok=True)"
    )
    try:
        r = subprocess.run([sys.executable, "-c", code], timeout=35, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 and dst.exists():
            print(f"Exported fresh PDF -> {dst}")
            return True
    except Exception:
        pass
    return False


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Compile Markdown manuscript to academic DOCX (and optional PDF).")
    ap.add_argument("md_path", nargs="?", default=MD_PATH, help="Input Markdown manuscript (default: report/final_report_solar_pro4.md)")
    ap.add_argument("docx_path", nargs="?", default=DOCX_PATH, help="Output DOCX path (default: report/final.docx)")
    ap.add_argument("--export-pdf", action="store_true", help="Also export report/final.pdf via clean temp-copy Word COM")
    args = ap.parse_args()
    build_docx(args.md_path, args.docx_path)
    if args.export_pdf:
        pdf_out = str(Path(args.docx_path).with_suffix(".pdf"))
        export_pdf_via_word_com(args.docx_path, pdf_out)
