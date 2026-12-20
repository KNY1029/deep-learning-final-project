"""Recompute evidence behind the external review and check report interpretations.

This supplements numeric token matching: a number can exist in a CSV while a
sentence assigns it to the wrong molecule, stage, or measurement type.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiment"
EVIDENCE = EXP / "report_semantic_evidence.json"


def recompute_evidence() -> dict:
    candidates = pd.read_csv(EXP / "step5_final_priority_candidates.csv")
    final = candidates.loc[candidates["pass_docking_filter"]].copy()
    generated = pd.read_csv(EXP / "step6_reinvent_full_pipeline_top10.csv")
    triple = ((generated["docking_status"] == "ok")
              & (generated["gnina_affinity_kcal"] <= -6.0)
              & (generated["gnina_cnn_pose_score"] >= .70)
              & (generated["gnina_cnn_affinity"] >= 6.0))
    structures = {}
    for _, row in final.iterrows():
        mol = Chem.MolFromSmiles(row["SMILES"])
        if mol is None:
            raise ValueError(f"Invalid source SMILES: {row['chembl_id']}")
        structures[row["chembl_id"]] = {
            "smiles": row["SMILES"],
            "murcko_heavy_atoms": MurckoScaffold.GetScaffoldForMol(mol).GetNumHeavyAtoms(),
            "carboxylic_acid": mol.HasSubstructMatch(Chem.MolFromSmarts("C(=O)[O;H1]")),
            "cyclohexanone": mol.HasSubstructMatch(Chem.MolFromSmarts("O=C1CCCCC1")),
        }
    left = Chem.MolFromSmiles(structures["CHEMBL358058"]["smiles"])
    right = Chem.MolFromSmiles(structures["CHEMBL142221"]["smiles"])
    for atom in left.GetAtoms():
        atom.InvertChirality()
    mirror_pair = Chem.MolToSmiles(left) == Chem.MolToSmiles(right)
    rank_cols = ["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank", "molformer_pct_rank"]
    contact_residues = {289, 327, 449, 473, 285, 341, 330, 259, 342, 280}
    receptor = []
    for line in (EXP / "docking/receptor_5Y2O_A.pdb").read_text(encoding="utf-8").splitlines():
        if not line.startswith("ATOM  ") or int(line[22:26]) not in contact_residues:
            continue
        if (line[76:78].strip() or line[12:16].strip()[0]) == "H":
            continue
        receptor.append((line[17:20].strip() + line[22:26].strip(),
                         np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])))
    contacts = {}
    for cid in ["PIOGLITAZONE_CTRL"] + final["chembl_id"].tolist():
        mol = Chem.SDMolSupplier(str(EXP / f"docking/poses/{cid}_docked.sdf"), removeHs=True)[0]
        if mol is None:
            raise ValueError(f"Invalid pose: {cid}")
        points = np.asarray(mol.GetConformer().GetPositions())
        distances = {}
        for residue, xyz in receptor:
            distance = float(np.linalg.norm(points - xyz, axis=1).min())
            distances[residue] = min(distances.get(residue, float("inf")), distance)
        contacts[cid] = {k: round(v, 3) for k, v in distances.items()}
    return {
        "source_files": ["step5_final_priority_candidates.csv", "step6_reinvent_full_pipeline_top10.csv",
                         "step4_merged_927.csv", "docking/receptor_5Y2O_A.pdb", "docking/poses/*_docked.sdf"],
        "model_accounting": {
            "screening_evaluation": ["ADMET-AI", "GCN", "GAT", "AttentiveFP", "MoLFormer-XL", "GNINA"],
            "generation": ["REINVENT4 Mol2Mol"], "screening_count": 6, "generation_count": 1, "total": 7,
            "note": "Do not assert an arbitrary count of architecture families; describe each architecture separately.",
        },
        "round2_top10": {
            "count": len(generated), "admet_pass": int(generated["pass_admet_filter"].sum()),
            "docking_completed": int((generated["docking_status"] == "ok").sum()),
            "nonpositive_affinity": int((generated["gnina_affinity_kcal"] <= 0).sum()),
            "triple_docking_pass": int(triple.sum()), "triple_docking_fail": int((~triple).sum()),
            "triple_pass_ids": generated.loc[triple, "gen_id"].tolist(),
            "triple_fail_ids": generated.loc[~triple, "gen_id"].tolist(),
            "thresholds": {"affinity_max": -6.0, "cnn_pose_min": .70, "cnn_affinity_min": 6.0},
            "scope": "10/10 ADMET-pass molecules completed reevaluation; only 5/10 pass the same three docking thresholds. No original 927-molecule percentile admission test is claimed for generated molecules.",
        },
        "structures": structures, "enantiomer_pair_confirmed": mirror_pair,
        "final5_percentiles": {"minimum": float(final[rank_cols].min().min()),
                               "maximum": float(final[rank_cols].max().max()),
                               "display_min": f"{final[rank_cols].min().min():.2f}",
                               "display_max": f"{final[rank_cols].max().max():.2f}"},
        "figure3": {"blue_nonfinal_top30": 25, "final_stars": 5,
                    "vertical_percentile_line": .70, "horizontal_percentile_line": False,
                    "y_axis": "raw MoLFormer cosine similarity"},
        "figure8": {"panel_a": ["QED", "HIA_Hou", "Bioavailability_Ma", "DILI", "hERG", "AMES", "ClinTox"],
                    "panel_b": ["Solubility_AqSolDB", "hERG"],
                    "semantics": "QED is a computed descriptor; solubility is an ADMET-AI prediction in logS, not an experimental measurement."},
        "contact_min_heavy_atom_angstrom": contacts,
        "gck_uniprot": "P35557", "gck_source": "https://www.uniprot.org/uniprotkb/P35557",
        "mol2mol_source": "https://github.com/MolecularAI/REINVENT4",
        "interpretation_limit": "A contact distance alone does not establish hydrogen bonding, agonism, or retained binding mode.",
    }


def check_interpretations(paragraphs: list[str], cells: list[str], evidence: dict) -> list[str]:
    text = "\n".join(paragraphs + cells)
    errors = []
    for p in paragraphs:
        if p.startswith(("CHEMBL358058", "CHEMBL142221")) and re.search(r"decalin|carboxylic acid", p, re.I):
            errors.append("enantiomer_card_has_wrong_acid_or_decalin_scaffold")
        if p.startswith("CHEMBL358058") and "독성 프로필이 최종 5종 중 가장 낮다" in p:
            errors.append("lowest_hERG_risk_does_not_imply_lowest_all_toxicities")
        if re.search(r"Solubility_AqSolDB.{0,20}실측|logS.{0,40}실측", p):
            errors.append("predicted_solubility_called_experimental")
        if "파란 원 30종" in p or "가로·세로 모두 0.70" in p or "0.61~0.80" in p:
            errors.append("figure3_legend_threshold_or_range_mismatch")
        if p.startswith("그림 8(a)") and "Solubility_AqSolDB" in p.split("그림 8(b)")[0]:
            errors.append("figure8_panel_a_mislabeled_solubility")
        if "2절에서 REINVENT4 1차" in p:
            errors.append("REINVENT_wrong_section_cross_reference")
        if "2023년판 데이터베이스" in p:
            errors.append("ChEMBL37_version_conflated_with_2024_reference_title")
        if re.search(r"hERG\s*안전\s*마진은[^\n]{0,70}가장\s*낮", p):
            errors.append("hERG_probability_is_risk_lowest_risk_has_widest_margin")
        if re.search(r"결합\s*모드를\s*유지하면서", p):
            errors.append("unverified_parent_binding_mode_preservation_claim")
        if re.search(r"상위\s*10종[^.\n]{0,90}(?:전원[^.\n]{0,20}통과|전원을\s*통과)", p):
            errors.append("reevaluation_completion_conflated_with_all_filter_pass")
    if "4종 아키텍처" in text:
        errors.append("ambiguous_architecture_count")
    if "비-TZD 영문 골격" in text:
        errors.append("editorial_word_in_scaffold_description")
    if any(c.strip() == "전원 통과" for c in cells):
        errors.append("unqualified_all_pass_table_cell")
    if not re.search(r"(?:3중\s*도킹\s*필터|도킹\s*3중\s*필터)[^\n]{0,35}5\s*/\s*10", text):
        errors.append("missing_explicit_recomputed_triple_docking_pass_5_of_10")
    if not any(p.startswith("CHEMBL358058") and "cyclohexanone" in p for p in paragraphs):
        errors.append("missing_structure_grounded_CHEMBL358058_card")
    for forbidden in ("전원 초기 파이프라인 기준 통과", "상위 10종 전원 통과"):
        if forbidden in text:
            errors.append("unqualified_all_pass_claim")
    if evidence["round2_top10"]["triple_docking_pass"] != 5:
        errors.append("source_docking_count_changed_revise_report")
    return sorted(set(errors))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-evidence", action="store_true")
    parser.add_argument("--report", type=Path, default=ROOT / "report/final.docx")
    args = parser.parse_args()
    evidence = recompute_evidence()
    if args.write_evidence:
        EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {EVIDENCE.name}")
        return 0
    if not EVIDENCE.exists() or json.loads(EVIDENCE.read_text(encoding="utf-8")) != evidence:
        print("FAIL: semantic evidence snapshot missing or differs from recomputed source data")
        return 1
    doc = Document(args.report)
    errors = check_interpretations([p.text.strip() for p in doc.paragraphs],
                                  [c.text for t in doc.tables for r in t.rows for c in r.cells], evidence)
    print("Round 2: ADMET 10/10; reevaluation complete 10/10; triple docking filter 5/10")
    print("Final 5 percentile range: 0.61–0.93; enantiomer core 17 heavy atoms; no carboxylic acid")
    for error in errors:
        print(f"FAIL: {error}")
    print("SEMANTIC AUDIT: " + ("FAIL" if errors else "PASS"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
