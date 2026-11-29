"""
입력 정리·검증 도구 (prep_input.py)
====================================
대량 계산 **전에** 입력을 미리 검사합니다.
- 유효/무효/중복/빈 SMILES 분류
- 정상 SMILES만 별도 파일로 저장 (원본 열 보존)
- 무효·중복은 report 파일에 기록 (값을 만들지 않음)

사용 예:
  python prep_input.py --input chembl_37_id_smiles.txt --out-clean clean.tsv --out-report report.csv
  python prep_input.py --input bace_input.csv --id-col row_id --smiles-col smiles --out-clean clean.tsv
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def detect_sep(path: Path) -> str:
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        first = fh.readline()
    return "\t" if "\t" in first else ("," if "," in first else None)


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="입력 SMILES 정리·검증")
    p.add_argument("--input", required=True)
    p.add_argument("--out-clean", required=True, help="정상 행만 담은 출력 파일(TSV)")
    p.add_argument("--out-report", default="input_report.csv", help="무효/중복 기록 CSV")
    p.add_argument("--id-col", default=None, help="없으면 row_id 자동 생성")
    p.add_argument("--smiles-col", default="smiles")
    p.add_argument("--out-id-name", default="chembl_id", help="정리 파일의 ID 열 이름")
    p.add_argument("--sep", default="auto")
    args = p.parse_args()

    inp = Path(args.input)
    if not inp.is_file():
        print("ERROR 입력 파일 없음:", inp)
        return 1
    sep = args.sep
    if sep == "auto":
        sep = detect_sep(inp)
    elif sep == "tab":
        sep = "\t"
    elif sep == "comma":
        sep = ","
    if sep is None:
        print("ERROR 구분자를 감지하지 못했습니다.")
        return 1

    with inp.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=sep)
        rows = list(reader)

    if not rows:
        print("ERROR 입력에 데이터 행이 없습니다.")
        return 1
    fields = list(rows[0].keys())
    if args.smiles_col not in fields:
        print(f"ERROR '{args.smiles_col}' 열이 없습니다. 실제 열: {fields[:8]}")
        return 1
    # --id-col 미지정 시 흔한 ID 열을 자동 인식 (없으면 새로 생성)
    if args.id_col is None:
        for cand in ("chembl_id", "row_id", "id"):
            if cand in fields:
                args.id_col = cand
                print(f"ID 열 자동 인식: '{cand}'")
                break
    has_id = bool(args.id_col) and args.id_col in fields
    if args.id_col and not has_id:
        print(f"WARN '{args.id_col}' 열이 없어 row_id를 자동 생성합니다. 실제 열: {fields[:8]}")

    clean: list[dict] = []
    report: list[dict] = []
    seen: dict[str, str] = {}
    n = 0
    for idx, r in enumerate(rows, start=1):
        n += 1
        rid = str(r.get(args.id_col, "")).strip() if has_id else f"row_{idx:07d}"
        smi = "" if r.get(args.smiles_col) is None else str(r[args.smiles_col]).strip()
        if not smi:
            report.append({"row_id": rid, "smiles": "", "stage": "validation", "error": "empty SMILES"})
            continue
        if Chem.MolFromSmiles(smi) is None:
            report.append({"row_id": rid, "smiles": smi, "stage": "validation", "error": "invalid SMILES"})
            continue
        if smi in seen:
            report.append({"row_id": rid, "smiles": smi, "stage": "duplicate", "error": f"duplicate of {seen[smi]}"})
            continue
        seen[smi] = rid
        clean.append({args.out_id_name: rid, "smiles": smi, **{f"orig_{k}": r[k] for k in fields if k not in {args.smiles_col}}})

    out_clean = Path(args.out_clean)
    out_clean.parent.mkdir(parents=True, exist_ok=True)
    with out_clean.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=[args.out_id_name, "smiles"], delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(clean)

    out_report = Path(args.out_report)
    out_report.parent.mkdir(parents=True, exist_ok=True)
    with out_report.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["row_id", "smiles", "stage", "error"])
        w.writeheader()
        w.writerows(report)

    print(f"전체 행          : {n}")
    print(f"정상(clean)      : {len(clean)}")
    print(f"문제(report)     : {len(report)}  (무효/빈값/중복)")
    print(f"정상 저장        : {out_clean}")
    print(f"문제 기록        : {out_report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
