"""
결과 검증 도우미 (verify_outputs.py)
=====================================
계산이 끝난 뒤 "행 수·ID 보존·status 분포·필수 열"을 자동 점검합니다.
값을 새로 만들지 않고, 있는 파일만 읽어서 통과/실패를 판정합니다.

사용법 1) ADMET 병렬 결과 검증
  python verify_outputs.py admet --input 입력.tsv --output-dir 결과폴더

사용법 2) BACE 결과 검증
  python verify_outputs.py bace --results bace_results.csv [--input bace_input.csv]

종료 코드: 0 = 통과, 1 = 실패
"""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

import pandas as pd


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def norm(v) -> str:
    return "" if pd.isna(v) else str(v)


def report(checks: list[tuple[str, bool, str]]) -> int:
    print("\n=== 검증 결과 ===")
    all_ok = True
    for name, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        print(f"[{mark}] {name}" + (f"  ({detail})" if detail else ""))
    print("\n최종:", "통과 ✅" if all_ok else "실패 ❌")
    return 0 if all_ok else 1


# ---------------------------------------------------------------- ADMET

def verify_admet(args) -> int:
    sep = "\t" if args.sep == "tab" else ("," if args.sep == "comma" else args.sep)
    if not Path(args.input).is_file():
        print("ERROR 입력 파일 없음:", args.input)
        return 1

    inp = pd.read_csv(args.input, sep=sep, dtype=str)
    if args.id_col not in inp.columns or args.smiles_col not in inp.columns:
        print(f"ERROR 입력에 '{args.id_col}' 또는 '{args.smiles_col}' 열이 없음")
        return 1

    exp_ids = inp[args.id_col].map(norm).tolist()
    exp_smiles = {i: norm(s) for i, s in zip(exp_ids, inp[args.smiles_col])}
    if args.limit:
        exp_ids = exp_ids[: args.limit]

    chunk_files = sorted(glob.glob(str(Path(args.output_dir) / "chunks" / "shard_*" / "chunk_*.csv")))
    checks: list[tuple[str, bool, str]] = []
    checks.append(("청크 파일 존재", len(chunk_files) > 0, f"{len(chunk_files)}개"))
    if not chunk_files:
        return report(checks)

    out = pd.concat([pd.read_csv(f, dtype=str) for f in chunk_files], ignore_index=True)
    got_ids = out[args.id_col].map(norm).tolist() if args.id_col in out.columns else []

    checks.append(("필수 열 존재", all(c in out.columns for c in [args.id_col, "SMILES", "status", "error"]),
                   ", ".join(out.columns[:4]) + " ..."))
    checks.append(("행 수 일치", len(out) == len(exp_ids), f"기대 {len(exp_ids)} / 실제 {len(out)}"))
    checks.append(("ID 중복 없음", len(got_ids) == len(set(got_ids)),
                   f"중복 {len(got_ids) - len(set(got_ids))}개"))
    missing = set(exp_ids) - set(got_ids)
    extra = set(got_ids) - set(exp_ids)
    checks.append(("ID 누락 없음", len(missing) == 0, f"누락 {len(missing)}개"))
    checks.append(("불필요 ID 없음", len(extra) == 0, f"추가 {len(extra)}개"))

    # SMILES 보존 확인 (ID 기준 대조)
    mismatch = 0
    if "SMILES" in out.columns:
        for i, s in zip(out[args.id_col].map(norm), out["SMILES"].map(norm)):
            if i in exp_smiles and exp_smiles[i] != s:
                mismatch += 1
    checks.append(("SMILES 보존", mismatch == 0, f"불일치 {mismatch}개"))

    if "status" in out.columns:
        vc = out["status"].map(norm).value_counts().to_dict()
        checks.append(("status 열 값 존재", len(vc) > 0, str(vc)))
        ok_rows = out[out["status"].map(norm) == "ok"]
        pred_cols = [c for c in out.columns if c not in {args.id_col, "SMILES", "status", "error"}]
        all_empty = 0
        for _, r in ok_rows.iterrows():
            if all(norm(r[c]) == "" for c in pred_cols):
                all_empty += 1
        checks.append(("ok 행에 예측값 존재", all_empty == 0, f"예측값 비어있는 ok행 {all_empty}개"))

    return report(checks)


# ---------------------------------------------------------------- BACE

def verify_bace(args) -> int:
    if not Path(args.results).is_file():
        print("ERROR 결과 파일 없음:", args.results)
        return 1

    df = pd.read_csv(args.results, dtype=str)
    checks: list[tuple[str, bool, str]] = []

    required = {"row_id", "smiles"}
    checks.append(("필수 열 존재", required.issubset(df.columns), ", ".join(df.columns[:4]) + " ..."))
    checks.append(("행 수 > 0", len(df) > 0, f"{len(df)}행"))

    if args.input and Path(args.input).is_file():
        src = pd.read_csv(args.input, dtype=str)
        same_rows = len(df) == len(src)
        same_ids = df["row_id"].map(norm).tolist() == src["row_id"].map(norm).tolist()
        same_smi = df["smiles"].map(norm).tolist() == src["smiles"].map(norm).tolist()
        checks.append(("입력 행 수 일치", same_rows, f"입력 {len(src)} / 결과 {len(df)}"))
        checks.append(("row_id 순서 보존", same_ids, ""))
        checks.append(("SMILES 보존", same_smi, ""))

    status_cols = [c for c in df.columns if c.endswith("_status")]
    checks.append(("모델 status 열 존재", len(status_cols) > 0, f"{len(status_cols)}개"))

    for sc in status_cols:
        model = sc[: -len("_status")]
        logit_col = f"{model}_logits"
        vals = df[sc].map(norm)
        vc = vals.value_counts().to_dict()
        success_no_value = 0
        if logit_col in df.columns:
            mask = (vals == "SUCCESS") & (df[logit_col].map(norm) == "")
            success_no_value = int(mask.sum())
        ok = success_no_value == 0
        checks.append((f"{model} status 분포", ok, f"{vc}" + (f" / SUCCESS인데 logit 없음 {success_no_value}" if success_no_value else "")))

    return report(checks)


# ---------------------------------------------------------------- 진입점

def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="결과 검증 도우미")
    sub = p.add_subparsers(dest="mode", required=True)

    a = sub.add_parser("admet", help="ADMET 병렬 결과 검증")
    a.add_argument("--input", required=True)
    a.add_argument("--output-dir", required=True)
    a.add_argument("--sep", default="tab")
    a.add_argument("--id-col", default="chembl_id")
    a.add_argument("--smiles-col", default="smiles")
    a.add_argument("--limit", type=int, default=0)

    b = sub.add_parser("bace", help="BACE 결과 검증")
    b.add_argument("--results", required=True)
    b.add_argument("--input", default=None)

    args = p.parse_args()
    if args.mode == "admet":
        return verify_admet(args)
    return verify_bace(args)


if __name__ == "__main__":
    sys.exit(main())
