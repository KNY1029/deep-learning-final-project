import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"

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
    merged_final.to_csv(out_final, index=False, encoding="utf-8-sig")
    n_pass = int(merged_final["pass_docking_filter"].sum())
    record("Final Priority Table Generated", os.path.exists(out_final) and len(merged_final) == 30,
           f"{len(merged_final)} rows saved; {n_pass} passed strict docking filter (Aff<=-6.0, CNNscore>=0.70, CNNaff>=6.0)")

    # Print passed candidates
    print("\n=== FINAL PRIORITY CANDIDATES (Strict Docking Filter Passed) ===")
    cols = ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity", "QED", "DILI", "hERG", "molformer_cos_max_ctrl"]
    print(merged_final.loc[merged_final["pass_docking_filter"], cols].to_string(index=False))

    all_pass = all(c[1] == "PASS" for c in checks)
    print(f"\nOVERALL VERIFICATION: {'ALL PASS' if all_pass else 'FAILED'}")
    sys.exit(0 if all_pass else 1)

if __name__ == "__main__":
    main()
