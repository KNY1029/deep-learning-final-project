import os
import sys
import subprocess
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, QED

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
REINV_DIR = os.path.join(EXP_DIR, "reinvent")
os.makedirs(REINV_DIR, exist_ok=True)

PRIOR_FILE = "D:/dee-lerning/REINVENT4_PubChem_Prior_Bundle/pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior"
REINVENT_EXE = r"C:\Users\DS\miniforge3\envs\reinvent4\Scripts\reinvent.exe"

def main():
    df_top = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    seeds = df_top.loc[df_top["pass_docking_filter"]].head(3)[["chembl_id", "SMILES"]].copy()
    print("Seed molecules for REINVENT4 Mol2Mol:")
    print(seeds.to_string(index=False))

    seeds_smi_path = os.path.join(REINV_DIR, "seeds.smi")
    with open(seeds_smi_path, "w", encoding="utf-8") as f:
        for _, r in seeds.iterrows():
            f.write(f"{r['SMILES']}\n")

    raw_out = os.path.join(REINV_DIR, "mol2mol_raw_output.csv").replace("\\", "/")
    toml_path = os.path.join(REINV_DIR, "mol2mol_pparg.toml")
    toml_content = f"""run_type = "sampling"
device = "cpu"

[parameters]
model_file = "{PRIOR_FILE}"
smiles_file = "{seeds_smi_path.replace(chr(92), '/')}"
sample_strategy = "multinomial"
temperature = 1.0
output_file = "{raw_out}"
num_smiles = 20
unique_molecules = true
randomize_smiles = true
"""
    with open(toml_path, "w", encoding="utf-8") as f:
        f.write(toml_content)

    print("\nRunning REINVENT4 Mol2Mol sampling...")
    proc = subprocess.run([REINVENT_EXE, toml_path], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if proc.returncode != 0:
        print("REINVENT4 stderr:", proc.stderr[-1000:])
        sys.exit(1)

    df_raw = pd.read_csv(os.path.join(REINV_DIR, "mol2mol_raw_output.csv"))
    print(f"Raw generated rows: {len(df_raw)}")

    seed_canon = set()
    seed_map = {}
    for _, r in seeds.iterrows():
        m = Chem.MolFromSmiles(str(r["SMILES"]))
        if m:
            cs = Chem.MolToSmiles(m, canonical=True)
            seed_canon.add(cs)
            seed_map[cs] = r["chembl_id"]

    records = []
    seen_canon = set()
    gen_idx = 0
    for _, row in df_raw.iterrows():
        smi = str(row.get("SMILES", ""))
        in_smi = str(row.get("Input_SMILES", ""))
        nll = row.get("NLL", None)
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            continue
        cs = Chem.MolToSmiles(mol, canonical=True)
        # Skip if identical to seed or duplicate
        if cs in seed_canon or cs in seen_canon:
            continue
        seen_canon.add(cs)
        gen_idx += 1

        in_mol = Chem.MolFromSmiles(in_smi)
        in_cs = Chem.MolToSmiles(in_mol, canonical=True) if in_mol else ""
        parent_id = seed_map.get(in_cs, "UNKNOWN")

        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        hbd = Descriptors.NumHDonors(mol)
        hba = Descriptors.NumHAcceptors(mol)
        qed_val = QED.qed(mol)
        ro5_pass = (mw <= 500) and (logp <= 5) and (hbd <= 5) and (hba <= 10)

        records.append({
            "gen_id": f"REINV_{gen_idx:03d}",
            "parent_chembl_id": parent_id,
            "SMILES": cs,
            "NLL": nll,
            "MW": round(mw, 2),
            "LogP": round(logp, 3),
            "HBD": hbd,
            "HBA": hba,
            "QED": round(qed_val, 4),
            "ro5_pass": ro5_pass
        })

    df_gen = pd.DataFrame(records).sort_values(by=["ro5_pass", "QED"], ascending=[False, False]).reset_index(drop=True)
    out_csv = os.path.join(EXP_DIR, "step6_reinvent_generated.csv")
    df_gen.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"Saved {len(df_gen)} novel valid generated molecules (Ro5 pass: {df_gen['ro5_pass'].sum()}) -> {out_csv}")
    print("\nTop 8 Novel Generated Molecules:")
    print(df_gen.head(8)[["gen_id", "parent_chembl_id", "MW", "LogP", "QED", "ro5_pass"]].to_string(index=False))

if __name__ == "__main__":
    main()
