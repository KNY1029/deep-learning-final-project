import os
import sys
import json
import sqlite3
import urllib.request
import re
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project"
EXP_DIR = os.path.join(ROOT, "experiment")
FIG_DIR = os.path.join(EXP_DIR, "figures")
REP_DIR = os.path.join(ROOT, "report")
SKILL_PATH = os.path.join(ROOT, "skill", "screening-report", "SKILL.md")
os.makedirs(REP_DIR, exist_ok=True)

def get_upstage_api_key():
    key = os.environ.get("UPSTAGE_API_KEY")
    if key:
        return key
    conn = sqlite3.connect(r"C:\Users\DS\.local\share\opencode\opencode.db")
    c = conn.cursor()
    c.execute("SELECT value FROM credential WHERE integration_id = 'upstage' AND active = 1 LIMIT 1")
    row = c.fetchone()
    conn.close()
    if not row:
        raise RuntimeError("Upstage API key not found in opencode.db")
    val = row[0]
    try:
        parsed = json.loads(val)
        if isinstance(parsed, dict):
            return parsed.get("apiKey") or parsed.get("key") or parsed.get("token") or str(val)
    except Exception:
        pass
    return str(val).strip()

def load_context_files():
    with open(SKILL_PATH, "r", encoding="utf-8") as f:
        skill_text = f.read()
    with open(os.path.join(EXP_DIR, "target_selection.json"), "r", encoding="utf-8") as f:
        target_json = f.read()
    counts_csv = open(os.path.join(EXP_DIR, "counts.csv"), "r", encoding="utf-8-sig").read()
    gnina_df = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))
    ctrl_csv = gnina_df.loc[gnina_df["is_control"]].to_csv(index=False)
    final5_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    final5_csv = final5_df.loc[final5_df["pass_docking_filter"]].to_csv(index=False)
    reinv_eval_csv = open(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"), "r", encoding="utf-8-sig").read()
    reinv_sum_csv = open(os.path.join(EXP_DIR, "step6_reinvent_failure_summary.csv"), "r", encoding="utf-8-sig").read()

    return {
        "skill": skill_text,
        "target_json": target_json,
        "counts_csv": counts_csv,
        "ctrl_csv": ctrl_csv,
        "final5_csv": final5_csv,
        "reinv_eval_csv": reinv_eval_csv,
        "reinv_sum_csv": reinv_sum_csv,
    }

def call_solar_pro4(api_key, ctx):
    url = "https://api.upstage.ai/v1/chat/completions"
    system_prompt = (
        "너는 AI딥러닝 기초 기말 프로젝트 최종 보고서를 작성하는 전문 과학 보고서 작성 에이전트다.\n"
        "아래 제공된 SKILL.md 규칙과 experiment/ 실제 데이터만 사용하여 **극도로 간결하고 함축적인** 한국어 보고서를 Markdown 형식으로 작성하라.\n"
        "중요 형식 규칙:\n"
        "1. 그림 삽입 위치에는 반드시 정확히 다음 6개 마커를 모두 단독 줄로 작성하라:\n"
        "   [FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL에서 PPARG 최종 우선 검토 후보까지의 Virtual Screening 깔때기]\n"
        "   [FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보에 대한 다중 모델 일치(Consensus) 분포]\n"
        "   [FIGURE: fig3_gnina_docking_comparison.png | 그림 3. 양성 대조군, ChEMBL 최종 5종 및 REINVENT4 상위 3종의 GNINA 도킹 점수 비교]\n"
        "   [FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), 최종 후보 5종 및 REINVENT4 생성 분자 2D 구조]\n"
        "   [FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 흡수·안전성 프로파일]\n"
        "   [FIGURE: fig6_reinvent_tradeoff.png | 그림 6. REINVENT4 상위 10종의 ADMET 항목별 탈락 빈도 및 도킹-hERG 트레이드오프]\n"
        "2. 표는 표준 Markdown 표(| col | ... |)로 작성하되, **Word에서 셀 글자가 세로로 줄바꿈되지 않도록 모든 표의 열 수를 최대 7개 이내로 간결하게 구성하라.** (긴 열 이름은 짧은 약어 사용: 예 `Vina Aff`, `CNN Score`, `CNN Aff`, `DILI`, `hERG`)\n"
        "3. **분량 압축 필수 (가산점 핵심)**: 전체 분량은 DOCX 변환 시 **9~12쪽 이내**가 되도록 긴 문단 서술을 피하고, 각 섹션은 깔끔한 짧은 문단/불릿 + 표 + 그림으로 구성하라. `fig5_admet_safety_profile.png`는 섹션 4(최종 5종 결과)에 배치하라.\n"
        "4. 모든 수치는 제공된 CSV/JSON과 100% 일치해야 하며, 단위가 다른 raw score를 절대 합산하지 마라.\n"
        "5. 모든 결론은 '모델 예측 기준 우선 검토 후보'로 표현하고, 실제 약효·안전성 확정 표현을 절대 쓰지 마라."
    )

    user_prompt = f"""=== skill/screening-report/SKILL.md ===
{ctx['skill']}

=== experiment/target_selection.json ===
{ctx['target_json']}

=== experiment/counts.csv ===
{ctx['counts_csv']}

=== experiment/step5_gnina_results.csv (Controls) ===
{ctx['ctrl_csv']}

=== experiment/step5_final_priority_candidates.csv (Strict Docking Filter Passed Top 5) ===
{ctx['final5_csv']}

=== experiment/step6_reinvent_failure_summary.csv ===
{ctx['reinv_sum_csv']}

=== experiment/step6_reinvent_evaluated_top10.csv ===
{ctx['reinv_eval_csv']}

위 SKILL.md와 실제 experiment/ 데이터를 기반으로 6개 필수 섹션을 모두 포함한 최종 기말 보고서를 한국어 Markdown으로 작성해 줘."""

    payload = {
        "model": "solar-pro4",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "reasoning_effort": "medium",
        "temperature": 0.2,
        "max_tokens": 16384,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    print("Calling Upstage solar-pro4 API (reasoning_effort=high)...")
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    print(f"Solar Pro 4 response received! Usage: {usage}")
    return content

def set_font(run, name="Malgun Gothic", size_pt=11, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_formatted_runs(p, text, size_pt=11):
    # Handle **bold** and `code`
    tokens = re.split(r"(\*\*.*?\*\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_font(r, size_pt=size_pt, bold=True)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_font(r, name="Consolas", size_pt=size_pt - 0.5, bold=False)
        else:
            r = p.add_run(tok)
            set_font(r, size_pt=size_pt, bold=False)

def md_to_docx(md_text, out_docx):
    doc = Document()
    # Margins: 0.8 inch
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)

    # Default Normal style = 11pt Malgun Gothic
    style = doc.styles["Normal"]
    style.font.name = "Malgun Gothic"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    style.font.size = Pt(11)

    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        # Figure marker
        m_fig = re.match(r"^\[FIGURE:\s*([^|\]]+)(?:\|\s*(.+))?\]$", line)
        if m_fig:
            fname = m_fig.group(1).strip()
            caption = (m_fig.group(2) or fname).strip()
            fpath = os.path.join(FIG_DIR, fname)
            if os.path.exists(fpath):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(2)
                p_img.paragraph_format.keep_with_next = True
                p_img.add_run().add_picture(fpath, width=Inches(6.2))
                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_after = Pt(8)
                r_cap = p_cap.add_run(caption)
                set_font(r_cap, size_pt=9.5, bold=False, color=(71, 85, 105))
                r_cap.italic = True
            i += 1
            continue

        # Markdown Table (Academic style: #E8EAED header, #FFFFFF body, cell padding, cantSplit)
        if line.startswith("|") and line.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                    continue
                rows.append(cells)
            if rows:
                ncols = max(len(r) for r in rows)
                table = doc.add_table(rows=len(rows), cols=ncols)
                table.style = "Table Grid"
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                table.autofit = True
                for r_idx, r_data in enumerate(rows):
                    tr = table.rows[r_idx]._tr
                    trPr = tr.get_or_add_trPr()
                    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
                    if r_idx == 0:
                        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
                    for c_idx in range(ncols):
                        val = r_data[c_idx] if c_idx < len(r_data) else ""
                        cell = table.cell(r_idx, c_idx)
                        tcPr = cell._tc.get_or_add_tcPr()
                        # Cell padding
                        tcPr.append(parse_xml(
                            f'<w:tcMar {nsdecls("w")}>'
                            '<w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/>'
                            '<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>'
                            '</w:tcMar>'
                        ))
                        if r_idx == 0:
                            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="E8EAED"/>'))
                        else:
                            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="FFFFFF"/>'))
                        cell_p = cell.paragraphs[0]
                        cell_p.paragraph_format.space_before = Pt(1)
                        cell_p.paragraph_format.space_after = Pt(1)
                        cell_p.paragraph_format.line_spacing = 1.1
                        clean_val = val.replace("**", "").replace("`", "")
                        run = cell_p.add_run(clean_val)
                        set_font(run, size_pt=9.5, bold=(r_idx == 0), color=(26, 26, 26))
            p_sp = doc.add_paragraph()
            p_sp.paragraph_format.space_after = Pt(4)
            continue

        # Headings (keep_with_next prevents orphan headings; neutral charcoal colors per SKILL_TEMPLATE)
        if line.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[2:].strip())
            set_font(r, size_pt=16, bold=True, color=(26, 26, 26))
        elif line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[3:].strip())
            set_font(r, size_pt=13, bold=True, color=(45, 55, 72))
        elif line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[4:].strip())
            set_font(r, size_pt=11.5, bold=True, color=(45, 55, 72))
        elif line.startswith(("- ", "* ")):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.15)
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_after = Pt(3)
            r_bul = p.add_run("• ")
            set_font(r_bul, size_pt=11)
            add_formatted_runs(p, line[2:].strip(), size_pt=11)
        elif re.match(r"^\d+\.\s+", line):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, line, size_pt=11)
        elif line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_after = Pt(4)
            add_formatted_runs(p, line[2:].strip(), size_pt=10.5)
        elif line.startswith("---"):
            pass
        else:
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_after = Pt(5)
            add_formatted_runs(p, line, size_pt=11)
        i += 1

    doc.save(out_docx)
    print(f"Saved DOCX -> {out_docx}")

def main():
    api_key = get_upstage_api_key()
    ctx = load_context_files()
    md_text = call_solar_pro4(api_key, ctx)

    md_path = os.path.join(REP_DIR, "final_report_solar_pro4.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)
    print(f"Saved Markdown -> {md_path} ({len(md_text)} chars)")

    docx_path = os.path.join(REP_DIR, "final.docx")
    md_to_docx(md_text, docx_path)

if __name__ == "__main__":
    main()
