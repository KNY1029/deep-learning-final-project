import os
import sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from rdkit import Chem
from rdkit.Chem import Draw

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
FIG_DIR = os.path.join(EXP_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# Okabe-Ito colorblind-safe publication palette
OI = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "orange": "#E69F00",
    "skyblue": "#56B4E9",
    "gray": "#8C8C8C",
    "dark": "#1A1A1A",
}

plt.rcParams.update({
    "axes.unicode_minus": False,
    "figure.dpi": 300,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "font.size": 9,
})

def despine(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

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
    colors = [OI["gray"], OI["gray"], OI["skyblue"], OI["skyblue"], OI["blue"], OI["purple"], OI["orange"], OI["green"], OI["vermilion"]]

    fig, ax = plt.subplots(figsize=(8.2, 4.4), layout="constrained")
    y_pos = np.arange(len(labels))
    bars = ax.barh(y_pos, vals, color=colors, edgecolor="#222222", linewidth=0.5)
    ax.set_xscale("log")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Compounds (Log Scale)", fontweight="bold")
    ax.set_title("Virtual Screening Funnel: ChEMBL to PPARG Priority Candidates", fontweight="bold")
    ax.set_xlim(1, 3e7)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    despine(ax)

    for bar, v in zip(bars, vals):
        ax.text(v * 1.2, bar.get_y() + bar.get_height() / 2, f"{v:,}", va="center", ha="left", fontsize=8.5, fontweight="bold", color=OI["dark"])

    out = os.path.join(FIG_DIR, "fig1_screening_funnel.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()

def make_fig2_consensus():
    df = pd.read_csv(os.path.join(EXP_DIR, "step4_merged_927.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    final5_ids = set(final_df.loc[final_df["pass_docking_filter"], "chembl_id"])
    df["gnn_median_pct"] = df[["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank"]].median(axis=1)

    fig, ax = plt.subplots(figsize=(7.2, 4.8), layout="constrained")
    m_other = ~df["selected_for_docking"]
    m_top30 = df["selected_for_docking"] & (~df["chembl_id"].isin(final5_ids))
    m_final5 = df["chembl_id"].isin(final5_ids)

    ax.scatter(df.loc[m_other, "gnn_median_pct"], df.loc[m_other, "molformer_cos_max_ctrl"],
               c="#BDBDBD", s=16, alpha=0.55, label=f"Other Scaffold Reps (n={m_other.sum()})")
    ax.scatter(df.loc[m_top30, "gnn_median_pct"], df.loc[m_top30, "molformer_cos_max_ctrl"],
               c=OI["blue"], s=45, alpha=0.88, edgecolors="#222222", linewidths=0.4, label=f"Consensus Top 30 (n={m_top30.sum()})")
    ax.scatter(df.loc[m_final5, "gnn_median_pct"], df.loc[m_final5, "molformer_cos_max_ctrl"],
               c=OI["vermilion"], s=110, marker="*", edgecolors="#111111", linewidths=0.5, zorder=5, label=f"Final Priority 5 (n={m_final5.sum()})")

    for _, r in df.loc[m_final5].iterrows():
        ax.annotate(r["chembl_id"], (r["gnn_median_pct"], r["molformer_cos_max_ctrl"]),
                    xytext=(5, 4), textcoords="offset points", fontsize=7.8, fontweight="bold", color=OI["vermilion"])

    ax.axvline(0.70, color="#666666", linestyle="--", linewidth=0.8)
    ax.set_xlabel("Tox21 GNN (GCN/GAT/AttentiveFP) Median Percentile Rank", fontweight="bold")
    ax.set_ylabel("IBM MoLFormer-XL Cosine Similarity (Max vs Controls)", fontweight="bold")
    ax.set_title("Multi-Model Consensus Selection (927 Scaffold Representatives)", fontweight="bold")
    ax.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="white")
    ax.grid(True, linestyle=":", alpha=0.35)
    despine(ax)

    out = os.path.join(FIG_DIR, "fig2_multimodel_consensus.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()

def make_fig3_docking():
    gnina = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))
    cross = pd.read_csv(os.path.join(EXP_DIR, "step5_cross_docking_2xkw.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    reinvx = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv"))

    ctrl = gnina.loc[gnina["is_control"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    ctrl["group"] = "Control"
    f5 = final_df.loc[final_df["pass_docking_filter"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    f5["group"] = "ChEMBL Final 5"
    r3 = reinvx.loc[reinvx["gen_id"].isin(["REINVX_096", "REINVX_173", "REINVX_140"]), ["gen_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].rename(columns={"gen_id": "chembl_id"}).copy()
    r3["group"] = "REINVENT4 (ADMET Pass)"

    # Left: 5Y2O vs 2XKW Cross-Docking (Controls + Final 5)
    cd_df = pd.concat([ctrl, f5], ignore_index=True).merge(cross[["chembl_id", "aff_2xkw_kcal"]], on="chembl_id", how="left")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4), layout="constrained")

    x0 = np.arange(len(cd_df))
    w0 = 0.36
    axes[0].bar(x0 - w0/2, -cd_df["gnina_affinity_kcal"], width=w0, color=OI["blue"], edgecolor="#222222", linewidth=0.5, label="PDB 5Y2O (1.80 Å)")
    axes[0].bar(x0 + w0/2, -cd_df["aff_2xkw_kcal"], width=w0, color=OI["skyblue"], edgecolor="#222222", linewidth=0.5, label="PDB 2XKW (2.02 Å)")
    axes[0].set_xticks(x0)
    axes[0].set_xticklabels(cd_df["chembl_id"], rotation=38, ha="right", fontsize=8)
    axes[0].set_ylabel("-Vina Affinity (kcal/mol, higher = stronger)", fontweight="bold")
    axes[0].set_title("Cross-Docking Consistency: 5Y2O vs. 2XKW", fontweight="bold")
    axes[0].legend(fontsize=8, frameon=True, facecolor="white")
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    despine(axes[0])

    # Right: 5Y2O CNN Affinity & Pose Score (Controls + Final 5 + REINVX Top 3)
    plot_df = pd.concat([ctrl, f5, r3], ignore_index=True)
    color_map = {"Control": OI["gray"], "ChEMBL Final 5": OI["blue"], "REINVENT4 (ADMET Pass)": OI["green"]}
    colors = [color_map[g] for g in plot_df["group"]]
    x1 = np.arange(len(plot_df))
    w1 = 0.38
    axes[1].bar(x1 - w1/2, plot_df["gnina_cnn_affinity"], width=w1, color=colors, alpha=0.92, edgecolor="#222222", linewidth=0.5, label="CNN Affinity")
    axes[1].bar(x1 + w1/2, plot_df["gnina_cnn_pose_score"] * 10.0, width=w1, color=colors, alpha=0.4, hatch="//", edgecolor="#222222", linewidth=0.5, label="CNN Pose Score (x10)")
    axes[1].set_xticks(x1)
    axes[1].set_xticklabels(plot_df["chembl_id"], rotation=38, ha="right", fontsize=8)
    axes[1].set_ylabel("GNINA 3D CNN Score Metric", fontweight="bold")
    axes[1].set_title("5Y2O 3D CNN Scores (Incl. REINVENT4 Hits)", fontweight="bold")
    axes[1].legend(fontsize=8, frameon=True, facecolor="white")
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    despine(axes[1])

    handles = [Patch(facecolor=v, edgecolor="#222222", label=k) for k, v in color_map.items()]
    fig.legend(handles=handles, loc="outside upper center", ncol=3, fontsize=8.5, frameon=False)

    out = os.path.join(FIG_DIR, "fig3_gnina_docking_comparison.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()

def make_fig4_structures():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    reinvx = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv"))

    items = [("PIOGLITAZONE (Ctrl)\nAff:-7.62 | CNN:0.95", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1")]
    for _, r in final_df.loc[final_df["pass_docking_filter"]].iterrows():
        lbl = f"{r['chembl_id']}\nAff:{r['gnina_affinity_kcal']:.2f} | CNN:{r['gnina_cnn_pose_score']:.2f} | DILI:{r['DILI']:.2f}"
        items.append((lbl, r["SMILES"]))
    for gid in ["REINVX_096", "REINVX_173"]:
        r = reinvx.loc[reinvx["gen_id"] == gid].iloc[0]
        lbl = f"{gid} (REINVENT4)\nAff:{r['gnina_affinity_kcal']:.2f} | CNN:{r['gnina_cnn_pose_score']:.2f} | hERG:{r['hERG']:.2f}"
        items.append((lbl, r["SMILES"]))

    mols = [Chem.MolFromSmiles(s) for _, s in items]
    legends = [l for l, _ in items]
    img = Draw.MolsToGridImage(mols, molsPerRow=4, subImgSize=(320, 250), legends=legends)
    img.save(os.path.join(FIG_DIR, "fig4_final_structures.png"))

def make_fig5_admet_profile():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5 = final_df.loc[final_df["pass_docking_filter"]].copy()
    metrics = ["QED", "HIA_Hou", "Bioavailability_Ma", "DILI", "hERG", "AMES", "ClinTox"]
    labels = ["QED\n(↑)", "HIA\n(↑)", "Bioavail\n(↑)", "DILI\n(↓)", "hERG\n(↓)", "AMES\n(↓)", "ClinTox\n(↓)"]

    x = np.arange(len(metrics))
    w = 0.15
    fig, ax = plt.subplots(figsize=(8.8, 4.2), layout="constrained")
    palette = [OI["blue"], OI["vermilion"], OI["green"], OI["orange"], OI["purple"]]
    for idx, (_, r) in enumerate(f5.iterrows()):
        vals = [float(r[m]) for m in metrics]
        ax.bar(x + (idx - 2) * w, vals, width=w, color=palette[idx % len(palette)], edgecolor="#222222", linewidth=0.4, label=r["chembl_id"])

    ax.axhline(0.2, color=OI["vermilion"], linestyle="--", linewidth=1.0, label="Toxicity Cutoff (<=0.2)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontweight="bold")
    ax.set_ylabel("Predicted Probability / Score", fontweight="bold")
    ax.set_title("ADMET-AI Profile of Final 5 Priority Candidates", fontweight="bold")
    ax.set_ylim(0, 1.15)
    ax.legend(ncol=3, fontsize=8, loc="upper right", frameon=True, facecolor="white")
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    despine(ax)

    plt.savefig(os.path.join(FIG_DIR, "fig5_admet_safety_profile.png"), dpi=300, facecolor="white")
    plt.close()

def make_fig6_reinvent_tradeoff():
    reinv1 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"))
    reinv2 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5 = final_df.loc[final_df["pass_docking_filter"]]

    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.3), layout="constrained")

    # Left: Round 1 (3 seeds, 49 gen -> 0/10 pass) vs Round 2 (5 seeds, 184 gen -> 60/184 pass)
    cats = ["Round 1\n(Top-10 Eval)", "Round 2\n(184 Gen All)"]
    pass_rates = [0.0, 60.0 / 184.0 * 100.0]
    bars = axes[0].bar(cats, pass_rates, color=[OI["gray"], OI["green"]], edgecolor="#222222", linewidth=0.6, width=0.5)
    axes[0].set_ylim(0, 45)
    axes[0].set_ylabel("Strict 7-ADMET Pass Rate (%)", fontweight="bold")
    axes[0].set_title("REINVENT4 Expansion: Seed & Scale Effect", fontweight="bold")
    axes[0].text(0, 1.5, "0 / 10\n(0.0%)", ha="center", va="bottom", fontsize=9, fontweight="bold")
    axes[0].text(1, pass_rates[1] + 1.5, "60 / 184\n(32.6%)", ha="center", va="bottom", fontsize=9, fontweight="bold", color=OI["green"])
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    despine(axes[0])

    # Right: Docking Affinity vs hERG (Round 1 failed vs Round 2 ADMET-passed vs Parents)
    sub1 = reinv1.loc[reinv1["gnina_affinity_kcal"] < 0]
    axes[1].scatter(-sub1["gnina_affinity_kcal"], sub1["hERG"], c=OI["vermilion"], s=45, alpha=0.75, marker="x", label="Round 1 (hERG > 0.2, n=9)")
    axes[1].scatter(-reinv2["gnina_affinity_kcal"], reinv2["hERG"], c=OI["green"], s=65, edgecolors="#222222", linewidths=0.5, label="Round 2 ADMET-Pass (n=10)")
    axes[1].scatter(-f5["gnina_affinity_kcal"], f5["hERG"], c=OI["blue"], s=95, marker="*", edgecolors="#111111", linewidths=0.5, zorder=5, label="Parent ChEMBL 5")
    axes[1].axhline(0.2, color=OI["vermilion"], linestyle="--", linewidth=1.0, label="hERG Cutoff (<=0.2)")

    for _, r in reinv2.iterrows():
        if r["gen_id"] in ("REINVX_096", "REINVX_173", "REINVX_140"):
            axes[1].annotate(r["gen_id"], (-r["gnina_affinity_kcal"], r["hERG"]), xytext=(4, -9), textcoords="offset points", fontsize=7.8, fontweight="bold", color="#00695C")

    axes[1].set_xlabel("-Vina Affinity (kcal/mol, higher = stronger)", fontweight="bold")
    axes[1].set_ylabel("Predicted hERG Toxicity (lower = safer)", fontweight="bold")
    axes[1].set_title("Docking vs. hERG: Round 1 vs. Round 2", fontweight="bold")
    axes[1].legend(fontsize=7.5, loc="upper left", frameon=True, facecolor="white")
    axes[1].grid(True, linestyle=":", alpha=0.35)
    despine(axes[1])

    plt.savefig(os.path.join(FIG_DIR, "fig6_reinvent_tradeoff.png"), dpi=300, facecolor="white")
    plt.close()

def main():
    make_fig1_funnel()
    make_fig2_consensus()
    make_fig3_docking()
    make_fig4_structures()
    make_fig5_admet_profile()
    make_fig6_reinvent_tradeoff()
    print("All 6 publication-grade figures (Okabe-Ito, despine, 300 DPI) generated.")

if __name__ == "__main__":
    main()
