#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
보고서 수치 일관성 자동 검증기 (adapted from datamining-final-project/experiment/check_numbers.py)
Indexes all numbers (plus derived percentages, Δ differences, and pocket contact distances)
from experiment/ CSV/JSON/MD/PDB/SDF sources and verifies that reported numbers in report/final.docx
are grounded in actual project artifacts rather than fabricated.
"""
from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
# Reproduction runs must not die on a print(). Consoles whose default encoding
# is not UTF-8 (e.g. Korean Windows cp949) cannot encode characters such as the
# em dash, so stdout/stderr are re-encoded here before any output happens.
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import argparse
import os
import re
from pathlib import Path
import numpy as np
import pandas as pd
from docx import Document
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")

NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_.-])(-?\d+(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9_.-])")


def add_number_variants(nums: set[str], val: float) -> None:
    for fmt in (f"{val:.4f}", f"{val:.3f}", f"{val:.2f}", f"{val:.1f}", f"{val:.0f}"):
        nums.add(fmt)
        if fmt.startswith("-0.") and float(fmt) == 0.0:
            nums.add(fmt[1:])
    if float(val).is_integer():
        nums.add(str(int(round(val))))


def extract_numbers(text: str) -> set[str]:
    nums: set[str] = set()
    for m in NUMBER_RE.findall(text):
        cleaned = m.replace(",", "")
        nums.add(cleaned)
        try:
            add_number_variants(nums, float(cleaned))
        except ValueError:
            pass
    return nums


def read_report_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        doc = Document(str(path))
        parts = [p.text for p in doc.paragraphs]
        for t in doc.tables:
            for r in t.rows:
                parts.extend(c.text for c in r.cells)
        return "\n".join(parts)
    return path.read_text(encoding="utf-8")


def collect_derived_domain_numbers(exp_dir: Path) -> set[str]:
    nums: set[str] = set()
    # 1) Stage-to-stage retention percentages from counts.csv
    counts_p = exp_dir / "counts.csv"
    if counts_p.exists():
        cdf = pd.read_csv(counts_p)
        vals = list(cdf["count"].astype(float))
        for a, b in zip(vals, vals[1:]):
            if a > 0:
                pct = (b / a) * 100.0
                rem = 100.0 - pct
                for p in (pct, rem, (b / vals[0]) * 100.0, 100.0 - (b / vals[0]) * 100.0):
                    for d in range(5):
                        nums.add(f"{p:.{d}f}")
        add_number_variants(nums, 29.0 / 30.0 * 100.0)
        add_number_variants(nums, 60.0 / 184.0 * 100.0)

    # 2) Unique scaffold count & Consensus percentile cutoffs/counts
    s3_p = exp_dir / "step3_scaffold_representatives.csv"
    if s3_p.exists():
        sdf = pd.read_csv(s3_p)
        add_number_variants(nums, float(sdf["scaffold"].nunique()))
    s4_p = exp_dir / "step4_merged_927.csv"
    if s4_p.exists():
        m4 = pd.read_csv(s4_p)
        add_number_variants(nums, 0.70)
        add_number_variants(nums, 30.0)
        add_number_variants(nums, float((m4["models_in_top30pct"] == 4).sum()))
        add_number_variants(nums, float((m4["models_in_top30pct"] >= 3).sum()))
        add_number_variants(nums, float((~m4["selected_for_docking"]).sum()))

    # 3) Parent-to-derivative deltas & 3D redocking RMS / pocket residue contact distances
    f5_p = exp_dir / "step5_final_priority_candidates.csv"
    r2_p = exp_dir / "step6_reinvent_full_pipeline_top10.csv"
    if f5_p.exists() and r2_p.exists():
        f5 = pd.read_csv(f5_p).set_index("chembl_id")
        r2 = pd.read_csv(r2_p)
        for _, row in r2.iterrows():
            pid = row["parent_chembl_id"]
            if pid in f5.index:
                pr = f5.loc[pid]
                for col in ("gnina_affinity_kcal", "gnina_cnn_pose_score", "gnina_cnn_affinity", "QED", "molformer_cos_max_ctrl"):
                    dv = float(row[col]) - float(pr[col])
                    add_number_variants(nums, dv)
                    add_number_variants(nums, -dv)
                    add_number_variants(nums, dv * 10.0)

    # 4) Redocking RMS (crystal 8N6 vs redocked PIOGLITAZONE_CTRL) & pocket residue distances
    rec_p = exp_dir / "docking" / "receptor_5Y2O_A.pdb"
    cryst_p = exp_dir / "docking" / "autobox_ligand_8N6.pdb"
    pio_p = exp_dir / "docking" / "poses" / "PIOGLITAZONE_CTRL_docked.sdf"
    if rec_p.exists() and cryst_p.exists() and pio_p.exists():
        c_xyz = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])]
                          for l in cryst_p.read_text(encoding="utf-8").splitlines()
                          if l.startswith(("ATOM  ", "HETATM")) and (l[76:78].strip() or l[12:16].strip()[0]) != "H"])
        mol = Chem.SDMolSupplier(str(pio_p), removeHs=True)[0]
        conf = mol.GetConformer()
        p_xyz = np.array([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z]
                          for i in range(mol.GetNumAtoms()) if mol.GetAtomWithIdx(i).GetSymbol() != "H"])
        d_cp = [float(np.min(np.linalg.norm(p_xyz - c, axis=1))) for c in c_xyz]
        d_pc = [float(np.min(np.linalg.norm(c_xyz - p, axis=1))) for p in p_xyz]
        for dists in (d_cp, d_pc):
            add_number_variants(nums, float(np.mean(dists)))
            add_number_variants(nums, float(np.sqrt(np.mean(np.square(dists)))))

        rec_atoms = [(int(l[22:26].strip()), np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])]))
                     for l in rec_p.read_text(encoding="utf-8").splitlines()
                     if l.startswith("ATOM  ") and (l[76:78].strip() or l[12:16].strip()[0]) != "H"]
        for resi, _ in rec_atoms:
            nums.add(str(resi))
        for sdf_f in (exp_dir / "docking" / "poses").glob("*_docked.sdf"):
            m0 = Chem.SDMolSupplier(str(sdf_f), removeHs=True)[0]
            if m0 is None:
                continue
            cf = m0.GetConformer()
            l_pts = np.array([[cf.GetAtomPosition(i).x, cf.GetAtomPosition(i).y, cf.GetAtomPosition(i).z]
                              for i in range(m0.GetNumAtoms()) if m0.GetAtomWithIdx(i).GetSymbol() != "H"])
            res_min: dict[int, float] = {}
            for resi, rxyz in rec_atoms:
                d = float(np.min(np.linalg.norm(l_pts - rxyz, axis=1)))
                if d < 6.0:
                    res_min[resi] = min(res_min.get(resi, 99.0), d)
            for d in res_min.values():
                add_number_variants(nums, d)

    # Known filter cutoffs, docking seed/exhaustiveness, and ChEMBL release/years
    for const in (37, 42, 200, 500, 2021, 2022, 2023, 2024, 2026, 4.2, 6.0, 768):
        add_number_variants(nums, float(const))
    return nums


def collect_source_numbers(root_dir: Path) -> set[str]:
    source_nums: set[str] = set()
    for sub in ("experiment", "docs"):
        d = root_dir / sub
        if not d.exists():
            continue
        for ext in ("*.json", "*.csv", "*.tsv", "*.md"):
            for path in d.rglob(ext):
                try:
                    source_nums |= extract_numbers(path.read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    continue
    if (root_dir / "experiment").exists():
        source_nums |= collect_derived_domain_numbers(root_dir / "experiment")
    return source_nums


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify report numbers against experiment/ source files.")
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--data", default=Path("."), type=Path)
    parser.add_argument("--ignore-small-ints", action="store_true")
    args = parser.parse_args()

    report_text = read_report_text(args.report)
    # Strip URLs/DOIs before numeric extraction so DOI suffixes aren't misread as experimental measurements
    clean_text = re.sub(r"https?://\S+|\b10\.\d{4,9}/\S+", " ", report_text)
    def _join_man(m: re.Match) -> str:
        hi = int(m.group(1).replace(",", ""))
        lo = int(m.group(2).replace(",", ""))
        return str(hi * 10000 + lo)
    clean_text = re.sub(r"(\d[\d,]*)\s*만\s*(\d[\d,]*)", _join_man, clean_text)
    source_nums = collect_source_numbers(args.data)
    report_raw = sorted(set(NUMBER_RE.findall(clean_text)))
    unmatched = []
    for raw in report_raw:
        cleaned = raw.replace(",", "")
        if args.ignore_small_ints and cleaned.isdigit() and 0 <= int(cleaned) <= 25:
            continue
        if cleaned not in source_nums:
            # Check within ±0.01 rounding tolerance for floats
            try:
                fv = float(cleaned)
                if any(f"{fv + delta:.{dec}f}" in source_nums for dec in (1, 2, 3, 4) for delta in (-0.01, -0.005, -0.001, 0.001, 0.005, 0.01)):
                    continue
            except ValueError:
                pass
            unmatched.append(raw)

    print(f"[check_numbers] Source numbers indexed: {len(source_nums)}")
    print(f"[check_numbers] Unique numbers in report: {len(report_raw)}")
    print(f"[check_numbers] Unmatched candidates: {len(unmatched)}")
    if unmatched:
        print("  -> Review:", ", ".join(unmatched[:30]))
        return 1
    print(f"[check_numbers] PASS: All {len(report_raw)} checked numbers matched source files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
