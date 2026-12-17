---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 가상 스크리닝)의 결과 검증 및 최종 보고서(report/final.docx, report/final.pdf) 작성 요청에 사용
---

# PPARG Virtual Screening 기말 보고서 작성 및 검산 스킬 (v3)

## 0. 재현 실행 환경 명시 (Reproducibility Metadata)

- **권장 실행 모델**: `solar-pro4` (Upstage Solar Pro 4)
- **추론(Reasoning) 레벨**: `high` *(안정성 및 출력 완결성 검증 완료)*
- **컨텍스트(Context)**: 최대(max)
- **수치 표기 고정 규칙** *(재생성 시 표기 편차 최소화)*:
  - 후보 수: 천 단위 쉼표 정수 (`2,897,819`, `927`, `30`, `29`, `5`)
  - `Vina Affinity`: 소수점 2자리 (`-7.77`)
  - `CNN Pose Score`: 소수점 4자리 (`0.8671`)
  - `CNN Affinity`: 소수점 3자리 (`6.394`)
  - `QED`, `DILI`, `hERG`, `AMES`, `ClinTox`, `MoLFormer 유사도`: 소수점 3자리 (`0.044`)

## 1. 최우선 검증 및 충돌 해결 규칙 (위반 시 즉시 중단)

1. **파일 간 충돌 시 우선순위**:
   - 항상 **`experiment/` 폴더의 원본 CSV/JSON 파일이 최우선**이다.
   - `docs/` 요약 문서와 `experiment/` 원본 데이터가 충돌하면 `experiment/` 원자료를 기준으로 삼고, 즉시 불일치를 보고한 뒤 보고서 생성을 중단한다.
2. **사전 자동 검증 실행**:
   - 가능하면 보고서 작성 전 `scripts/verify_pipeline_all.py`를 실행해 `OVERALL VERIFICATION: ALL PASS`를 확인한다.
3. **필수 입력 파일 존재 및 수치 대조 (누락 또는 불일치 시 즉시 중단)**:
   - `experiment/target_selection.json` — 질병(`MONDO_0005148`), 타겟(`PPARG`, `P37231`), PDB(`5Y2O`, `1.801 Å`, Wild Type, 공결정 리간드 `8N6`)
   - `experiment/counts.csv` — Stage 0(`2,897,819`) ~ Stage 7(`29`) 단계별 후보 수
   - `experiment/audit.csv` — `selected_representative == True` 행 수(`927`) == `counts.csv` Stage 5 수(`927`)
   - `experiment/failed_admet_rows.csv` — ADMET-AI 실패 행 수(`15`), `2,897,819 == 2,897,804 + 15`
   - `experiment/step5_gnina_results.csv` — 양성 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) + 후보 30종(`ok=29`, `failed=1: CHEMBL2373953`)
   - `experiment/step5_final_priority_candidates.csv` — 엄격 도킹 필터(`Affinity <= -6.0`, `CNNscore >= 0.70`, `CNNaffinity >= 6.0`) 통과 최종 우선 검토 후보 `5`종
   - `experiment/step6_reinvent_evaluated_top10.csv` 및 `experiment/step6_reinvent_failure_summary.csv` — REINVENT4 생성 후 평가된 상위 10종(엄격 7종 ADMET 동시 통과 `0`종, 항목별 탈락 사유 포함)
   - 시각화 이미지 6종 존재 확인:
     - `experiment/figures/fig1_screening_funnel.png`
     - `experiment/figures/fig2_multimodel_consensus.png`
     - `experiment/figures/fig3_gnina_docking_comparison.png`
     - `experiment/figures/fig4_final_structures.png`
     - `experiment/figures/fig5_admet_safety_profile.png`
     - `experiment/figures/fig6_reinvent_tradeoff.png`

---

## 2. 모델별 점수 정의·방향·Consensus 계산 규칙 (보고서 본문 필수 명시)

- **ADMET-AI (Chemprop GNN)**:
  - `HIA_Hou`, `Bioavailability_Ma`: 높을수록 유리(≥ 0.9, ≥ 0.7). `Solubility_AqSolDB`: logS(≥ -4.0).
  - `DILI`, `hERG`, `AMES`, `ClinTox`: 독성 예측 확률, **낮을수록 유리**(≤ 0.2).
- **DGL-LifeSci Tox21 GNN 3종 (`NR-PPAR-gamma`, index 6)**:
  - `GCN` (단순 그래프 합성곱), `GAT` (노드 어텐션), `AttentiveFP` (엣지 특성 + GRU Readout) — 서로 다른 메시지 전달 구조로 예측 다양성 확보.
  - Tox21 데이터셋의 극심한 클래스 불균형으로 절대 확률값은 낮게 분포하므로, 절대 임계값이 아닌 **후보 927개 내 백분위 순위(`pct_rank`)**로 비교한다.
- **IBM `MoLFormer-XL` (`ibm-research/MoLFormer-XL-both-10pct`)**:
  - 768차원 화학 언어모델 임베딩 공간에서 양성 대조군(`Pioglitazone`, `Rosiglitazone`)과의 코사인 유사도 최댓값(`molformer_cos_max_ctrl`)을 계산. 높을수록 기준 약물과 화학적 표현 공간이 유사함을 의미.
- **Consensus Top 30 선별 및 동률 처리**:
  - 단위가 다른 raw score를 **절대 합산하지 않는다.**
  - 4개 모델(`GCN`, `GAT`, `AttentiveFP`, `MoLFormer-XL`)의 백분위 순위를 기준으로: ① 상위 30%(`pct_rank >= 0.70`) 포함 모델 수 내림차순 → ② 최악 순위(`min_pct_rank`) 내림차순 → ③ 중앙 순위(`median_pct_rank`) 내림차순 → ④ 동률 시 `chembl_id` 오름차순으로 상위 30개를 선정.
- **GNINA v1.3.3 (3D CNN GPU, `PDB 5Y2O`)**:
  - `gnina_affinity_kcal`: Vina 결합 에너지(음수로 더 작을수록 유리, 양수는 입체 충돌로 제외).
  - `gnina_cnn_pose_score`: 포즈 신뢰도(0~1, 높을수록 유리). `gnina_cnn_affinity`: CNN 예측 친화도(높을수록 유리).
- **REINVENT4 (Mol2Mol) 생성 후 평가 결과**:
  - **"성공 후보"가 아니라 "생성 후 평가된 분자"**로 표현한다.
  - 10종 중 `REINV_011` 등은 도킹 점수가 부모보다 개선되었으나, 10종 모두 엄격한 7종 ADMET 기준을 동시에 통과하지 못했으므로(`pass_admet_filter=False`) `step6_reinvent_failure_summary.csv`의 항목별 탈락 원인을 그대로 명시한다.

---

## 3. 절대 금지 사항 (과장 해석 및 Slop 방지)

- 파일에 없는 숫자·ID·SMILES를 지어내지 않는다.
- 단위가 다른 raw score를 임의로 합산하지 않는다.
- 모든 결과와 결론에서 **"실제 약효 입증" / "안전함"** 표현을 금지하고, **"모델 예측 기준 우선 검토 후보"**로 반복 명시한다.
- 실패 행(`ADMET 15건`, `GNINA 3D 임베딩 1건: CHEMBL2373953`)과 REINVENT4 ADMET 탈락 사실을 숨기지 않는다.

---

## 4. 보고서 필수 구성 및 종료 조건 (완료 기준)

- **출력 파일**: `report/final.docx` (필수) 및 `report/final.pdf` (가능 시)
- **표 디자인 규칙 (학술지 표준 — AI 티 방지)**:
  - 모든 Word 표의 **제목 행(Header)만 연한 중립 회색(`#E8EAED`) + 짙은 먹색 굵은 글씨(`#1A1A1A`)**, **본문 행은 순백색(`#FFFFFF`)**으로 구성한다. (진한 파란색 헤더 및 줄무늬 금지)
  - 워드에서 셀 글자가 세로로 줄바꿈되지 않도록 **모든 표의 열 수는 최대 7~8개 이내**로 간결하게 구성한다.
- **시각화 디자인 규칙 (`scientific-visualization` 표준)**:
  - `matplotlib` 그림은 **색맹 안전 학술지 팔레트(Okabe-Ito)**, 상·우측 테두리 제거(`despine`), `layout="constrained"`, 흰색 배경, **300 DPI** 고해상도로 출력한다.
- **필수 섹션**:
  1. 요약 (Executive Summary)
  2. 질병·타겟 단백질(`PPARG`) 및 3D 구조(`5Y2O`) 선정 근거 (수업 예시 제외, `GCK` 비교, 공식 URL)
  3. Virtual Screening 파이프라인 및 모델 선정 이유 (자원 제약 고려, `fig1_screening_funnel.png`, `counts.csv` 표)
  4. 다중 모델 일치 선별 및 GNINA 3D 도킹 결과 (`fig2`, `fig3`, `fig4`, 대조군 검증, 최종 5종 비교표, `CHEMBL358058`/`CHEMBL142221` 입체이성질체 특징)
  5. REINVENT4 화학 공간 확장 및 순환 평가 결과 (`step6_reinvent_evaluated_top10.csv` 및 `step6_reinvent_failure_summary.csv` 기반 탈락 원인 분석)
  6. 한계점 및 향후 연구 방향 (모델 예측 한계, 정적 구조 도킹 한계, Tox21 보정 한계)
- **종료 조건 (보고서 생성 후 반드시 자체 점검)**:
  - [ ] `report/final.docx`가 정상 생성되었고 본문 글자 크기가 **`11pt`로 고정**되었는가?
  - [ ] 전체 분량이 **20쪽 이내**(권장 8~14쪽)인가?
  - [ ] `fig1`~`fig4` 4개 그림이 모두 깨지지 않고 삽입되었는가?
  - [ ] 보고서 내 모든 숫자(`2,897,819`, `927`, `30`, `29`, `5`, `15`, `1`, `49`, `10`)와 후보 ID가 `experiment/` 원본 CSV와 100% 일치하는가?
