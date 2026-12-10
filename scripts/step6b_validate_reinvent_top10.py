import os
import sys
import re
import time
import subprocess
import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from admet_ai import ADMETModel

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
DOCK_DIR = os.path.join(EXP_DIR, "docking")
REINV_DIR = os.path.join(EXP_DIR, "reinvent")
LIG_DIR = os.path.join(DOCK_DIR, "ligands")
OUT_CSV = os.path.join(EXP_DIR, "step6_reinvent_validated_top10.csv")

MODE1_RE = re.compile(r"^\s*1\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", re.MULTILINE)

def smiles_to_3d_sdf(cid, smi, sdf_path):
    mol = Chem.MolFromSmiles(str(smi))
    if mol is None:
        return False, "invalid_smiles"
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    if AllChem.EmbedMolecule(mol, params) != 0:
        if AllChem.EmbedMolecule(mol, randomSeed=42, useRandomCoords=True) != 0:
            return False, "embed_failed"
    try:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
    except Exception:
        pass
    mol.SetProp("_Name", cid)
    w = Chem.SDWriter(sdf_path)
    w.write(mol)
    w.close()
    return True, "ok"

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
        return {"docking_status": "failed", "docking_error": err, "elapsed_s": round(elapsed, 2)}
    m = MODE1_RE.search(proc.stdout)
    if not m:
        return {"docking_status": "failed", "docking_error": "parse_mode1_failed", "elapsed_s": round(elapsed, 2)}
    return {
        "docking_status": "ok",
        "docking_error": "",
        "gnina_affinity_kcal": float(m.group(1)),
        "gnina_cnn_pose_score": float(m.group(3)),
        "gnina_cnn_affinity": float(m.group(4)),
        "elapsed_s": round(elapsed, 2),
    }

def main():
    df_gen = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_generated.csv")).head(10).copy()
    print(f"Validating Top {len(df_gen)} REINVENT4 novel molecules with ADMET-AI + GNINA GPU...")

    # 1. ADMET-AI prediction
    model = ADMETModel()
    preds = model.predict(smiles=df_gen["SMILES"].tolist())
    admet_cols = ["HIA_Hou", "Bioavailability_Ma", "Solubility_AqSolDB", "DILI", "hERG", "AMES", "ClinTox"]
    for col in admet_cols:
        df_gen[col] = preds[col].values

    # Check if passes same strict ADMET safety filter
    df_gen["pass_admet_filter"] = (
        (df_gen["HIA_Hou"] >= 0.9) &
        (df_gen["Bioavailability_Ma"] >= 0.7) &
        (df_gen["Solubility_AqSolDB"] >= -4.0) &
        (df_gen["DILI"] <= 0.2) &
        (df_gen["hERG"] <= 0.2) &
        (df_gen["AMES"] <= 0.2) &
        (df_gen["ClinTox"] <= 0.2)
    )

    # 2. 3D SDF & GNINA GPU docking
    dock_records = []
    for i, row in df_gen.iterrows():
        cid = row["gen_id"]
        smi = row["SMILES"]
        sdf_path = os.path.join(LIG_DIR, f"{cid}.sdf")
        ok, st = smiles_to_3d_sdf(cid, smi, sdf_path)
        if not ok:
            dock_records.append({"docking_status": "failed", "docking_error": st, "gnina_affinity_kcal": np.nan, "gnina_cnn_pose_score": np.nan, "gnina_cnn_affinity": np.nan, "elapsed_s": 0.0})
            continue
        res = run_gnina_single(cid)
        dock_records.append(res)
        print(f"  [{i+1:2d}/10] {cid} | ADMET_pass={row['pass_admet_filter']} | DILI={row['DILI']:.3f} | Aff={res.get('gnina_affinity_kcal')} | CNNscore={res.get('gnina_cnn_pose_score')} | CNNaff={res.get('gnina_cnn_affinity')}")

    df_dock = pd.DataFrame(dock_records)
    df_out = pd.concat([df_gen.reset_index(drop=True), df_dock.reset_index(drop=True)], axis=1)
    df_out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nSaved {OUT_CSV} ({len(df_out)} rows)")

if __name__ == "__main__":
    main()
