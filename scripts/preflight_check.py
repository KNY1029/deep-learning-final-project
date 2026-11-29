"""
실행 전 사전 점검 (preflight_check.py)
======================================
계산을 돌리기 **전에** 환경 문제를 미리 확인합니다. 읽기 전용(설치/변경 없음).

점검 항목:
- GPU(호스트 nvidia-smi)
- Docker 실행 여부 (+ 옵션: 컨테이너 GPU 테스트)
- 디스크 여유 공간
- 입력 파일 존재/크기
- 출력 폴더 쓰기 가능 여부
- 현재 파이썬 환경 패키지 버전

사용 예:
  python preflight_check.py --input "D:\\...\\input.txt" --output-dir "D:\\...\\out"
  python preflight_check.py --docker --docker-image gnina/gnina:v1.3.3
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


def utf8() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def run(cmd: list[str], timeout: int = 60) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, f"명령 없음: {cmd[0]}"
    except Exception as e:
        return 1, f"{type(e).__name__}: {e}"


def pkg_version(name: str) -> str | None:
    if importlib.util.find_spec(name) is None:
        return None
    try:
        mod = __import__(name)
        return getattr(mod, "__version__", "?")
    except Exception:
        return "?"


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description="실행 전 사전 점검")
    p.add_argument("--input", default=None)
    p.add_argument("--output-dir", default=None)
    p.add_argument("--docker", action="store_true", help="Docker/GPU 컨테이너 점검")
    p.add_argument("--docker-image", default="gnina/gnina:v1.3.3")
    args = p.parse_args()

    results: list[tuple[str, str, str]] = []  # (상태, 항목, 설명)
    hard_fail = False

    # 1) GPU (호스트)
    code, out = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    if code == 0 and out.strip():
        results.append(("PASS", "GPU(호스트)", out.strip().splitlines()[0]))
    else:
        results.append(("WARN", "GPU(호스트)", "nvidia-smi 사용 불가 (GPU 계산이 필요할 때만 문제)"))

    # 2) Docker
    if args.docker:
        code, out = run(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=30)
        if code == 0:
            results.append(("PASS", "Docker", f"서버 {out.strip()}"))
            code2, out2 = run(
                ["docker", "run", "--pull=never", "--rm", "--gpus", "all", args.docker_image, "nvidia-smi", "-L"],
                timeout=120,
            )
            if code2 == 0 and "GPU" in out2:
                results.append(("PASS", "Docker GPU", "컨테이너에서 GPU 인식됨"))
            else:
                results.append(("WARN", "Docker GPU", f"GPU 미인식 또는 테스트 실패: {out2.strip()[:80]}"))
        else:
            results.append(("WARN", "Docker", "실행 중 아님 (Docker Desktop 켜기)"))

    # 3) 디스크
    for label, path in [("C:", "C:\\")] + ([("출력드라이브", args.output_dir)] if args.output_dir else []):
        try:
            drive = Path(path).anchor or path
            du = shutil.disk_usage(drive)
            free_gb = du.free / (1024 ** 3)
            status = "PASS" if free_gb >= 5 else "WARN"
            results.append((status, f"디스크 {label}", f"{free_gb:.1f} GB 여유"))
        except Exception as e:
            results.append(("WARN", f"디스크 {label}", str(e)[:60]))

    # 4) 입력 파일
    if args.input:
        ip = Path(args.input)
        if ip.is_file():
            size_mb = ip.stat().st_size / (1024 ** 2)
            results.append(("PASS", "입력 파일", f"{ip.name} ({size_mb:.1f} MB)"))
        else:
            results.append(("FAIL", "입력 파일", f"없음: {ip}"))
            hard_fail = True

    # 5) 출력 폴더 쓰기
    if args.output_dir:
        od = Path(args.output_dir)
        try:
            od.mkdir(parents=True, exist_ok=True)
            probe = od / ".write_probe.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            results.append(("PASS", "출력 폴더 쓰기", str(od)))
        except Exception as e:
            results.append(("FAIL", "출력 폴더 쓰기", str(e)[:60]))
            hard_fail = True

    # 6) 패키지 버전
    versions = []
    for name in ["torch", "dgl", "dgllife", "rdkit", "admet_ai", "transformers", "pandas", "numpy", "reinvent"]:
        v = pkg_version(name)
        if v:
            versions.append(f"{name}={v}")
    results.append(("INFO", "패키지", ", ".join(versions) if versions else "(없음)"))

    print("=== 사전 점검 결과 ===")
    for status, name, detail in results:
        print(f"[{status}] {name}: {detail}")
    print("\n최종:", "실행 가능 ✅" if not hard_fail else "문제 있음 ❌")
    return 0 if not hard_fail else 1


if __name__ == "__main__":
    sys.exit(main())
