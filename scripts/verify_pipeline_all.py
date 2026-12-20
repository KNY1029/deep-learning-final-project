"""Read-only integrity audit over saved intermediate result files.

This script checks that selected stored outputs agree with calculations repeated
from the saved intermediate CSVs. It does not rerun the end-to-end screening
pipeline from raw ChEMBL data and is not an independent reproduction run.
"""

from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import os
import sys
import json
from pathlib import Path
import pandas as pd

EXP_DIR = str(Path(__file__).resolve().parents[1] / "experiment")

def main():
    checks = []
    def record(name, passed, detail):
        checks.append((name, "PASS" if passed else "FAIL", detail))
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")

    # 1. Target & PDB metadata
    t_json = os.path.join(EXP_DIR, "target_selection.json")
    pdb_file = os.path.join(EXP_DIR, "pdb", "5Y2O.pdb")
    with open(t_json, "r", encoding="utf-8") as f:
        meta = json.load(f)
    record("Target/PDB JSON & File", os.path.exists(pdb_file) and meta["pdb"]["pdb_id"] == "5Y2O",
           f"{meta['disease']['efo_id']} / {meta['target']['symbol']} / PDB {meta['pdb']['pdb_id']} (WT={meta['pdb']['is_wild_type']})")

    # 2. Load core tables
    counts = pd.read_csv(os.path.join(EXP_DIR, "counts.csv"))
    audit = pd.read_csv(os.path.join(EXP_DIR, "audit.csv"))
    failed_admet = pd.read_csv(os.path.join(EXP_DIR, "failed_admet_rows.csv"))
    s3_reps = pd.read_csv(os.path.join(EXP_DIR, "step3_scaffold_representatives.csv"))
    s4_gnn = pd.read_csv(os.path.join(EXP_DIR, "step4_tox21_gnn_scores.csv"))
    s4_mf = pd.read_csv(os.path.join(EXP_DIR, "step4_molformer_scores.csv"))
    s4_merged = pd.read_csv(os.path.join(EXP_DIR, "step4_merged_927.csv"))
    s4_top30 = pd.read_csv(os.path.join(EXP_DIR, "step4_consensus_top30.csv"))
    s5_gnina = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))

    # 3. Cross-check counts
    c_map = dict(zip(counts["stage"], counts["count"]))
    s0 = int(counts.iloc[0]["count"])
    s1 = int(counts.iloc[1]["count"])
    record("Stage 0 = Stage 1 + Failed ADMET", s0 == s1 + len(failed_admet),
           f"{s0:,} == {s1:,} + {len(failed_admet)}")

    audit_sel = int(audit["selected_representative"].sum())
    record("Audit selected == Step 3 Reps == counts Stage 5",
           audit_sel == len(s3_reps) == int(counts.iloc[5]["count"]),
           f"audit={audit_sel}, s3_reps={len(s3_reps)}, counts={int(counts.iloc[5]['count'])}")

    record("Step 4 GNN & MoLFormer row counts (927 + 2 controls)",
           len(s4_gnn) == 929 and len(s4_mf) == 929 and len(s4_merged) == 927,
           f"gnn={len(s4_gnn)}, mf={len(s4_mf)}, merged={len(s4_merged)}")

    record("No duplicate chembl_id in Step 3/4/5",
           s3_reps["chembl_id"].is_unique and s4_merged["chembl_id"].is_unique and s5_gnina["chembl_id"].is_unique,
           "all unique")

    # 4. Step 5 GNINA check
    s5_cand = s5_gnina.loc[~s5_gnina["is_control"]]
    s5_ctrl = s5_gnina.loc[s5_gnina["is_control"]]
    s5_ok = s5_cand.loc[s5_cand["docking_status"] == "ok"]
    s5_fail = s5_cand.loc[s5_cand["docking_status"] != "ok"]
    record("Step 5 GNINA total = 30 candidates + 2 controls",
           len(s5_cand) == 30 and len(s5_ctrl) == 2 and (len(s5_ok) + len(s5_fail) == 30),
           f"candidates ok={len(s5_ok)}, failed={len(s5_fail)} ({list(s5_fail['chembl_id'])}), controls ok={(s5_ctrl['docking_status']=='ok').sum()}")

    # 5. Build final merged priority table (Step 4 Top 30 + Step 5 GNINA)
    merged_final = s4_top30.merge(
        s5_cand.drop(columns=["SMILES", "is_control"]),
        on="chembl_id",
        how="left"
    )
    # Apply physical docking quality filter (no steric clash: Affinity <= -6.0, CNNscore >= 0.70, CNNaffinity >= 6.0)
    merged_final["pass_docking_filter"] = (
        (merged_final["docking_status"] == "ok") &
        (merged_final["gnina_affinity_kcal"] <= -6.0) &
        (merged_final["gnina_cnn_pose_score"] >= 0.70) &
        (merged_final["gnina_cnn_affinity"] >= 6.0)
    )
    merged_final = merged_final.sort_values(
        by=["pass_docking_filter", "gnina_cnn_affinity", "gnina_affinity_kcal"],
        ascending=[False, False, True]
    ).reset_index(drop=True)

    out_final = os.path.join(EXP_DIR, "step5_final_priority_candidates.csv")
    if os.path.exists(out_final):
        saved_final = pd.read_csv(out_final)
        key_cols = ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score",
                    "gnina_cnn_affinity", "pass_docking_filter"]
        missing_cols = [col for col in key_cols if col not in saved_final.columns]
        ids_match = (not missing_cols and saved_final["chembl_id"].astype(str).tolist()
                     == merged_final["chembl_id"].astype(str).tolist())
        scores_match = False
        filter_match = False
        if not missing_cols and len(saved_final) == len(merged_final):
            numeric_cols = key_cols[1:4]
            saved_scores = saved_final[numeric_cols].apply(pd.to_numeric, errors="coerce").to_numpy()
            rebuilt_scores = merged_final[numeric_cols].apply(pd.to_numeric, errors="coerce").to_numpy()
            scores_match = bool(pd.DataFrame(saved_scores).equals(pd.DataFrame(rebuilt_scores)))
            saved_pass = saved_final["pass_docking_filter"].astype(str).str.lower().isin(["true", "1"]).tolist()
            rebuilt_pass = merged_final["pass_docking_filter"].astype(bool).tolist()
            filter_match = saved_pass == rebuilt_pass
        n_pass = int(merged_final["pass_docking_filter"].sum())
        record("Saved Final Priority Table Integrity Check",
               len(merged_final) == 30 and len(saved_final) == 30 and ids_match and scores_match and filter_match,
               f"saved rows={len(saved_final)}, recomputed rows={len(merged_final)}, IDs={ids_match}, scores={scores_match}, filters={filter_match}, strict passes={n_pass}")
    else:
        record("Saved Final Priority Table Integrity Check", False,
               f"missing read-only input: {out_final}")

    # Re-evaluation completion is distinct from passing the original docking filter.
    r2 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_full_pipeline_top10.csv"))
    admet = (r2["ro5_pass"] & (r2["QED"] >= .6) & (r2["HIA_Hou"] >= .9)
             & (r2["Bioavailability_Ma"] >= .7) & (r2["Solubility_AqSolDB"] >= -4)
             & (r2[["DILI", "hERG", "AMES", "ClinTox"]] <= .2).all(axis=1))
    triple = ((r2["docking_status"] == "ok") & (r2["gnina_affinity_kcal"] <= -6)
              & (r2["gnina_cnn_pose_score"] >= .7) & (r2["gnina_cnn_affinity"] >= 6))
    record("REINVENT round 2 ADMET versus completion versus triple docking",
           len(r2) == 10 and admet.all() and (admet == r2["pass_admet_filter"]).all()
           and (r2["docking_status"] == "ok").all() and int(triple.sum()) == 5,
           f"ADMET {int(admet.sum())}/{len(r2)}, completed {(r2['docking_status']=='ok').sum()}/{len(r2)}, triple docking {int(triple.sum())}/{len(r2)}")

    # Print passed candidates
    print("\n=== FINAL PRIORITY CANDIDATES (Strict Docking Filter Passed) ===")
    cols = ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity", "QED", "DILI", "hERG", "molformer_cos_max_ctrl"]
    print(merged_final.loc[merged_final["pass_docking_filter"], cols].to_string(index=False))

    all_pass = all(c[1] == "PASS" for c in checks)
    print(f"\nDATA INTEGRITY AUDIT: {'ALL PASS' if all_pass else 'FAILED'}")
    sys.exit(0 if all_pass else 1)

if __name__ == "__main__":
    main()
