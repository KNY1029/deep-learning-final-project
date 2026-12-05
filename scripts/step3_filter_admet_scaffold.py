import glob
import os
import sys
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

sys.stdout.reconfigure(encoding="utf-8")

CHUNKS_DIR = r"D:\dee-lerning\chembl_37_id_smiles\admet_results\chunks"
OUT_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
os.makedirs(OUT_DIR, exist_ok=True)

# Filter thresholds (Type 2 Diabetes oral PPARG candidate criteria)
USE_COLS = [
    "chembl_id", "SMILES", "status", "error",
    "molecular_weight", "logP", "hydrogen_bond_acceptors", "hydrogen_bond_donors",
    "Lipinski", "QED",
    "HIA_Hou", "Bioavailability_Ma", "Solubility_AqSolDB",
    "DILI", "hERG", "AMES", "ClinTox", "BBB_Martins"
]

def get_murcko_scaffold(smi):
    try:
        mol = Chem.MolFromSmiles(str(smi))
        if mol is None:
            return None
        scaf = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
        return scaf if scaf else "ACYCLIC"
    except Exception:
        return None

def main():
    files = sorted(glob.glob(os.path.join(CHUNKS_DIR, "chunk_*.csv")))
    if not files:
        print(f"ERROR: No chunk files found in {CHUNKS_DIR}")
        sys.exit(1)

    print(f"Scanning {len(files)} ADMET-AI chunk files...")

    total_rows = 0
    ok_rows = 0
    s2_rows = 0
    s3_rows = 0
    s4_rows = 0

    failed_list = []
    passed_list = []

    for i, fpath in enumerate(files):
        df = pd.read_csv(fpath, usecols=lambda c: c.lstrip("\ufeff") in USE_COLS, encoding="utf-8-sig", low_memory=False)
        # Normalize BOM if any
        df.columns = [c.lstrip("\ufeff") for c in df.columns]
        total_rows += len(df)

        # Stage 1: status == ok
        m_ok = df["status"].astype(str).str.lower() == "ok"
        if (~m_ok).any():
            failed_list.append(df.loc[~m_ok, ["chembl_id", "SMILES", "status", "error"]].copy())
        df_ok = df.loc[m_ok].copy()
        ok_rows += len(df_ok)

        # Stage 2: Lipinski == 4, 200 <= MW <= 500, QED >= 0.6
        m_s2 = (
            (df_ok["Lipinski"] >= 4.0) &
            (df_ok["molecular_weight"] >= 200.0) &
            (df_ok["molecular_weight"] <= 500.0) &
            (df_ok["QED"] >= 0.6)
        )
        df_s2 = df_ok.loc[m_s2]
        s2_rows += len(df_s2)

        # Stage 3: Oral absorption & solubility
        m_s3 = (
            (df_s2["HIA_Hou"] >= 0.9) &
            (df_s2["Bioavailability_Ma"] >= 0.7) &
            (df_s2["Solubility_AqSolDB"] >= -4.0)
        )
        df_s3 = df_s2.loc[m_s3]
        s3_rows += len(df_s3)

        # Stage 4: Toxicity avoidance (DILI, hERG, AMES, ClinTox <= 0.2)
        m_s4 = (
            (df_s3["DILI"] <= 0.2) &
            (df_s3["hERG"] <= 0.2) &
            (df_s3["AMES"] <= 0.2) &
            (df_s3["ClinTox"] <= 0.2)
        )
        df_s4 = df_s3.loc[m_s4].copy()
        s4_rows += len(df_s4)

        if len(df_s4) > 0:
            passed_list.append(df_s4)

        if (i + 1) % 100 == 0 or (i + 1) == len(files):
            print(f"  [{i+1:3d}/{len(files)}] total={total_rows:,} | s2={s2_rows:,} | s3={s3_rows:,} | s4={s4_rows:,}")

    # Save failed rows
    if failed_list:
        df_failed = pd.concat(failed_list, ignore_index=True)
    else:
        df_failed = pd.DataFrame(columns=["chembl_id", "SMILES", "status", "error"])
    df_failed.to_csv(os.path.join(OUT_DIR, "failed_admet_rows.csv"), index=False, encoding="utf-8-sig")

    if not passed_list:
        print("WARNING: 0 molecules passed Stage 4!")
        sys.exit(0)

    df_passed = pd.concat(passed_list, ignore_index=True)
    # Deduplicate by chembl_id and SMILES just in case
    before_dedup = len(df_passed)
    df_passed = df_passed.drop_duplicates(subset=["chembl_id"]).drop_duplicates(subset=["SMILES"]).reset_index(drop=True)
    after_dedup = len(df_passed)
    print(f"Stage 4 passed: {before_dedup:,} -> after deduplication: {after_dedup:,}")

    # Stage 5: Bemis-Murcko Scaffold extraction & top-2 per scaffold by QED (tie-break: chembl_id)
    print("Extracting Bemis-Murcko scaffolds with RDKit...")
    df_passed["scaffold"] = [get_murcko_scaffold(s) for s in df_passed["SMILES"]]
    df_passed = df_passed.dropna(subset=["scaffold"]).reset_index(drop=True)

    df_passed = df_passed.sort_values(by=["scaffold", "QED", "chembl_id"], ascending=[True, False, True]).reset_index(drop=True)
    df_passed["rank_in_scaffold"] = df_passed.groupby("scaffold").cumcount() + 1
    df_passed["selected_representative"] = df_passed["rank_in_scaffold"] <= 2
    df_passed["audit_reason"] = df_passed["selected_representative"].map(
        lambda x: "selected_top2_in_scaffold" if x else "excluded_scaffold_redundancy"
    )

    n_scaffolds = df_passed["scaffold"].nunique()
    df_reps = df_passed.loc[df_passed["selected_representative"]].copy().reset_index(drop=True)
    n_reps = len(df_reps)
    print(f"Unique scaffolds: {n_scaffolds:,} | Selected representatives (top-2/scaffold): {n_reps:,}")

    # Save outputs
    df_passed.to_csv(os.path.join(OUT_DIR, "step3_admet_passed.csv"), index=False, encoding="utf-8-sig")
    df_passed[["chembl_id", "SMILES", "QED", "scaffold", "rank_in_scaffold", "selected_representative", "audit_reason"]].to_csv(
        os.path.join(OUT_DIR, "audit.csv"), index=False, encoding="utf-8-sig"
    )
    df_reps.to_csv(os.path.join(OUT_DIR, "step3_scaffold_representatives.csv"), index=False, encoding="utf-8-sig")

    # Save counts.csv
    counts_df = pd.DataFrame([
        {"stage": "Stage 0: ChEMBL ADMET-AI Raw", "count": total_rows, "rule": "580 chunks from D:\\dee-lerning\\chembl_37_id_smiles\\admet_results\\chunks"},
        {"stage": "Stage 1: Valid ADMET-AI (status=ok)", "count": ok_rows, "rule": f"status == 'ok' (failed={len(df_failed)} recorded in failed_admet_rows.csv)"},
        {"stage": "Stage 2: Ro5 + MW + QED", "count": s2_rows, "rule": "Lipinski==4, 200<=MW<=500, QED>=0.6"},
        {"stage": "Stage 3: Oral Absorption & Solubility", "count": s3_rows, "rule": "HIA_Hou>=0.9, Bioavailability_Ma>=0.7, Solubility_AqSolDB>=-4.0"},
        {"stage": "Stage 4: Low Toxicity (DILI/hERG/AMES/ClinTox)", "count": after_dedup, "rule": "DILI<=0.2, hERG<=0.2, AMES<=0.2, ClinTox<=0.2 (deduplicated)"},
        {"stage": "Stage 5: Bemis-Murcko Scaffold Representatives", "count": n_reps, "rule": f"Top 2 per scaffold by QED ({n_scaffolds} unique scaffolds)"},
    ])
    counts_df.to_csv(os.path.join(OUT_DIR, "counts.csv"), index=False, encoding="utf-8-sig")
    print("\n=== SUMMARY COUNTS ===")
    print(counts_df.to_string(index=False))

if __name__ == "__main__":
    main()
