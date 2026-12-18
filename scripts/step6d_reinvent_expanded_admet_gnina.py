import os
import sys
import re
import time
import subprocess
import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import Descriptors, QED, AllChem
from admet_ai import ADMETModel

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
REINV_DIR = os.path.join(EXP_DIR, "reinvent_expanded")
DOCK_DIR = os.path.join(EXP_DIR, "docking")
LIG_DIR = os.path.join(DOCK_DIR, "ligands")
os.makedirs(REINV_DIR, exist_ok=True)
os.makedirs(LIG_DIR, exist_ok=True)

PRIOR_FILE = "D:/dee-lerning/REINVENT4_PubChem_Prior_Bundle/pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior"
REINVENT_EXE = r"C:\Users\DS\miniforge3\envs\reinvent4\Scripts\reinvent.exe"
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
        return {"docking_status": "failed", "docking_error": "docker_err", "elapsed_s": round(elapsed, 2)}
    m = MODE1_RE.search(proc.stdout)
    if not m:
        return {"docking_status": "failed", "docking_error": "parse_failed", "elapsed_s": round(elapsed, 2)}
    return {
        "docking_status": "ok",
        "docking_error": "",
        "gnina_affinity_kcal": float(m.group(1)),
        "gnina_cnn_pose_score": float(m.group(3)),
        "gnina_cnn_affinity": float(m.group(4)),
        "elapsed_s": round(elapsed, 2),
    }

def main():
    df_top = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    seeds = df_top.loc[df_top["pass_docking_filter"], ["chembl_id", "SMILES"]].copy()
    print(f"Using all {len(seeds)} final priority candidates as REINVENT4 seeds.")

    seeds_smi = os.path.join(REINV_DIR, "seeds5.smi")
    with open(seeds_smi, "w", encoding="utf-8") as f:
        for _, r in seeds.iterrows():
            f.write(f"{r['SMILES']}\n")

    raw_out = os.path.join(REINV_DIR, "mol2mol_expanded_raw.csv").replace("\\", "/")
    toml_path = os.path.join(REINV_DIR, "mol2mol_expanded.toml")
    with open(toml_path, "w", encoding="utf-8") as f:
        f.write(f"""run_type = "sampling"
device = "cpu"

[parameters]
model_file = "{PRIOR_FILE}"
smiles_file = "{seeds_smi.replace(chr(92), '/')}"
sample_strategy = "multinomial"
temperature = 1.0
output_file = "{raw_out}"
num_smiles = 60
unique_molecules = true
randomize_smiles = true
""")

    print("Running REINVENT4 Mol2Mol expanded sampling (60 per seed)...")
    proc = subprocess.run([REINVENT_EXE, toml_path], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if proc.returncode != 0:
        print("REINVENT4 error:", proc.stderr[-800:])
        sys.exit(1)

    df_raw = pd.read_csv(os.path.join(REINV_DIR, "mol2mol_expanded_raw.csv"))
    seed_canon, seed_map = set(), {}
    for _, r in seeds.iterrows():
        m = Chem.MolFromSmiles(str(r["SMILES"]))
        if m:
            cs = Chem.MolToSmiles(m, canonical=True)
            seed_canon.add(cs)
            seed_map[cs] = r["chembl_id"]

    records, seen = [], set()
    idx = 0
    for _, row in df_raw.iterrows():
        smi = str(row.get("SMILES", ""))
        in_smi = str(row.get("Input_SMILES", ""))
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            continue
        cs = Chem.MolToSmiles(mol, canonical=True)
        if cs in seed_canon or cs in seen:
            continue
        seen.add(cs)
        idx += 1
        in_mol = Chem.MolFromSmiles(in_smi)
        parent_id = seed_map.get(Chem.MolToSmiles(in_mol, canonical=True) if in_mol else "", "UNKNOWN")
        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        hbd = Descriptors.NumHDonors(mol)
        hba = Descriptors.NumHAcceptors(mol)
        qed_val = QED.qed(mol)
        ro5 = (mw <= 500) and (logp <= 5) and (hbd <= 5) and (hba <= 10)
        records.append({
            "gen_id": f"REINVX_{idx:03d}",
            "parent_chembl_id": parent_id,
            "SMILES": cs,
            "MW": round(mw, 2), "LogP": round(logp, 3), "HBD": hbd, "HBA": hba,
            "QED": round(qed_val, 4), "ro5_pass": ro5
        })

    df_gen = pd.DataFrame(records)
    print(f"Generated {len(df_gen)} unique novel valid molecules (Ro5 pass: {df_gen['ro5_pass'].sum()}). Running ADMET-AI on ALL...")

    model = ADMETModel()
    preds = model.predict(smiles=df_gen["SMILES"].tolist())
    for col in ["HIA_Hou", "Bioavailability_Ma", "Solubility_AqSolDB", "DILI", "hERG", "AMES", "ClinTox"]:
        df_gen[col] = preds[col].values

    df_gen["pass_admet_filter"] = (
        df_gen["ro5_pass"] &
        (df_gen["QED"] >= 0.6) &
        (df_gen["HIA_Hou"] >= 0.9) &
        (df_gen["Bioavailability_Ma"] >= 0.7) &
        (df_gen["Solubility_AqSolDB"] >= -4.0) &
        (df_gen["DILI"] <= 0.2) &
        (df_gen["hERG"] <= 0.2) &
        (df_gen["AMES"] <= 0.2) &
        (df_gen["ClinTox"] <= 0.2)
    )
    out_all = os.path.join(EXP_DIR, "step6_reinvent_expanded_all.csv")
    df_gen.to_csv(out_all, index=False, encoding="utf-8-sig")
    passed = df_gen.loc[df_gen["pass_admet_filter"]].sort_values("QED", ascending=False).copy()
    print(f"ADMET 7-endpoint strict PASS count: {len(passed)} / {len(df_gen)}")

    if len(passed) > 0:
        to_dock = passed.head(10).copy().reset_index(drop=True)
        dock_res = []
        for i, r in to_dock.iterrows():
            cid = r["gen_id"]
            ok, st = smiles_to_3d_sdf(cid, r["SMILES"], os.path.join(LIG_DIR, f"{cid}.sdf"))
            if not ok:
                dock_res.append({"docking_status": "failed", "docking_error": st})
                continue
            res = run_gnina_single(cid)
            dock_res.append(res)
            print(f"  [{i+1}/{len(to_dock)}] {cid} (parent={r['parent_chembl_id']}) | QED={r['QED']:.3f} | DILI={r['DILI']:.3f} | hERG={r['hERG']:.3f} | Aff={res.get('gnina_affinity_kcal')} | CNNscore={res.get('gnina_cnn_pose_score')} | CNNaff={res.get('gnina_cnn_affinity')}")
        df_final = pd.concat([to_dock, pd.DataFrame(dock_res)], axis=1)
        df_final.to_csv(os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv"), index=False, encoding="utf-8-sig")
        print(f"Saved step6_reinvent_admet_passed_docked.csv ({len(df_final)} rows)")

if __name__ == "__main__":
    main()
