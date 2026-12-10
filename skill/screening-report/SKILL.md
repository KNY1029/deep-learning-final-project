---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 가상 스크리닝)의 결과 검증 및 최종 보고서(report/final.docx, report/final.pdf) 작성 요청에 사용
---

# PPARG Virtual Screening 기말 보고서 작성 및 검산 스킬

## 1. 최우선 검증 규칙 (위반 시 즉시 중단)

보고서를 작성하기 전에 **반드시 아래 실제 데이터 파일들을 모두 직접 읽고** 숫자를 대조해야 합니다. 파일이 누락되었거나 숫자가 불일치하면 **보고서 생성을 중단**하고 원인 파일을 보고하십시오.

1. `experiment/target_selection.json` — 질병(`MONDO_0005148`), 타겟(`PPARG`, `P37231`), PDB(`5Y2O`, `1.801 Å`, Wild Type, 공결정 리간드 `8N6`)
2. `experiment/counts.csv` — Stage 0(`2,897,819`) ~ Stage 7(`29`) 단계별 후보 수
3. `experiment/audit.csv` — `selected_representative == True` 행 수(`927`)가 `counts.csv`의 Stage 5 수(`927`)와 정확히 일치하는지 확인
4. `experiment/failed_admet_rows.csv` — ADMET-AI 실패 행 수(`15`) 확인 (`2,897,819 == 2,897,804 + 15`)
5. `experiment/step5_gnina_results.csv` — 양성 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) 및 후보 30종(`ok=29`, `failed=1: CHEMBL2373953`) 확인
6. `experiment/step5_final_priority_candidates.csv` — 엄격 도킹 필터(`Affinity <= -6.0`, `CNNscore >= 0.70`, `CNNaffinity >= 6.0`) 통과 최종 우선 검토 후보 5종 확인
7. `experiment/step6_reinvent_validated_top10.csv` — REINVENT4 생성 상위 10종 순환 검증 결과 확인
8. 시각화 이미지 4종 존재 확인:
   - `experiment/figures/fig1_screening_funnel.png`
   - `experiment/figures/fig2_multimodel_consensus.png`
   - `experiment/figures/fig3_gnina_docking_comparison.png`
   - `experiment/figures/fig4_final_structures.png`

---

## 2. 절대 금지 사항 (Slop 및 과장 해석 방지)

- **파일에 없는 숫자·ID·SMILES를 지어내지 않는다.** 모든 수치는 `experiment/` CSV/JSON 원문에서 직접 인용한다.
- **단위가 다른 raw score를 임의로 합산하지 않는다.** (ADMET 확률, GNN logit/prob, MoLFormer 코사인 유사도, GNINA Vina Affinity/CNNscore는 각각 별도 열과 단위로 표기한다.)
- **과장 해석 금지**: 최종 후보를 *"실제 약효가 입증되었다"* 또는 *"안전하다"*라고 쓰지 말고, 반드시 **"모델 예측 기준 우선 검토 후보"**로 표현한다.
- **실패·제외 기록 누락 금지**: ADMET-AI 실패 `15`건과 GNINA 3D 임베딩 실패 `1`건(`CHEMBL2373953`), 그리고 REINVENT4 생성 분자의 ADMET 7종 동시 미통과(`pass_admet_filter=False`) 한계를 숨기지 않고 명시한다.

---

## 3. 보고서 필수 구성 및 서식 규격

- **출력 파일**: `report/final.docx` (필수) 및 `report/final.pdf` (가능 시 변환)
- **분량 및 서식**:
  - **최대 20장 이내** (동점 시 짧고 명료한 보고서에 가산점이 있으므로 **8~12쪽** 내외로 핵심 표·그림 중심 구성)
  - **본문 글자 크기: `11pt` 고정**
  - 장황한 서술을 줄이고 **표 + 4개 시각화 그림(`fig1`~`fig4`)**을 중심으로 간결하게 작성

### 필수 섹션 구성
1. **요약 (Executive Summary)**: 질병–타겟–PDB 한 줄 요약, 전체 축소 수(`2,897,819 → 5`), REINVENT4 확장 결과 요약.
2. **질병·타겟 단백질 및 3D 구조 선정**:
   - 수업 예시(여성 탈모, EGFR, BACE-1) 제외 근거
   - 제2형 당뇨병(`MONDO_0005148`) 및 `PPARG` (`P37231`, Open Targets Score `0.861`) 선정 이유 (`GCK` 대비 비교 포함)
   - RCSB PDB `5Y2O` (`1.801 Å`, Human WT, 변이 0개, 공결정 리간드 `8N6` = *(S)-Pioglitazone*, 포켓 중심 좌표) 및 공식 근거 URL 기재.
3. **Virtual Screening 파이프라인 및 모델 선정 이유 (자원 제약 고려)**:
   - 4가지 서로 다른 딥러닝 아키텍처 조합: **ADMET-AI (Chemprop GNN)** → **DGL-LifeSci Tox21 GNN 3종 (GCN/GAT/AttentiveFP)** + **IBM `MoLFormer-XL` (Transformer)** → **GNINA v1.3.3 (3D CNN GPU)** → **REINVENT4 (Mol2Mol 생성 모델)**.
   - 289만 개 전체에 3D 도킹을 직접 돌릴 수 없는 계산 자원 제약을 해결하기 위한 단계별 깔때기(Funnel) 설계 설명 + **`fig1_screening_funnel.png`** 삽입.
   - 단계별 후보 수 변화표 (`counts.csv` 기반) 및 실패 행 기록(`15`건 + `1`건).
4. **다중 모델 일치 선별 및 GNINA 3D 도킹 결과**:
   - 927개 골격 대표에 대한 GNN 3종 + IBM `MoLFormer-XL` 다중 모델 일치 선별 + **`fig2_multimodel_consensus.png`** 삽입.
   - 양성 대조군(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) 검증 결과 및 최종 우선 검토 후보 5종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`) 상세 비교표 + **`fig3_gnina_docking_comparison.png`**, **`fig4_final_structures.png`** 삽입.
   - `CHEMBL358058`과 `CHEMBL142221`이 입체이성질체 관계임에도 도킹 점수 차이를 보이는 구조적 특징 간단 언급.
5. **REINVENT4 기반 화학 공간 확장 및 순환 검증**:
   - 최상위 3종 Seed → 신규 유효 분자 49종 생성 (49/49 Ro5 통과, `REINV_020` 등 QED 상승).
   - 상위 10종 ADMET-AI + GNINA 순환 검증 결과: `REINV_011` (`Aff -7.58`, `CNNscore 0.8764`) 등 도킹 개선 사례와 동시에, 10종 모두 엄격한 7종 ADMET 동시 기준은 미통과하여 순환 검증이 필수적임을 객관적으로 서술.
6. **한계점 및 향후 연구 방향**:
   - 모든 수치는 모델 예측값이며 실험적 효능·안전성 검증(in vitro/in vivo)이 아님.
   - 단일 정적 PDB 구조(`5Y2O`) 기반 도킹의 한계(단백질 유연성 미반영), Tox21 데이터 불균형에 따른 확률 보정(calibration) 한계 명시.
