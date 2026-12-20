# Deep Learning Final Project — 제2형 당뇨병(PPARG) 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

**AI딥러닝 기초 (2026-2)** 기말 프로젝트 최종 제출 저장소입니다.  
ChEMBL 37 대규모 화합물 라이브러리(`2,897,819`개)에서 **제2형 당뇨병(`MONDO_0005148`) 표적 단백질 `PPARG` (`UniProt P37231`; 주 구조 `PDB 5Y2O` `1.801 Å`, 교차 검증 구조 `PDB 2XKW` `2.02 Å`)**에 대해 **선별·평가 6개 모델과 생성 1개 모델(총 7개)**(`ADMET-AI` → `Tox21 GNN 3종: GCN/GAT/AttentiveFP` + `IBM MoLFormer-XL` 백분위 합의 → `GNINA v1.3.3` GPU 3D 도킹·교차 검증 → `REINVENT4 Mol2Mol` 확장 및 선별된 10종의 추가 모델 평가)을 적용한 재현 가능한 연구 산출물과 `Solar Pro 4` 보고서 작성 스킬을 관리합니다.

---

## 1. 저장소 구조 (Repository Structure)

| 폴더 / 파일 | 역할 | 주요 파일 |
|---|---|---|
| `experiment/` | 단계별 정량 데이터, 3D 도킹 포즈, 10종 고해상도 그림, 검증된 참고문헌 및 시행착오 로그 | `target_selection.json`, `references_verified.json`, `attempt_log.md`, `counts.csv`, `audit.csv`, `failed_admet_rows.csv`, `step3~6_*.csv`, `figures/` (`fig1_*.png`–`fig10_*.png`, `py3Dmol` 3D 포즈 및 Murcko 골격 강조 포함), `docking/`, `pdb/` |
| `scripts/` | 전처리·추론·도킹·확장·10종 시각화·보고서 빌드 및 22-Point 자동 검증 스크립트 | `step3_filter_admet_scaffold.py`, `step4a`–`4c`, `step5a`–`5c`, `step6`–`6e`, `step7_generate_figures.py`, `step8_generate_report_solar_pro4.py`, `build_final_docx.py`, `audit_report_quality.py` (`--selftest`), `verify_pipeline_all.py`, `check_numbers.py`, `verify_citations.py`, `verify_skill_numbers.py` |
| `skill/` | `Solar Pro 4` 주 재현 스킬 및 4종 동봉 보조 스킬 | `skill/screening-report/SKILL.md` + 동봉 `scientific-visualization`, `scientific-writing`, `humanizer`, `docx` |
| `report/` | `Solar Pro 4` 작성 한국어 최종 보고서 (`19쪽`, `<= 20쪽`, 본문 `11.0pt` 고정) | `final.docx`, `final.pdf`, `final_report_solar_pro4.md` |
| `docs/` | 프로젝트 체크리스트, 운영 런북, 핸드오프 문서 | `deep-learning_FINAL_PROJECT_CHECKLIST.md`, `deep-learning_OPERATIONS_RUNBOOK.md`, `deep-learning_PROJECT_HANDOFF_AND_GUIDE.md` |
| `opencode.json` | OpenCode / Omx 로컬 스킬 경로 설정 | `{"skills": {"paths": ["./skill"]}}` |
| `기말고사_공지_원문.md` / `.docx` | LMS 공식 기말 프로젝트 공지 원문 | 본문 `11pt` 고정, `<= 20쪽`, 필수 평가 항목 및 배점 기준 |

---

## 2. 실행 및 자동 검증 명령어 (Reproducibility & Audit Commands)

```bash
# 1) 저장된 중간 산출물 정합성 감사 (읽기 전용; 전체 ChEMBL 추론 재실행 아님)
python scripts/verify_pipeline_all.py

# 2) 10종 고해상도 시각화 재생성 (py3Dmol 3D 포켓 도킹 포즈 및 청록색 Murcko 골격 강조 포함)
python scripts/step7_generate_figures.py

# 3) Solar Pro 4 최종 보고서 생성 + DOCX/PDF 빌드 + 22-Point 자동 품질 게이트 루프
python scripts/step8_generate_report_solar_pro4.py

# 4) 단독 검증: 게이트 자가 점검(--selftest), 22-Point 전체 감사, 수치 대조, 인용 DOI/PMID 및 스킬 수치 검증
python scripts/audit_report_quality.py --selftest
python scripts/audit_report_quality.py
python scripts/check_numbers.py --report report/final.docx --data . --ignore-small-ints
python scripts/verify_citations.py --report report/final.docx
python scripts/verify_skill_numbers.py
python scripts/verify_report_semantics.py
```

외부 검토에서 확인한 구조·예측값·도킹 통과 수·본문–그림 해석 오류의 근거와 수정 내역은 [`docs/external_review_corrections.md`](docs/external_review_corrections.md)에 기록했습니다. Gate 16은 `verify_report_semantics.py`를 실행해 도킹 재평가 완료와 필터 통과를 구분하고, 저장된 SMILES·CSV·도킹 포즈에서 재계산한 근거와 보고서 서술을 대조합니다.

두 번째 독립 검토에서 확인한 CHEMBL1077087의 불포화 골격명, 실제 LogP 범위, 생성물 후속 평가 범위 및 2XKW 기준 유지 2/5 결과는 [`docs/independent_review_round2_corrections.md`](docs/independent_review_round2_corrections.md)에 정리했습니다. 표적 간 데이터 규모의 상대 우열을 입증하지 않은 점과 과거 Open Targets 원 API 응답 미보존 한계도 제출본에 명시했습니다.

---

## 3. 재현성 설정 및 채점자 프롬프트 (Omx / Solar Pro 4 Instructions)
- **권장 모델 (Recommended Model)**: `solar-pro4` (`upstage/solar-pro4`)
- **권장 추론 강도 (Reasoning Effort)**: `low` (`max_tokens >= 32768`; Upstage API는 `reasoning_tokens`와 본문 출력 토큰을 함께 소모하므로 장문 보고서 잘림 방지를 위해 `low` 고정. 공식 스펙 상한: 입력 512K / 출력 128K — [Solar Pro 4](https://console.upstage.ai/docs/models/solar-pro-4), [Reasoning 가이드](https://console.upstage.ai/docs/capabilities/generate/reasoning))
- **컨텍스트 크기 (Context Window)**: `max`

**재현 실행의 범위**: 대용량 원본(ChEMBL 37 전체 580개 ADMET-AI 청크) 및 GPU Docker 도킹(`gnina/gnina:v1.3.3`)의 정제된 결과 스냅샷과 포즈 SDF는 `experiment/`에 보존되어 있습니다. 독립 재현 실행은 이 고정된 `experiment/` 증거로부터 10종의 시각화를 확인·재생성하고, 저장된 기존 보고서 문장이나 `SKILL.md` 안내 문장을 복사하지 않은 채 새로운 한국어 학술 보고서와 `report/final.docx`를 독립 작성한 뒤 22-Point 게이트로 검증합니다. 세부 작성 규칙·금지 표현·절별 분량 가이드·에스컬레이션 사다리는 모두 [`skill/screening-report/SKILL.md`](skill/screening-report/SKILL.md) 단일 정본을 따릅니다.

> **채점자 클린룸 재현 프롬프트 (Grader Reproducibility Prompt — 그대로 붙여넣기용)**:
>
> "You are running a clean, independent reproducibility test inside this repository (`report/` is preserved outside the output path). Read `README.md` and `skill/screening-report/SKILL.md` carefully, along with the bundled companion skills under `skill/` (`scientific-visualization`, `scientific-writing`, `humanizer`, `docx`) as needed.
>
> Follow `skill/screening-report/SKILL.md` end-to-end:
> 1. Run `python scripts/verify_pipeline_all.py` and `python scripts/step7_generate_figures.py` to confirm data integrity and all 10 high-resolution figures (`experiment/figures/fig1_*.png`–`fig10_*.png`).
> 2. Inspect `experiment/*.csv`, `experiment/target_selection.json`, `experiment/references_verified.json`, and `experiment/attempt_log.md`.
> 3. Author a fresh, complete Korean academic report from scratch (do NOT copy saved sentences from prior drafts or from `SKILL.md`, and do NOT modify any validation scripts).
> 4. Build `report/final.docx` (and `report/final.pdf` if a local renderer is available) and run all three mandatory verification-and-repair rounds in Section 6.1 of `SKILL.md` until `python scripts/audit_report_quality.py` prints `SUMMARY: 22/22 PASSED, 0 FAILED` (including `check_numbers.py` 0 unmatched, `verify_citations.py` PASS, and `verify_skill_numbers.py` PASS). Never edit or weaken the audit scripts.
>
> Do not fabricate numbers, chemical IDs, DOIs or PMIDs, and do not sum raw model scores with distinct units. The 20-page cap applies to the submitted report; an evaluation reproduction is not penalized solely for page differences."

과거 재현 테스트에서 시간을 가장 많이 소모시켰던 두 가지 함정(장문 생성기 파일 조각 편집 스래싱 및 축약 과정에서의 수치·인용 변형/1·2차 실험 혼동)을 막는 절차는 `skill/screening-report/SKILL.md`의 2절 및 6.2절에 반영되어 있습니다.

---

## 4. 독자 수준 및 분량 기준 (Reader Level & Length)
이 수업을 수강한 학부생이 명확히 이해할 수 있도록 전문 약어와 평가 지표(`QED`, `Bemis–Murcko 골격`, `백분위 Consensus`, `Vina Affinity` 대 `3D CNN Pose Score/Affinity`, `Mol2Mol`)는 첫 등장 시 간결히 정의하고, 표와 그림에 이미 제시된 숫자를 줄글로 반복 나열하지 않습니다. 제출 보고서는 표·그림·참고문헌을 모두 포함해 **20쪽 이하**(본문 `11.0pt` 고정)로 작성합니다.
