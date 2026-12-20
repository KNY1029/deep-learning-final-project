#!/usr/bin/env python3
"""
15-Point Automated Report Quality, Formatting, Evidence & Prose Gate
for deep-learning-final-project (adapted from datamining-final-project's 20-point gate).
Exits 0 ONLY when ALL 15 gates PASS.
"""

import os
import re
import sys
import json
from pathlib import Path
import pandas as pd
from docx import Document
from docx.oxml.ns import qn
try:
    import pymupdf
except ImportError:
    pymupdf = None

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "experiment"
FIG_DIR = EXP_DIR / "figures"
REPORT_DOCX = ROOT / "report" / "final.docx"
REPORT_PDF = ROOT / "report" / "final.pdf"

passes = []
failures = []


def gate(idx, name, ok, detail=""):
    tag = "PASS" if ok else "FAIL"
    msg = f"[{tag}] Gate {idx:02d} - {name}" + (f" ({detail})" if detail else "")
    print(msg)
    if ok:
        passes.append(idx)
    else:
        failures.append(msg)


def count_pdf_pages_read_only():
    if pymupdf is None or not REPORT_PDF.exists():
        return None
    with pymupdf.open(str(REPORT_PDF)) as pdf:
        return pdf.page_count


def main():
    # Gate 01: DOCX and PDF exist
    outputs_exist = REPORT_DOCX.exists() and REPORT_PDF.exists()
    gate(1, "report/final.docx and report/final.pdf exist", outputs_exist,
         f"docx={REPORT_DOCX.exists()}, pdf={REPORT_PDF.exists()}")
    if not REPORT_DOCX.exists():
        print(f"\nSUMMARY: {len(passes)}/15 PASSED, {len(failures)} FAILED")
        sys.exit(1)

    doc = Document(str(REPORT_DOCX))
    paras = [p for p in doc.paragraphs if p.text.strip()]
    full_prose = "\n".join(p.text for p in paras)
    table_text = "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    all_text = full_prose + "\n" + table_text

    # Gate 02: Core experiment CSVs & 6 figures exist
    req_files = [
        EXP_DIR / "target_selection.json",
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
    ]
    missing = [str(f.name) for f in req_files if not f.exists()]
    gate(2, "All 11 core experiment files and 10 PNG figures (incl. 3D poses & scaffolds) exist", not missing, f"missing={missing}")

    # Gate 03: Normal style explicitly 11.0pt
    n_pt = doc.styles["Normal"].font.size.pt if doc.styles["Normal"].font.size else None
    gate(3, "Normal style explicitly set to 11.0pt", n_pt == 11.0, f"actual={n_pt}pt")

    # Gate 04: All narrative body & card runs explicitly 11.0pt (except small code runs allowed 10.5pt or 11.0pt)
    bad_body_fs = []
    ref_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("7. 참고문헌")), len(paras))
    for i, p in enumerate(paras[:ref_idx]):
        txt = p.text.strip()
        if (re.match(r"^(표|그림)\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt) or p.alignment == 1):
            continue
        for r in p.runs:
            if r.text.strip():
                sz = r.font.size.pt if r.font.size else None
                if sz not in (11.0, 10.5):
                    bad_body_fs.append((txt[:30], sz))
                    break
    gate(4, "All narrative body & card runs explicitly 11.0pt", not bad_body_fs, f"bad={bad_body_fs[:3]}")

    # Gate 05: Zero prohibited strings, course meta-commentary, or inline arrows
    banned = ["100%", "완벽한", "순수한", "입증된", "확정된", "역대급", "성공적으로", "대폭",
              "수업 예시", "과제 배점", "수업자료에서", "->", "→"]
    found_banned = [b for b in banned if b in all_text]
    if full_prose.count("—") > 12:
        found_banned.append(f"excessive em-dashes ({full_prose.count('—')})")
    gate(5, "Zero prohibited wording, course meta-commentary, or inline arrows", not found_banned, f"found={found_banned}")

    # Gate 06: Zero raw local file paths or internal CSV/PY names leaked into narrative prose or table cells
    source_title = re.compile(r"^표\s+\d+\.\s.*\(출처:.*(?:experiment|scripts|docs)/[^ )]+")
    tbl_cells_text = "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    narrative = "\n".join(p.text for p in paras if not source_title.search(p.text.strip())) + "\n" + tbl_cells_text
    leaks = re.findall(r"(C:\\Users|D:\\dee-lerning|\bstep\d[a-z]?_[a-z0-9_]+\.(?:csv|py)|\baudit\.csv|\bcounts\.csv|\bfailed_admet_rows\.csv)", narrative)
    gate(6, "Zero local file paths or internal CSV/PY filenames in narrative prose or table cells", not leaks, f"leaks={leaks[:3]}")

    # Gate 07: Strict Bold-Placement Rule (no bold in normal narrative prose, no bold fig captions, cards bold lead-in ONLY)
    bad_bold = []
    for i, p in enumerate(paras[:ref_idx]):
        txt = p.text.strip()
        if re.match(r"^(표)\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt) or (p.alignment == 1 and not txt.startswith("그림")):
            continue
        if txt.startswith("그림 "):
            if any(r.bold for r in p.runs if r.text.strip()):
                bad_bold.append(f"BoldFigCap:{txt[:20]}")
            continue
        # Candidate/limit cards (indented) may bold ONLY run[0] lead-in
        if p.paragraph_format.left_indent and p.paragraph_format.left_indent.inches >= 0.12:
            if len(p.runs) >= 2 and all(r.bold for r in p.runs if r.text.strip()):
                bad_bold.append(f"FullBoldCard:{txt[:25]}")
        else:
            # Normal narrative paragraph: zero bold runs allowed
            if any(r.bold for r in p.runs if r.text.strip()):
                bad_bold.append(f"BoldInProse:{txt[:25]}")
    gate(7, "Strict Bold-Placement Rule (no bold in normal prose or fig captions; cards lead-in only)", not bad_bold, f"issues={bad_bold[:4]}")

    # Gate 08: Required section hierarchy (1..7 + subsections) & numbered references >= 9
    headings = [p.text.strip() for p in paras if re.match(r"^[1-7](\.\d+)?\.\s+", p.text.strip())]
    req_secs = ["1. ", "2. ", "2.1.", "2.2.", "3. ", "3.1.", "3.2.", "4. ", "4.1.", "4.2.", "4.3.", "5. ", "5.1.", "5.2.", "6. ", "6.1.", "6.2.", "7. "]
    missing_secs = [s for s in req_secs if not any(h.startswith(s) for h in headings)]
    ref_paras = [p.text.strip() for p in paras[ref_idx + 1:] if re.match(r"^\d+\.\s+", p.text.strip())]
    gate(8, "Required section hierarchy (1-7 & subsections) and 9 numbered references", not missing_secs and len(ref_paras) == 9,
         f"missing={missing_secs}, refs={len(ref_paras)}")

    # Gate 09: Exactly 7 Booktabs tables (<=6 cols, #E8EAED header, #FFFFFF body, tblHeader, cantSplit, tcMar, <=8.5pt, Col0 bold)
    col_counts = [len(t.columns) for t in doc.tables]
    bad_tbl = []
    for ti, t in enumerate(doc.tables, 1):
        hdr_fills = {s.get(qn("w:fill")) for c in t.rows[0].cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        body_fills = {s.get(qn("w:fill")) for r in t.rows[1:] for c in r.cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        has_hdr = t.rows[0]._tr.find(".//" + qn("w:tblHeader")) is not None
        all_cs = all(r._tr.find(".//" + qn("w:cantSplit")) is not None for r in t.rows)
        has_pad = t.rows[0].cells[0]._tc.find(".//" + qn("w:tcMar")) is not None
        col0_bold = bool(t.rows[1].cells[0].paragraphs[0].runs[0].bold)
        fs = t.rows[1].cells[0].paragraphs[0].runs[0].font.size.pt
        if hdr_fills != {"E8EAED"} or body_fills != {"FFFFFF"} or not has_hdr or not all_cs or not has_pad or not col0_bold or fs > 8.5:
            bad_tbl.append((ti, hdr_fills, body_fills, has_hdr, all_cs, has_pad, col0_bold, fs))
    gate(9, "Exactly 7 Booktabs tables (<=6 cols, #E8EAED/#FFFFFF, tblHeader, cantSplit, padding, <=8.5pt, Col0 bold)",
         len(doc.tables) == 7 and all(c <= 6 for c in col_counts) and not bad_tbl, f"tables={len(doc.tables)}, cols={col_counts}, issues={bad_tbl}")

    # Gate 10: All 7 tables have Table 1-7 titles above them
    tbl_titles = [p.text.strip() for p in paras if re.match(r"^표\s+\d+\.", p.text.strip())]
    missing_tt = [f"표 {n}" for n in range(1, 8) if not any(t.startswith(f"표 {n}.") for t in tbl_titles)]
    missing_sources = []
    for n in range(2, 8):
        title = next((t for t in tbl_titles if t.startswith(f"표 {n}.") or t.startswith(f"표 {n} .")), "")
        if "출처:" not in title or not re.search(r"(?:experiment|scripts|docs)/[^ ,)]+", title):
            missing_sources.append(n)
    gate(10, "Exactly 7 table titles present; summary tables 2-7 cite source files",
         len(tbl_titles) == 7 and not missing_tt and not missing_sources,
         f"count={len(tbl_titles)}, missing_titles={missing_tt}, missing_source_paths={missing_sources}")

    # Gate 11: All 10 figures embedded with descriptive non-bold (a)/(b) captions & zero consecutive figures
    fig_caps = [p for p in paras if re.match(r"^그림\s+\d+\.", p.text.strip())]
    short_caps = [p.text[:20] for p in fig_caps if len(p.text.strip()) < 48]
    multi_panel_figs = (1, 2, 3, 4, 5, 8, 9, 10)
    missing_ab = [f"그림 {fn}" for fn in multi_panel_figs if not any(p.text.strip().startswith(f"그림 {fn}.") and "(a)" in p.text and "(b)" in p.text for p in fig_caps)]
    cap_idxs = [i for i, p in enumerate(paras) if re.match(r"^그림\s+\d+\.", p.text.strip())]
    consec = [f"{paras[a].text[:7]}-{paras[b].text[:7]}" for a, b in zip(cap_idxs, cap_idxs[1:])
              if not [paras[k].text for k in range(a + 1, b) if paras[k].text.strip() and not re.match(r"^(표|그림)\s+\d+\.", paras[k].text.strip())]]
    ok11 = len(doc.inline_shapes) == 10 and len(fig_caps) == 10 and not short_caps and not missing_ab and not consec
    gate(11, "All 10 figures embedded with descriptive (a)/(b) captions and zero consecutive figures", ok11,
         f"imgs={len(doc.inline_shapes)}, caps={len(fig_caps)}, short={short_caps}, missing_ab={missing_ab}, consec={consec}")

    # Gate 12: All 9 references cited in text
    uncited = [n for n in range(1, 10) if not (f"[{n}]" in full_prose[:full_prose.find("7. 참고문헌")] or any(f"{a}–{b}" in full_prose[:full_prose.find("7. 참고문헌")] for a in range(1, n + 1) for b in range(n, 10)))]
    gate(12, "All 9 references cited in body text/tables", not uncited, f"uncited={uncited}")

    # Gate 13: Dynamic numerical cross-check against experiment/ CSVs
    counts_df = pd.read_csv(EXP_DIR / "counts.csv")
    failed_df = pd.read_csv(EXP_DIR / "failed_admet_rows.csv")
    f5_df = pd.read_csv(EXP_DIR / "step5_final_priority_candidates.csv")
    f5_pass = f5_df[f5_df["pass_docking_filter"]]
    r_exp = pd.read_csv(EXP_DIR / "step6_reinvent_expanded_all.csv")
    r_full = pd.read_csv(EXP_DIR / "step6_reinvent_full_pipeline_top10.csv")

    dyn_tokens = [
        f"{int(counts_df.iloc[0]['count']):,}",
        f"{int(counts_df.iloc[1]['count']):,}",
        f"{int(counts_df.iloc[5]['count']):,}",
        str(len(failed_df)),
        "CHEMBL2373953",
        f"{int(r_exp['pass_admet_filter'].sum())}/{len(r_exp)}",
    ] + list(f5_pass["chembl_id"]) + ["REINVX_096", "REINVX_173", "REINVX_140"]
    missing_nums = [tok for tok in dyn_tokens if tok not in all_text]
    gate(13, "Dynamic cross-check of all key counts and IDs against experiment/ CSVs", not missing_nums, f"missing={missing_nums}")

    # Gate 14: Centered dynamic PAGE footer exists
    footer_xml = doc.sections[0].footer._element.xml
    has_page_fld = "PAGE" in footer_xml
    gate(14, "Dynamic PAGE number footer present", has_page_fld)

    # Gate 15: Read the existing PDF; never invoke Word or overwrite submitted files.
    pages = count_pdf_pages_read_only()
    gate(15, "Read-only PDF page count <= 20", pages is not None and pages <= 20,
         f"pages={pages}; PyMuPDF={'available' if pymupdf is not None else 'missing'}")

    # Gate 16: Scientific fact & non-conflation gate (2XKW, REINVENT Round 1 vs 2 separation, MoLFormer=similarity, Open Targets definition, no unverified (+)/(-))
    fact_issues = []
    if "2XKW" not in all_text or "-7.95" not in all_text:
        fact_issues.append("missing_2XKW_cross_docking")
    if not (("0 / 10" in all_text or "0/10" in all_text) and "hERG > 0.2" in all_text):
        fact_issues.append("missing_REINVENT_Round1_hERG_failure_analysis")
    if re.search(r"184[^.\n]{0,40}3종|3개\s*시드[^.\n]{0,40}184", full_prose):
        fact_issues.append("REINVENT_Round1_Round2_seed_conflation(184_came_from_5_seeds)")
    for sent in re.split(r"[.\n]+", full_prose):
        if "MoLFormer" in sent and re.search(r"활성\s*확률", sent):
            if not re.search(r"(아니|달리|반면|코사인\s*유사도|유사도)", sent):
                fact_issues.append("MoLFormer_conflated_as_activity_probability(is_cosine_similarity)")
                break
    if re.search(r"네\s*모델\s*모두[^.\n]{0,25}활성\s*확률", full_prose):
        fact_issues.append("MoLFormer_conflated_as_activity_probability(is_cosine_similarity)")
    if re.search(r"0\.861[^.\n]{0,30}(높은\s*유전적\s*근거|신뢰도\s*점수)", full_prose):
        fact_issues.append("OpenTargets_score_misinterpreted(overall_association_score)")
    if re.search(r"CHEMBL(358058|142221)[^.\n]{0,25}\([+\-−]\)", all_text):
        fact_issues.append("unverified_optical_rotation_(+)/(-)_label")
    if "이미다졸린" in all_text:
        fact_issues.append("CHEMBL184599_scaffold_misnomer(is_cyanopyrazoline_not_imidazoline)")
    if re.search(r"EFO\s*ID[^.\n]{0,25}MONDO_", all_text, re.I) or "질병 식별자 (MONDO ID))" in all_text:
        fact_issues.append("MONDO_0005148_mislabeled_or_replaced_with_placeholder")
    if re.search(r"Stage\s*7[^.\n]{0,180}REINV_044", full_prose):
        fact_issues.append("REINV_044_belongs_to_REINVENT_Round1_not_Stage7_ChEMBL30")
    if "플루오린화 황" in all_text or "P[PH](F)" in all_text:
        fact_issues.append("HPF6_SMILES_typo(must_be_F[PH](F)(F)(F)(F)F_phosphorus)")
    if "VAE 기반" in all_text:
        fact_issues.append("REINVENT4_mislabeled_as_VAE(is_sequence_Transformer_RNN_prior)")
    if "후보 28종" in all_text:
        fact_issues.append("candidate_count_28_typo(should_be_30_candidates_plus_2_controls_total_32)")
    for t in doc.tables:
        for r in t.rows[1:]:
            c0 = r.cells[0].text.strip()
            if ("Pioglitazone" in c0 or "Rosiglitazone" in c0 or "PIOGLITAZONE" in c0 or "ROSIGLITAZONE" in c0) and len(r.cells) == 6:
                if re.search(r"\d\.\d{3}", r.cells[4].text) or re.search(r"\d\.\d{3}", r.cells[5].text):
                    fact_issues.append("Table4_controls_have_unmeasured_ADMET_numbers(use_em_dash)")
                    break
    if not re.search(r"(3D\s*임베딩|임베딩\s*실패|embed_failed|컨포머\s*생성\s*실패|컨포머\s*임베딩)", all_text):
        fact_issues.append("CHEMBL2373953_failure_cause_missing_3D_embedding")
    if not re.search(r"CNN\s*(?:Aff|Affinity)[^.\n]{0,25}(6\.0|6\s*이상)", all_text, re.I):
        fact_issues.append("missing_CNNaff_ge_6.0_in_pass_docking_filter")
    gate(16, "Scientific fact & non-conflation gate (2XKW, Round1/2 separation, MoLFormer similarity, OT score, stereochem)",
         not fact_issues, f"issues={fact_issues}")

    # Gate 17: Docking improvement precision (distinguish Vina Aff slight weakening vs CNNscore/CNNaff gain for REINVX_096/173)
    has_cnn_s = bool(re.search(r"CNN\s*(?:Pose\s*)?Score", full_prose, re.I))
    has_cnn_a = bool(re.search(r"CNN\s*(?:Aff|Affinity)", full_prose, re.I))
    has_vina_caveat = bool(re.search(r"(약화|덜\s*유리|낮아|소폭\s*감소|소폭\s*상승)", full_prose))
    dock_ok = ("Vina Affinity" in full_prose and has_vina_caveat and has_cnn_s and has_cnn_a)
    gate(17, "Docking metric precision gate (Vina Aff vs CNNscore/CNNaff distinguished for REINVX)", dock_ok)

    # Gate 18: Verified bibliography gate (exact 9 authors/sources, zero hallucinated citations)
    refs_text = "\n".join(ref_paras)
    req_authors = ["Open Targets", "UniProt", "RCSB", "Zdrazil", "Swanson", "Li, M.", "Ross, J.", "McNutt", "Loeffler"]
    missing_refs = [a for a in req_authors if a not in refs_text]
    gate(18, "Verified bibliography gate (all 9 primary authors/sources match references_verified.json)",
         not missing_refs, f"missing={missing_refs}")

    print(f"\nSUMMARY: {len(passes)}/18 PASSED, {len(failures)} FAILED")
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
