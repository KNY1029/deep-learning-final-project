import os
import sys
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
PDB_IN = os.path.join(EXP_DIR, "pdb", "5Y2O.pdb")
TOP30_CSV = os.path.join(EXP_DIR, "step4_consensus_top30.csv")

DOCK_DIR = os.path.join(EXP_DIR, "docking")
LIG_DIR = os.path.join(DOCK_DIR, "ligands")
OUT_DIR = os.path.join(DOCK_DIR, "poses")
os.makedirs(LIG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

RECEPTOR_PDB = os.path.join(DOCK_DIR, "receptor_5Y2O_A.pdb")
AUTOBOX_PDB = os.path.join(DOCK_DIR, "autobox_ligand_8N6.pdb")

CONTROLS = [
    ("PIOGLITAZONE_CTRL", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1"),
    ("ROSIGLITAZONE_CTRL", "CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1"),
]

def prepare_receptor_and_autobox():
    rec_lines = []
    lig_lines = []
    with open(PDB_IN, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("ATOM") and line[21] == "A":
                # keep alternate location ' ' or 'A'
                if line[16] in (" ", "A"):
                    rec_lines.append(line)
            elif line.startswith("HETATM") and line[21] == "A" and line[17:20].strip() == "8N6":
                if line[16] in (" ", "A"):
                    lig_lines.append(line)

    with open(RECEPTOR_PDB, "w", encoding="utf-8") as f:
        f.writelines(rec_lines)
        f.write("END\n")
    with open(AUTOBOX_PDB, "w", encoding="utf-8") as f:
        f.writelines(lig_lines)
        f.write("END\n")
    print(f"Saved receptor ({len(rec_lines)} atoms) -> {RECEPTOR_PDB}")
    print(f"Saved autobox ligand 8N6 ({len(lig_lines)} atoms) -> {AUTOBOX_PDB}")

def smiles_to_3d_sdf(cid, smi, sdf_path):
    mol = Chem.MolFromSmiles(str(smi))
    if mol is None:
        return False, "invalid_smiles"
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    res = AllChem.EmbedMolecule(mol, params)
    if res != 0:
        res = AllChem.EmbedMolecule(mol, randomSeed=42, useRandomCoords=True)
        if res != 0:
            return False, "embed_failed"
    try:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
    except Exception:
        try:
            AllChem.UFFOptimizeMolecule(mol, maxIters=500)
        except Exception:
            pass
    mol.SetProp("_Name", cid)
    w = Chem.SDWriter(sdf_path)
    w.write(mol)
    w.close()
    return True, "ok"

def main():
    prepare_receptor_and_autobox()
    df = pd.read_csv(TOP30_CSV)
    items = list(CONTROLS) + list(zip(df["chembl_id"], df["SMILES"]))
    manifest = []
    ok_cnt = 0
    for cid, smi in items:
        sdf_path = os.path.join(LIG_DIR, f"{cid}.sdf")
        ok, status = smiles_to_3d_sdf(cid, smi, sdf_path)
        if ok:
            ok_cnt += 1
        manifest.append({"chembl_id": cid, "SMILES": smi, "sdf_status": status, "sdf_file": f"ligands/{cid}.sdf"})

    man_df = pd.DataFrame(manifest)
    man_df.to_csv(os.path.join(DOCK_DIR, "ligand_manifest.csv"), index=False, encoding="utf-8-sig")
    print(f"Prepared 3D SDF ligands: {ok_cnt}/{len(items)} succeeded.")

if __name__ == "__main__":
    main()
