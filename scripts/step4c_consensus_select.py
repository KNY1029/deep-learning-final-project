import os
import sys
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
S3_CSV = os.path.join(EXP_DIR, "step3_scaffold_representatives.csv")
GNN_CSV = os.path.join(EXP_DIR, "step4_tox21_gnn_scores.csv")
MF_CSV = os.path.join(EXP_DIR, "step4_molformer_scores.csv")
COUNTS_CSV = os.path.join(EXP_DIR, "counts.csv")

def main():
    df_s3 = pd.read_csv(S3_CSV)
    df_gnn = pd.read_csv(GNN_CSV)
    df_mf = pd.read_csv(MF_CSV)

    # Filter out controls for candidate merging (controls kept separately)
    gnn_cand = df_gnn.loc[~df_gnn["is_control"]].drop(columns=["SMILES", "is_control"])
    mf_cand = df_mf.loc[~df_mf["is_control"]].drop(columns=["SMILES", "is_control"])

    df = df_s3.merge(gnn_cand, on="chembl_id", how="inner").merge(mf_cand, on="chembl_id", how="inner")
    assert len(df) == len(df_s3), f"Row mismatch: {len(df)} vs {len(df_s3)}"

    # Multi-model consensus rule (no raw score summing! Use per-model percentile thresholds)
    rank_cols = ["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank", "molformer_pct_rank"]
    df["models_in_top30pct"] = (df[rank_cols] >= 0.70).sum(axis=1)
    df["min_pct_rank"] = df[rank_cols].min(axis=1)
    df["median_pct_rank"] = df[rank_cols].median(axis=1)

    # Sort by: number of models in top 30% (desc), then worst-case min_pct_rank (desc), then median_pct_rank (desc), then chembl_id
    df = df.sort_values(
        by=["models_in_top30pct", "min_pct_rank", "median_pct_rank", "chembl_id"],
        ascending=[False, False, False, True]
    ).reset_index(drop=True)
    df["consensus_rank"] = np.arange(1, len(df) + 1)
    df["selected_for_docking"] = df["consensus_rank"] <= 30

    out_all = os.path.join(EXP_DIR, "step4_merged_927.csv")
    out_top30 = os.path.join(EXP_DIR, "step4_consensus_top30.csv")
    df.to_csv(out_all, index=False, encoding="utf-8-sig")
    df_top30 = df.loc[df["selected_for_docking"]].copy()
    df_top30.to_csv(out_top30, index=False, encoding="utf-8-sig")

    # Update counts.csv (idempotent: remove existing Stage 6 if re-run)
    counts_df = pd.read_csv(COUNTS_CSV)
    counts_df = counts_df.loc[~counts_df["stage"].str.startswith("Stage 6")].copy()
    new_row = pd.DataFrame([{
        "stage": "Stage 6: Multi-Model Consensus Top 30 (for GNINA)",
        "count": len(df_top30),
        "rule": "Consensus across Tox21 GNN (GCN/GAT/AttentiveFP) + IBM MoLFormer-XL percentile ranks (no raw score summing)"
    }])
    counts_df = pd.concat([counts_df, new_row], ignore_index=True)
    counts_df.to_csv(COUNTS_CSV, index=False, encoding="utf-8-sig")

    print(f"Merged {len(df)} candidates -> Selected Top {len(df_top30)} for GNINA 3D docking.")
    print(f"  Candidates in top 30% on ALL 4 models: {(df['models_in_top30pct'] == 4).sum()}")
    print(f"  Candidates in top 30% on >=3 models:   {(df['models_in_top30pct'] >= 3).sum()}")
    print("\nTop 10 Consensus Candidates:")
    cols_show = [
        "consensus_rank", "chembl_id", "models_in_top30pct",
        "GCN_pparg_prob", "GAT_pparg_prob", "AttentiveFP_pparg_prob",
        "molformer_cos_max_ctrl", "QED", "DILI", "hERG"
    ]
    print(df_top30.head(10)[cols_show].to_string(index=False))

if __name__ == "__main__":
    main()
