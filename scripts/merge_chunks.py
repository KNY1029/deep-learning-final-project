"""
결과 합치기 도구 (merge_chunks.py)
==================================
ADMET 병렬 실행으로 생긴 청크 CSV들을 하나로 합칩니다. (청크 원본은 건드리지 않음)

사용 예:
  python merge_chunks.py --output-dir "결과폴더" --out merged.csv
  python merge_chunks.py --output-dir "결과폴더" --out merged.csv --sort --id-col chembl_id

합친 파일 옆에 ``<out>.meta.json`` (청크 수, 행 수, status 분포, 시각) 도 함께 저장됩니다.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="청크 CSV 합치기")
    p.add_argument("--output-dir", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sort", action="store_true", help="ID 기준 정렬")
    p.add_argument("--id-col", default="chembl_id")
    args = p.parse_args()

    root = Path(args.output_dir)
    files = sorted(root.rglob("chunk_*.csv"))
    if not files:
        print("ERROR 청크 파일이 없습니다:", root)
        return 1

    frames = []
    for f in files:
        try:
            frames.append(pd.read_csv(f, dtype=str))
        except Exception as e:
            print(f"WARN 읽기 실패 {f.name}: {e}")

    df = pd.concat(frames, ignore_index=True)
    if args.sort and args.id_col in df.columns:
        df = df.sort_values(args.id_col).reset_index(drop=True)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8-sig")

    status_counts = df["status"].value_counts().to_dict() if "status" in df.columns else {}
    meta = {
        "created": datetime.now().astimezone().isoformat(),
        "source_dir": str(root),
        "chunk_files": len(files),
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "status_counts": status_counts,
        "output": str(out),
    }
    meta_path = out.with_suffix(out.suffix + ".meta.json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"청크 파일 : {len(files)}개")
    print(f"행        : {len(df)}")
    print(f"열        : {len(df.columns)}")
    print(f"status    : {status_counts}")
    print(f"저장      : {out}")
    print(f"메타      : {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
