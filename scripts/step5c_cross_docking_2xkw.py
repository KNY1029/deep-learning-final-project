import os
import sys
import re
import time
import urllib.request
import subprocess
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
PDB_DIR = os.path.join(EXP_DIR, "pdb")
DOCK_DIR = os.path.join(EXP_DIR, "docking")
OUT_CSV = os.path.join(EXP_DIR, "step5_cross_docking_2xkw.csv")

MODE1_RE = re.compile(r"^\s*1\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", re.MULTILINE)

def prepare_2xkw():
    pdb_path = os.path.join(PDB_DIR, "2XKW.pdb")
    if not os.path.exists(pdb_path):
        print("Downloading RCSB PDB 2XKW (2.02 A, Human WT PPARG + Pioglitazone)...")
        urllib.request.urlretrieve("https://files.rcsb.org/download/2XKW.pdb", pdb_path)

    rec_lines, lig_lines = [], []
    with open(pdb_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("ATOM") and line[21] == "A" and line[16] in (" ", "A"):
                rec_lines.append(line)
            elif line.startswith("HETATM") and line[21] == "A" and line[17:20].strip() == "P1B" and line[16] in (" ", "A"):
                lig_lines.append(line)

    rec_path = os.path.join(DOCK_DIR, "receptor_2XKW_A.pdb")
    box_path = os.path.join(DOCK_DIR, "autobox_ligand_2XKW_P1B.pdb")
    with open(rec_path, "w", encoding="utf-8") as f:
        f.writelines(rec_lines); f.write("END\n")
    with open(box_path, "w", encoding="utf-8") as f:
        f.writelines(lig_lines); f.write("END\n")
    print(f"Prepared 2XKW receptor ({len(rec_lines)} atoms) & autobox P1B ({len(lig_lines)} atoms)")

def run_gnina_2xkw(cid):
    cmd = [
        "docker", "run", "--pull=never", "--rm", "--gpus", "all",
        "-v", f"{DOCK_DIR}:/data",
        "gnina/gnina:v1.3.3",
        "gnina",
        "-r", "/data/receptor_2XKW_A.pdb",
        "-l", f"/data/ligands/{cid}.sdf",
        "--autobox_ligand", "/data/autobox_ligand_2XKW_P1B.pdb",
        "--autobox_add", "4",
        "-o", f"/data/poses/{cid}_2XKW_docked.sdf",
        "--exhaustiveness", "8",
        "--num_modes", "3",
        "--seed", "42"
    ]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    elapsed = time.time() - t0
    if proc.returncode != 0:
        return {"status_2xkw": "failed", "elapsed_s": round(elapsed, 2)}
    m = MODE1_RE.search(proc.stdout)
    if not m:
        return {"status_2xkw": "failed", "elapsed_s": round(elapsed, 2)}
    return {
        "status_2xkw": "ok",
        "aff_2xkw_kcal": float(m.group(1)),
        "cnn_score_2xkw": float(m.group(3)),
        "cnn_aff_2xkw": float(m.group(4)),
        "elapsed_s": round(elapsed, 2),
    }

def main():
    prepare_2xkw()
    f5 = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5_ids = list(f5.loc[f5["pass_docking_filter"], "chembl_id"])
    targets = ["PIOGLITAZONE_CTRL", "ROSIGLITAZONE_CTRL"] + f5_ids

    rows = []
    for cid in targets:
        res = run_gnina_2xkw(cid)
        res["chembl_id"] = cid
        rows.append(res)
        print(f"  2XKW | {cid:18s} | Aff={res.get('aff_2xkw_kcal')} | CNNscore={res.get('cnn_score_2xkw')} | CNNaff={res.get('cnn_aff_2xkw')} ({res.get('elapsed_s')}s)")

    out_df = pd.DataFrame(rows)[["chembl_id", "status_2xkw", "aff_2xkw_kcal", "cnn_score_2xkw", "cnn_aff_2xkw", "elapsed_s"]]
    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"Saved {OUT_CSV}")

if __name__ == "__main__":
    main()
