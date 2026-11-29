"""
환경 스냅샷 기록 (snapshot_env.py)
==================================
"그때 어떤 버전·설정으로 돌렸나"를 JSON 한 파일로 남깁니다. 읽기 전용.

사용 예:
  python snapshot_env.py --out environment_snapshot.json
  python snapshot_env.py --out run_env.json --hash "가중치.pth" --hash "입력.csv"
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def pkg_version(name: str) -> str | None:
    if importlib.util.find_spec(name) is None:
        return None
    try:
        mod = __import__(name)
        return getattr(mod, "__version__", "?")
    except Exception:
        return "?"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gpu_info() -> str | None:
    try:
        p = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace",
        )
        return p.stdout.strip() if p.returncode == 0 else None
    except Exception:
        return None


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="환경 스냅샷")
    p.add_argument("--out", default="environment_snapshot.json")
    p.add_argument("--hash", action="append", default=[], help="SHA256 계산할 파일(여러 번 가능)")
    args = p.parse_args()

    packages = {}
    for name in ["torch", "dgl", "dgllife", "rdkit", "admet_ai", "transformers", "pandas", "numpy", "reinvent", "openpyxl"]:
        v = pkg_version(name)
        if v:
            packages[name] = v

    cuda = None
    if "torch" in packages:
        try:
            import torch
            cuda = bool(torch.cuda.is_available())
        except Exception:
            pass

    hashes = {}
    for h in args.hash:
        fp = Path(h)
        if fp.is_file():
            hashes[str(fp)] = {"sha256": sha256(fp), "size": fp.stat().st_size}
        else:
            hashes[str(fp)] = {"error": "not found"}

    disk = {}
    for anchor in {Path.cwd().anchor or "C:\\", "C:\\"}:
        try:
            du = shutil.disk_usage(anchor)
            disk[anchor] = round(du.free / (1024 ** 3), 1)
        except Exception:
            pass

    snap = {
        "created": datetime.now().astimezone().isoformat(),
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "platform": platform.platform(),
        "packages": packages,
        "cuda_available": cuda,
        "gpu": gpu_info(),
        "free_gb": disk,
        "file_hashes": hashes,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(snap, ensure_ascii=False, indent=2))
    print(f"\n저장: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
