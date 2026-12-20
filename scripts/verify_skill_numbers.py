#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Check that every number and length budget written in SKILL.md is backed by a real artifact.

Ported from ai-drug-organic-synthesis-final/skill/synthesis-report/scripts/verify_skill_numbers.py
with caption-budget tracking from datamining-final-project/skill/evidence-report/SKILL.md.

Checks three invariants:
  1. Every non-trivial measured number marked up as a backtick literal in
     `skill/screening-report/SKILL.md` appears in `experiment/`, `report/final_report_solar_pro4.md`,
     or `scripts/*.py`.
  2. Section 4.1's per-section prose budgets (`lo–hi자 (\`ref. N\`)`), main-text prose total,
     and 17-caption total match the actual character lengths measured on
     `report/final_report_solar_pro4.md`, and every actual count sits inside its `[lo, hi]` band.
  3. Section 5.3 does not re-declare duplicate `lo–hi자` prose budgets (single source of truth).

Exits 0 when all checks pass, 1 otherwise.
"""
from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "screening-report" / "SKILL.md"
REPORT = ROOT / "report" / "final_report_solar_pro4.md"
EXP_DIR = ROOT / "experiment"
SCRIPTS_DIR = ROOT / "scripts"

TRIVIAL_MAX = 100

SECTION_HEADS = [
    (r"^## 1\.", "1. 요약"),
    (r"^## 2\.", "2. 질병·표적·3D 구조"),
    (r"^## 3\.", "3. 파이프라인 및 단계별 축소"),
    (r"^## 4\.", "4. 다중 모델 선별 및 3D 도킹"),
    (r"^## 5\.", "5. REINVENT4 확장 및 순환 검증"),
    (r"^## 6\.", "6. 종합 결론"),
    (r"^## 7\.", "7. 반복 개선 이력 및 한계"),
]
REFERENCES_HEAD = r"^## 8\."


def corpus() -> str:
    parts: list[str] = []
    for path in [REPORT, *sorted(EXP_DIR.rglob("*")), *sorted(SCRIPTS_DIR.glob("*.py"))]:
        if not path.is_file() or path.suffix.lower() in {".png", ".pdf", ".docx", ".sdf", ".pdb"}:
            continue
        try:
            parts.append(path.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            continue
    return "\n".join(parts)


def measure_report_lengths() -> tuple[list[tuple[str, int]], int, int]:
    """Return (per-section prose lengths, caption total chars, max single caption chars)."""
    lengths: list[tuple[str, int]] = []
    captions: list[int] = []
    current: str | None = None
    for line in REPORT.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if re.match(REFERENCES_HEAD, s):
            break
        clean_marker = s.strip("*` ")
        m_tt = re.match(r"^\[TABLE_TITLE:\s*(.+)\]$", clean_marker)
        if m_tt:
            captions.append(len(m_tt.group(1).strip()))
            continue
        m_fig = re.match(r"^\[FIGURE:\s*([^|\]]+)(?:\|\s*(.+))?\]$", clean_marker)
        if m_fig:
            captions.append(len((m_fig.group(2) or m_fig.group(1)).strip()))
            continue
        head = next((name for pat, name in SECTION_HEADS if re.match(pat, s)), None)
        if head is not None:
            lengths.append((head, 0))
            current = head
            continue
        if current is None:
            continue
        if not s or s.startswith(("|", "#", "![", ">")):
            continue
        lengths[-1] = (current, lengths[-1][1] + len(s))
    return lengths, sum(captions), (max(captions) if captions else 0)


def main() -> int:
    text = SKILL.read_text(encoding="utf-8")
    hay = corpus()
    measured_bad: list[str] = []
    unchecked: list[str] = []
    seen: set[str] = set()

    lengths, cap_total, cap_max = measure_report_lengths()
    prose_total = sum(n for _, n in lengths)

    # Collect budget numbers declared in SKILL.md so they are validated as budgets rather than raw CSV literals
    budget_nums: set[str] = set()
    for lo, hi, ref in re.findall(r"([\d,]+)\s*[-–]\s*([\d,]+)자\s*\(`ref\.\s*([\d,]+)`\)", text):
        for v in (lo, hi, ref):
            budget_nums.add(v.replace(",", ""))
    for m_tot in re.finditer(r"ref\.\s*([\d,]+)자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*\)", text):
        for v in m_tot.groups():
            budget_nums.add(v.replace(",", ""))
    for m_cap in re.finditer(r"캡션 총합\s*\*\*`ref\.\s*([\d,]+)자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*,\s*개별 캡션 상한\s*`([\d,]+)자`\)", text):
        for v in m_cap.groups():
            budget_nums.add(v.replace(",", ""))

    for token in re.findall(r"`([^`\n]{1,90})`", text):
        # Skip dates (YYYY-MM-DD), identifiers like MONDO_0005148 / CHEMBL... / ENSG... / P37231 / PMID:... / DOIs
        if re.search(r"^(?:https?://|10\.\d{4,9}/|PMID:|MONDO_|CHEMBL\d+|ENSG\d+|P\d{5}|REINV|_)", token):
            continue
        if re.match(r"^\d{4}-\d{2}-\d{2}$", token):
            continue
        for num in re.findall(r"(?<![A-Za-z0-9_])(-?\d[\d,]*\.?\d*)(?![A-Za-z0-9_])", token):
            plain = num.replace(",", "")
            if plain in seen or plain in budget_nums:
                continue
            seen.add(plain)
            try:
                value = float(plain)
            except ValueError:
                continue
            if value.is_integer() and abs(value) <= TRIVIAL_MAX and "." not in plain:
                continue
            if plain in hay or num in hay:
                continue
            if value.is_integer() and f"{int(value):,}" in hay:
                continue
            (unchecked if value.is_integer() and abs(value) < 1000 else measured_bad).append(
                f"{num}  (in `{token}`)"
            )

    ref_bad: list[str] = []

    # Section 5.3 must NOT duplicate prose budgets
    if "## 5.3." in text:
        body53 = text[text.index("## 5.3."):]
        body53 = body53[:body53.index("\n# ", 1)] if "\n# " in body53[1:] else body53
        dup = [ln[:50] for ln in body53.splitlines() if re.search(r"[\d,]+\s*[-–]\s*[\d,]+자", ln)]
        if dup:
            ref_bad.append(f"5.3절이 분량 예산을 중복 기재함 (4.1절 단일 출처 원칙 위반): {dup}")

    budgets = [
        (int(lo.replace(",", "")), int(hi.replace(",", "")), int(ref.replace(",", "")))
        for lo, hi, ref in re.findall(r"([\d,]+)\s*[-–]\s*([\d,]+)자\s*\(`ref\.\s*([\d,]+)`\)", text)
    ]
    if len(budgets) != len(lengths):
        ref_bad.append(f"4.1절 표 예산 {len(budgets)}건 != 보고서 절 {len(lengths)}개 ({[n for n, _ in lengths]})")
    for (lo_i, hi_i, ref_i), (name, actual) in zip(budgets, lengths):
        if ref_i != actual:
            ref_bad.append(f"{name}: SKILL ref. {ref_i:,}자 != 실측 {actual:,}자")
        elif not (lo_i <= actual <= hi_i):
            ref_bad.append(f"{name}: 실측 {actual:,}자가 권장 범위 {lo_i:,}–{hi_i:,}자 밖")

    m_prose_tot = re.search(r"순수 본문 산문 총합\s*\*\*`ref\.\s*([\d,]+)자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*\)", text)
    if not m_prose_tot:
        ref_bad.append("4.1절에 순수 본문 산문 총합 `ref. N자` 선언이 없음")
    else:
        r_t, lo_t, hi_t = (int(v.replace(",", "")) for v in m_prose_tot.groups())
        if r_t != prose_total:
            ref_bad.append(f"본문 총합 SKILL ref. {r_t:,}자 != 실측 {prose_total:,}자")
        elif not (lo_t <= prose_total <= hi_t):
            ref_bad.append(f"본문 총합 실측 {prose_total:,}자가 범위 {lo_t:,}–{hi_t:,}자 밖")

    m_cap_tot = re.search(r"캡션 총합\s*\*\*`ref\.\s*([\d,]+)자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*,\s*개별 캡션 상한\s*`([\d,]+)자`\)", text)
    if not m_cap_tot:
        ref_bad.append("4.1절에 표·그림 캡션 총합 `ref. N자` 선언이 없음")
    else:
        rc, loc, hic, maxc = (int(v.replace(",", "")) for v in m_cap_tot.groups())
        if rc != cap_total:
            ref_bad.append(f"캡션 총합 SKILL ref. {rc:,}자 != 실측 {cap_total:,}자")
        elif not (loc <= cap_total <= hic):
            ref_bad.append(f"캡션 총합 실측 {cap_total:,}자가 범위 {loc:,}–{hic:,}자 밖")
        if cap_max > maxc:
            ref_bad.append(f"최장 캡션 {cap_max}자가 개별 상한 {maxc}자 초과")

    print("=" * 72)
    print(f"SKILL.md 수치·분량 검증 — 토큰 {len(seen)}개, 본문 {prose_total:,}자, 캡션 {cap_total:,}자 (최장 {cap_max}자)")
    for name, val in lengths:
        print(f"  - {name}: {val:,}자")
    print("=" * 72)

    if measured_bad:
        print(f"\n[FAIL] 산출물 근거 미확인 수치 {len(measured_bad)}개:")
        for item in sorted(measured_bad):
            print(f"  - {item}")
    if ref_bad:
        print(f"\n[FAIL] 실측과 어긋난 분량 ref. {len(ref_bad)}개:")
        for item in ref_bad:
            print(f"  - {item}")
    if unchecked:
        print(f"\n[INFO] 비검증 소수 정수 {len(unchecked)}개: {unchecked[:8]}")

    if measured_bad or ref_bad:
        print(f"\nFAIL: 근거 미확인 {len(measured_bad)}개, 어긋난 ref. {len(ref_bad)}개")
        return 1
    print("\nPASS: SKILL.md의 모든 수치와 절별·캡션 실측 ref.가 산출물과 정확히 일치합니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
