#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
22-Point Automated Report Quality, Formatting, Evidence, Citation, Sync & Skill Gate
for deep-learning-final-project.

Synchronized with:
- ai-drug-finals-hub (9c5b9ba): UTF-8 cp949 console guard, Korean-particle leak regex `(?![A-Za-z0-9_])`,
  `must_get()` silent-pass prevention, `--selftest` defective-input testing.
- datamining-final-project (a2c9477): authoring-directive leak checks, 11.0pt paragraph terminal punctuation,
  structural single-paragraph card checks, first-use term presence without redundant glossing, caption ceiling.
- ai-drug-organic-synthesis-final (f370ec9): official model repo URLs in SKILL.md, standalone dynamic PAGE
  footer gate, manuscript-to-DOCX paragraph sync gate (Gate 21), and SKILL.md number/ref. gate (Gate 22).

Exits 0 ONLY when ALL 22 gates PASS.
"""
from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
# Reproduction runs must not die on a print(). Consoles whose default encoding
# is not UTF-8 (e.g. Korean Windows cp949) cannot encode characters such as the
# em dash, so stdout/stderr are re-encoded here before any output happens.
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import argparse
import re
import subprocess
import sys
from pathlib import Path
import pandas as pd
from docx import Document
from docx.oxml.ns import qn

try:
    import pymupdf
except ImportError:
    pymupdf = None

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "experiment"
FIG_DIR = EXP_DIR / "figures"
SCRIPTS_DIR = ROOT / "scripts"
SKILL_MD = ROOT / "skill" / "screening-report" / "SKILL.md"
REPORT_MD = ROOT / "report" / "final_report_solar_pro4.md"
REPORT_DOCX = ROOT / "report" / "final.docx"
REPORT_PDF = ROOT / "report" / "final.pdf"

REQ_MODEL_URLS = [
    "https://github.com/swansonk14/admet_ai",
    "https://github.com/awslabs/dgl-lifesci",
    "https://huggingface.co/ibm/MoLFormer-XL-both-10pct",
    "https://github.com/gnina/gnina",
    "https://github.com/MolecularAI/REINVENT4",
]

# Korean-particle-safe path/extension leak patterns (never use `\b` after ASCII extensions before Hangul!)
PROSE_PATH_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"C:\\Users|D:\\", "local_absolute_path"),
    (r"\b(?:experiment|scripts|skill|docs)/", "repo_relative_dir_in_prose_or_cell"),
    (r"\.csv(?![A-Za-z0-9_])", "'.csv'_filename_in_prose_or_cell"),
    (r"\.py(?![A-Za-z0-9_])", "'.py'_filename_in_prose_or_cell"),
    (r"\.md(?![A-Za-z0-9_])", "'.md'_filename_in_prose_or_cell"),
)

passes: list[int] = []
failures: list[str] = []


def gate(idx: int, name: str, ok: bool, detail: str = "") -> None:
    tag = "PASS" if ok else "FAIL"
    msg = f"[{tag}] Gate {idx:02d} - {name}" + (f" ({detail})" if detail else "")
    print(msg)
    if ok:
        passes.append(idx)
    else:
        failures.append(msg)


def must_get(row: dict | pd.Series, key: str, where: str = ""):
    if key not in row:
        cols = sorted(list(row.keys()))[:12]
        raise KeyError(f"{where} missing column '{key}'. Available: {cols} (silent-pass prevention)")
    return row[key]


def run_subcheck(script_path: Path, *args: str) -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, str(script_path), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    if r.returncode != 0:
        salient = [line.strip() for line in out.splitlines() if "FAIL" in line or "Error" in line]
        if salient:
            return False, " | ".join(salient[-12:])
    tail = " | ".join(line.strip() for line in out.splitlines()[-3:] if line.strip())
    return r.returncode == 0, tail


def ensure_fresh_pdf_if_needed() -> None:
    if REPORT_DOCX.exists() and ((not REPORT_PDF.exists()) or (REPORT_PDF.stat().st_mtime < REPORT_DOCX.stat().st_mtime - 2.0)):
        pdf_code = (
            "import pathlib, shutil, tempfile, win32com.client as w; "
            f"src=pathlib.Path(r'{REPORT_DOCX.resolve()}'); dst=pathlib.Path(r'{REPORT_PDF.resolve()}'); "
            "tmp=pathlib.Path(tempfile.gettempdir())/'audit_dl_pdf_export_clean.docx'; shutil.copy2(src, tmp); "
            "app=w.DispatchEx('Word.Application'); app.Visible=False; app.DisplayAlerts=0;\n"
            "try:\n"
            "    d=app.Documents.Open(str(tmp), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False, NoEncodingDialog=True)\n"
            "    d.ExportAsFixedFormat(str(dst), 17); d.Close(False)\n"
            "finally:\n"
            "    app.Quit(); tmp.unlink(missing_ok=True)"
        )
        try:
            subprocess.run([sys.executable, "-c", pdf_code], timeout=35, capture_output=True)
        except Exception:
            pass


def count_pdf_pages_read_only() -> int | None:
    if not REPORT_PDF.exists():
        return None
    if pymupdf is not None:
        with pymupdf.open(str(REPORT_PDF)) as pdf:
            return pdf.page_count
    raw = REPORT_PDF.read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b", raw))


def check_banned_and_artifacts(all_text: str, full_prose: str, fig_caps_text: list[str]) -> list[str]:
    banned = [
        "100%", "완벽한", "순수한", "입증된", "확정된", "역대급", "성공적으로", "대폭",
        "불구하고", "구조가 두드러진다", "엄격 7종", "엄격 ADMET", "lesson learned", "교훈",
        "향후 계획", "검토 계획", "검증 계획",
        "시아노피라졸린", "하이드록시아다만탄", "메톡시-하이드록시피리딘", "바이사이클릭", "옥타하이드로나프탈렌", "데칼린계",
        "수업 예시", "과제 배점", "수업자료에서", "과제 루브릭", "기말 프로젝트 요구사항",
        "->", "→", "as an ai", "this report does not claim", "without repeating",
        "스킬 지시에 따라", "보고서 작성 지침", "작성 규칙에 따라", "구분하기 위해 명시해야",
    ]
    found = [b for b in banned if b.lower() in all_text.lower()]
    if full_prose.count("—") > 12:
        found.append(f"excessive em-dashes ({full_prose.count('—')} > 12)")
    if re.search(r"#[0-9A-Fa-f]{6}\b", all_text):
        found.append("raw hex color code in text/caption")
    if re.search(r"\balpha\s*=\s*[0-9.]+", all_text):
        found.append("matplotlib alpha= parameter in text/caption")
    if re.search(r"\bPMID\s+\d", all_text):
        found.append("PMID without colon (use 'PMID:<id>')")
    if "$" in all_text or "\\text{" in all_text:
        found.append("raw LaTeX math marker in text")
    pre_ref_all = full_prose.split("8. 참고문헌")[0] + "\n" + (
        all_text[len(full_prose):] if all_text.startswith(full_prose) else all_text.split("8. 참고문헌")[0]
    )
    if re.search(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", pre_ref_all):
        found.append("bracketed numeric citation tag ([1], [5][7] etc.) in prose/table — use (Author et al., Year)")
    not_x_cnt = len(re.findall(r"아니라", full_prose))
    if not_x_cnt > 2:
        found.append(f"excessive '~가 아니라' contrasts ({not_x_cnt} > 2)")
    for cap in fig_caps_text:
        for letter in "abcd":
            if len(re.findall(rf"\({letter}\)", cap)) > 1:
                found.append(f"{cap[:10]} repeats panel label ({letter})")
        if re.search(r"\bSource:\s", cap, re.I):
            found.append(f"{cap[:10]} has 'Source:' trailer")
    return found


def check_path_leaks(all_text: str, narrative_and_cells: str) -> list[str]:
    leaks: list[str] = []
    # `.py` must NEVER appear anywhere in the entire DOCX (including table titles!)
    if re.search(r"\.py(?![A-Za-z0-9_])", all_text):
        leaks.append("'.py'_anywhere_in_docx")
    for pat, label in PROSE_PATH_PATTERNS:
        if re.search(pat, narrative_and_cells):
            leaks.append(label)
    return leaks


def plain_sync_text(s: str) -> str:
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"^\s*[-*+]\s+", "", s)
    return re.sub(r"[`*_]", "", s).strip()


def is_table_title(text: str) -> bool:
    return bool(re.match(r"^표\s+\d+\.", text.strip()))


def selftest() -> int:
    print("=== [selftest] Verifying that quality gates actively reject defective inputs ===")
    cases = [
        ("Table title accepted", is_table_title("표 1. 후보 표적 비교")),
        ("Prose mentioning numbered table rejected", not is_table_title("결과는 표 1. 후보 표적 비교에 제시하였다.")),
        ("Prohibited superlative & arrow", bool(check_banned_and_artifacts("100% 성공적으로 -> 완료", "100%", []))),
        ("Generator hex/alpha/LaTeX leak", bool(check_banned_and_artifacts("#C99738 alpha = 0.38 $x$", "#C99738", []))),
        ("Authoring directive leak in prose", bool(check_banned_and_artifacts("스킬 지시에 따라 구분하기 위해 명시해야 한다.", "스킬 지시에 따라", []))),
        ("Repeated panel (b) in caption", bool(check_banned_and_artifacts("", "", ["그림 1. (a) 첫 패널 (b) 둘째 패널. (b) 중복 패널."]))),
        ("PMID missing colon", bool(check_banned_and_artifacts("PMID 38913862", "PMID 38913862", []))),
        ("Bracketed numeric citation [5][7]", bool(check_banned_and_artifacts("분자를 확보하였다[5][7].", "확보하였다[5][7].", []))),
        ("Korean-particle '.csv에서' / '.py를' leak",
         bool(check_path_leaks("본문은 counts.csv에서 읽고 step3.py를 실행했다.", "본문은 counts.csv에서 읽고 step3.py를 실행했다."))),
    ]
    bad = 0
    for label, caught in cases:
        print(f"  [{'OK' if caught else 'MISS'}] {label}")
        if not caught:
            bad += 1
    try:
        must_get({"chembl_id": "X"}, "nonexistent_col", "selftest")
        print("  [MISS] must_get missing column did not raise KeyError")
        bad += 1
    except KeyError:
        print("  [OK] must_get missing column raised KeyError")
    print(f"SELFTEST PASSED ({len(cases) + 1}/{len(cases) + 1})" if bad == 0 else f"SELFTEST FAILED ({bad} broken checks)")
    return 0 if bad == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="22-gate automated report quality auditor.")
    ap.add_argument("--selftest", action="store_true", help="Verify gates catch deliberately invalid inputs")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    ensure_fresh_pdf_if_needed()

    # Gate 01: DOCX and up-to-date PDF exist
    docx_ok = REPORT_DOCX.exists()
    pdf_ok = REPORT_PDF.exists()
    fresh_pdf = (docx_ok and pdf_ok and REPORT_PDF.stat().st_mtime >= REPORT_DOCX.stat().st_mtime - 2.0)
    gate(1, "report/final.docx and up-to-date report/final.pdf exist", docx_ok and pdf_ok and fresh_pdf,
         f"docx={docx_ok}, pdf={pdf_ok}, pdf_fresh={fresh_pdf}")
    if not docx_ok:
        print(f"\nSUMMARY: {len(passes)}/22 PASSED, {len(failures)} FAILED")
        return 1

    doc = Document(str(REPORT_DOCX))
    paras = [p for p in doc.paragraphs if p.text.strip()]
    full_prose = "\n".join(p.text for p in paras)
    table_text = "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    all_text = full_prose + "\n" + table_text
    md_text = REPORT_MD.read_text(encoding="utf-8") if REPORT_MD.exists() else ""
    skill_text = SKILL_MD.read_text(encoding="utf-8") if SKILL_MD.exists() else ""

    # Gate 02: Core experiment CSVs/JSONs/attempt_log, 10 PNG figures, 4 companion skills & 5 model repo URLs
    req_files = [
        EXP_DIR / "target_selection.json",
        EXP_DIR / "references_verified.json",
        EXP_DIR / "attempt_log.md",
        EXP_DIR / "counts.csv",
        EXP_DIR / "audit.csv",
        EXP_DIR / "failed_admet_rows.csv",
        EXP_DIR / "step4_merged_927.csv",
        EXP_DIR / "step5_gnina_results.csv",
        EXP_DIR / "step5_final_priority_candidates.csv",
        EXP_DIR / "step5_cross_docking_2xkw.csv",
        EXP_DIR / "step6_reinvent_evaluated_top10.csv",
        EXP_DIR / "step6_reinvent_expanded_all.csv",
        EXP_DIR / "step6_reinvent_full_pipeline_top10.csv",
        FIG_DIR / "fig1_screening_funnel.png",
        FIG_DIR / "fig2_scaffold_diversity.png",
        FIG_DIR / "fig3_multimodel_consensus.png",
        FIG_DIR / "fig4_3d_docking_poses.png",
        FIG_DIR / "fig5_gnina_docking_comparison.png",
        FIG_DIR / "fig6_pocket_residue_contacts.png",
        FIG_DIR / "fig7_final_structures.png",
        FIG_DIR / "fig8_admet_safety_profile.png",
        FIG_DIR / "fig9_reinvent_tradeoff.png",
        FIG_DIR / "fig10_reinvent_parent_derivative.png",
        ROOT / "skill" / "docx" / "SKILL.md",
        ROOT / "skill" / "humanizer" / "SKILL.md",
        ROOT / "skill" / "scientific-visualization" / "SKILL.md",
        ROOT / "skill" / "scientific-writing" / "SKILL.md",
    ]
    missing = [str(f.relative_to(ROOT)) for f in req_files if not f.exists()]
    missing_urls = [u for u in REQ_MODEL_URLS if u not in skill_text]
    gate(2, "All 13 experiment files, 10 figures, 4 companion skills & 5 model URLs in SKILL.md",
         not missing and not missing_urls,
         f"checked={len(req_files)}, missing={missing}, missing_urls={missing_urls}")

    # Gate 03: Normal style explicitly 11.0pt
    n_pt = doc.styles["Normal"].font.size.pt if doc.styles["Normal"].font.size else None
    gate(3, "Normal style explicitly set to 11.0pt", n_pt == 11.0, f"actual={n_pt}pt")

    # Gate 04: All narrative body & card runs explicitly 11.0pt + terminal punctuation on 11pt paragraphs
    bad_body_fs = []
    unpunctuated = []
    ref_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("8. 참고문헌")), len(paras))
    checked_runs = 0
    for p in paras[:ref_idx]:
        txt = p.text.strip()
        if re.match(r"^(표|그림)\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt) or p.alignment == 1:
            continue
        for r in p.runs:
            if r.text.strip():
                checked_runs += 1
                sz = r.font.size.pt if r.font.size else None
                if sz != 11.0:
                    bad_body_fs.append((txt[:30], sz))
                    break
        if len(txt) > 20 and txt[-1] not in ".?!:)]”":
            unpunctuated.append(txt[-32:])
    gate(4, "All narrative body & card runs 11.0pt with clean terminal punctuation",
         not bad_body_fs and not unpunctuated and checked_runs > 0,
         f"checked_runs={checked_runs}, bad_fs={bad_body_fs[:3]}, unpunctuated={unpunctuated[:3]}")

    # Gate 05: Zero prohibited strings, authoring directives, generator leaks, repeated panel labels, or excess contrasts
    fig_caps = [p for p in paras if re.match(r"^그림\s+\d+\.", p.text.strip())]
    found_banned = check_banned_and_artifacts(all_text, full_prose, [p.text.strip() for p in fig_caps])
    gate(5, "Zero prohibited terms, directives, generator leaks, panel repeats, or excess '~가 아니라'",
         not found_banned, f"found={found_banned}")

    # Gate 06: Korean-particle-safe path/extension leak check (no `.py`, `.csv`, `.md`, or repo dirs anywhere in DOCX)
    narrative_and_cells = "\n".join(p.text for p in paras) + "\n" + table_text
    leaks = check_path_leaks(all_text, narrative_and_cells)
    gate(6, "Zero local paths, zero '.py' anywhere, and Korean-particle-safe '.csv'/'.md' isolation",
         not leaks, f"leaks={leaks[:4]}")

    # Gate 07: Strict Bold-Placement & Structural Single-Paragraph Card Rule (5 cards in 4.3, 5 cards in 6.2)
    bad_bold = []
    for p in paras[:ref_idx]:
        txt = p.text.strip()
        if re.match(r"^표\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt) or (p.alignment == 1 and not txt.startswith("그림")):
            continue
        if txt.startswith("그림 "):
            if any(r.bold for r in p.runs if r.text.strip()):
                bad_bold.append(f"BoldFigCap:{txt[:20]}")
            continue
        non_empty_runs = [r for r in p.runs if r.text.strip()]
        if non_empty_runs and non_empty_runs[0].bold:
            if len(non_empty_runs) < 2 or all(r.bold for r in non_empty_runs) or any(r.bold for r in non_empty_runs[1:]):
                bad_bold.append(f"BadCardBold:{txt[:28]}")
        else:
            if any(r.bold for r in non_empty_runs):
                bad_bold.append(f"BoldMidProse:{txt[:28]}")

    def count_section_cards(sec_prefix: str) -> list:
        start_i = next((i for i, p in enumerate(paras) if p.text.strip().startswith(sec_prefix)), None)
        if start_i is None:
            return []
        found_cards = []
        for p in paras[start_i + 1:]:
            t = p.text.strip()
            if re.match(r"^\d+(\.\d+)?\.\s+", t):
                break
            ne = [r for r in p.runs if r.text.strip()]
            if ne and ne[0].bold and any(not r.bold for r in ne[1:]):
                found_cards.append(t[:24])
        return found_cards

    cards_43 = count_section_cards("4.3.")
    cards_72 = count_section_cards("7.2.")
    gate(7, "Strict Bold-Placement & structural single-paragraph cards (4.3=5 cards, 7.2=5 cards)",
         not bad_bold and len(cards_43) == 5 and len(cards_72) == 5,
         f"4.3_cards={len(cards_43)}, 7.2_cards={len(cards_72)}, issues={bad_bold[:4]}")

    # Gate 08: Required section hierarchy (1..8 + concise noun-phrase subsections) & 11 numbered 8.4pt references
    headings = [p.text.strip() for p in paras if re.match(r"^[1-8](\.\d+)?\.\s+", p.text.strip())]
    req_secs = ["1. ", "2. ", "2.1.", "2.2.", "3. ", "3.1.", "3.2.", "4. ", "4.1.", "4.2.", "4.3.", "5. ", "5.1.", "5.2.", "6. ", "7. ", "7.1.", "7.2.", "8. "]
    missing_secs = [s for s in req_secs if not any(h.startswith(s) for h in headings)]
    clause_h = [h for h in headings if re.search(r"\?|어떻게|왜\s", h)]
    ref_paras_objs = [p for p in paras[ref_idx + 1:] if re.match(r"^\d+\.\s+", p.text.strip())]
    ref_paras = [p.text.strip() for p in ref_paras_objs]
    ref_font_ok = all(
        (r.font.size is not None and 8.0 <= r.font.size.pt <= 8.6 and not r.bold)
        for p in ref_paras_objs for r in p.runs if r.text.strip()
    )
    gate(8, "Required noun-phrase section hierarchy (1-8 & N.M.) and 11 numbered 8.4pt references",
         not missing_secs and not clause_h and len(ref_paras) == 11 and ref_font_ok,
         f"missing={missing_secs}, clause_headings={clause_h}, refs={len(ref_paras)}, ref_font_ok={ref_font_ok}")

    # Gate 09: Exactly 7 Booktabs tables (<=6 cols, #E8EAED/#FFFFFF, tblHeader, hdrKeepNext, cantSplit, padding, <=8.5pt, Col0 bold only)
    col_counts = [len(t.columns) for t in doc.tables]
    bad_tbl = []
    for ti, t in enumerate(doc.tables, 1):
        hdr_fills = {s.get(qn("w:fill")) for c in t.rows[0].cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        body_fills = {s.get(qn("w:fill")) for r in t.rows[1:] for c in r.cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        has_hdr = t.rows[0]._tr.find(".//" + qn("w:tblHeader")) is not None
        hdr_keep_next = all(c.paragraphs[0].paragraph_format.keep_with_next is True for c in t.rows[0].cells if c.paragraphs)
        all_cs = all(r._tr.find(".//" + qn("w:cantSplit")) is not None for r in t.rows)
        has_pad = t.rows[0].cells[0]._tc.find(".//" + qn("w:tcMar")) is not None
        col0_bold = bool(t.rows[1].cells[0].paragraphs[0].runs and t.rows[1].cells[0].paragraphs[0].runs[0].bold)
        col1_not_bold = bool(t.rows[1].cells[1].paragraphs[0].runs and not t.rows[1].cells[1].paragraphs[0].runs[0].bold)
        fs = t.rows[1].cells[0].paragraphs[0].runs[0].font.size.pt if t.rows[1].cells[0].paragraphs[0].runs else None
        if (hdr_fills != {"E8EAED"} or body_fills != {"FFFFFF"} or not has_hdr or not hdr_keep_next
                or not all_cs or not has_pad or not col0_bold or not col1_not_bold or fs is None or fs > 8.5):
            bad_tbl.append((ti, has_hdr, hdr_keep_next, all_cs, has_pad, col0_bold, col1_not_bold, fs))
    gate(9, "Exactly 7 Booktabs tables (<=6 cols, #E8EAED/#FFFFFF, tblHeader, cantSplit, Col0 bold only)",
         len(doc.tables) == 7 and all(c <= 6 for c in col_counts) and not bad_tbl,
         f"tables={len(doc.tables)}, cols={col_counts}, issues={bad_tbl}")

    # Gate 10: All seven table titles are clean and contain no source paths.
    tbl_titles = [p.text.strip() for p in paras if is_table_title(p.text)]
    missing_tt = [n for n in range(1, 8) if not any(re.match(rf"^\uD45C\s+{n}\.", t) for t in tbl_titles)]
    dirty_titles = [t for t in tbl_titles if "experiment/" in t or ".csv" in t or ".md" in t]
    gate(10, "All seven table titles present; no source paths in titles",
         len(tbl_titles) == 7 and not missing_tt and not dirty_titles,
         f"count={len(tbl_titles)}, missing={missing_tt}, dirty={dirty_titles}")

    # Gate 11: All 10 figures embedded with keep_together non-bold (a)/(b) captions (48-220 chars) & zero consecutive figures
    short_or_long_caps = [f"{p.text[:16]}({len(p.text.strip())})" for p in fig_caps if not (48 <= len(p.text.strip()) <= 220)]
    split_caps = [p.text[:15] for p in fig_caps if p.paragraph_format.keep_together is not True]
    multi_panel_figs = (1, 2, 3, 4, 5, 8, 9, 10)
    missing_ab = [f"그림 {fn}" for fn in multi_panel_figs if not any(p.text.strip().startswith(f"그림 {fn}.") and "(a)" in p.text and "(b)" in p.text for p in fig_caps)]
    cap_idxs = [i for i, p in enumerate(paras) if re.match(r"^그림\s+\d+\.", p.text.strip())]
    consec = [f"{paras[a].text[:7]}-{paras[b].text[:7]}" for a, b in zip(cap_idxs, cap_idxs[1:])
              if not [paras[k].text for k in range(a + 1, b) if paras[k].text.strip() and not re.match(r"^(표|그림)\s+\d+\.", paras[k].text.strip())]]
    ok11 = len(doc.inline_shapes) == 10 and len(fig_caps) == 10 and not short_or_long_caps and not split_caps and not missing_ab and not consec
    gate(11, "All 10 figures embedded with keep_together (a)/(b) captions (48-220 chars) & connecting prose", ok11,
         f"imgs={len(doc.inline_shapes)}, caps={len(fig_caps)}, bounds={short_or_long_caps}, split={split_caps}, missing_ab={missing_ab}, consec={consec}")

    # Gate 12: Parenthetical (Author et al., Year) paper citations & named DB provenance (zero [N] tags)
    body_before_refs = full_prose[:full_prose.find("8. 참고문헌")] + "\n" + table_text
    req_author_year = [
        "Zdrazil et al., 2024",
        "Swanson et al., 2024",
        "Li et al., 2021",
        "Ross et al., 2022",
        "McNutt et al., 2021",
        "Loeffler et al., 2024",
        "Nesto et al., 2003",
        "Loke et al., 2009",
    ]
    req_dbs = ["Open Targets", "P37231", "5Y2O"]
    missing_cites = [c for c in (req_author_year + req_dbs) if c not in body_before_refs]
    bracket_cites = re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", body_before_refs)
    gate(12, "Parenthetical (Author et al., Year) paper citations & named DBs (zero [N] tags)",
         not missing_cites and not bracket_cites,
         f"compared={len(req_author_year) + len(req_dbs)}, missing={missing_cites}, bracket_tags={bracket_cites[:4]}")

    # Gate 13: Dynamic cross-check of all key counts and IDs against experiment/ CSVs using must_get()
    counts_df = pd.read_csv(EXP_DIR / "counts.csv")
    failed_df = pd.read_csv(EXP_DIR / "failed_admet_rows.csv")
    f5_df = pd.read_csv(EXP_DIR / "step5_final_priority_candidates.csv")
    reinv_all = pd.read_csv(EXP_DIR / "step6_reinvent_expanded_all.csv")

    c_vals = [int(must_get(row, "count", "counts.csv")) for _, row in counts_df.iterrows()]
    s0, s1, s4, s5, s6, s7 = c_vals[0], c_vals[1], c_vals[4], c_vals[5], c_vals[6], c_vals[7]
    n_fail = len(failed_df)
    f5_mask = [bool(must_get(row, "pass_docking_filter", "step5_final")) for _, row in f5_df.iterrows()]
    f5_ids = [str(must_get(f5_df.iloc[idx], "chembl_id", "step5_final")) for idx, m in enumerate(f5_mask) if m]
    n_r2_tot = len(reinv_all)
    n_r2_pass = sum(int(bool(must_get(row, "pass_admet_filter", "step6_expanded"))) for _, row in reinv_all.iterrows())

    must_tokens = [f"{s0:,}", f"{s1:,}", str(n_fail), f"{s4:,}", str(s5), str(s6), str(s7),
                   str(n_r2_tot), str(n_r2_pass), "REINVX_096", "REINVX_173", "REINVX_140"] + f5_ids
    missing_nums = [tok for tok in must_tokens if tok not in all_text and tok.replace(",", "") not in all_text]
    gate(13, "Dynamic cross-check of all key counts and IDs via must_get()", not missing_nums,
         f"compared={len(must_tokens)}, missing={missing_nums}")

    # Gate 14: Standalone Dynamic PAGE-number footer present in EVERY section (both w:fldSimple and instrText)
    footers = [s.footer for s in doc.sections]
    no_page_field = []
    for idx_f, f in enumerate(footers):
        xml = f._element.xml if f._element is not None else ""
        if not (('w:instr="PAGE"' in xml) or ("instrText" in xml and "PAGE" in xml)):
            no_page_field.append(idx_f)
    footer_blank = [idx_f for idx_f, f in enumerate(footers) if not any(p.text.strip() for p in f.paragraphs)]
    gate(14, "Dynamic PAGE-number XML field present in every section footer",
         not no_page_field and not footer_blank,
         f"sections={len(footers)}, no_page_field={no_page_field}, blank={footer_blank}")

    # Gate 15: Read-only PDF page count <= 20
    pages = count_pdf_pages_read_only()
    gate(15, "Rendered PDF page count <= 20 pages", pages is not None and 10 <= pages <= 20,
         f"pages={pages}; PyMuPDF={'available' if pymupdf is not None else 'regex-fallback'}")

    # Gate 16: Scientific fact, architecture accuracy, key-term presence & non-conflation gate
    fact_issues = []
    cross_df = pd.read_csv(EXP_DIR / "step5_cross_docking_2xkw.csv")
    cross_aff_tokens = [f"{float(must_get(row, 'aff_2xkw_kcal', 'step5_cross_docking_2xkw')):.2f}" for _, row in cross_df.iterrows()]
    if "2XKW" not in all_text or not any(tok in all_text for tok in cross_aff_tokens):
        fact_issues.append("missing_2XKW_cross_docking")
    if not (("0 / 10" in all_text or "0/10" in all_text) and "hERG > 0.2" in all_text):
        fact_issues.append("missing_REINVENT_Round1_hERG_failure_analysis")
    if re.search(r"184[^.\n]{0,40}3종|3개\s*시드[^.\n]{0,40}184", full_prose):
        fact_issues.append("REINVENT_Round1_Round2_seed_conflation(184_came_from_5_seeds)")
    for sent in re.split(r"[.\n]+", full_prose):
        if "MoLFormer" in sent and re.search(r"활성\s*확률", sent):
            if not re.search(r"(아니|달리|반면|코사인\s*유사도|유사도)", sent):
                fact_issues.append("MoLFormer_conflated_as_activity_probability")
                break
    if re.search(r"네\s*모델\s*모두[^.\n]{0,25}활성\s*확률", full_prose):
        fact_issues.append("MoLFormer_conflated_as_activity_probability")
    if re.search(r"0\.861[^.\n]{0,30}(높은\s*유전적\s*근거|신뢰도\s*점수)", full_prose):
        if not re.search(r"(아니|않는다)", full_prose[max(0, full_prose.find("0.861") - 10):full_prose.find("0.861") + 90]):
            fact_issues.append("OpenTargets_score_misinterpreted")
    if re.search(r"CHEMBL(358058|142221)[^.\n]{0,25}\([+\-−]\)", all_text):
        fact_issues.append("unverified_optical_rotation_(+)/(-)_label")
    if "이미다졸린" in all_text or "imidazoline" in all_text.lower():
        fact_issues.append("CHEMBL184599_scaffold_misnomer(is_cyanopyrazoline_not_imidazoline)")
    if "그래디언트 부스팅" in all_text:
        fact_issues.append("ADMET_AI_mislabeled_as_gradient_boosting(must_be_Chemprop_DMPNN_MLP)")
    if "단순 사이클로헥센" in all_text or "simple cyclohexene" in all_text.lower():
        fact_issues.append("CHEMBL1077087_mislabeled_as_simple_cyclohexene(is_hexahydronaphthalene)")
    if re.search(r"EFO\s*ID[^.\n]{0,25}MONDO_", all_text, re.I) or "질병 식별자 (MONDO ID))" in all_text:
        fact_issues.append("MONDO_0005148_mislabeled_or_placeholder")
    if "플루오린화 황" in all_text or "P[PH](F)" in all_text:
        fact_issues.append("HPF6_SMILES_typo(must_be_F[PH](F)(F)(F)(F)F_phosphorus)")
    if "VAE 기반" in all_text:
        fact_issues.append("REINVENT4_mislabeled_as_VAE")
    if "후보 28종" in all_text:
        fact_issues.append("candidate_count_28_typo")
    if re.search(r"Stage\s*7[^.\n]{0,180}REINV_044", full_prose):
        fact_issues.append("REINV_044_belongs_to_REINVENT_Round1_not_Stage7")
    for t in doc.tables:
        for r in t.rows[1:]:
            c0 = r.cells[0].text.strip()
            if any(k in c0 for k in ("Pioglitazone", "Rosiglitazone", "PIOGLITAZONE", "ROSIGLITAZONE")) and len(r.cells) == 6:
                if re.search(r"\d\.\d{3}", r.cells[4].text) or re.search(r"\d\.\d{3}", r.cells[5].text):
                    fact_issues.append("Table4_controls_have_unmeasured_ADMET_numbers(use_em_dash)")
                    break
    if not re.search(r"(3D\s*임베딩|임베딩\s*실패|embed_failed|컨포머\s*생성\s*실패|컨포머\s*임베딩)", all_text):
        fact_issues.append("CHEMBL2373953_failure_cause_missing_3D_embedding")
    if not re.search(r"CNN\s*(?:Aff|Affinity)[^.\n]{0,25}(6\.0|6\s*이상)", all_text, re.I):
        fact_issues.append("missing_CNNaff_ge_6.0_in_pass_docking_filter")
    if len(doc.tables) == 7:
        t7_hdr = [c.text.strip() for c in doc.tables[6].rows[0].cells]
        if t7_hdr != ["오류·시행착오 항목", "발생 단계", "원인 진단", "개선 조치", "적용 결과"]:
            fact_issues.append(f"Table7_headers_mismatch:{t7_hdr}")
    req_terms = ["종합 연관 점수", "Bemis–Murcko", "코사인 유사도", "강체", "Mol2Mol", "cyanopyrazoline-hydroxyadamantane"]
    missing_terms = [tm for tm in req_terms if tm not in all_text]
    if missing_terms:
        fact_issues.append(f"missing_key_terms:{missing_terms}")
    ok_semantics, out_semantics = run_subcheck(SCRIPTS_DIR / "verify_report_semantics.py")
    if not ok_semantics:
        fact_issues.append("external_review_semantics:" + out_semantics[-2200:])
    gate(16, "Scientific fact, model architecture, scaffold accuracy & key-term gate",
         not fact_issues, f"issues={fact_issues}")

    # Gate 17: Docking metric precision gate
    has_cnn_s = bool(re.search(r"CNN\s*(?:Pose\s*)?Score", full_prose, re.I))
    has_cnn_a = bool(re.search(r"CNN\s*(?:Aff|Affinity)", full_prose, re.I))
    has_vina_caveat = bool(re.search(r"(약화|덜\s*유리|낮아|소폭\s*감소|소폭\s*상승)", full_prose))
    dock_ok = ("Vina Affinity" in full_prose and has_vina_caveat and has_cnn_s and has_cnn_a)
    gate(17, "Docking metric precision gate (Vina Aff vs CNNscore/CNNaff distinguished for REINVX)", dock_ok)

    # Gate 18: End-to-end pipeline integrity subcheck (scripts/verify_pipeline_all.py)
    ok18, out18 = run_subcheck(SCRIPTS_DIR / "verify_pipeline_all.py")
    gate(18, "scripts/verify_pipeline_all.py PASS (intermediate CSV integrity)", ok18, out18)

    # Gate 19: Automated report number cross-check (scripts/check_numbers.py --ignore-small-ints)
    ok19, out19 = run_subcheck(SCRIPTS_DIR / "check_numbers.py", "--report", str(REPORT_DOCX), "--data", ".", "--ignore-small-ints")
    gate(19, "scripts/check_numbers.py PASS (0 unmatched numbers)", ok19, out19)

    # Gate 20: Live/manifest bibliography & DOI/PMID verification (scripts/verify_citations.py)
    refs_text = "\n".join(ref_paras)
    req_authors = ["Open Targets", "UniProt", "RCSB", "Zdrazil", "Swanson", "Li, M.", "Ross, J.", "McNutt", "Loeffler", "Nesto", "Loke"]
    missing_refs = [a for a in req_authors if a not in refs_text]
    ok20_sub, out20 = run_subcheck(SCRIPTS_DIR / "verify_citations.py", "--report", str(REPORT_DOCX))
    gate(20, "scripts/verify_citations.py PASS (all 11 authors + live DOI/PMID verification)",
         (not missing_refs) and ok20_sub, f"missing_authors={missing_refs} | {out20}")

    # Gate 21: Manuscript-to-DOCX paragraph sync check (catches a DOCX that was never rebuilt from final_report_solar_pro4.md)
    md_paras = []
    for ln in md_text.splitlines():
        s = ln.strip()
        if not s or s == "---" or s.startswith(("|", "#", "![", ">")):
            continue
        cm = s.strip("*` ")
        if re.match(r"^\[(?:TABLE_TITLE|FIGURE):", cm):
            continue
        md_paras.append(plain_sync_text(s))
    docx_plain_set = {plain_sync_text(p.text) for p in paras}
    missing_from_docx = [mp[:55] for mp in md_paras if mp and mp not in docx_plain_set]
    gate(21, "report/final.docx rebuilt from current report/final_report_solar_pro4.md",
         bool(md_paras) and not missing_from_docx,
         f"md_paras={len(md_paras)}, missing={len(missing_from_docx)}" + (f", first={missing_from_docx[0]!r}" if missing_from_docx else ""))

    # Gate 22: SKILL.md self-consistency check (scripts/verify_skill_numbers.py)
    ok22, out22 = run_subcheck(SCRIPTS_DIR / "verify_skill_numbers.py")
    gate(22, "scripts/verify_skill_numbers.py PASS (SKILL.md numbers & ref. budgets match artifacts)", ok22, out22)

    print(f"\nSUMMARY: {len(passes)}/22 PASSED, {len(failures)} FAILED")
    if failures:
        print("ACTION REQUIRED: Fix EVERY failed gate above, rebuild report/final.docx & report/final.pdf, and re-run until 22/22 PASS.")
        return 1
    print("ALL 22 AUTOMATED GATES PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
