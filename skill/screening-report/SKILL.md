---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 가상 스크리닝)의 결과 검증 및 최종 보고서(report/final.docx, report/final.pdf) 재현 생성에 사용한다.
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# AI딥러닝 기초 기말 프로젝트 보고서 작성 Skill (Solar Pro 4 재현용)

## 1. 목적 및 절대 원칙
- 저장소 루트 기준으로 작업하며, **Solar Pro 4 (`recommended_model: solar-pro4`, `reasoning_effort: medium`, `context_window: max`)**가 로컬 `experiment/` 실측 파일만을 근거로 최종 보고서(`report/final.docx`, `report/final.pdf`)를 재현 생성한다.
- 보고서 본문을 사람이 직접 수정하지 않고, 문체·분량·구성이 부족하면 이 `SKILL.md` 또는 변환 스크립트를 수정한 뒤 새 세션에서 재생성한다.
- `docs/` 요약 문서와 `experiment/` 원본 CSV/JSON이 충돌하면 **항상 `experiment/` 원자료를 최우선**으로 삼고 불일치를 보고한 뒤 중단한다.

## 2. 필수 입력 파일 확인 및 사전 검산 (누락·불일치 시 즉시 중단)
보고서 작성 전 아래 파일이 모두 존재하는지 확인하고 직접 읽어 검산한다. 파일이 없거나 숫자가 불일치하면 보고서를 생성하지 말고 원인 파일명을 반환한다.
- `experiment/target_selection.json`: 질병, 타겟, 비교 후보(`GCK`), 주 PDB(`5Y2O`) 메타데이터 및 공식 URL
- `experiment/counts.csv`: Stage 0부터 Stage 7까지의 단계별 후보 수 및 필터 규칙
- `experiment/audit.csv`: `selected_representative == True` 행 수를 직접 집계해 `counts.csv`의 Stage 5 수와 일치하는지 확인
- `experiment/failed_admet_rows.csv`: ADMET-AI 계산 실패 행 수를 직접 집계해 `Stage 0 == Stage 1 + 실패 행 수` 일치 확인
- `experiment/step5_gnina_results.csv`: 양성 대조군(`is_control == True`) 및 후보 30종의 도킹 성공/실패 건수와 실패 ID 확인
- `experiment/step5_final_priority_candidates.csv`: 엄격 도킹 필터(`pass_docking_filter == True`) 통과 최종 우선 검토 후보 추출
- `experiment/step5_cross_docking_2xkw.csv`: 두 번째 Human WT 구조(`PDB 2XKW`) 교차 도킹 결과
- `experiment/step6_reinvent_evaluated_top10.csv` 및 `experiment/step6_reinvent_failure_summary.csv`: REINVENT4 1차 탐색 상위 10종 평가 및 항목별 ADMET 탈락 집계
- `experiment/step6_reinvent_expanded_all.csv` 및 `experiment/step6_reinvent_full_pipeline_top10.csv`: REINVENT4 2차 5종 Seed 확장 전체 생성 수, 엄격 ADMET 7종 통과 수 및 상위 10종의 풀 파이프라인 순환 검증(ADMET + Tox21 GNN 3종 + `MoLFormer-XL` + GNINA 도킹) 결과
- 시각화 이미지 6종 (`experiment/figures/`): `fig1_screening_funnel.png`, `fig2_multimodel_consensus.png`, `fig3_gnina_docking_comparison.png`, `fig4_final_structures.png`, `fig5_admet_safety_profile.png`, `fig6_reinvent_tradeoff.png`

## 3. 수치 표기·해석 및 디자인 규칙
- **수치 표기 고정**: 후보 수 천 단위 쉼표 정수, `Vina Aff` 소수점 2자리, `CNN Score` 4자리, `CNN Aff` 3자리, `QED/DILI/hERG/AMES/ClinTox/MoLFormer` 3자리.
- **절대 금지**: 파일에 없는 수치·ID 창작 금지, 단위 다른 raw score 임의 합산 금지, 과장·광고성 표현(`100%`, `완벽한`, `실제 약효 입증`, `안전함`) 금지 → 반드시 **"모델 예측 기준 우선 검토 후보"**로 표기하며 실패·탈락 사례를 숨기지 않는다.
- **Word 타이포그래피 & 표 규칙 (학술지 표준 — 데이터마이닝 보고서 디자인 통일)**:
  - **목차 생략**, **본문 글자 크기 `11pt` 고정**, 참고문헌 포함 **20쪽 이하** (권장 10~14쪽), 문단은 억지로 단축하지 않고 각 절의 근거·구조·실패 분석을 자연스럽고 충실하게 서술한다.
  - 여백 `0.65"`, 제목(H1) `#1A1A1A` + 하단 은은한 회색 밑줄(`#D1D5DB`), 소제목(H2) `#2D3748`, 표는 Booktabs 3선 스타일(세로선 제거, 헤더만 `#E8EAED` + `#1A1A1A` 볼드, 본문 순백색 `#FFFFFF`).
  - **모든 표의 열 수는 최대 6개 이내**, 세부 표는 **대표 10행 이하**, 행 분할 방지(`cantSplit`) 및 제목·그림 `keep_with_next` 적용. 본문 텍스트에 로컬 파일 경로/내부 CSV 파일명을 직접 노출하지 않는다.
- **시각화 규칙**: 6종 그림 전체 삽입(`embedded image count == 6`), 너비 `6.2"` 가운데 정렬 + 이탤릭 캡션.

## 4. 절·문단별 구성 청사진 (Section-by-Section Blueprint)

### 1. 요약 (Executive Summary)
- `target_selection.json`, `counts.csv`, `step5_final_priority_candidates.csv`, `step6_reinvent_expanded_all.csv`에서 읽은 실측 수치를 바탕으로 대상 질환–표적–PDB, 전체 스크리닝 축소 흐름, 최종 우선 검토 후보 수, REINVENT4 1·2차 확장 결과를 2~3문장으로 요약.

### 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O, 2XKW) 선정 근거
- 경구용 제2형 당뇨병 치료제 개발에서 물성(Ro5)·ADMET 안전성 필터링의 약학적 명분을 서술하고, `target_selection.json`을 근거로 `GCK` 대비 `PPARG` 최종 선정 비교표(**표 1**, 열 ≤ 3)를 작성.
- `PDB 5Y2O`(주 도킹 구조)와 `PDB 2XKW`(교차 도킹 검증 구조)의 해상도, Wild-Type 여부, 공결정 리간드, 포켓 중심 좌표를 제시.

### 3. Virtual Screening 파이프라인 및 모델 선정 이유
- 대규모 화합물 라이브러리 전체에 3D 도킹을 직접 적용할 수 없는 계산 자원 제약을 고려한 4종 아키텍처 깔때기 설계(ADMET-AI Chemprop GNN → DGL-LifeSci Tox21 GNN 3종 + IBM `MoLFormer-XL` Transformer → GNINA v1.3.3 3D CNN GPU → REINVENT4 `Mol2Mol`)를 4개 불릿으로 설명.
- **그림 1**(`fig1_screening_funnel.png`) 삽입 후, `counts.csv`와 `failed_admet_rows.csv`·`step5_gnina_results.csv`의 실패 기록을 반영한 단계별 후보 수 표(**표 2**, 열 ≤ 3)를 작성.

### 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과
- 골격 대표 후보에 대해 raw score 합산 없이 4개 모델의 백분위 순위(`pct_rank`)와 동률 처리(`chembl_id` 오름차순)로 상위 30종을 선별한 규칙을 설명하고 **그림 2**(`fig2_multimodel_consensus.png`)를 삽입.
- `step5_gnina_results.csv`의 양성 대조군 검증 수치, 입체 충돌(`Affinity > 0`) 제외 및 엄격 도킹 기준(`Aff ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaff ≥ 6.0`)을 설명.
- `step5_final_priority_candidates.csv`(`pass_docking_filter == True`)와 `step5_cross_docking_2xkw.csv`를 `chembl_id`로 병합하여 대조군 2종 + 최종 우선 검토 후보 비교표(**표 3**, 열 ≤ 6: `ID`, `5Y2O / 2XKW Aff`, `5Y2O CNN Score`, `5Y2O CNN Aff`, `QED`, `DILI / hERG`)를 작성하고 입체이성질체 쌍의 교차 도킹 차이를 언급.
- **그림 3**(`fig3_gnina_docking_comparison.png`), **그림 4**(`fig4_final_structures.png`), **그림 5**(`fig5_admet_safety_profile.png`) 삽입.

### 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과
- `step6_reinvent_evaluated_top10.csv` 및 `step6_reinvent_failure_summary.csv`에서 1차 소규모 탐색의 `hERG` 탈락 원인을 객관적으로 서술.
- `step6_reinvent_expanded_all.csv`와 `step6_reinvent_full_pipeline_top10.csv`에서 2차 5종 Seed 확장의 전체 생성 수, 엄격 7종 ADMET 통과 수 및 비율을 산출하고, Tox21 GNN 3종·`MoLFormer-XL`·GNINA까지 풀 파이프라인 순환 검증을 마친 상위 생성 분자 표(**표 4**, 열 ≤ 6: `신규 생성 ID`, `부모 후보`, `QED`, `DILI / hERG`, `5Y2O Aff`, `5Y2O CNN Score`)와 **그림 6**(`fig6_reinvent_tradeoff.png`)을 삽입.

### 6. 한계점 및 향후 연구 방향
- 3개 불릿으로 ① 모델 예측값의 한계(실험적 효능·안전성 아님), ② Tox21 클래스 불균형 및 정적 구조 도킹의 유연성 미반영(`2XKW` 교차 도킹으로 일부 완화), ③ 향후 MD 시뮬레이션·합성 접근성 검토·실험 검증 계획을 간결하게 정리.

### 7. 참고문헌 (References)
- Open Targets(`MONDO_0005148`), UniProt(`P37231`), RCSB PDB(`5Y2O`, `2XKW`), ChEMBL, ADMET-AI, DGL-LifeSci, IBM `MoLFormer-XL`, GNINA, REINVENT4 공식 출처 9건을 번호 목록으로 기재.

## 5. 생성 후 자동 검증 절차 (종료 조건)
1. `report/final.docx` 본문 `11pt` 고정, 참고문헌 포함 **20쪽 이하** 확인.
2. 삽입된 그림 수 == **6개**, 모든 표 열 수 **≤ 6개**, 표 헤더 `#E8EAED` / 본문 `#FFFFFF` 확인.
3. 보고서 내 모든 수치와 후보 ID가 `experiment/` 원본 CSV/JSON과 100% 일치하는지 대조 완료 후 종료.
