import os
import sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem
from rdkit.Chem import Draw

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
FIG_DIR = os.path.join(EXP_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300

def make_fig1_funnel():
    counts = pd.read_csv(os.path.join(EXP_DIR, "counts.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    n_final5 = int(final_df["pass_docking_filter"].sum())

    labels = [
        "Stage 0: ChEMBL Raw",
        "Stage 1: Valid ADMET",
        "Stage 2: Ro5 + QED",
        "Stage 3: Oral + Sol",
        "Stage 4: Low Toxicity",
        "Stage 5: Scaffold Top-2",
        "Stage 6: Consensus Top-30",
        "Stage 7: GNINA Docked",
        "Final: Priority Hits"
    ]
    vals = list(counts["count"].astype(int).values) + [n_final5]

    fig, ax = plt.subplots(figsize=(9, 5))
    y_pos = np.arange(len(labels))
    colors = ["#4C72B0", "#4C72B0", "#55A868", "#55A868", "#C44E52", "#8172B3", "#CCB974", "#64B5CD", "#DD8452"]
    bars = ax.barh(y_pos, vals, color=colors, edgecolor="black", linewidth=0.6)
    ax.set_xscale("log")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Compounds (Log Scale)", fontsize=10, fontweight="bold")
    ax.set_title("Virtual Screening Funnel: ChEMBL to PPARG Priority Candidates", fontsize=11, fontweight="bold")
    ax.set_xlim(1, 2e7)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for bar, v in zip(bars, vals):
        ax.text(v * 1.18, bar.get_y() + bar.get_height() / 2, f"{v:,}", va="center", ha="left", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig1_screening_funnel.png")
    plt.savefig(out, dpi=300)
    plt.close()
    print(f"Saved {out}")

def make_fig2_consensus():
    df = pd.read_csv(os.path.join(EXP_DIR, "step4_merged_927.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    final5_ids = set(final_df.loc[final_df["pass_docking_filter"], "chembl_id"])

    df["gnn_median_pct"] = df[["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank"]].median(axis=1)

    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    m_other = ~df["selected_for_docking"]
    m_top30 = df["selected_for_docking"] & (~df["chembl_id"].isin(final5_ids))
    m_final5 = df["chembl_id"].isin(final5_ids)

    ax.scatter(df.loc[m_other, "gnn_median_pct"], df.loc[m_other, "molformer_cos_max_ctrl"],
               c="#B0BEC5", s=16, alpha=0.55, label=f"Other Scaffold Reps (n={m_other.sum()})")
    ax.scatter(df.loc[m_top30, "gnn_median_pct"], df.loc[m_top30, "molformer_cos_max_ctrl"],
               c="#1E88E5", s=45, alpha=0.85, edgecolors="black", linewidths=0.5, label=f"Consensus Top 30 (n={m_top30.sum()})")
    ax.scatter(df.loc[m_final5, "gnn_median_pct"], df.loc[m_final5, "molformer_cos_max_ctrl"],
               c="#E53935", s=95, marker="*", edgecolors="black", linewidths=0.6, zorder=5, label=f"Final Priority 5 (n={m_final5.sum()})")

    for _, r in df.loc[m_final5].iterrows():
        ax.annotate(r["chembl_id"], (r["gnn_median_pct"], r["molformer_cos_max_ctrl"]),
                    xytext=(5, 4), textcoords="offset points", fontsize=7.5, fontweight="bold", color="#B71C1C")

    ax.axvline(0.70, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.set_xlabel("Tox21 GNN (GCN/GAT/AttentiveFP) Median Percentile Rank", fontsize=9.5, fontweight="bold")
    ax.set_ylabel("IBM MoLFormer-XL Cosine Similarity (Max vs Controls)", fontsize=9.5, fontweight="bold")
    ax.set_title("Multi-Model Consensus Selection (927 Scaffold Representatives)", fontsize=11, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    ax.grid(True, linestyle=":", alpha=0.4)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig2_multimodel_consensus.png")
    plt.savefig(out, dpi=300)
    plt.close()
    print(f"Saved {out}")

def make_fig3_docking():
    gnina = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    reinv = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_validated_top10.csv"))

    ctrl = gnina.loc[gnina["is_control"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    ctrl["group"] = "Control"

    f5 = final_df.loc[final_df["pass_docking_filter"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    f5["group"] = "ChEMBL Final 5"

    r3 = reinv.loc[reinv["gen_id"].isin(["REINV_011", "REINV_009", "REINV_001"]), ["gen_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].rename(columns={"gen_id": "chembl_id"}).copy()
    r3["group"] = "REINVENT4 Top 3"

    plot_df = pd.concat([ctrl, f5, r3], ignore_index=True)
    color_map = {"Control": "#546E7A", "ChEMBL Final 5": "#1E88E5", "REINVENT4 Top 3": "#43A047"}
    colors = [color_map[g] for g in plot_df["group"]]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    x = np.arange(len(plot_df))

    # Left: Vina Affinity (more negative is stronger)
    axes[0].bar(x, -plot_df["gnina_affinity_kcal"], color=colors, edgecolor="black", linewidth=0.5)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(plot_df["chembl_id"], rotation=40, ha="right", fontsize=8)
    axes[0].set_ylabel("-Vina Affinity (kcal/mol, higher = stronger)", fontsize=9, fontweight="bold")
    axes[0].set_title("GNINA Vina Binding Affinity (PDB 5Y2O)", fontsize=10, fontweight="bold")
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    # Right: CNN Pose Score & CNN Affinity
    w = 0.38
    axes[1].bar(x - w/2, plot_df["gnina_cnn_affinity"], width=w, color=colors, alpha=0.9, edgecolor="black", linewidth=0.5, label="CNN Affinity")
    axes[1].bar(x + w/2, plot_df["gnina_cnn_pose_score"] * 10.0, width=w, color=colors, alpha=0.45, hatch="//", edgecolor="black", linewidth=0.5, label="CNN Pose Score (x10)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(plot_df["chembl_id"], rotation=40, ha="right", fontsize=8)
    axes[1].set_ylabel("CNN Score Metric", fontsize=9, fontweight="bold")
    axes[1].set_title("GNINA 3D CNN Affinity & Pose Score", fontsize=10, fontweight="bold")
    axes[1].legend(fontsize=8)
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    from matplotlib.patches import Patch
    handles = [Patch(facecolor=v, edgecolor="black", label=k) for k, v in color_map.items()]
    fig.legend(handles=handles, loc="upper center", ncol=3, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 1.0))

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out = os.path.join(FIG_DIR, "fig3_gnina_docking_comparison.png")
    plt.savefig(out, dpi=300)
    plt.close()
    print(f"Saved {out}")

def make_fig4_structures():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    reinv = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_validated_top10.csv"))

    items = [
        ("PIOGLITAZONE (Ctrl)\nAff:-7.62 | CNN:0.95", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1")
    ]
    for _, r in final_df.loc[final_df["pass_docking_filter"]].iterrows():
        lbl = f"{r['chembl_id']}\nAff:{r['gnina_affinity_kcal']:.2f} | CNN:{r['gnina_cnn_pose_score']:.2f} | DILI:{r['DILI']:.2f}"
        items.append((lbl, r["SMILES"]))

    for gid in ["REINV_011", "REINV_009"]:
        r = reinv.loc[reinv["gen_id"] == gid].iloc[0]
        lbl = f"{gid} (REINVENT4)\nAff:{r['gnina_affinity_kcal']:.2f} | CNN:{r['gnina_cnn_pose_score']:.2f} | DILI:{r['DILI']:.2f}"
        items.append((lbl, r["SMILES"]))

    mols = [Chem.MolFromSmiles(s) for _, s in items]
    legends = [l for l, _ in items]
    img = Draw.MolsToGridImage(mols, molsPerRow=4, subImgSize=(320, 260), legends=legends)
    out = os.path.join(FIG_DIR, "fig4_final_structures.png")
    img.save(out)
    print(f"Saved {out}")

def make_fig5_admet_profile():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5 = final_df.loc[final_df["pass_docking_filter"]].copy()
    metrics = ["QED", "HIA_Hou", "Bioavailability_Ma", "DILI", "hERG", "AMES", "ClinTox"]
    labels = ["QED\n(↑)", "HIA\n(↑)", "Bioavail\n(↑)", "DILI\n(↓)", "hERG\n(↓)", "AMES\n(↓)", "ClinTox\n(↓)"]

    x = np.arange(len(metrics))
    w = 0.15
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    palette = ["#1E88E5", "#E53935", "#43A047", "#FB8C00", "#8E24AA"]
    for idx, (_, r) in enumerate(f5.iterrows()):
        vals = [float(r[m]) for m in metrics]
        ax.bar(x + (idx - 2) * w, vals, width=w, color=palette[idx % len(palette)], edgecolor="black", linewidth=0.4, label=r["chembl_id"])

    ax.axhline(0.2, color="#D32F2F", linestyle="--", linewidth=1.0, alpha=0.8, label="Toxicity Cutoff (<=0.2)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_ylabel("Predicted Probability / Score", fontsize=9.5, fontweight="bold")
    ax.set_title("ADMET-AI Profile of Final 5 Priority Candidates (High Absorption & Low Toxicity)", fontsize=10.5, fontweight="bold")
    ax.set_ylim(0, 1.12)
    ax.legend(ncol=3, fontsize=8, loc="upper right", frameon=True)
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig5_admet_safety_profile.png")
    plt.savefig(out, dpi=300)
    plt.close()
    print(f"Saved {out}")

def make_fig6_reinvent_tradeoff():
    reinv = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"))
    fail_sum = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_failure_summary.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    parent = final_df.loc[final_df["chembl_id"] == "CHEMBL5314241"].iloc[0]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4))

    # Left: Failure count per ADMET endpoint
    axes[0].barh(fail_sum["endpoint"], fail_sum["failed_count_out_of_10"], color="#EF5350", edgecolor="black", linewidth=0.5)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0, 11.5)
    axes[0].set_xlabel("Failed Molecules (out of 10)", fontsize=9, fontweight="bold")
    axes[0].set_title("REINVENT4 Top 10: ADMET Failure Breakdown", fontsize=10, fontweight="bold")
    for i, v in enumerate(fail_sum["failed_count_out_of_10"]):
        axes[0].text(v + 0.2, i, f"{v}/10", va="center", fontsize=8.5, fontweight="bold")
    axes[0].grid(axis="x", linestyle="--", alpha=0.4)

    # Right: Docking Affinity vs hERG trade-off (excluding outlier REINV_044 with Aff=+15.25 for clarity)
    sub = reinv.loc[reinv["gnina_affinity_kcal"] < 0].copy()
    axes[1].scatter(-sub["gnina_affinity_kcal"], sub["hERG"], c="#43A047", s=55, edgecolors="black", linewidths=0.6, label="REINVENT4 Generated (n=9, Aff<0)")
    axes[1].scatter([-parent["gnina_affinity_kcal"]], [parent["hERG"]], c="#1E88E5", s=110, marker="*", edgecolors="black", linewidths=0.7, zorder=5, label="Parent: CHEMBL5314241")
    axes[1].axhline(0.2, color="#D32F2F", linestyle="--", linewidth=1.0, label="hERG Cutoff (<=0.2)")

    for _, r in sub.iterrows():
        if r["gen_id"] in ("REINV_011", "REINV_009", "REINV_001"):
            axes[1].annotate(r["gen_id"], (-r["gnina_affinity_kcal"], r["hERG"]), xytext=(4, 4), textcoords="offset points", fontsize=8, fontweight="bold")

    axes[1].set_xlabel("-Vina Affinity (kcal/mol, higher = stronger)", fontsize=9, fontweight="bold")
    axes[1].set_ylabel("Predicted hERG Toxicity Probability (lower = safer)", fontsize=9, fontweight="bold")
    axes[1].set_title("Docking Improvement vs. hERG Trade-off", fontsize=10, fontweight="bold")
    axes[1].legend(fontsize=7.8, loc="upper left", frameon=True)
    axes[1].grid(True, linestyle=":", alpha=0.4)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig6_reinvent_tradeoff.png")
    plt.savefig(out, dpi=300)
    plt.close()
    print(f"Saved {out}")

def main():
    make_fig1_funnel()
    make_fig2_consensus()
    make_fig3_docking()
    make_fig4_structures()
    make_fig5_admet_profile()
    make_fig6_reinvent_tradeoff()
    print("All 6 figures generated successfully.")

if __name__ == "__main__":
    main()
