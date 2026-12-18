---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 가상 스크리닝)의 결과 검증 및 최종 보고서(report/final.docx, report/final.pdf) 작성 요청에 사용
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# AI딥러닝 기초 기말 프로젝트 보고서 작성 Skill (Solar Pro 4 재현용)

## 1. 목적 및 절대 원칙
- 이 Skill은 **Solar Pro 4 (`recommended_model: solar-pro4`, `reasoning_effort: medium`, `context_window: max`)**가 로컬 `experiment/` 결과 파일만을 근거로 최종 보고서(`report/final.docx`)를 재현 생성하기 위한 지침서입니다.
- **보고서 본문을 사람이 직접 수정하지 않고**, 문체·분량·논리가 부족하면 이 `SKILL.md` 또는 후처리 스크립트를 수정해 재생성합니다.
- `docs/` 요약 문서와 `experiment/` 원본 CSV/JSON이 충돌하면 **항상 `experiment/` 원자료를 최우선**으로 삼고 불일치를 보고한 뒤 중단합니다.

## 2. 필수 입력 파일 확인 (누락 또는 불일치 시 즉시 중단)
보고서 작성 전 `scripts/verify_pipeline_all.py` 실행 또는 아래 파일 대조를 통해 모든 파일 존재 및 수치 일치를 확인합니다.
- `experiment/target_selection.json`: `MONDO_0005148`, `PPARG` (`P37231`, OT `0.861`), `PDB 5Y2O` (`1.801 Å`, WT, 리간드 `8N6`)
- `experiment/counts.csv`: Stage 0(`2,897,819`) ~ Stage 7(`29`)
- `experiment/audit.csv`: `selected_representative == True` 행 수(`927`) == `counts.csv` Stage 5(`927`)
- `experiment/failed_admet_rows.csv`: 실패 `15`건 (`2,897,819 == 2,897,804 + 15`)
- `experiment/step5_gnina_results.csv`: 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) + 후보 30종(`ok=29`, `failed=1: CHEMBL2373953`)
- `experiment/step5_final_priority_candidates.csv`: 엄격 도킹 필터 통과 최종 우선 검토 후보 `5`종
- `experiment/step5_cross_docking_2xkw.csv`: 두 번째 Human WT 구조 `PDB 2XKW` (`2.02 Å`) 교차 도킹 결과
- `experiment/step6_reinvent_evaluated_top10.csv` 및 `experiment/step6_reinvent_failure_summary.csv`: REINVENT4 1차 탐색 상위 10종 평가 (엄격 7종 ADMET 동시 통과 `0/10`)
- `experiment/step6_reinvent_expanded_all.csv` 및 `experiment/step6_reinvent_admet_passed_docked.csv`: REINVENT4 2차 5종 Seed 확장 (`184`종 생성 → `60/184` ADMET 7종 통과 → 상위 10종 도킹, `REINVX_096`/`REINVX_173`/`REINVX_140` 확보)
- 시각화 이미지 6종 (`experiment/figures/`): `fig1_screening_funnel.png`, `fig2_multimodel_consensus.png`, `fig3_gnina_docking_comparison.png`, `fig4_final_structures.png`, `fig5_admet_safety_profile.png`, `fig6_reinvent_tradeoff.png`

## 3. 수치 표기·해석 및 디자인 규칙
- **수치 표기 고정**: 후보 수 천 단위 쉼표 정수, `Vina Aff` 소수점 2자리, `CNN Score` 4자리, `CNN Aff` 3자리, `QED/DILI/hERG/AMES/ClinTox/MoLFormer` 3자리.
- **절대 금지**: 파일에 없는 수치/ID 창작 금지, 단위 다른 raw score 임의 합산 금지, 과장·광고성 표현(`100%`, `완벽한`, `실제 약효 입증`, `안전함`) 금지 → 반드시 **"모델 예측 기준 우선 검토 후보"**로 표기.
- **Word 타이포그래피 & 표 규칙 (학술지 표준)**:
  - **본문 글자 크기 `11pt` 고정**, 분량 **20쪽 이하** (권장 9~14쪽), **문단은 1~3문장 이하**로 압축.
  - 제목(H1/H2)은 진한 먹색/진회색(`#1A1A1A` / `#2D3748`), 표 헤더만 연한 중립 회색(`#E8EAED`) + 짙은 먹색 굵은 글씨(`#1A1A1A`), 본문 행은 순백색(`#FFFFFF`).
  - 표 열 수는 **최대 6개 이내**, 세부 표는 **대표 10행 이하**, 행 쪼개짐 방지(`cantSplit`) 및 제목·그림 `keep_with_next` 적용. 본문 텍스트에 로컬 파일 경로/내부 CSV 파일명을 직접 노출하지 않는다.
- **시각화 규칙 (`scientific-visualization` 표준)**: Okabe-Ito 색맹 안전 팔레트, 상·우측 테두리 제거(`despine`), `layout="constrained"`, 300 DPI, Word 삽입 너비 `6.2"` 가운데 정렬 + 이탤릭 캡션, 6종 그림 전체 삽입 확인.

## 4. 절·문단별 상세 청사진 (Section-by-Section Blueprint)

### 1. 요약 (Executive Summary)
- **문단 1 (2~3문장)**: 제2형 당뇨병(`MONDO_0005148`) 타겟 `PPARG`(`P37231`, `PDB 5Y2O`) 대상으로 ChEMBL `2,897,819`개 화합물에서 다단계 딥러닝 가상 스크리닝을 수행해 모델 기준 우선 검토 후보 `5`종을 도출하고, REINVENT4로 `49`종 신규 구조를 탐색·재평가한 전체 결과를 요약.

### 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O) 선정 근거
- **문단 1 (2~3문장)**: 수업 예시(여성 탈모, EGFR, BACE-1) 제외 원칙과 제2형 당뇨병 경구 치료제 개발에서 Ro5·ADMET(DILI·hERG 회피) 필터링의 타당성 서술.
- **표 1 (열 ≤ 6)**: `GCK`(OT `0.868`) vs `PPARG`(OT `0.861`, 최종 선정) 비교표 + 공식 근거 URL(Open Targets, UniProt `P37231`, RCSB PDB `5Y2O`).
- **문단 2 (2문장)**: `PDB 5Y2O` (`1.801 Å`, *Homo sapiens*, Wild Type 변이 0개, 공결정 리간드 `8N6` = *(S)-Pioglitazone*, Chain A 포켓 중심 `(-48.350, -2.169, 78.208)`) 선정 이유.

### 3. Virtual Screening 파이프라인 및 모델 선정 이유
- **문단 1 (2~3문장)**: 계산 자원 제약(289만 건 전체에 3D 도킹 불가)을 고려한 4종 아키텍처 깔때기 설계(ADMET-AI Chemprop GNN → Tox21 GNN 3종 + IBM `MoLFormer-XL` Transformer → GNINA v1.3.3 3D CNN GPU → REINVENT4 Mol2Mol).
- **그림 1**: `fig1_screening_funnel.png`
- **표 2 (열 ≤ 4)**: `counts.csv` 기반 Stage 0(`2,897,819`) ~ Final(`5`) 단계별 후보 수 및 필터 규칙 표 (실패 기록: ADMET `15`건, GNINA 3D 임베딩 `1`건 `CHEMBL2373953` 명시).

### 4. 다중 모델 일치 선별 및 GNINA 3D 도킹 결과
- **문단 1 (2~3문장)**: 927개 골격 대표(`747`개 고유 골격)에 대한 Tox21 GNN 3종(`GCN`/`GAT`/`AttentiveFP`, `NR-PPAR-gamma`) 및 IBM `MoLFormer-XL` 코사인 유사도 정의, raw score 합산 없는 백분위 순위 기반 Consensus Top 30(동률 시 `chembl_id` 오름차순) 규칙 설명.
- **그림 2**: `fig2_multimodel_consensus.png`
- **문단 2 (2~3문장)**: 양성 대조군 `PIOGLITAZONE_CTRL`(`-7.62`, `0.9496`, `7.470`)·`ROSIGLITAZONE_CTRL`(`-6.49`, `0.9184`, `6.343`) 포켓 검증 및 입체 충돌(`Affinity > 0`) 제외 기준(`Aff ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaff ≥ 6.0`) 설명. `CHEMBL358058`과 `CHEMBL142221`의 입체이성질체 관계와 도킹 점수 차이 언급.
- **표 3 (열 ≤ 7)**: 양성 대조군 2종 + 최종 우선 검토 후보 5종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`) 핵심 비교표 (`ID`, `Vina Aff`, `CNN Score`, `CNN Aff`, `QED`, `DILI`, `hERG`).
- **그림 3**: `fig3_gnina_docking_comparison.png`
- **그림 4**: `fig4_final_structures.png`
- **그림 5**: `fig5_admet_safety_profile.png`

### 5. REINVENT4 화학 공간 확장 및 순환 평가 결과
- **문단 1 (2~3문장)**: 최상위 3종 Seed → 신규 유효 분자 `49`종 생성(`49/49` Ro5 통과) 후 상위 `10`종을 ADMET-AI + GNINA로 재평가한 결과 설명. **"생성 후 평가된 분자"**로 표기하며, `REINV_011`(`Aff -7.58`, `CNNscore 0.8764`) 등 도킹 개선 사례와 동시에 `10/10` 모두 `hERG > 0.2`로 엄격 7종 ADMET 동시 기준은 미통과(`pass_admet_filter=False`)한 반례를 투명하게 서술.
- **표 4 (열 ≤ 7)**: `step6_reinvent_evaluated_top10.csv` 상위 10종 평가 요약표 (`ID`, `부모`, `Vina Aff`, `CNN Score`, `DILI`, `hERG`, `탈락 항목 수`).
- **그림 6**: `fig6_reinvent_tradeoff.png`

### 6. 한계점 및 향후 연구 방향
- **문단 1 (3개 짧은 불릿)**: ① 모델 예측값의 한계(실제 in vitro/in vivo 효능·안전성 아님), ② Tox21 클래스 불균형에 따른 확률 보정 한계 및 단일 정적 PDB(`5Y2O`) 도킹의 단백질 유연성 미반영(`2XKW` 교차 도킹으로 일부 완화), ③ 향후 분자동역학(MD) 시뮬레이션 및 합성 접근성·실험 검증 방향.

### 7. 참고문헌 (References)
- Open Targets(`MONDO_0005148`), UniProt(`P37231`), RCSB PDB(`5Y2O`, `2XKW`), ChEMBL, ADMET-AI, DGL-LifeSci, IBM `MoLFormer-XL`, GNINA, REINVENT4 공식 출처 9건을 번호 목록으로 기재.

## 5. 생성 후 자동 검증 절차 (종료 조건)
1. `report/final.docx` 본문 `11pt` 고정, 전체 **20쪽 이하** 확인.
2. 삽입된 그림 수 == **6개** (`fig1`~`fig6`), 표 헤더 `#E8EAED` / 본문 `#FFFFFF` 확인.
3. 보고서 내 모든 핵심 수치(`2,897,819`, `927`, `30`, `29`, `5`, `15`, `1`, `49`, `10`) 및 후보 ID가 `experiment/` 원본 CSV와 일치하는지 확인.
