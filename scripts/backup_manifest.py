"""
가중치·스크립트 백업 목록 (backup_manifest.py)
==============================================
중요 파일들의 SHA256과 크기를 목록(JSON)으로 남기고, 원하면 다른 폴더로 복사합니다.
원본은 변경하지 않습니다.

사용 예:
  python backup_manifest.py --path "BACE*.pth" --path "bace_batched_inference.py" --out manifest.json
  python backup_manifest.py --path "C:\\Users\\DS\\NY\\deep-learning\\*.py" --copy-to "D:\\backup\\scripts"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expand(patterns: list[str]) -> list[Path]:
    files: list[Path] = []
    for pat in patterns:
        pth = Path(pat)
        if pth.is_file():
            files.append(pth)
        else:
            parent = pth.parent if pth.parent != Path("") else Path(".")
            name = pth.name
            if parent.is_dir():
                files.extend(sorted(parent.glob(name)))
    # 중복 제거(절대경로 기준)
    uniq = {}
    for f in files:
        if f.is_file():
            uniq[str(f.resolve())] = f
    return list(uniq.values())


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="가중치·스크립트 백업 목록")
    p.add_argument("--path", action="append", required=True, help="파일/글롭(여러 번 가능)")
    p.add_argument("--out", default="backup_manifest.json")
    p.add_argument("--copy-to", default=None, help="지정하면 이 폴더로 복사")
    args = p.parse_args()

    files = expand(args.path)
    if not files:
        print("ERROR 대상 파일을 못 찾았습니다.")
        return 1

    entries = []
    for f in files:
        entries.append({"path": str(f), "size": f.stat().st_size, "sha256": sha256(f)})

    manifest = {
        "created": datetime.now().astimezone().isoformat(),
        "count": len(entries),
        "total_bytes": sum(e["size"] for e in entries),
        "files": entries,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    copied = 0
    if args.copy_to:
        dst = Path(args.copy_to)
        dst.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy2(f, dst / f.name)
            copied += 1
        print(f"복사 완료: {copied}개 -> {dst}")

    print(f"파일 수 : {len(entries)}")
    print(f"총 크기 : {manifest['total_bytes'] / (1024**2):.1f} MB")
    print(f"목록    : {out}")
    for e in entries:
        print(f"  {e['sha256'][:12]}  {e['size']:>12,}  {Path(e['path']).name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
