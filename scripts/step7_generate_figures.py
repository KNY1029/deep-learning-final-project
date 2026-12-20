from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import os
import shutil
import sys
import tempfile
import subprocess
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from PIL import Image, ImageChops
import py3Dmol
from rdkit import Chem
from rdkit.Chem import Draw
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.Chem.Draw import rdMolDraw2D

EXP_DIR = str(Path(__file__).resolve().parents[1] / "experiment")
FIG_DIR = os.path.join(EXP_DIR, "figures")
DOCK_DIR = os.path.join(EXP_DIR, "docking")
os.makedirs(FIG_DIR, exist_ok=True)

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BROWSER_EXE = (
    EDGE_EXE if os.path.exists(EDGE_EXE)
    else CHROME_EXE if os.path.exists(CHROME_EXE)
    else (shutil.which("msedge") or shutil.which("google-chrome") or shutil.which("chromium") or EDGE_EXE)
)

# Okabe-Ito colorblind-safe publication palette
OI = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "orange": "#E69F00",
    "skyblue": "#56B4E9",
    "gray": "#7F8C8D",
    "dark": "#1A1A1A",
}

plt.rcParams.update({
    "font.family": "Malgun Gothic",
    "axes.unicode_minus": False,
    "figure.dpi": 300,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "font.size": 8.8,
})


def despine(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# ---------------------------------------------------------------------------
# Figure 1: End-to-End Multi-Architecture Pipeline & Screening Funnel (2-panel)
# ---------------------------------------------------------------------------
def compute_oneway_nearest_heavy_atom_rms() -> float:
    cryst_lines = open(os.path.join(DOCK_DIR, "autobox_ligand_8N6.pdb"), encoding="utf-8").read().splitlines()
    cryst_pts = np.array([
        [float(ln[30:38]), float(ln[38:46]), float(ln[46:54])]
        for ln in cryst_lines
        if ln.startswith(("HETATM", "ATOM  ")) and (ln[76:78].strip() or ln[12:16].strip()[0]) != "H"
    ])
    mol = Chem.SDMolSupplier(os.path.join(DOCK_DIR, "poses", "PIOGLITAZONE_CTRL_docked.sdf"), removeHs=True)[0]
    conf = mol.GetConformer()
    pio_pts = np.array([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z]
                        for i in range(mol.GetNumAtoms()) if mol.GetAtomWithIdx(i).GetSymbol() != "H"])
    d2 = np.min(np.sum((pio_pts[:, None, :] - cryst_pts[None, :, :]) ** 2, axis=2), axis=1)
    return float(np.sqrt(np.mean(d2)))


def make_fig1_funnel():
    counts = pd.read_csv(os.path.join(EXP_DIR, "counts.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    n_final5 = int(final_df["pass_docking_filter"].sum())
    c_vals = list(counts["count"].astype(int).values)
    n_fail = len(pd.read_csv(os.path.join(EXP_DIR, "failed_admet_rows.csv")))
    n_scaf = int(pd.read_csv(os.path.join(EXP_DIR, "step3_scaffold_representatives.csv"))["scaffold"].nunique())
    r1_df = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"))
    n_r1_pass = int(r1_df["pass_admet_filter"].sum()) if "pass_admet_filter" in r1_df.columns else 0
    r2_all = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_expanded_all.csv"))
    n_r2_pass = int(r2_all["pass_admet_filter"].sum())
    rms_pio = compute_oneway_nearest_heavy_atom_rms()

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={"width_ratios": [1.05, 1.25]}, layout="constrained")

    # (a) Architecture workflow schematic
    ax0.set_xlim(0, 10)
    ax0.set_ylim(0, 10)
    ax0.axis("off")
    ax0.set_title("(a) 6 Screening/Evaluation Models + 1 Generator", fontweight="bold", fontsize=10)

    boxes = [
        (8.55, "#F1F5F9", "#475569", "1. Target & Wild-Type 3D Structures", "T2DM (MONDO_0005148) -> PPARG (P37231) | PDB 5Y2O (1.80 Å) & 2XKW"),
        (6.85, "#E0F2FE", OI["blue"], "2. ChEMBL 37 + ADMET-AI + Murcko Scaffold", f"Chemprop/MLP ADMET ({c_vals[0]/1e6:.2f}M -> {c_vals[4]:,}) -> {n_scaf} Scaffolds ({c_vals[5]} Reps)"),
        (5.15, "#FEF3C7", OI["orange"], "3. Multi-Model Rank Consensus (No Raw Sum)", f"Tox21 GNN x3 (GCN, GAT, AttentiveFP) + IBM MoLFormer-XL -> Top {c_vals[6]}"),
        (3.45, "#DCFCE7", OI["green"], "4. GNINA v1.3.3 GPU 3D CNN Docking", f"5Y2O Redocking ({rms_pio:.2f} Å) & Triple Filter + 2XKW Cross-Docking -> Final {n_final5}"),
        (1.55, "#FCE7F3", OI["purple"], "5. REINVENT4 Mol2Mol Expansion + Selected-10 Evaluation", f"R1 ({n_r1_pass}/{len(r1_df)} hERG) -> R2 {len(r2_all)} ADMET ({n_r2_pass} Pass) -> QED Top 10: Docking + GNN/MF"),
    ]
    for y, bg, ec, title, sub in boxes:
        rect = FancyBboxPatch((0.35, y - 0.62), 9.3, 1.22, boxstyle="round,pad=0.12,rounding_size=0.22",
                              facecolor=bg, edgecolor=ec, linewidth=1.3)
        ax0.add_patch(rect)
        ax0.text(0.65, y + 0.20, title, fontsize=8.4, fontweight="bold", color="#111827", va="center")
        ax0.text(0.65, y - 0.26, sub, fontsize=7.3, color="#374151", va="center")
    for y_top, y_bot in [(7.93, 7.47), (6.23, 5.77), (4.53, 4.07), (2.83, 2.17)]:
        ax0.annotate("", xy=(5.0, y_bot), xytext=(5.0, y_top),
                     arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.3, mutation_scale=11))

    # (b) Quantitative log-scale screening funnel
    labels = [
        "Stage 0: ChEMBL Raw",
        "Stage 1: Valid ADMET",
        "Stage 2: Ro5 + QED",
        "Stage 3: Oral + Sol",
        "Stage 4: Low Toxicity",
        "Stage 5: Scaffold Top-2",
        "Stage 6: Consensus Top-30",
        "Stage 7: GNINA Docked",
        "Final: Priority Hits",
    ]
    vals = list(counts["count"].astype(int).values) + [n_final5]
    colors = [OI["gray"], OI["gray"], OI["skyblue"], OI["skyblue"], OI["blue"], OI["purple"], OI["orange"], OI["green"], OI["vermilion"]]

    y_pos = np.arange(len(labels))
    bars = ax1.barh(y_pos, vals, color=colors, edgecolor="#222222", linewidth=0.5, height=0.68)
    ax1.set_xscale("log")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=8.3, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlabel("Number of Compounds (Log10 Scale)", fontweight="bold")
    ax1.set_title("(b) Stepwise Candidate Reduction & Bottleneck", fontweight="bold", fontsize=10)
    ax1.set_xlim(1, 5e7)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    despine(ax1)

    notes = [
        "",
        f" (-{n_fail} invalid)",
        f" ({100.0 * c_vals[2] / c_vals[1]:.1f}%)",
        f" ({100.0 * c_vals[3] / c_vals[2]:.1f}%)",
        f" ({100.0 * c_vals[4] / c_vals[3]:.2f}% bottleneck)",
        f" ({n_scaf} scaffolds)",
        f" (Top {c_vals[6]})",
        f" (-{c_vals[6] - c_vals[7]} 3D embed)",
        " (Triple filter)",
    ]
    for bar, v, nt in zip(bars, vals, notes):
        ax1.text(v * 1.18, bar.get_y() + bar.get_height() / 2, f"{v:,}{nt}",
                 va="center", ha="left", fontsize=9.0, fontweight="bold", color=OI["dark"])

    plt.savefig(os.path.join(FIG_DIR, "fig1_screening_funnel.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 2: Bemis-Murcko Scaffold Highlighting & Physicochemical Filtering (W13 S10-11 style)
# ---------------------------------------------------------------------------
def render_rdkit_highlight_png(smiles, highlight_scaffold=True, size=(340, 230)):
    mol = Chem.MolFromSmiles(smiles)
    Chem.rdDepictor.Compute2DCoords(mol)
    scaf = MurckoScaffold.GetScaffoldForMol(mol)
    match = mol.GetSubstructMatch(scaf) if (highlight_scaffold and scaf.GetNumAtoms() > 0) else ()
    hit_bonds = []
    if match:
        match_set = set(match)
        for b in mol.GetBonds():
            if b.GetBeginAtomIdx() in match_set and b.GetEndAtomIdx() in match_set:
                hit_bonds.append(b.GetIdx())
    d2d = rdMolDraw2D.MolDraw2DCairo(size[0], size[1])
    opts = d2d.drawOptions()
    opts.bondLineWidth = 1.8
    opts.padding = 0.06
    c_teal = (0.34, 0.71, 0.91, 0.45)  # skyblue/cyan scaffold highlight like W13 Slide 11
    atom_cols = {idx: c_teal for idx in match}
    bond_cols = {idx: c_teal for idx in hit_bonds}
    rdMolDraw2D.PrepareAndDrawMolecule(
        d2d, mol,
        highlightAtoms=list(match),
        highlightBonds=hit_bonds,
        highlightAtomColors=atom_cols,
        highlightBondColors=bond_cols,
    )
    d2d.FinishDrawing()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    tmp.write(d2d.GetDrawingText())
    tmp.close()
    im = Image.open(tmp.name).convert("RGB")
    os.unlink(tmp.name)
    return im


def make_fig2_scaffold_diversity():
    s3_all = pd.read_csv(os.path.join(EXP_DIR, "step3_admet_passed.csv"))
    s3_rep = pd.read_csv(os.path.join(EXP_DIR, "step3_scaffold_representatives.csv"))
    f5 = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5_pass = f5.loc[f5["pass_docking_filter"]].copy()

    fig = plt.figure(figsize=(11.0, 4.15), layout="constrained")
    gs = fig.add_gridspec(2, 5, width_ratios=[1.45, 1, 1, 1, 1])

    # (a) MW vs LogP chemical space & scaffold count distribution
    ax_a = fig.add_subplot(gs[:, 0])
    ax_a.scatter(s3_all["molecular_weight"], s3_all["logP"], c="#CBD5E1", s=11, alpha=0.5, label=f"Stage 4 Low-Tox (n={len(s3_all):,})")
    ax_a.scatter(s3_rep["molecular_weight"], s3_rep["logP"], c=OI["skyblue"], s=14, alpha=0.75, label=f"Stage 5 Reps (n={len(s3_rep)})")
    ax_a.scatter(f5_pass["molecular_weight"], f5_pass["logP"], c=OI["vermilion"], s=95, marker="*", edgecolors="#111111", linewidths=0.6, zorder=5, label="Final 5 Hits")
    for _, r in f5_pass.iterrows():
        if r["chembl_id"] != "CHEMBL142221":
            lbl = "CHEMBL358058/142221" if r["chembl_id"] == "CHEMBL358058" else r["chembl_id"]
            ax_a.annotate(lbl, (r["molecular_weight"], r["logP"]), xytext=(4, 4), textcoords="offset points", fontsize=6.9, fontweight="bold", color=OI["vermilion"])
    n_scaf_fig2 = int(s3_rep["scaffold"].nunique())
    ax_a.set_xlabel("Molecular Weight (Da, Filter: 200–500)", fontweight="bold", fontsize=8.3)
    ax_a.set_ylabel("Calculated LogP (Ro5 <= 5)", fontweight="bold", fontsize=8.3)
    ax_a.set_title(f"(a) Stage 4–5 Chemical Space\n({n_scaf_fig2} Unique Murcko Scaffolds)", fontweight="bold", fontsize=9.2)
    ax_a.set_xlim(190, 510)
    ax_a.legend(loc="lower right", fontsize=7.0, frameon=True, facecolor="white")
    ax_a.grid(True, linestyle=":", alpha=0.4)
    despine(ax_a)

    # (b) 4 unique Bemis-Murcko scaffolds of Final 5 (top: full molecule w/ cyan scaffold highlight, bottom: extracted scaffold)
    f5_idx = f5_pass.set_index("chembl_id")
    rep_rows = [
        ("CHEMBL5314241", f"QED {f5_idx.loc['CHEMBL5314241', 'QED']:.3f} | Pyridine-Bicyclic"),
        ("CHEMBL358058 / 142221", f"QED {f5_idx.loc['CHEMBL358058', 'QED']:.3f} | Enantiomer Pair"),
        ("CHEMBL184599", f"QED {f5_idx.loc['CHEMBL184599', 'QED']:.3f} | Cyanopyrazoline"),
        ("CHEMBL1077087", f"QED {f5_idx.loc['CHEMBL1077087', 'QED']:.3f} | Decalin Acid"),
    ]
    smi_list = [
        f5_pass.loc[f5_pass["chembl_id"] == "CHEMBL5314241", "SMILES"].iloc[0],
        f5_pass.loc[f5_pass["chembl_id"] == "CHEMBL358058", "SMILES"].iloc[0],
        f5_pass.loc[f5_pass["chembl_id"] == "CHEMBL184599", "SMILES"].iloc[0],
        f5_pass.loc[f5_pass["chembl_id"] == "CHEMBL1077087", "SMILES"].iloc[0],
    ]
    for col_i, ((cid, sub), smi) in enumerate(zip(rep_rows, smi_list), start=1):
        im_full = render_rdkit_highlight_png(smi, highlight_scaffold=True)
        scaf_mol = MurckoScaffold.GetScaffoldForMol(Chem.MolFromSmiles(smi))
        scaf_smi = Chem.MolToSmiles(scaf_mol)
        im_scaf = render_rdkit_highlight_png(scaf_smi, highlight_scaffold=True)

        ax_top = fig.add_subplot(gs[0, col_i])
        ax_top.imshow(im_full)
        ax_top.set_xticks([])
        ax_top.set_yticks([])
        prefix = "(b) " if col_i == 1 else ""
        ax_top.set_title(f"{prefix}{cid}\n{sub}", fontsize=9.0, fontweight="bold", color="#1E293B")
        for sp in ax_top.spines.values():
            sp.set_edgecolor("#CBD5E1")

        ax_bot = fig.add_subplot(gs[1, col_i])
        ax_bot.imshow(im_scaf)
        ax_bot.set_xticks([])
        ax_bot.set_yticks([])
        ax_bot.set_title(f"Extracted Murcko Core\n({scaf_mol.GetNumHeavyAtoms()} heavy atoms)", fontsize=7.2, color="#0369A1", fontweight="bold")
        for sp in ax_bot.spines.values():
            sp.set_edgecolor("#BAE6FD")

    plt.savefig(os.path.join(FIG_DIR, "fig2_scaffold_diversity.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 3: Multi-Model Consensus Scatter + Model Rank Heatmap (2-panel, non-overlapping labels)
# ---------------------------------------------------------------------------
def make_fig3_consensus():
    df = pd.read_csv(os.path.join(EXP_DIR, "step4_merged_927.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    final5_ids = list(final_df.loc[final_df["pass_docking_filter"], "chembl_id"])
    df["gnn_median_pct"] = df[["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank"]].median(axis=1)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11.0, 4.3), gridspec_kw={"width_ratios": [1.25, 1.0]}, layout="constrained")

    m_other = ~df["selected_for_docking"]
    m_top30 = df["selected_for_docking"] & (~df["chembl_id"].isin(final5_ids))
    m_final5 = df["chembl_id"].isin(final5_ids)

    ax0.scatter(df.loc[m_other, "gnn_median_pct"], df.loc[m_other, "molformer_cos_max_ctrl"],
                c="#CBD5E1", s=15, alpha=0.55, label=f"Other Scaffold Reps (n={m_other.sum()})")
    ax0.scatter(df.loc[m_top30, "gnn_median_pct"], df.loc[m_top30, "molformer_cos_max_ctrl"],
                c=OI["blue"], s=42, alpha=0.88, edgecolors="#222222", linewidths=0.4, label=f"Consensus Top 30 (n={m_top30.sum()})")
    ax0.scatter(df.loc[m_final5, "gnn_median_pct"], df.loc[m_final5, "molformer_cos_max_ctrl"],
                c=OI["vermilion"], s=115, marker="*", edgecolors="#111111", linewidths=0.5, zorder=5, label=f"Final Priority 5 (n={m_final5.sum()})")

    # Carefully placed custom offsets so zero labels overlap
    offsets = {
        "CHEMBL1077087": (-78, 9),
        "CHEMBL5314241": (-82, -4),
        "CHEMBL184599": (-78, -16),
        "CHEMBL142221": (7, 7),
        "CHEMBL358058": (7, -11),
    }
    for _, r in df.loc[m_final5].iterrows():
        cid = r["chembl_id"]
        dx, dy = offsets.get(cid, (5, 4))
        ax0.annotate(
            cid,
            (r["gnn_median_pct"], r["molformer_cos_max_ctrl"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=9.0,
            fontweight="bold",
            color=OI["vermilion"],
            arrowprops=dict(arrowstyle="-", color=OI["vermilion"], lw=0.6, alpha=0.7),
        )

    ax0.axvline(0.70, color="#666666", linestyle="--", linewidth=0.9, label="Top 30% Cutoff (0.70)")
    ax0.set_xlabel("Tox21 GNN (GCN/GAT/AttentiveFP) Median Percentile Rank", fontweight="bold")
    ax0.set_ylabel("IBM MoLFormer-XL Cosine Similarity (Max vs Controls)", fontweight="bold")
    ax0.set_title(f"(a) {len(df)}-Representative Multi-Model Consensus Space", fontweight="bold", fontsize=9.8)
    ax0.legend(loc="lower left", fontsize=8.6, frameon=True, facecolor="white")
    ax0.grid(True, linestyle=":", alpha=0.35)
    despine(ax0)

    # (b) Per-model percentile rank heatmap for Final 5 + Top 5 other consensus candidates
    show_df = pd.concat([
        df.loc[df["chembl_id"].isin(final5_ids)],
        df.loc[df["selected_for_docking"] & (~df["chembl_id"].isin(final5_ids))].head(5)
    ], ignore_index=True)
    cols = ["GCN_pct_rank", "GAT_pct_rank", "AttentiveFP_pct_rank", "molformer_pct_rank"]
    mat = show_df[cols].values
    im = ax1.imshow(mat, cmap="YlGnBu", vmin=0.45, vmax=1.0, aspect="auto")
    ax1.set_xticks(np.arange(4))
    ax1.set_xticklabels(["Tox21\nGCN", "Tox21\nGAT", "Tox21\nAttentiveFP", "MoLFormer\nCosine"], fontsize=9.0, fontweight="bold")
    ylabels = [f"★ {c}" if c in final5_ids else c for c in show_df["chembl_id"]]
    ax1.set_yticks(np.arange(len(show_df)))
    ax1.set_yticklabels(ylabels, fontsize=8.8, fontweight="bold")
    for r_i in range(mat.shape[0]):
        for c_i in range(mat.shape[1]):
            val = mat[r_i, c_i]
            tc = "white" if val >= 0.80 else "#111827"
            ax1.text(c_i, r_i, f"{val:.2f}", ha="center", va="center", fontsize=9.0, fontweight="bold", color=tc)
    ax1.set_title("(b) Per-Model Percentile Ranks (★ = Final 5)", fontweight="bold", fontsize=9.8)
    cb = fig.colorbar(im, ax=ax1, fraction=0.045, pad=0.03)
    cb.set_label("Percentile Rank (0–1)", fontsize=7.8)

    plt.savefig(os.path.join(FIG_DIR, "fig3_multimodel_consensus.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 4: 3D Pocket Binding Poses via py3Dmol + Headless Browser (4-panel)
# ---------------------------------------------------------------------------
def parse_pdb_pocket_residues(pdb_text, lig_coords, cutoff=3.6):
    res_min = {}
    for line in pdb_text.splitlines():
        if line.startswith("ATOM  "):
            elem = (line[76:78].strip() or line[12:16].strip()[0])
            if elem == "H":
                continue
            resi = int(line[22:26].strip())
            resn = line[17:20].strip()
            xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            d = float(np.min(np.linalg.norm(lig_coords - xyz, axis=1)))
            if d <= cutoff:
                res_min[(resi, resn)] = min(res_min.get((resi, resn), 99.0), d)
    return [k for k, _ in sorted(res_min.items(), key=lambda x: x[1])[:6]]


def get_sdf_first_pose_and_coords(sdf_path):
    raw = open(sdf_path, encoding="utf-8").read().split("$$$$")[0] + "$$$$\n"
    mol = Chem.SDMolSupplier(sdf_path, removeHs=True)[0]
    conf = mol.GetConformer()
    pts = np.array([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z]
                    for i in range(mol.GetNumAtoms()) if mol.GetAtomWithIdx(i).GetSymbol() != "H"])
    return raw, pts


def trim_whitespace(im, pad=10):
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if not bbox:
        return im
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(im.size[0], bbox[2] + pad)
    y1 = min(im.size[1], bbox[3] + pad)
    return im.crop((x0, y0, x1, y1))


def render_3dmol_panel(rec_pdb, ligands, key_residues, width=820, height=620):
    v = py3Dmol.view(width=width, height=height)
    v.addModel(rec_pdb, "pdb")
    v.setStyle({"model": 0}, {"cartoon": {"color": "#CBD5E1", "opacity": 0.68}})
    for resi, resn in key_residues:
        v.addStyle({"model": 0, "resi": resi}, {"stick": {"colorscheme": "whiteCarbon", "radius": 0.12}})
        v.addResLabels({"model": 0, "resi": resi},
                       {"fontSize": 16, "fontColor": "#1E293B", "backgroundColor": "#F8FAFC", "backgroundOpacity": 0.78})
    for idx, (fmt, data, colorscheme, radius, opacity) in enumerate(ligands, start=1):
        v.addModel(data, fmt)
        st = {"stick": {"colorscheme": colorscheme, "radius": radius}}
        if opacity < 1.0:
            st["stick"]["opacity"] = opacity
        v.setStyle({"model": idx}, st)
    v.zoomTo({"model": len(ligands)})
    v.zoom(0.86)

    tmp_html = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
    tmp_png = tmp_html.name.replace(".html", ".png")
    html = "<!doctype html><html><body style='margin:0;background:#ffffff;overflow:hidden;'>" + v._make_html() + "</body></html>"
    tmp_html.write(html.encode("utf-8"))
    tmp_html.close()

    url = "file:///" + tmp_html.name.replace("\\", "/")
    subprocess.run([
        BROWSER_EXE, "--headless", "--disable-gpu-sandbox",
        "--virtual-time-budget=4500", f"--window-size={width+20},{height+40}",
        f"--screenshot={tmp_png}", url
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(tmp_png).convert("RGB")
    im = im.crop((0, 0, width, height))
    os.unlink(tmp_html.name)
    os.unlink(tmp_png)
    return trim_whitespace(im, pad=14)


def make_fig4_3d_poses():
    rec_pdb = open(os.path.join(DOCK_DIR, "receptor_5Y2O_A.pdb"), encoding="utf-8").read()
    cryst_8n6 = open(os.path.join(DOCK_DIR, "autobox_ligand_8N6.pdb"), encoding="utf-8").read()

    pio_sdf, pio_pts = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", "PIOGLITAZONE_CTRL_docked.sdf"))
    c358_sdf, c358_pts = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", "CHEMBL358058_docked.sdf"))
    c142_sdf, _ = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", "CHEMBL142221_docked.sdf"))
    c531_sdf, c531_pts = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", "CHEMBL5314241_docked.sdf"))
    c184_sdf, c184_pts = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", "CHEMBL184599_docked.sdf"))

    gnina_df = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv")).set_index("chembl_id")
    rms_pio = compute_oneway_nearest_heavy_atom_rms()
    pio_row = gnina_df.loc["PIOGLITAZONE_CTRL"]
    c358_row = gnina_df.loc["CHEMBL358058"]
    c142_row = gnina_df.loc["CHEMBL142221"]
    c531_row = gnina_df.loc["CHEMBL5314241"]
    c184_row = gnina_df.loc["CHEMBL184599"]

    panels = [
        (
            f"(a) Pioglitazone redocking\nOne-way nearest-atom RMS {rms_pio:.2f} \u00c5",
            [("pdb", cryst_8n6, "grayCarbon", 0.16, 0.85), ("sdf", pio_sdf, "greenCarbon", 0.24, 1.0)],
            [(289, "SER"), (327, "TYR"), (449, "HIS"), (473, "TYR"), (285, "CYS")],
        ),
        (
            "(b) Enantiomer pair\nCHEMBL358058 / CHEMBL142221",
            [("pdb", cryst_8n6, "grayCarbon", 0.11, 0.45), ("sdf", c142_sdf, "orangeCarbon", 0.20, 0.92), ("sdf", c358_sdf, "cyanCarbon", 0.24, 1.0)],
            parse_pdb_pocket_residues(rec_pdb, c358_pts, cutoff=3.7),
        ),
        (
            "(c) Final candidate\nCHEMBL5314241",
            [("pdb", cryst_8n6, "grayCarbon", 0.11, 0.45), ("sdf", c531_sdf, "magentaCarbon", 0.24, 1.0)],
            parse_pdb_pocket_residues(rec_pdb, c531_pts, cutoff=3.5),
        ),
        (
            "(d) Final candidate\nCHEMBL184599",
            [("pdb", cryst_8n6, "grayCarbon", 0.11, 0.45), ("sdf", c184_sdf, "orangeCarbon", 0.24, 1.0)],
            parse_pdb_pocket_residues(rec_pdb, c184_pts, cutoff=3.6),
        ),
    ]

    # Panel images are 820x620 (aspect 1.32); at 1x4 each axes is ~2.7" wide, so ~2.05" of
    # image height plus the two-line title fills the canvas. A taller canvas would only add
    # dead whitespace under the panels and waste page budget in the DOCX.
    fig, axes = plt.subplots(1, 4, figsize=(11.2, 2.9), layout="constrained")
    for ax, (title, ligs, res_list) in zip(np.atleast_1d(axes), panels):
        im = render_3dmol_panel(rec_pdb, ligs, res_list)
        ax.imshow(im)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=10.2, fontweight="bold", color="#111827")
        for sp in ax.spines.values():
            sp.set_edgecolor("#CBD5E1")
            sp.set_linewidth(0.9)

    plt.savefig(os.path.join(FIG_DIR, "fig4_3d_docking_poses.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 5: Quantitative 5Y2O vs 2XKW Cross-Docking & 3D CNN Scores (2-panel)
# ---------------------------------------------------------------------------
def make_fig5_docking_metrics():
    gnina = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))
    cross = pd.read_csv(os.path.join(EXP_DIR, "step5_cross_docking_2xkw.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    ctrl = gnina.loc[gnina["is_control"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    ctrl["group"] = "Control"
    f5 = final_df.loc[final_df["pass_docking_filter"], ["chembl_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity"]].copy()
    f5["group"] = "ChEMBL Final 5"
    cd_df = pd.concat([ctrl, f5], ignore_index=True).merge(cross[["chembl_id", "aff_2xkw_kcal"]], on="chembl_id", how="left")
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.3), layout="constrained")

    x0 = np.arange(len(cd_df))
    w0 = 0.36
    axes[0].bar(x0 - w0 / 2, -cd_df["gnina_affinity_kcal"], width=w0, color=OI["blue"], edgecolor="#222222", linewidth=0.5, label="PDB 5Y2O (1.80 Å)")
    axes[0].bar(x0 + w0 / 2, -cd_df["aff_2xkw_kcal"], width=w0, color=OI["skyblue"], edgecolor="#222222", linewidth=0.5, label="PDB 2XKW (2.02 Å)")
    axes[0].axhline(6.0, color=OI["vermilion"], linestyle="--", linewidth=0.9, label="Filter (-6.0 kcal/mol)")
    axes[0].set_xticks(x0)
    axes[0].set_xticklabels(cd_df["chembl_id"], rotation=35, ha="right", fontsize=8.8, fontweight="bold")
    axes[0].set_ylabel("-Vina Affinity (kcal/mol, higher = stronger)", fontweight="bold")
    axes[0].set_title("(a) Cross-Docking Consistency: 5Y2O vs. 2XKW", fontweight="bold")
    axes[0].set_ylim(0, max((-cd_df["gnina_affinity_kcal"]).max(), (-cd_df["aff_2xkw_kcal"]).max()) * 1.55)
    axes[0].legend(fontsize=8.3, loc="upper right", frameon=False)
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    despine(axes[0])

    plot_df = pd.concat([ctrl, f5], ignore_index=True)
    color_map = {"Control": OI["gray"], "ChEMBL Final 5": OI["blue"]}
    colors = [color_map[g] for g in plot_df["group"]]
    x1 = np.arange(len(plot_df))
    w1 = 0.38
    axes[1].bar(x1 - w1 / 2, plot_df["gnina_cnn_affinity"], width=w1, color=colors, alpha=0.92, edgecolor="#222222", linewidth=0.5, label="CNN Affinity (>=6.0)")
    axes[1].bar(x1 + w1 / 2, plot_df["gnina_cnn_pose_score"] * 10.0, width=w1, color=colors, alpha=0.40, hatch="//", edgecolor="#222222", linewidth=0.5, label="CNN Pose Score (x10, >=7.0)")
    axes[1].set_xticks(x1)
    axes[1].set_xticklabels(plot_df["chembl_id"], rotation=35, ha="right", fontsize=8.8, fontweight="bold")
    axes[1].set_ylabel("GNINA 3D CNN Metric", fontweight="bold")
    axes[1].set_title("(b) 5Y2O 3D CNN Affinity & Pose Scores", fontweight="bold")
    axes[1].set_ylim(0, max(plot_df["gnina_cnn_affinity"].max(), (plot_df["gnina_cnn_pose_score"] * 10).max()) * 1.40)
    axes[1].legend(fontsize=8.3, loc="upper right", frameon=False)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    despine(axes[1])

    handles = [Patch(facecolor=v, edgecolor="#222222", label=k) for k, v in color_map.items()]
    fig.legend(handles=handles, loc="outside lower center", ncol=2, fontsize=8.4, frameon=False)

    plt.savefig(os.path.join(FIG_DIR, "fig5_gnina_docking_comparison.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 6: Pocket Residue Contact Distance Matrix (<4.5 Å, PDB 5Y2O)
# ---------------------------------------------------------------------------
def make_fig6_residue_contacts():
    rec_lines = [l for l in open(os.path.join(DOCK_DIR, "receptor_5Y2O_A.pdb"), encoding="utf-8") if l.startswith("ATOM  ")]
    rec_atoms = []
    for l in rec_lines:
        elem = (l[76:78].strip() or l[12:16].strip()[0])
        if elem == "H":
            continue
        rec_atoms.append((f"{l[17:20].strip()}{l[22:26].strip()}", int(l[22:26].strip()),
                          np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])))

    lig_names = [
        "PIOGLITAZONE_CTRL",
        "CHEMBL5314241",
        "CHEMBL358058",
        "CHEMBL142221",
        "CHEMBL184599",
        "CHEMBL1077087",
    ]
    key_res = [
        "GLU259", "ARG280", "ILE281", "GLY284", "CYS285", "ARG288", "SER289",
        "HIS323", "TYR327", "LEU330", "VAL339", "LEU340", "ILE341", "SER342",
        "MET348", "PHE363", "MET364", "HIS449", "TYR473",
    ]

    mat = np.full((len(lig_names), len(key_res)), 6.0)
    for li, ln in enumerate(lig_names):
        _, l_pts = get_sdf_first_pose_and_coords(os.path.join(DOCK_DIR, "poses", f"{ln}_docked.sdf"))
        res_d = {}
        for rk, _, rxyz in rec_atoms:
            if rk in key_res:
                d = float(np.min(np.linalg.norm(l_pts - rxyz, axis=1)))
                res_d[rk] = min(res_d.get(rk, 99.0), d)
        for ri, rk in enumerate(key_res):
            mat[li, ri] = min(res_d.get(rk, 6.0), 6.0)

    fig, ax = plt.subplots(figsize=(11.0, 3.9), layout="constrained")
    im = ax.imshow(mat, cmap="YlGnBu_r", vmin=2.5, vmax=5.5, aspect="auto")
    ax.set_xticks(np.arange(len(key_res)))
    ax.set_xticklabels(key_res, rotation=38, ha="right", fontsize=9.0, fontweight="bold")
    ax.set_yticks(np.arange(len(lig_names)))
    ax.set_yticklabels(lig_names, fontsize=9.0, fontweight="bold")

    for r_i in range(mat.shape[0]):
        for c_i in range(mat.shape[1]):
            v = mat[r_i, c_i]
            if v < 6.0:
                tc = "white" if v <= 3.3 else "#111827"
                ax.text(c_i, r_i, f"{v:.1f}", ha="center", va="center", fontsize=8.4, fontweight="bold", color=tc)

    ax.axhline(0.5, color="#334155", linewidth=1.1, linestyle="--")
    ax.axhline(5.5, color="#009E73", linewidth=1.1, linestyle="--")
    ax.set_title("PDB 5Y2O Pocket Contact Distances (\u00c5; values < 6.0 \u00c5 shown; capped cells blank)", fontweight="bold", fontsize=9.8)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cb.set_label("Min Distance (Å)", fontsize=8.0)

    plt.savefig(os.path.join(FIG_DIR, "fig6_pocket_residue_contacts.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 7: High-Clarity 2D Chemical Structure Cards (Control + Final 5)
# ---------------------------------------------------------------------------
def render_clean_mol(smiles, size=(380, 250)):
    mol = Chem.MolFromSmiles(smiles)
    Chem.rdDepictor.Compute2DCoords(mol)
    d2d = rdMolDraw2D.MolDraw2DCairo(size[0], size[1])
    opts = d2d.drawOptions()
    opts.bondLineWidth = 2.0
    opts.addStereoAnnotation = True
    opts.padding = 0.06
    d2d.DrawMolecule(mol)
    d2d.FinishDrawing()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    tmp.write(d2d.GetDrawingText())
    tmp.close()
    im = Image.open(tmp.name).convert("RGB")
    os.unlink(tmp.name)
    return im


def make_fig7_structures():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))

    cards = [
        ("PIOGLITAZONE_CTRL (Control)", "5Y2O -7.62 | CNN 0.950 | Crystal Ref", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1", "#475569"),
    ]
    for _, r in final_df.loc[final_df["pass_docking_filter"]].iterrows():
        cards.append((
            f"{r['chembl_id']} (Final 5)",
            f"5Y2O {r['gnina_affinity_kcal']:.2f} | CNN {r['gnina_cnn_pose_score']:.3f} | QED {r['QED']:.3f}",
            r["SMILES"],
            OI["blue"],
        ))
    fig, axes = plt.subplots(2, 3, figsize=(11.2, 4.6), layout="constrained")
    for ax, (title, sub, smi, col) in zip(axes.flat, cards):
        im = render_clean_mol(smi)
        ax.imshow(im)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"{title}\n{sub}", fontsize=10.5, fontweight="bold", color=col)
        for sp in ax.spines.values():
            sp.set_edgecolor(col)
            sp.set_linewidth(1.1)

    plt.savefig(os.path.join(FIG_DIR, "fig7_final_structures.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 8: Multi-Axis ADMET Safety Margin & Solubility Profile (2-panel)
# ---------------------------------------------------------------------------
def make_fig8_admet_profile():
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5 = final_df.loc[final_df["pass_docking_filter"]].copy()

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11.0, 4.2), gridspec_kw={"width_ratios": [1.35, 1.0]}, layout="constrained")

    metrics = ["QED", "HIA_Hou", "Bioavailability_Ma", "DILI", "hERG", "AMES", "ClinTox"]
    labels = ["QED\n(>=0.6)", "HIA\n(>=0.9)", "Bioavail\n(>=0.7)", "DILI\n(<=0.2)", "hERG\n(<=0.2)", "AMES\n(<=0.2)", "ClinTox\n(<=0.2)"]
    x = np.arange(len(metrics))
    w = 0.15
    palette = [OI["blue"], OI["vermilion"], OI["green"], OI["orange"], OI["purple"]]
    for idx, (_, r) in enumerate(f5.iterrows()):
        vals = [float(r[m]) for m in metrics]
        ax0.bar(x + (idx - 2) * w, vals, width=w, color=palette[idx], edgecolor="#222222", linewidth=0.4, label=r["chembl_id"])
    ax0.axhline(0.2, color=OI["vermilion"], linestyle="--", linewidth=1.0, label="Toxicity Max Cutoff (0.20)")
    ax0.set_xticks(x)
    ax0.set_xticklabels(labels, fontweight="bold", fontsize=8.0)
    ax0.set_ylabel("Computed QED / ADMET-AI Predicted Probability", fontweight="bold")
    ax0.set_title("(a) Computed QED + 6 ADMET Predictions of Final 5", fontweight="bold")
    ax0.set_ylim(0, 1.15)
    ax0.legend(ncol=2, fontsize=7.4, loc="upper right", frameon=True, facecolor="white")
    ax0.grid(axis="y", linestyle=":", alpha=0.4)
    despine(ax0)

    # (b) Keep this section on the ChEMBL final-five set; generated derivatives are introduced in Section 5.
    ax1.scatter(f5["Solubility_AqSolDB"], f5["hERG"], c=OI["blue"], s=95, marker="*", edgecolors="#111111", linewidths=0.6, zorder=5, label="ChEMBL Final 5")
    f5_off = {
        "CHEMBL5314241": (-65, 8),
        "CHEMBL1077087": (6, 6),
        "CHEMBL142221": (6, 6),
        "CHEMBL358058": (6, 4),
        "CHEMBL184599": (-82, 8),
    }
    for _, r in f5.iterrows():
        dx, dy = f5_off.get(r["chembl_id"], (5, 5))
        ax1.annotate(r["chembl_id"], (r["Solubility_AqSolDB"], r["hERG"]), xytext=(dx, dy), textcoords="offset points",
                     fontsize=7.3, fontweight="bold", color=OI["blue"])
    ax1.axhline(0.20, color=OI["vermilion"], linestyle="--", linewidth=1.0, label="hERG Cutoff (<= 0.20)")
    ax1.axvline(-4.0, color="#64748B", linestyle=":", linewidth=1.0, label="Solubility Cutoff (>= -4.0)")
    ax1.set_xlim(-4.2, -1.2)
    ax1.set_ylim(0.08, 0.225)
    ax1.set_xlabel("Predicted Solubility_AqSolDB (logS, higher = more soluble)", fontweight="bold", fontsize=8.1)
    ax1.set_ylabel("Predicted hERG Risk (lower = wider safety margin)", fontweight="bold", fontsize=8.1)
    ax1.set_title("(b) Solubility vs. hERG Safety Margin", fontweight="bold")
    ax1.legend(loc="lower right", fontsize=7.4, frameon=True, facecolor="white")
    ax1.grid(True, linestyle=":", alpha=0.4)
    despine(ax1)

    plt.savefig(os.path.join(FIG_DIR, "fig8_admet_safety_profile.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 9: REINVENT4 Round 1 Failure Diagnosis vs Round 2 Trade-off (2-panel, non-overlapping)
# ---------------------------------------------------------------------------
def make_fig9_reinvent_tradeoff():
    fail_sum = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_failure_summary.csv"))
    reinv1 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"))
    reinv2 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv"))
    final_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    f5 = final_df.loc[final_df["pass_docking_filter"]]

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11.0, 4.3), gridspec_kw={"width_ratios": [1.0, 1.25]}, layout="constrained")

    # (a) Per-endpoint Round 1 failure breakdown vs Round 2 pass count
    f_sub = fail_sum.copy()
    short_ep = ["hERG\n(<=0.2)", "ClinTox\n(<=0.2)", "DILI\n(<=0.2)", "AMES\n(<=0.2)", "Solub\n(>=-4)", "HIA\n(>=0.9)", "Bioavail\n(>=0.7)"]
    x0 = np.arange(len(short_ep))
    bars = ax0.bar(x0, f_sub["failed_count_out_of_10"], color=[OI["vermilion"] if v > 0 else OI["skyblue"] for v in f_sub["failed_count_out_of_10"]],
                   edgecolor="#222222", linewidth=0.5, width=0.58)
    for b, v in zip(bars, f_sub["failed_count_out_of_10"]):
        ax0.text(b.get_x() + b.get_width() / 2, v + 0.25, f"{v}/10", ha="center", va="bottom", fontsize=8.8, fontweight="bold")
    ax0.set_xticks(x0)
    ax0.set_xticklabels(short_ep, fontsize=9.0, fontweight="bold")
    ax0.set_ylim(0, 11.8)
    reinv2_all = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_expanded_all.csv"))
    n_r1_ok = int(reinv1["pass_admet_filter"].sum()) if "pass_admet_filter" in reinv1.columns else 0
    n_r2_ok = int(reinv2_all["pass_admet_filter"].sum())
    n_r2_tot = len(reinv2_all)
    ax0.set_ylabel("Failed Molecules in Round 1 Top 10", fontweight="bold")
    ax0.set_title(
        f"(a) Round 1 Failure Breakdown ({n_r1_ok}/{len(reinv1)} Pass)\nvs. Round 2 Full Screen ({n_r2_ok}/{n_r2_tot} = {100.0 * n_r2_ok / n_r2_tot:.1f}% Pass)",
        fontweight="bold",
        fontsize=9.2,
    )
    ax0.grid(axis="y", linestyle="--", alpha=0.35)
    despine(ax0)

    # (b) Docking vs hERG scatter (clean non-overlapping offsets)
    sub1 = reinv1.loc[reinv1["gnina_affinity_kcal"] < 0]
    ax1.scatter(-sub1["gnina_affinity_kcal"], sub1["hERG"], c=OI["vermilion"], s=48, alpha=0.80, marker="x", label="Round 1 Eval (hERG > 0.2, n=9; +1 clash)")
    ax1.scatter(-reinv2["gnina_affinity_kcal"], reinv2["hERG"], c=OI["green"], s=65, edgecolors="#222222", linewidths=0.5, label="Round 2 ADMET-Pass Top 10")
    ax1.scatter(-f5["gnina_affinity_kcal"], f5["hERG"], c=OI["blue"], s=95, marker="*", edgecolors="#111111", linewidths=0.5, zorder=5, label="Parent ChEMBL Final 5")
    ax1.axhline(0.20, color=OI["vermilion"], linestyle="--", linewidth=1.0, label="hERG Cutoff (<= 0.20)")

    lbl_offsets = {
        "REINVX_096": (-28, -24),
        "REINVX_173": (-6, 18),
        "REINVX_140": (-52, 22),
    }
    for _, r in reinv2.iterrows():
        gid = r["gen_id"]
        if gid in lbl_offsets:
            dx, dy = lbl_offsets[gid]
            ax1.annotate(gid, (-r["gnina_affinity_kcal"], r["hERG"]), xytext=(dx, dy), textcoords="offset points",
                         fontsize=9.0, fontweight="bold", color="#00695C",
                         bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.82),
                         arrowprops=dict(arrowstyle="-", color="#00695C", lw=0.7))

    ax1.set_xlabel("-Vina Affinity on 5Y2O (kcal/mol, higher = stronger)", fontweight="bold")
    ax1.set_ylabel("Predicted hERG Risk (lower = safer)", fontweight="bold")
    ax1.set_title("(b) Affinity vs. hERG Safety: Round 1 vs. Round 2", fontweight="bold", fontsize=9.5)
    ax1.set_xlim(1.2, 8.5)
    ax1.set_ylim(0.05, 0.84)
    ax1.legend(fontsize=7.3, loc="upper left", frameon=True, facecolor="white")
    ax1.grid(True, linestyle=":", alpha=0.35)
    despine(ax1)

    plt.savefig(os.path.join(FIG_DIR, "fig9_reinvent_tradeoff.png"), dpi=300, facecolor="white")
    plt.close()


# ---------------------------------------------------------------------------
# Figure 10: Parent-to-Derivative Modification & Full-Pipeline Radar/Delta Comparison
# ---------------------------------------------------------------------------
def make_fig10_parent_derivative():
    f5 = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv")).set_index("chembl_id")
    r2 = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_full_pipeline_top10.csv")).set_index("gen_id")

    fig = plt.figure(figsize=(11.0, 4.3), layout="constrained")
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 1.35])

    p358, d096 = f5.loc["CHEMBL358058"], r2.loc["REINVX_096"]
    p184, d140 = f5.loc["CHEMBL184599"], r2.loc["REINVX_140"]
    pairs = [
        (
            "CHEMBL358058 (Parent)",
            p358["SMILES"],
            f"Aff {p358['gnina_affinity_kcal']:.2f} | CNN {p358['gnina_cnn_pose_score']:.3f} | CNNaff {p358['gnina_cnn_affinity']:.3f}",
            "REINVX_096 (Allyl Derivative)",
            d096["SMILES"],
            f"Aff {d096['gnina_affinity_kcal']:.2f} | CNN {d096['gnina_cnn_pose_score']:.3f} ({d096['gnina_cnn_pose_score'] - p358['gnina_cnn_pose_score']:+.3f}) | CNNaff {d096['gnina_cnn_affinity']:.3f}",
        ),
        (
            "CHEMBL184599 (Parent)",
            p184["SMILES"],
            f"Aff {p184['gnina_affinity_kcal']:.2f} | CNN {p184['gnina_cnn_pose_score']:.3f} | CNNaff {p184['gnina_cnn_affinity']:.3f}",
            "REINVX_140 (Methoxy Derivative)",
            d140["SMILES"],
            f"Aff {d140['gnina_affinity_kcal']:.2f} ({d140['gnina_affinity_kcal'] - p184['gnina_affinity_kcal']:+.2f}) | CNN {d140['gnina_cnn_pose_score']:.3f} | CNNaff {d140['gnina_cnn_affinity']:.3f}",
        ),
    ]

    for row_i, (p_title, p_smi, p_sub, d_title, d_smi, d_sub) in enumerate(pairs):
        ax_p = fig.add_subplot(gs[row_i, 0])
        ax_p.imshow(render_clean_mol(p_smi, size=(340, 210)))
        ax_p.set_xticks([]); ax_p.set_yticks([])
        pref = "(a) " if row_i == 0 else ""
        ax_p.set_title(f"{pref}{p_title}\n{p_sub}", fontsize=7.4, fontweight="bold", color=OI["blue"])
        for sp in ax_p.spines.values():
            sp.set_edgecolor(OI["blue"])

        ax_d = fig.add_subplot(gs[row_i, 1])
        ax_d.imshow(render_clean_mol(d_smi, size=(340, 210)))
        ax_d.set_xticks([]); ax_d.set_yticks([])
        ax_d.set_title(f"{d_title}\n{d_sub}", fontsize=7.4, fontweight="bold", color=OI["green"])
        for sp in ax_d.spines.values():
            sp.set_edgecolor(OI["green"])

    # (b) Metric-by-metric delta comparison bar chart (Derivative minus Parent)
    ax_b = fig.add_subplot(gs[:, 2])
    metrics_lbl = ["-Vina Aff\n(kcal/mol)", "CNN Pose\nScore (x10)", "CNN Aff\n(pKd unit)", "QED\n(x10)", "MoLFormer\nCos (x10)"]
    derivs = [
        ("REINVX_096 vs CHEMBL358058", "REINVX_096", "CHEMBL358058", OI["green"]),
        ("REINVX_173 vs CHEMBL358058", "REINVX_173", "CHEMBL358058", OI["skyblue"]),
        ("REINVX_140 vs CHEMBL184599", "REINVX_140", "CHEMBL184599", OI["orange"]),
    ]
    x = np.arange(len(metrics_lbl))
    w = 0.25
    for idx, (lbl, gid, pid, col) in enumerate(derivs):
        rd = r2.loc[gid]
        rp = f5.loc[pid]
        deltas = [
            (-rd["gnina_affinity_kcal"]) - (-rp["gnina_affinity_kcal"]),
            (rd["gnina_cnn_pose_score"] - rp["gnina_cnn_pose_score"]) * 10.0,
            rd["gnina_cnn_affinity"] - rp["gnina_cnn_affinity"],
            (rd["QED"] - rp["QED"]) * 10.0,
            (rd["molformer_cos_max_ctrl"] - rp["molformer_cos_max_ctrl"]) * 10.0,
        ]
        bars = ax_b.bar(x + (idx - 1) * w, deltas, width=w, color=col, edgecolor="#222222", linewidth=0.5, label=lbl)
        for b, dv in zip(bars, deltas):
            va = "bottom" if dv >= 0 else "top"
            off = 0.05 if (idx == 0 and abs(dv - 0.41) < 0.02) else (0.02 if dv >= 0 else -0.02)
            ax_b.text(b.get_x() + b.get_width() / 2, dv + off, f"{dv:+.2f}", ha="center", va=va, fontsize=6.6, fontweight="bold")

    ax_b.axhline(0, color="#1E293B", linewidth=0.9)
    ax_b.set_xticks(x)
    ax_b.set_xticklabels(metrics_lbl, fontsize=9.0, fontweight="bold")
    ax_b.set_ylim(-0.65, 1.35)
    ax_b.set_ylabel("Metric Change (Derivative - Parent; >0 Improved)", fontweight="bold", fontsize=8.1)
    ax_b.set_title("(b) Selected-Derivative Metrics vs. Parent", fontweight="bold", fontsize=9.4)
    ax_b.legend(loc="upper right", fontsize=7.3, frameon=True, facecolor="white")
    ax_b.grid(axis="y", linestyle="--", alpha=0.35)
    despine(ax_b)

    plt.savefig(os.path.join(FIG_DIR, "fig10_reinvent_parent_derivative.png"), dpi=300, facecolor="white")
    plt.close()


def main():
    # Clean legacy 6-figure filenames that changed numbering so experiment/figures stays exact
    for old_f in ["fig2_multimodel_consensus.png", "fig3_gnina_docking_comparison.png",
                  "fig4_final_structures.png", "fig5_admet_safety_profile.png", "fig6_reinvent_tradeoff.png"]:
        p = os.path.join(FIG_DIR, old_f)
        if os.path.exists(p):
            os.remove(p)

    print("Generating Fig 1 (Workflow + Funnel)...")
    make_fig1_funnel()
    print("Generating Fig 2 (Bemis-Murcko Scaffold Highlighting + MW/LogP)...")
    make_fig2_scaffold_diversity()
    print("Generating Fig 3 (Multi-Model Consensus Scatter + Rank Heatmap)...")
    make_fig3_consensus()
    print("Generating Fig 4 (py3Dmol 3D Pocket Poses 1x4)...")
    make_fig4_3d_poses()
    print("Generating Fig 5 (5Y2O vs 2XKW Cross-Docking & 3D CNN Scores)...")
    make_fig5_docking_metrics()
    print("Generating Fig 6 (PDB 5Y2O Residue Contact Distance Matrix)...")
    make_fig6_residue_contacts()
    print("Generating Fig 7 (2D Chemical Structure Grid Cards)...")
    make_fig7_structures()
    print("Generating Fig 8 (7-Endpoint ADMET + Solubility vs hERG Margin)...")
    make_fig8_admet_profile()
    print("Generating Fig 9 (REINVENT4 R1 Failure Breakdown + R2 Tradeoff)...")
    make_fig9_reinvent_tradeoff()
    print("Generating Fig 10 (Parent-to-Derivative Structure & Full-Pipeline Delta)...")
    make_fig10_parent_derivative()
    print("All 10 publication-grade figures (300 DPI, Okabe-Ito, 3D py3Dmol poses) generated in experiment/figures/.")


if __name__ == "__main__":
    main()
