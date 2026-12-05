import os
import sys
import re
import time
import subprocess
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
DOCK_DIR = os.path.join(EXP_DIR, "docking")
MANIFEST_CSV = os.path.join(DOCK_DIR, "ligand_manifest.csv")
OUT_CSV = os.path.join(EXP_DIR, "step5_gnina_results.csv")
COUNTS_CSV = os.path.join(EXP_DIR, "counts.csv")

# Parse top pose (mode 1) from gnina stdout table:
# mode |  affinity  |  intramol  |    CNN     |   CNN
#      | (kcal/mol) | (kcal/mol) | pose score | affinity
# -----+------------+------------+------------+----------
#    1       -8.42      -0.54       0.8712      7.123
MODE1_RE = re.compile(r"^\s*1\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", re.MULTILINE)

def run_gnina_single(cid):
    cmd = [
        "docker", "run", "--pull=never", "--rm", "--gpus", "all",
        "-v", f"{DOCK_DIR}:/data",
        "gnina/gnina:v1.3.3",
        "gnina",
        "-r", "/data/receptor_5Y2O_A.pdb",
        "-l", f"/data/ligands/{cid}.sdf",
        "--autobox_ligand", "/data/autobox_ligand_8N6.pdb",
        "--autobox_add", "4",
        "-o", f"/data/poses/{cid}_docked.sdf",
        "--exhaustiveness", "8",
        "--num_modes", "3",
        "--seed", "42"
    ]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    elapsed = time.time() - t0
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "unknown error").strip().splitlines()[-1][:200]
        return {"status": "failed", "error": err, "elapsed_s": round(elapsed, 2)}
    m = MODE1_RE.search(proc.stdout)
    if not m:
        return {"status": "failed", "error": "parse_mode1_failed", "elapsed_s": round(elapsed, 2)}
    return {
        "status": "ok",
        "error": "",
        "gnina_affinity_kcal": float(m.group(1)),
        "gnina_intramol_kcal": float(m.group(2)),
        "gnina_cnn_pose_score": float(m.group(3)),
        "gnina_cnn_affinity": float(m.group(4)),
        "elapsed_s": round(elapsed, 2),
    }

def main():
    t_all = time.time()
    man = pd.read_csv(MANIFEST_CSV)
    records = []
    total = len(man)
    print(f"Starting GNINA GPU docking for {total} ligands against PDB 5Y2O (Chain A, autobox 8N6)...")

    for i, row in man.iterrows():
        cid = row["chembl_id"]
        smi = row["SMILES"]
        if row["sdf_status"] != "ok":
            records.append({
                "chembl_id": cid, "SMILES": smi,
                "is_control": cid.endswith("_CTRL"),
                "docking_status": "failed", "docking_error": row["sdf_status"],
                "gnina_affinity_kcal": np.nan, "gnina_intramol_kcal": np.nan,
                "gnina_cnn_pose_score": np.nan, "gnina_cnn_affinity": np.nan, "elapsed_s": 0.0
            })
            continue

        res = run_gnina_single(cid)
        rec = {
            "chembl_id": cid, "SMILES": smi,
            "is_control": cid.endswith("_CTRL"),
            "docking_status": res["status"],
            "docking_error": res.get("error", ""),
            "gnina_affinity_kcal": res.get("gnina_affinity_kcal", np.nan),
            "gnina_intramol_kcal": res.get("gnina_intramol_kcal", np.nan),
            "gnina_cnn_pose_score": res.get("gnina_cnn_pose_score", np.nan),
            "gnina_cnn_affinity": res.get("gnina_cnn_affinity", np.nan),
            "elapsed_s": res.get("elapsed_s", 0.0),
        }
        records.append(rec)
        print(f"  [{i+1:2d}/{total}] {cid:18s} | {rec['docking_status']:6s} | Aff={rec['gnina_affinity_kcal']} | CNNscore={rec['gnina_cnn_pose_score']} | CNNaff={rec['gnina_cnn_affinity']} ({rec['elapsed_s']}s)")

        # Save incrementally
        pd.DataFrame(records).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    df_out = pd.DataFrame(records)
    # Sort candidates by CNNaffinity (desc) then Affinity (asc)
    cand_ok = df_out.loc[(~df_out["is_control"]) & (df_out["docking_status"] == "ok")].copy()
    cand_ok = cand_ok.sort_values(by=["gnina_cnn_affinity", "gnina_cnn_pose_score"], ascending=[False, False])
    print(f"\nCompleted {len(df_out)} ligands in {time.time() - t_all:.1f}s (ok={ (df_out['docking_status']=='ok').sum() }).")
    print("\nControls:")
    print(df_out.loc[df_out["is_control"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].to_string(index=False))
    print("\nTop 10 Docked Candidates (by CNNaffinity):")
    print(cand_ok.head(10)[["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].to_string(index=False))

    # Update counts.csv with Stage 7 (Final Top 5 Priority Candidates)
    counts_df = pd.read_csv(COUNTS_CSV)
    counts_df = counts_df.loc[~counts_df["stage"].str.startswith("Stage 7")].copy()
    new_row = pd.DataFrame([{
        "stage": "Stage 7: GNINA GPU Docking Completed (PDB 5Y2O)",
        "count": int(len(cand_ok)),
        "rule": f"GNINA v1.3.3 GPU (--autobox_ligand 8N6, exhaustiveness=8, seed=42) on Top 30 candidates (+2 controls)"
    }])
    counts_df = pd.concat([counts_df, new_row], ignore_index=True)
    counts_df.to_csv(COUNTS_CSV, index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    main()
