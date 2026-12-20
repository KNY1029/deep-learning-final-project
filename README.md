# Deep Learning Final Project — 제2형 당뇨병(PPARG) 가상 스크리닝 (`deep-learning-final-project`)

**AI딥러닝 기초** 기말 프로젝트 최종 제출 저장소입니다.  
ChEMBL 37 대규모 화합물 라이브러리(약 290만 개)에서 **제2형 당뇨병(T2DM) 표적 단백질 PPARG (`PDB: 5Y2O` 주 구조, `PDB: 2XKW` 교차 도킹 구조)**에 대한 다단계 가상 스크리닝(ADMET-AI + 물성/골격 필터 → Tox21 GNN 3종 + `MoLFormer-XL` 앙상블 → GNINA GPU 도킹 → REINVENT4 Mol2Mol 확장 및 풀 파이프라인 순환 검증)을 수행하고, `Solar Pro 4`가 재현할 수 있는 `SKILL.md`와 최종 보고서(`final.docx`, `final.pdf`)를 관리합니다.

---

## 1. 파이프라인 개요 및 핵심 구성
1. **질병·표적·3D 구조 선정**: 제2형 당뇨병 표적 **PPARG** (`GCK` 대비 비교 선정) — Human Wild-Type 공결정 구조 `PDB 5Y2O`(주 도킹) 및 `PDB 2XKW`(교차 도킹 검증).
2. **대규모 필터링 및 골격 대표 선택**: ChEMBL 37 전체 ADMET-AI 예측 결과 통합 → Lipinski 물성·ADMET 안전성 필터 → Bemis–Murcko 골격 대표 선별 (`experiment/counts.csv`, `audit.csv`, `failed_admet_rows.csv`).
3. **다중 딥러닝 활성 예측 앙상블**: Tox21 기반 GNN 3종(`GCN`, `GAT`, `AttentiveFP`) + `MoLFormer-XL` 합의 선별.
4. **3D 구조 기반 도킹 및 교차 검증**: GNINA GPU(`gnina/gnina:v1.3.3`)로 양성 대조군(Pioglitazone, Rosiglitazone) 및 후보 도킹 (`5Y2O` 주 도킹 + `2XKW` 교차 도킹).
5. **화학 공간 확장(REINVENT4 Mol2Mol)**: 1차·2차(5종 Seed) 분자 생성 → 항목별 ADMET 탈락 분석 → 상위 10종 풀 파이프라인 순환 검증(ADMET + GNN 3종 + `MoLFormer-XL` + GNINA).

---

## 2. 저장소 구조

| 폴더 / 파일 | 역할 | 주요 내용 |
|---|---|---|
| `experiment/` | 단계별 정량 증거, 도킹 포즈, 10종 시각화 그림 | `target_selection.json`, `counts.csv`, `audit.csv`, `failed_admet_rows.csv`, `step5_gnina_results.csv`, `step5_final_priority_candidates.csv`, `step5_cross_docking_2xkw.csv`, `step6_reinvent_*.csv`, `figures/` (`fig1`–`fig10`, `py3Dmol` 3D 도킹 포즈 및 Murcko 골격 강조 포함), `docking/`, `pdb/`, `reinvent_expanded/` |
| `scripts/` | 전처리·추론·도킹·확장·검증·보고서 빌드 스크립트 | `step3_filter_admet_scaffold.py`, `step4a_tox21_gnn_pparg.py`, `step4b_molformer_pparg.py`, `step4c_consensus_select.py`, `step5a`–`5c`, `step6_run_reinvent4_mol2mol.py`, `step6b`–`6e`, `step7_generate_figures.py`, `step8_generate_report_solar_pro4.py`, `build_final_docx.py`, `audit_report_quality.py`, `verify_pipeline_all.py` |
| `skill/screening-report/` | Solar Pro 4 보고서 재현용 지침서 | `SKILL.md` (`recommended_model: solar-pro4`, `reasoning_effort: low`, `context_window: max`, 필수 파일 검산 규칙, 18-Point 품질·과학 팩트 게이트, 본문 11pt·Booktabs 표 7종·시각화 그림 10종 규칙) |
| `report/` | 최종 보고서 산출물 | `final.docx`, `final.pdf`, `final_report_master.md`, `final_report_solar_pro4.md` |
| `docs/` | 프로젝트 체크리스트, 운영 런북, 인계 문서 | `deep-learning_FINAL_PROJECT_CHECKLIST.md`, `deep-learning_OPERATIONS_RUNBOOK.md`, `deep-learning_PROJECT_HANDOFF_AND_GUIDE.md` |
| `opencode.json` | OpenCode / Omx 로컬 스킬 경로 설정 | `{"skills": {"paths": ["./skill"]}}` |
| `기말고사_공지_원문.md` / `.docx` | LMS 공식 기말 프로젝트 공지 원문 | 본문 11pt 고정 및 배점 기준 |

---

## 3. 재현성 설정 및 실행 명령어 (Omx / Solar Pro 4)
- **보고서 생성 모델**: Solar Pro 4 (`solar-pro4`), reasoning **`low`** (`max_tokens >= 32768`, `context_window: max`). Upstage API는 `reasoning_tokens`와 본문 `content_tokens`를 출력 예산 내에서 합산 소모하므로, 시각 중심 학술 보고서(표 7개·시각화 그림 10개·참고문헌 9건) 생성 시 중간 잘림 없이 18개 품질·과학 팩트 게이트를 통과하도록 `low`를 표준 설정으로 고정합니다.
- **공식 모델 상한 (2026-12-20 확인)**: Solar Pro 4와 비교 대상 Solar Mini 4.5 모두 입력 컨텍스트 최대 512K, 출력 최대 128K이며 `low`/`medium`/`high`/`xhigh`/`max` reasoning을 지원합니다. `none`/`minimal`은 reasoning을 끕니다. 자세한 출처는 [Solar Pro 4](https://console.upstage.ai/docs/models/solar-pro-4), [Solar Mini 4.5](https://console.upstage.ai/docs/models/solar-mini-4-5), [Reasoning 설정](https://console.upstage.ai/docs/capabilities/generate/reasoning)을 참조하세요.
- **설정의 범위**: `skill/screening-report/SKILL.md`는 재현 시 사용할 선택값을 안내합니다. 이 저장소의 `opencode.json`은 스킬 경로만 설정하므로 모델·reasoning·실제 컨텍스트 사용량은 CLI에서 확인해 작업 기록에 남깁니다. `context_window: max`는 실행 시 최대 컨텍스트를 요청하는 정책이며, 모델의 공식 상한이나 실제로 사용된 토큰 수와 구분합니다.
- **서식 규정**: 목차 생략, **본문 글자 크기 11pt 고정**, 참고문헌 포함 **20쪽 이하** (제출본 기준; 평가 재현본은 구성 재현 중심으로 별도 분량 감점 없음).

> **재현성 검증 프롬프트 예시**:
> "Read `README.md` and `skill/screening-report/SKILL.md` in this repository. Verify all required files and counts under `experiment/`, ensure all 10 figures in `experiment/figures/` are embedded, and generate a fresh Korean visual-first evaluation report (`report/final.docx`) following `SKILL.md` (11pt body font, <= 20 pages including references, no fabricated numbers, keep raw scores with distinct units separate)."

```bash
# 1) 저장된 중간 산출물 정합성 점검 (읽기 전용; 전체 파이프라인 재현은 아님)
python scripts/verify_pipeline_all.py

# 2) 시각화 10종 재생성 (선택; py3Dmol 3D 도킹 포즈 포함)
python scripts/step7_generate_figures.py

# 3) Solar Pro 4 최종 보고서 재현 생성 + DOCX/PDF 빌드 + 18-Point 자동 감사
python scripts/step8_generate_report_solar_pro4.py

# 4) 생성된 최종 보고서(report/final.docx, report/final.pdf) 읽기 전용 18-Point 감사
python scripts/audit_report_quality.py
```

> **작업 환경 참고**: 대용량 원본 데이터(ChEMBL 37 전체 및 580개 ADMET-AI chunk)와 GPU Docker 도킹(`gnina/gnina:v1.3.3`)은 메인 워크스테이션에서 실행했으며, 재현과 보고서 생성에 필요한 모든 정제 CSV·JSON·포즈·시각화 파일은 `experiment/`에 저장되어 있습니다.
