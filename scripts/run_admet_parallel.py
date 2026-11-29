"""
ADMET-AI 병렬 실행 스크립트 (향후 신규/재계산용)
=================================================
기존 run_chembl_admet_checkpoints.py 의 청크 체크포인트/검증/실패기록 규칙을 그대로 따르되,
입력을 여러 조각(shard)으로 나눠 N개의 독립 프로세스로 병렬 실행합니다.

중요(안전 규칙):
- 기존 admet_results 결과 폴더를 덮어쓰지 않습니다. 반드시 새 --output-dir 를 사용하세요.
- 기존 폴더에 이 스크립트가 만든 표식(parallel_run.json)이 없는데 chunks/ 가 있으면 중단합니다.
- admet-ai 환경(패키지)은 수정하지 않습니다. 같은 환경의 프로세스를 여러 개 띄울 뿐입니다.
- 실행되지 않은 행은 값을 만들지 않고, 실패는 status/error 로 기록합니다.

사용 예:
  python run_admet_parallel.py ^
    --input "D:\\...\\chembl_37_id_smiles.txt" ^
    --output-dir "D:\\...\\admet_results_parallel" ^
    --chunk-size 5000 --workers 6 --threads-per-worker 4

  # 소량 스모크 테스트
  python run_admet_parallel.py --input test.tsv --output-dir test_out --workers 3 --threads-per-worker 2 --limit 30
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------- 공통 유틸

def log_line(path: Path, message: str) -> None:
    line = f"{datetime.now().astimezone().isoformat()} {message}"
    print(line, flush=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def detect_sep(path: Path) -> str:
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        first = fh.readline()
    if "\t" in first:
        return "\t"
    if "," in first:
        return ","
    raise ValueError("구분자(탭/쉼표)를 감지하지 못했습니다.")


def count_data_rows(path: Path) -> int:
    n = 0
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        fh.readline()  # header
        for _ in fh:
            n += 1
    return n


# ---------------------------------------------------------------- 워커 모드

def run_worker(args) -> int:
    # 콘솔 인코딩(cp949)에서 진행바 유니코드 출력 실패를 막기 위해 UTF-8 로 재설정
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    # 스레드 제한은 부모 Popen env 에서 설정되어 있어야 함(import 전 적용).
    import pandas as pd
    from admet_ai import ADMETModel
    from rdkit import Chem

    os.environ.setdefault("PYTHONUNBUFFERED", "1")

    output_dir: Path = args.output_dir
    shard_file: Path = args.shard_file
    name: str = args.shard_name
    chunks_dir = output_dir / "chunks" / name
    chunks_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / f"worker_{name}.log"
    progress_path = output_dir / f"progress_{name}.json"

    def valid_smiles(value: object) -> bool:
        if pd.isna(value):
            return False
        return Chem.MolFromSmiles(str(value).strip()) is not None

    def check_chunk(path: Path, expected_ids: list[str]) -> bool:
        if not path.is_file() or path.stat().st_size == 0:
            return False
        try:
            data = pd.read_csv(path)
            return (
                len(data) == len(expected_ids)
                and data[args.id_col].astype(str).tolist() == [str(x) for x in expected_ids]
                and "SMILES" in data.columns
                and "status" in data.columns
            )
        except Exception:
            return False

    log_line(log_path, f"WORKER {name} start shard={shard_file}")

    model = None
    completed = 0
    skipped = 0
    failed_rows = 0
    started = time.time()

    for chunk_index, chunk in enumerate(
        pd.read_csv(shard_file, sep=args.sep, dtype=str, chunksize=args.chunk_size)
    ):
        chunk_file = chunks_dir / f"chunk_{chunk_index:05d}.csv"
        ids = chunk[args.id_col].astype(str).tolist()
        if check_chunk(chunk_file, ids):
            skipped += len(chunk)
            completed += len(chunk)
            log_line(log_path, f"SKIP verified chunk={chunk_index} rows={len(chunk)} total={completed}")
            continue

        chunk = chunk.rename(columns={args.smiles_col: "SMILES"})
        chunk["status"] = "pending"
        chunk["error"] = ""
        valid_mask = chunk["SMILES"].map(valid_smiles)
        chunk.loc[~valid_mask, "status"] = "invalid_smiles"
        chunk.loc[~valid_mask, "error"] = "RDKit could not parse SMILES"
        valid_positions = list(chunk.index[valid_mask])

        if valid_positions:
            if model is None:
                log_line(log_path, "Loading ADMET-AI model")
                model = ADMETModel()
            valid_values = chunk.loc[valid_positions, "SMILES"].astype(str).tolist()
            try:
                predictions = model.predict(smiles=valid_values)
                if not isinstance(predictions, pd.DataFrame):
                    predictions = pd.DataFrame(predictions)
                predictions = predictions.reset_index(drop=True)
                if len(predictions) != len(valid_values):
                    raise RuntimeError(
                        f"prediction row count {len(predictions)} != input {len(valid_values)}"
                    )
                for column in predictions.columns:
                    chunk.loc[valid_positions, column] = predictions[column].to_numpy()
                chunk.loc[valid_positions, "status"] = "ok"
            except Exception as exc:
                chunk.loc[valid_positions, "status"] = "prediction_error"
                chunk.loc[valid_positions, "error"] = repr(exc)

        temp_file = chunk_file.with_suffix(".tmp.csv")
        chunk.to_csv(temp_file, index=False, encoding="utf-8-sig")
        os.replace(temp_file, chunk_file)
        if not check_chunk(chunk_file, ids):
            raise RuntimeError(f"chunk verification failed: {chunk_file}")

        n_failed = int((chunk["status"] != "ok").sum())
        failed_rows += n_failed
        completed += len(chunk)
        progress = {
            "shard": name,
            "chunk_index": chunk_index,
            "rows_saved": completed,
            "skipped_verified_rows": skipped,
            "failed_rows": failed_rows,
            "last_chunk_file": str(chunk_file),
            "elapsed_seconds": time.time() - started,
        }
        progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")
        log_line(
            log_path,
            f"DONE verified chunk={chunk_index} rows={len(chunk)} total={completed} failed={n_failed}",
        )

    log_line(log_path, f"WORKER {name} stop rows_saved={completed} failed={failed_rows}")
    return 0


# ---------------------------------------------------------------- 부모 모드

def make_shards(input_path: Path, shard_dir: Path, workers: int, sep: str, limit: int) -> list[Path]:
    shard_dir.mkdir(parents=True, exist_ok=True)
    shard_files = [shard_dir / f"shard_{i:02d}.tsv" for i in range(workers)]
    handles = [f.open("w", encoding="utf-8", newline="") for f in shard_files]
    try:
        with input_path.open("r", encoding="utf-8", errors="replace") as fh:
            header = fh.readline()
            for h in handles:
                h.write(header)
            i = 0
            for line in fh:
                if limit and i >= limit:
                    break
                handles[i % workers].write(line)
                i += 1
            total = i
    finally:
        for h in handles:
            h.close()
    print(f"shards: {workers}, rows distributed: {total}", flush=True)
    return shard_files


def run_parent(args) -> int:
    input_path: Path = args.input
    output_dir: Path = args.output_dir

    if not input_path.is_file():
        print(f"ERROR 입력 파일 없음: {input_path}", flush=True)
        return 2

    output_dir.mkdir(parents=True, exist_ok=True)
    marker = output_dir / "parallel_run.json"

    # 안전장치: 이 스크립트가 만든 폴더가 아닌데 chunks 가 이미 있으면 중단(원본 보호)
    if (output_dir / "chunks").exists() and not marker.exists():
        print(
            "ERROR 이 폴더에 이미 chunks/ 가 있지만 parallel_run.json 표식이 없습니다.\n"
            "       기존 결과를 덮어쓰지 않기 위해 중단합니다. 새 --output-dir 를 지정하세요.",
            flush=True,
        )
        return 3

    sep = args.sep if args.sep != "auto" else detect_sep(input_path)
    total_rows = count_data_rows(input_path)
    if args.limit:
        total_rows = min(total_rows, args.limit)

    shard_dir = output_dir / "_input_shards"
    shard_files = make_shards(input_path, shard_dir, args.workers, sep, args.limit)

    marker.write_text(
        json.dumps(
            {
                "created": datetime.now().astimezone().isoformat(),
                "input": str(input_path),
                "output_dir": str(output_dir),
                "workers": args.workers,
                "threads_per_worker": args.threads_per_worker,
                "chunk_size": args.chunk_size,
                "sep": sep,
                "id_col": args.id_col,
                "smiles_col": args.smiles_col,
                "limit": args.limit,
                "total_rows": total_rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    run_log = output_dir / "parallel_run.log"
    log_line(run_log, f"PARALLEL start rows={total_rows} workers={args.workers} threads/worker={args.threads_per_worker}")

    env = os.environ.copy()
    t = str(max(1, args.threads_per_worker))
    for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[var] = t
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    procs = []
    started = time.time()
    for i, shard in enumerate(shard_files):
        cmd = [
            sys.executable, str(Path(__file__).resolve()), "--worker",
            "--output-dir", str(output_dir),
            "--shard-file", str(shard),
            "--shard-name", f"shard_{i:02d}",
            "--chunk-size", str(args.chunk_size),
            "--id-col", args.id_col,
            "--smiles-col", args.smiles_col,
            "--sep", sep,
        ]
        procs.append(
            subprocess.Popen(
                cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
            )
        )

    # 스트리밍 로그
    for p in procs:
        for line in p.stdout:
            sys.stdout.write(line)
        p.wait()

    elapsed = time.time() - started
    codes = [p.returncode for p in procs]
    ok = all(c == 0 for c in codes)

    # 결과 집계
    total_saved = 0
    total_failed = 0
    for i in range(args.workers):
        pj = output_dir / f"progress_shard_{i:02d}.json"
        if pj.exists():
            try:
                d = json.loads(pj.read_text(encoding="utf-8"))
                total_saved += int(d.get("rows_saved", 0))
                total_failed += int(d.get("failed_rows", 0))
            except Exception:
                pass

    status = {
        "finished": datetime.now().astimezone().isoformat(),
        "elapsed_seconds": round(elapsed, 2),
        "workers": args.workers,
        "exit_codes": codes,
        "all_ok": ok,
        "rows_saved": total_saved,
        "rows_failed": total_failed,
        "output_dir": str(output_dir),
    }
    (output_dir / "parallel_status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    log_line(
        run_log,
        f"PARALLEL stop all_ok={ok} codes={codes} rows_saved={total_saved} rows_failed={total_failed} elapsed={elapsed:.1f}s",
    )
    return 0 if ok else 4


# ---------------------------------------------------------------- 진입점

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="ADMET-AI 병렬 실행")
    p.add_argument("--input", type=Path, help="입력 파일(탭 또는 쉼표)")
    p.add_argument("--output-dir", type=Path, required=True, help="새 결과 폴더(기존 결과 덮어쓰기 금지)")
    p.add_argument("--chunk-size", type=int, default=5000)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--threads-per-worker", type=int, default=5)
    p.add_argument("--sep", default="auto", help="auto|tab|comma 또는 실제 문자")
    p.add_argument("--id-col", default="chembl_id")
    p.add_argument("--smiles-col", default="smiles")
    p.add_argument("--limit", type=int, default=0, help="앞에서 N행만 처리(스모크 테스트)")
    # 워커 전용
    p.add_argument("--worker", action="store_true")
    p.add_argument("--shard-file", type=Path)
    p.add_argument("--shard-name")
    return p


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = build_parser().parse_args()
    if args.sep == "tab":
        args.sep = "\t"
    elif args.sep == "comma":
        args.sep = ","
    if args.worker:
        return run_worker(args)
    if args.input is None:
        print("ERROR --input 이 필요합니다.", flush=True)
        return 2
    return run_parent(args)


if __name__ == "__main__":
    sys.exit(main())
