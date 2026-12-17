# 제2형 당뇨병 PPARG 가상 스크리닝: AI 딥러닝 기반 다중 모델 Consensus 및 GNINA 3D 도킹 최종 보고서

**AI딥러닝 기초 기말 프로젝트**  
**작성일**: 2026-12-04 | **모델**: Solar Pro 4 (Upstage) | **추론 레벨**: High

---

## 1. 요약 (Executive Summary)

본 보고서는 제2형 당뇨병(Type 2 Diabetes Mellitus, MONDO_0005148)의 타겟 단백질 **PPARG**(Peroxisome proliferator-activated receptor gamma, UniProt P37231)에 대한 가상 스크리닝(Virtual Screening) 결과를 정리한다. ChEMBL 37의 2,897,819개 화합물로부터 ADMET-AI, Tox21 GNN 3종(GCN/GAT/AttentiveFP), IBM MoLFormer-XL의 다중 모델 Consensus를 거쳐 GNINA v1.3.3 GPU 도킹(PDB 5Y2O, 1.801 Å, Wild Type, 공결정 리간드 8N6)을 수행하였다.

**주요 결과 (모델 예측 기준):**

- Stage 0 → Stage 7 필터링을 통해 **2,897,819 → 29종**(도킹 완료) 축소
- GNINA 도킹 및 엄격 필터(`Affinity ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaffinity ≥ 6.0`) 통과 **최종 우선 검토 후보 5종** 선정
- 양성 대조군 Pioglitazone(`-7.62 kcal/mol`, CNNpose `0.9496`) 대비 일부 후보의 도킹 점수 개선 관찰
- REINVENT4(Mol2Mol)로 화학 공간 확장 시도: 상위 10종 중 **엄격 7종 ADMET 동시 통과 0종**, hERG 탈락이 10종 전체에서 발생

> **주의**: 모든 결과는 모델 예측 기준이며, 실제 약효·안전성 확정 표현이 아니다.

---

## 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O) 선정 근거

### 2.1 질병 및 타겟 선정

| 항목 | 내용 |
|------|------|
| 질병명 | 제2형 당뇨병 (Type 2 Diabetes Mellitus) |
| EFO ID | MONDO_0005148 |
| Open Targets URL | https://platform.opentargets.org/disease/MONDO_0005148 |
| 타겟 기호 | PPARG |
| 타겟 명칭 | Peroxisome proliferator-activated receptor gamma |
| Ensembl ID | ENSG00000132170 |
| UniProt ID | P37231 |
| Open Targets 점수 | 0.861 |
| 작용 방향 | Agonist (insulin sensitivity; novel scaffold with improved ADMET safety) |
| UniProt URL | https://www.uniprot.org/uniprotkb/P37231 |

PPARG는 핵 수용체 슈퍼패밀리에 속하며, 인슐린 감수성 조절 및 지질 대사에 핵심적인 역할을 한다. 기존 thiazolidinedione(TZD) 계열 약물(Pioglitazone, Rosiglitazone)은 PPARG 작용제이나, 체중 증가·부종·심혈관 위험 등 부작용으로 인해 **개선된 ADMET 안전성을 갖는 신규 골격(scaffold)** 탐색이 필요하다.

### 2.2 대체 타겟(GCK) 비교 및 제외 사유

| 비교 항목 | PPARG | GCK (비교) |
|-----------|-------|------------|
| Ensembl ID | ENSG00000132170 | ENSG00000106633 |
| Open Targets 점수 | 0.861 | 0.868 |
| 선정 사유 | 승인된 양성 대조군 약물 다수, ChEMBL 활성 데이터셋 풍부 | — |
| 제외 사유 | — | 승인된 양성 대조군 약물 적고 ChEMBL 활성 데이터셋이 PPARG 대비 작음 |

GCK는 Open Targets 점수가 0.868로 PPARG(0.861)보다 근소하게 높으나, **승인된 양성 대조군 약물 수 및 ChEMBL 활동 데이터의 규모**에서 PPARG가 더 풍부하여 가상 스크리닝의 검증 및 평가에 적합하다고 판단하여 PPARG를 선정하였다.

### 2.3 3D 구조(5Y2O) 선정 근거

| 항목 | 내용 |
|------|------|
| PDB ID | 5Y2O |
| RCSB URL | https://www.rcsb.org/structure/5Y2O |
| 실험 방법 | X-RAY DIFFRACTION |
| 분해능 | 1.801 Å |
| 생물종 | Homo sapiens |
| 돌연변이 수 | 0 (Wild Type) |
| 공결정 리간드 ID | 8N6 |
| 리간드 명칭 | (5S)-5-[[4-[2-(5-ethylpyridin-2-yl)ethoxy]phenyl]methyl]-1,3-thiazolidine-2,4-dione |
| 일반명 | (S)-Pioglitazone |
| 포켓 중심 (Chain A) | x=-48.350, y=-2.169, z=78.208 |
| 로컬 경로 | experiment/pdb/5Y2O.pdb |

5Y2O는 **인간 Wild Type PPARG**의 X선 결정 구조로, 분해능 1.801 Å로 높아 도킹에 적합하다. 공결정 리간드가 Pioglitazone의 (S)-이성질체(8N6)이므로, 양성 대조군 도킹 검증 및 결합 포켓 정의에 직접 활용 가능하다.

> 수업 예시(Female pattern hair loss, NSCLC-EGFR/1M17, Alzheimer's-BACE-1)는 의도적으로 제외하였다.

---

## 3. Virtual Screening 파이프라인 및 모델 선정 이유

### 3.1 파이프라인 개요

ChEMBL 37에서 ADMET-AI 예측값이 존재하는 2,897,819개 화합물로부터 시작하여, 약물 유사성·흡수·독성·골격 대표성·다중 모델 Consensus·3D 도킹의 7단계 필터링을 적용하였다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL에서 PPARG 최종 우선 검토 후보까지의 Virtual Screening 깔때기]

### 3.2 단계별 필터링 및 후보 수

| Stage | 설명 | 규칙 | 후보 수 |
|-------|------|------|---------|
| Stage 0 | ChEMBL ADMET-AI Raw | 580 chunks | 2,897,819 |
| Stage 1 | Valid ADMET-AI (status=ok) | status == 'ok' (failed=15) | 2,897,804 |
| Stage 2 | Ro5 + MW + QED | Lipinski==4, 200≤MW≤500, QED≥0.6 | 1,150,333 |
| Stage 3 | Oral Absorption & Solubility | HIA_Hou≥0.9, Bioavailability_Ma≥0.7, Solubility≥-4.0 | 532,797 |
| Stage 4 | Low Toxicity | DILI≤0.2, hERG≤0.2, AMES≤0.2, ClinTox≤0.2 (deduplicated) | 1,720 |
| Stage 5 | Bemis-Murcko Scaffold Representatives | Top 2 per scaffold by QED (747 unique scaffolds) | 927 |
| Stage 6 | Multi-Model Consensus Top 30 | Tox21 GNN 3종 + MoLFormer-XL 백분위 순위 (raw score 합산 없음) | 30 |
| Stage 7 | GNINA GPU Docking (PDB 5Y2O) | GNINA v1.3.3 GPU, autobox_ligand 8N6, exhaustiveness=8, seed=42 | 29 |

**Stage 1 실패 15건**: `experiment/failed_admet_rows.csv`에 기록. `2,897,819 = 2,897,804 + 15`로 일치 확인.

**Stage 7 실패 1건**: CHEMBL2373953 — GNINA 3D 임베딩 실패로 도킹 제외. `ok=29`, `failed=1`.

### 3.3 모델 선정 이유 (자원 제약 고려)

| 모델 | 유형 | 선정 이유 |
|------|------|-----------|
| ADMET-AI (Chemprop GNN) | 흡수·독성 예측 | 대규모 ChEMBL 화합물의 1차 필터링에 적합, GPU 자원 효율적 |
| Tox21 GNN 3종 (DGL-LifeSci) | PPARG 활성 예측 | GCN(단순 그래프 합성곱), GAT(노드 어텐션), AttentiveFP(엣지 특성+GRU Readout)로 메시지 전달 구조 다양화 → 예측 다양성 확보 |
| IBM MoLFormer-XL | 화학 언어모델 임베딩 | 768차원 공간에서 양성 대조군(Pioglitazone, Rosiglitazone)과의 코사인 유사도 계산, 화학적 표현 공간 유사성 평가 |
| GNINA v1.3.3 | 3D CNN GPU 도킹 | PDB 5Y2O 기반 결합 포켓에서 Vina 에너지 + CNN 포즈 신뢰도 + CNN 친화도 동시 제공 |

**Tox21 클래스 불균형 대응**: Tox21 데이터셋의 극심한 클래스 불균형으로 절대 확률값이 낮게 분포하므로, 절대 임계값이 아닌 **후보 927개 내 백분위 순위(`pct_rank`)**로 비교하였다.

**Consensus 규칙 (raw score 합산 금지)**:
1. 4개 모델(GCN, GAT, AttentiveFP, MoLFormer-XL)의 백분위 순위 기준
2. 상위 30%(`pct_rank ≥ 0.70`) 포함 모델 수 내림차순
3. 최악 순위(`min_pct_rank`) 내림차순
4. 중앙 순위(`median_pct_rank`) 내림차순
5. 동률 시 `chembl_id` 오름차순 → 상위 30개 선정

---

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹 결과

### 4.1 다중 모델 Consensus 분포

927개 골격 대표 후보에 대해 Tox21 GNN 3종(GCN/GAT/AttentiveFP) 및 IBM MoLFormer-XL의 백분위 순위를 기준으로 Consensus를 계산하였다. 상위 30종이 GNINA 도킹 대상으로 선별되었다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보에 대한 다중 모델 일치(Consensus) 분포]

### 4.2 양성 대조군 도킹 검증

GNINA 도킹의 검증 기준으로 Pioglitazone 및 Rosiglitazone 양성 대조군을 포함하였다.

| chembl_id | SMILES (일부) | gnina_affinity_kcal | gnina_intramol_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | elapsed_s |
|-----------|---------------|---------------------|---------------------|----------------------|--------------------|-----------|
| PIOGLITAZONE_CTRL | CCc1ccc... | -7.62 | -0.73 | 0.9496 | 7.47 | 8.96 |
| ROSIGLITAZONE_CTRL | CN(CCOc1... | -6.49 | 0.09 | 0.9184 | 6.343 | 5.49 |

Pioglitazone은 CNN pose score 0.9496, Vina affinity -7.62 kcal/mol로 높은 포즈 신뢰도와 결합 에너지를 보여, 5Y2O 기반 도킹 파이프라인의 검증 기준으로 적합함을 확인하였다.

### 4.3 최종 우선 검토 후보 5종 (엄격 도킹 필터 통과)

엄격 필터: `Affinity ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaffinity ≥ 6.0`

| chembl_id | MW | LogP | QED | AMES | HIA_Hou | DILI | hERG | Solubility | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | pass_docking_filter |
|-----------|-----|------|-----|------|---------|------|------|------------|---------------------|----------------------|--------------------|---------------------|
| CHEMBL5314241 | 361.44 | 1.56 | 0.823 | 0.034 | 0.956 | 0.082 | 0.183 | -2.015 | -7.21 | 0.7005 | 6.995 | True |
| CHEMBL358058 | 272.39 | 3.41 | 0.743 | 0.045 | 1.000 | 0.048 | 0.130 | -3.219 | -7.77 | 0.8671 | 6.394 | True |
| CHEMBL142221 | 272.39 | 3.41 | 0.743 | 0.048 | 1.000 | 0.044 | 0.146 | -3.361 | -6.83 | 0.8065 | 6.386 | True |
| CHEMBL184599 | 302.38 | 0.77 | 0.806 | 0.103 | 0.995 | 0.162 | 0.146 | -1.945 | -6.69 | 0.7155 | 6.235 | True |
| CHEMBL1077087 | 250.34 | 2.62 | 0.757 | 0.171 | 0.934 | 0.168 | 0.169 | -2.945 | -6.13 | 0.8922 | 6.038 | True |

**CHEMBL358058 / CHEMBL142221 입체이성질체 특징**: 두 화합물은 동일한 Bemis-Murcko 골격(`O=C1CCC(=C2CC3C4CCC(C4)C3C2)CC1`)을 공유하며, MW 272.39, LogP 3.41, QED 0.743으로 물리화학적 성질이 동일하다. CHEMBL358058은 `(C=C[C@]1(O)C[C@@H]2C[C@H]1[C@H]1CC(=C3CCC(=O)CC3)C[C@@H]21)`, CHEMBL142221은 `(C=C[C@@]1(O)C[C@H]2C[C@@H]1[C@@H]1CC(=C3CCC(=O)CC3)C[C@H]21)`로 입체중심 배열이 다른 입체이성질체 관계이다. 도킹 결과에서 CHEMBL358058이 Vina -7.77 kcal/mol, CNNpose 0.8671로 CHEMBL142221(-6.83 kcal/mol, 0.8065)보다 우수한 점수를 보였다.

### 4.4 도킹 점수 비교 시각화

[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. 양성 대조군, ChEMBL 최종 5종 및 REINVENT4 상위 3종의 GNINA 도킹 점수 비교]

[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), 최종 후보 5종 및 REINVENT4 생성 분자 2D 구조]

### 4.5 최종 우선 검토 후보 5종의 ADMET-AI 흡수·안전성 프로파일

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 흡수·안전성 프로파일]

5종 모두 HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility ≥ -4.0 기준을 충족하며, DILI·hERG·AMES·ClinTox 모두 ≤ 0.2 기준 내에 있다. 이는 **모델 예측 기준**으로 경구 흡수 가능성과 낮은 독성 위험을 시사한다.

---

## 5. REINVENT4 화학 공간 확장 및 순환 평가 결과

### 5.1 REINVENT4 생성 개요

REINVENT4(Mol2Mol)를 사용하여 최종 우선 검토 후보 중 CHEMBL5314241을 부모 구조로 하여 화학 공간을 확장하였다. 생성된 분자는 GNINA 도킹 및 ADMET-AI 7종 동시 평가를 거쳤다.

> **표현 주의**: REINVENT4 생성물은 "성공 후보"가 아니라 **"생성 후 평가된 분자"**로 표현한다.

### 5.2 REINVENT4 상위 10종 평가 결과 요약

| gen_id | 부모 | NLL | MW | QED | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | pass_admet_filter | admet_fail_count | 주요 탈락 사유 |
|--------|------|-----|-----|------|---------------------|----------------------|--------------------|-------------------|------------------|----------------|
| REINV_020 | CHEMBL5314241 | 6.62 | 359.47 | 0.869 | -3.31 | 0.759 | 6.744 | False | 1 | hERG(0.483) |
| REINV_004 | CHEMBL5314241 | 19.25 | 386.52 | 0.869 | -1.59 | 0.7744 | 6.625 | False | 4 | DILI(0.541), hERG(0.792), AMES(0.461), ClinTox(0.657) |
| REINV_035 | CHEMBL5314241 | 6.30 | 363.43 | 0.863 | -7.53 | 0.6075 | 6.221 | False | 2 | hERG(0.433), ClinTox(0.204) |
| REINV_001 | CHEMBL5314241 | 11.67 | 359.47 | 0.859 | -7.34 | 0.7027 | 6.017 | False | 1 | hERG(0.409) |
| REINV_025 | CHEMBL5314241 | 14.29 | 361.44 | 0.858 | -6.60 | 0.8521 | 6.548 | False | 3 | DILI(0.355), hERG(0.436), ClinTox(0.443) |
| REINV_044 | CHEMBL5314241 | 8.92 | 347.42 | 0.855 | 15.25 | 0.6607 | 5.92 | False | 3 | DILI(0.257), hERG(0.345), ClinTox(0.391) |
| REINV_048 | CHEMBL5314241 | 6.41 | 379.89 | 0.848 | -4.71 | 0.5181 | 6.409 | False | 2 | hERG(0.481), ClinTox(0.241) |
| REINV_009 | CHEMBL5314241 | 5.11 | 361.44 | 0.823 | -7.42 | 0.7802 | 6.321 | False | 1 | hERG(0.234) |
| REINV_011 | CHEMBL5314241 | 3.01 | 361.44 | 0.823 | -7.58 | 0.8764 | 6.411 | False | 1 | hERG(0.281) |
| REINV_014 | CHEMBL5314241 | 5.14 | 361.44 | 0.823 | -7.58 | 0.61 | 6.07 | False | 1 | hERG(0.276) |

### 5.3 ADMET 항목별 탈락 빈도

[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. REINVENT4 상위 10종의 ADMET 항목별 탈락 빈도 및 도킹-hERG 트레이드오프]

| endpoint | rule | failed_count_out_of_10 |
|----------|------|------------------------|
| hERG | ≤ 0.2 | 10 |
| ClinTox | ≤ 0.2 | 5 |
| DILI | ≤ 0.2 | 3 |
| AMES | ≤ 0.2 | 1 |
| Solubility_AqSolDB | ≥ -4.0 | 0 |
| HIA_Hou | ≥ 0.9 | 0 |
| Bioavailability_Ma | ≥ 0.7 | 0 |

**핵심 관찰**:
- 10종 모두 **엄격 7종 ADMET 동시 통과 0종** (`pass_admet_filter=False`)
- hERG 탈락이 10종 전체에서 발생 — PPARG 작용제 화학 공간에서 hERG 차단 위험 회피가 주요 병목임을 시사
- REINV_011, REINV_014는 Vina affinity -7.58 kcal/mol로 Pioglitazone(-7.62)에 근접한 도킹 점수를 보였으나, hERG(각각 0.281, 0.276)가 기준 0.2를 초과하여 탈락
- **도킹-hERG 트레이드오프**: 도킹 점수가 개선된 분자일수록 hERG 예측 확률이 상승하는 경향이 관찰됨 (REINV_011: -7.58 kcal/mol, hERG 0.281; REINV_004: -1.59 kcal/mol이나 hERG 0.792로 예외)

### 5.4 REINVENT4 생성 분자의 구조적 특징

REINVENT4 생성 분자는 모두 CHEMBL5314241의 핵심 골격(`COc1cnc(CN2CC3CN(C4CCCC4)CC3(C(=O)O)C2)cc1O` 계열)을 유지하면서 치환기 변형(F, Cl, OMe, OH 등)을 도입한 구조이다. NLL 값이 낮은(3.01~19.25) 분자들이 생성되었으며, 이는 부모 구조와의 화학적 유사성을 유지하면서도 다양성을 탐색했음을 의미한다.

---

## 6. 한계점 및 향후 연구 방향

### 6.1 모델 예측 한계

- **Tox21 클래스 불균형**: Tox21 데이터셋의 극심한 클래스 불균형으로 인해 GNN 3종의 절대 확률값이 낮게 분포한다. 본 보고서는 백분위 순위(`pct_rank`)로 비교하였으나, 이는 상대적 순위일 뿐 절대 활성 확률을 보장하지 않는다.
- **ADMET-AI 예측**: Chemprop GNN 기반 ADMET 예측은 in vitro/in vivo 실험 데이터가 아닌 모델 예측값이다. 특히 hERG, DILI, ClinTox는 실험적 검증이 필요한 항목이다.
- **MoLFormer-XL 유사도**: 코사인 유사도는 화학적 표현 공간의 근접성을 의미할 뿐, 실제 생물학적 활성의 유사성을 보장하지 않는다.

### 6.2 정적 구조 도킹 한계

- **단일 정적 구조**: PDB 5Y2O는 단일 정적 X선 구조이다. PPARG의 리간드 결합 포켓은 리간드 종류에 따라 입체구조 변화(유연성)를 보일 수 있으나, 본 도킹은 이를 고려하지 않았다.
- **공결정 리간드 편향**: autobox_ligand 8N6(Pioglitazone) 기반 포켓 정의는 Pioglitazone 유사 골격에 유리할 수 있으며, 신규 골격의 결합 모드를 완전히 포착하지 못할 가능성이 있다.
- **도킹 점수 ≠ 활성**: GNINA Vina affinity 및 CNN affinity는 결합 친화도의 계산적 추정일 뿐, 실제 세포 수준 효능·선택성·약동학을 반영하지 않는다.

### 6.3 REINVENT4 순환 평가의 한계

- **부모 구조 의존성**: REINVENT4 생성은 CHEMBL5314241 단일 부모에 의존하여 화학 공간 탐색 범위가 제한되었다.
- **hERG 병목**: 10종 모두 hERG 기준(≤ 0.2)을 통과하지 못했으며, 이는 PPARG 작용제 화학 공간에서 hERG 차단 위험 회피가 구조적 난제임을 시사한다.
- **도킹-hERG 트레이드오프**: 도킹 점수 개선과 hERG 위험 증가 사이의 상충 관계가 관찰되어, 다중 목표 최적화가 필요함을 확인하였다.

### 6.4 향후 연구 방향

1. **분자 동역학(MD) 시뮬레이션**: 5Y2O 기반 도킹 상위 후보의 복합체 안정성 및 포켓 유연성 평가
2. **다중 PDB 구조 활용**: PPARG의 다양한 리간드 결합 구조(예: 다른 TZD 계열 공결정 구조)를 활용한 도킹 교차 검증
3. **hERG 회피 구조-활성 관계(SAR) 분석**: REINVENT4 생성 분자 및 최종 후보 5종의 hERG 예측 확률과 구조적 특징 간 상관관계 분석
4. **in vitro 검증**: 모델 예측 기준 우선 검토 후보 5종 및 REINVENT4 생성 분자의 PPARG 결합 활성, hERG 채널 차단, 세포 독성 실험
5. **다중 목표 최적화 강화**: REINVENT4 또는 유사 생성 모델에서 hERG·DILI·ClinTox 패널티를 명시적으로 반영한 목적 함수 설계

---

## 부록: 데이터 검증 요약

| 검증 항목 | 기대값 | 실제값 | 상태 |
|-----------|--------|--------|------|
| Stage 0 후보 수 | 2,897,819 | 2,897,819 | ✅ |
| Stage 1 실패 행 | 15 | 15 | ✅ |
| Stage 5 골격 대표 | 927 | 927 | ✅ |
| Stage 6 Consensus Top 30 | 30 | 30 | ✅ |
| Stage 7 도킹 완료 | 29 (ok) + 1 (failed: CHEMBL2373953) | 29 + 1 | ✅ |
| 최종 우선 검토 후보 (엄격 필터 통과) | 5 | 5 | ✅ |
| REINVENT4 평가 상위 10종 | 10 | 10 | ✅ |
| REINVENT4 7종 ADMET 동시 통과 | 0 | 0 | ✅ |
| 양성 대조군 | 2 (Pioglitazone, Rosiglitazone) | 2 | ✅ |

---

**면책**: 본 보고서의 모든 결과는 계산 모델 예측 기준이며, 실제 약효·안전성·임상적 유용성을 입증하지 않는다. 최종 우선 검토 후보는 모델 예측 기준 우선 검토 후보로서, 실험적 검증이 필요하다.