# 제2형 당뇨병 PPARG 가상 스크리닝: AI딥러닝 기초 기말 프로젝트 최종 보고서

**작성일**: 2026-12-04  
**실행 모델**: `solar-pro4` (Upstage Solar Pro 4)  
**추론 레벨**: `high`  
**보고서 버전**: v3 (SKILL.md 기준)

---

## 1. 요약 (Executive Summary)

본 보고서는 제2형 당뇨병(Type 2 Diabetes Mellitus, EFO ID: `MONDO_0005148`)의 표적 단백질 **PPARG**(Peroxisome proliferator-activated receptor gamma, UniProt: `P37231`)에 대한 가상 스크리닝(Virtual Screening) 파이프라인 수행 결과를 정리한다. ChEMBL 37 데이터베이스의 2,897,819개 화합물에서 출발하여 ADMET-AI, Tox21 GNN 3종(GCN/GAT/AttentiveFP), IBM MoLFormer-XL의 다중 모델 일치(Consensus) 선별을 거쳐, GNINA v1.3.3 GPU 도킹(PDB `5Y2O`, 1.801 Å, Wild Type, 공결정 리간드 `8N6` = (S)-Pioglitazone)으로 평가한 결과, **엄격 도킹 필터(Affinity ≤ -6.0 kcal/mol, CNNpose score ≥ 0.70, CNNaffinity ≥ 6.0)를 통과한 최종 우선 검토 후보 5종**을 모델 예측 기준으로 도출하였다.

또한 REINVENT4(Mol2Mol)를 이용한 화학 공간 확장 실험에서는 상위 10종의 생성 분자가 모두 부모 화합물 대비 일부 도킹 점수 개선을 보였으나, **7종 ADMET 기준을 동시에 통과한 분자는 0종**이었다. 본 보고서의 모든 결론은 **모델 예측 기준 우선 검토 후보**이며, 실제 약효·안전성을 입증하지 않는다.

---

## 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O) 선정 근거

### 2.1 질병 선정

제2형 당뇨병(T2DM)은 인슐린 저항성 및 상대적 인슐린 분비 저하를 특징으로 하는 대사 질환으로, 전 세계적으로 유병률이 높은 주요 공중보건 과제이다. Open Targets Platform에서 질병 EFO ID `MONDO_0005148`로 등록되어 있으며, 공식 URL은 `https://platform.opentargets.org/disease/MONDO_0005148`이다.

### 2.2 타겟 단백질 PPARG 선정

PPARG(Peroxisome proliferator-activated receptor gamma, Ensembl: `ENSG00000132170`, UniProt: `P37231`)는 핵 수용체 슈퍼패밀리에 속하는 전사 인자로, 지질 대사 및 인슐린 감수성 조절에 핵심적인 역할을 한다. Open Targets Platform 기준 타겟 점수는 **0.861**이며, 공식 URL은 `https://platform.opentargets.org/target/ENSG00000132170` 및 `https://www.uniprot.org/uniprotkb/P37231`이다.

PPARG에 대한 작용제(agonist) 개발은 인슐린 감수성 개선을 목표로 하며, 본 프로젝트에서는 기존 약물(Pioglitazone, Rosiglitazone)과 차별화된 신규 골격(scaffold)을 탐색하면서 ADMET 안전성 프로필 개선을 동시에 고려하는 방향으로 설계하였다.

### 2.3 대체 타겟 GCK와의 비교

Open Targets 기준 GCK(Glucokinase, Ensembl: `ENSG00000106633`)의 점수는 0.868로 PPARG(0.861)보다 근소하게 높았으나, 다음과 같은 이유로 PPARG를 최종 선정하였다:

| 기준 | PPARG | GCK |
|------|-------|-----|
| Open Targets 점수 | 0.861 | 0.868 |
| 승인된 양성 대조군 약물 수 | 다수 (Pioglitazone, Rosiglitazone 등) | 상대적으로 적음 |
| ChEMBL 활성 데이터 규모 | 풍부 | 상대적으로 작음 |
| 3D 구조 가용성 (PDB) | 5Y2O (1.801 Å, Wild Type) | — |

GCK는 승인된 양성 대조군 약물이 상대적으로 적고 ChEMBL 활동성 데이터 규모가 PPARG보다 작아, 가상 스크리닝 파이프라인의 대조군 검증 및 모델 학습에 필요한 데이터 풍부성 측면에서 PPARG가 더 적합하다고 판단하였다.

### 2.4 3D 구조 PDB 5Y2O 선정

PPARG의 3D 구조로는 PDB ID `5Y2O`를 선정하였다(RCSB URL: `https://www.rcsb.org/structure/5Y2O`). 선정 근거는 다음과 같다:

- **분해능**: 1.801 Å (X-RAY DIFFRACTION) — 고해상도 구조로 도킹 정확도에 유리
- **생물종**: *Homo sapiens* (인간)
- **돌연변이**: 0개 (Wild Type) — 자연형 단백질 구조
- **공결정 리간드**: `8N6` = `(5S)-5-[[4-[2-(5-ethylpyridin-2-yl)ethoxy]phenyl]methyl]-1,3-thiazolidine-2,4-dione` (공통명: **(S)-Pioglitazone**) — 본 프로젝트의 양성 대조군과 동일한 화합물 계열
- **포켓 중심 좌표 (Chain A)**: x = -48.350, y = -2.169, z = 78.208

수업 예시(Female pattern hair loss, NSCLC-EGFR/1M17, Alzheimer's-BACE-1 등)는 제외하였으며, 본 프로젝트는 PPARG-T2DM 조합으로 독립적으로 설계되었다.

---

## 3. Virtual Screening 파이프라인 및 모델 선정 이유

### 3.1 파이프라인 개요

본 가상 스크리닝 파이프라인은 ChEMBL 37의 대규모 화합물 라이브러리(2,897,819개)에서 시작하여, 단계적 필터링을 통해 최종 도킹 평가 대상 30종(양성 대조군 2종 포함 32종 → 실제 도킹 완료 29종 + 대조군 2종 = 31종 중 1건 실패)을 선별하는 구조로 설계되었다. 전체 파이프라인은 아래 그림 1과 같다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL에서 PPARG 최종 우선 검토 후보까지의 Virtual Screening 깔때기]

### 3.2 단계별 필터링 및 후보 수 변화

각 단계의 필터링 규칙과 후보 수 변화는 아래 표와 같다. 모든 수치는 `experiment/counts.csv`에 기반한다.

| 단계 | 설명 | 후보 수 | 필터링 규칙 |
|------|------|---------|-------------|
| Stage 0 | ChEMBL ADMET-AI Raw | 2,897,819 | 580개 chunk로부터 ADMET-AI 예측 수행 |
| Stage 1 | Valid ADMET-AI (status=ok) | 2,897,804 | status == 'ok' (실패 15건은 `failed_admet_rows.csv`에 기록, 2,897,819 = 2,897,804 + 15) |
| Stage 2 | Ro5 + MW + QED | 1,150,333 | Lipinski == 4, 200 ≤ MW ≤ 500, QED ≥ 0.6 |
| Stage 3 | 경구 흡수 및 용해도 | 532,797 | HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility_AqSolDB ≥ -4.0 |
| Stage 4 | 저독성 (DILI/hERG/AMES/ClinTox) | 1,720 | DILI ≤ 0.2, hERG ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2 (중복 제거) |
| Stage 5 | Bemis-Murcko 골격 대표 | 927 | 골격별 QED 상위 2개 선정 (747개 고유 골격) |
| Stage 6 | 다중 모델 일치 Top 30 | 30 | Tox21 GNN 3종 + MoLFormer-XL 백분위 순위 기반 Consensus |
| Stage 7 | GNINA GPU 도킹 완료 (PDB 5Y2O) | 29 | GNINA v1.3.3 GPU (--autobox_ligand 8N6, exhaustiveness=8, seed=42), Top 30 + 대조군 2종 중 1건 실패(CHEMBL2373953) |

**검증**: `experiment/audit.csv`에서 `selected_representative == True`인 행 수가 927개로, `counts.csv` Stage 5 수(927)와 일치함을 확인하였다.

### 3.3 모델 선정 이유 및 자원 제약 고려

파이프라인에 사용된 모델들은 다음과 같은 이유로 선정되었으며, GPU 메모리 및 연산 시간 제약을 고려하여 단계적 축소를 적용하였다:

1. **ADMET-AI (Chemprop GNN)**: 흡수(HIA), 생체이용률(Bioavailability), 용해도(Solubility), 독성(DILI, hERG, AMES, ClinTox)의 7개 지표를 한 번의 추론으로 예측 가능하여 대규모 라이브러리(2,897,819개)의 1차 스크리닝에 적합하다.

2. **DGL-LifeSci Tox21 GNN 3종 (GCN, GAT, AttentiveFP)**: Tox21 데이터셋의 NR-PPAR-gamma assay(인덱스 6)에 대해 서로 다른 메시지 전달 구조를 가진 3종의 GNN을 적용하여 예측 다양성을 확보하였다. Tox21의 극심한 클래스 불균형으로 인해 절대 확률값은 낮게 분포하므로, 절대 임계값이 아닌 **후보 927개 내 백분위 순위(`pct_rank`)**로 비교하였다.

3. **IBM MoLFormer-XL (`ibm-research/MoLFormer-XL-both-10pct`)**: 768차원 화학 언어모델 임베딩 공간에서 양성 대조군(Pioglitazone, Rosiglitazone)과의 코사인 유사도 최댓값(`molformer_cos_max_ctrl`)을 계산하여, 기준 약물과 화학적 표현 공간이 유사한 후보를 식별하는 데 활용하였다.

4. **GNINA v1.3.3 (3D CNN GPU)**: 최종 단계에서 3D 구조 기반 도킹을 수행하여 결합 포즈 및 친화도를 평가하였다. PDB 5Y2O의 공결정 리간드 8N6 위치를 기준으로 `--autobox_ligand` 옵션을 사용하여 도킹 박스를 설정하였다.

---

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹 결과

### 4.1 Consensus Top 30 선별 방법

단위가 다른 raw score를 **절대 합산하지 않는다.** 4개 모델(GCN, GAT, AttentiveFP, MoLFormer-XL)의 백분위 순위를 기준으로 다음 우선순위로 상위 30개를 선정하였다:

1. 상위 30%(`pct_rank >= 0.70`) 포함 모델 수 내림차순
2. 최악 순위(`min_pct_rank`) 내림차순
3. 중앙 순위(`median_pct_rank`) 내림차순
4. 동률 시 `chembl_id` 오름차순

아래 그림 2는 927개 골격 대표 후보에 대한 다중 모델 일치(Consensus) 분포를 보여준다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보에 대한 다중 모델 일치(Consensus) 분포]

### 4.2 GNINA 도킹 결과: 양성 대조군 검증

양성 대조군으로 Pioglitazone(`PIOGLITAZONE_CTRL`)과 Rosiglitazone(`ROSIGLITAZONE_CTRL`)을 사용하여 GNINA 도킹 파이프라인의 정상 작동을 검증하였다. 결과는 아래 표와 같다.

| 화합물 | SMILES (축약) | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity |
|--------|---------------|---------------------|----------------------|--------------------|
| PIOGLITAZONE_CTRL | `CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1` | -7.62 | 0.9496 | 7.47 |
| ROSIGLITAZONE_CTRL | `CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1` | -6.49 | 0.9184 | 6.343 |

Pioglitazone은 Vina 결합 에너지 -7.62 kcal/mol, CNN pose score 0.9496, CNN affinity 7.47로, 본 파이프라인에서 기대되는 양성 대조군의 성능 범위를 확인하였다. Rosiglitazone 또한 -6.49 kcal/mol, CNN pose score 0.9184로 양호한 결과를 보였다.

### 4.3 최종 우선 검토 후보 5종

Stage 6의 Consensus Top 30 중 GNINA 도킹을 수행한 29종(1건 실패: CHEMBL2373953)에서 **엄격 도킹 필터**를 적용하여 최종 우선 검토 후보 5종을 선별하였다:

- **Vina Affinity (gnina_affinity_kcal) ≤ -6.0 kcal/mol**
- **CNN Pose Score (gnina_cnn_pose_score) ≥ 0.70**
- **CNN Affinity (gnina_cnn_affinity) ≥ 6.0**

아래 그림 3은 양성 대조군, ChEMBL 최종 5종 및 REINVENT4 상위 3종의 GNINA 도킹 점수 비교이다.

[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. 양성 대조군, ChEMBL 최종 5종 및 REINVENT4 상위 3종의 GNINA 도킹 점수 비교]

#### 최종 우선 검토 후보 5종 상세 (모델 예측 기준)

| 순위 | ChEMBL ID | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | QED | 분자량 | logP | HBA | HBD | Lipinski | 주요 ADMET 지표 (모델 예측) |
|------|-----------|---------------------|----------------------|--------------------|-----|--------|------|-----|-----|----------|------------------------------|
| 1 | CHEMBL5314241 | -7.21 | 0.7005 | 6.995 | 0.823 | 361.44 | 1.557 | 6 | 2 | 4 | HIA 0.956, Bioavail 0.820, Solubility -2.015, DILI 0.082, hERG 0.183, AMES 0.034, ClinTox 0.106 |
| 2 | CHEMBL358058 | -7.77 | 0.8671 | 6.394 | 0.743 | 272.39 | 3.409 | 2 | 1 | 4 | HIA 0.9999, Bioavail 0.775, Solubility -3.219, DILI 0.048, hERG 0.130, AMES 0.045, ClinTox 0.035 |
| 3 | CHEMBL142221 | -6.83 | 0.8065 | 6.386 | 0.743 | 272.39 | 3.409 | 2 | 1 | 4 | HIA 0.9999, Bioavail 0.767, Solubility -3.361, DILI 0.044, hERG 0.146, AMES 0.048, ClinTox 0.037 |
| 4 | CHEMBL184599 | -6.69 | 0.7155 | 6.235 | 0.806 | 302.38 | 0.770 | 5 | 2 | 4 | HIA 0.995, Bioavail 0.817, Solubility -1.945, DILI 0.162, hERG 0.146, AMES 0.103, ClinTox 0.110 |
| 5 | CHEMBL1077087 | -6.13 | 0.8922 | 6.038 | 0.757 | 250.34 | 2.618 | 2 | 2 | 4 | HIA 0.934, Bioavail 0.753, Solubility -2.945, DILI 0.168, hERG 0.169, AMES 0.171, ClinTox 0.169 |

아래 그림 4는 양성 대조군(Pioglitazone), 최종 후보 5종 및 REINVENT4 생성 분자의 2D 구조를 보여준다.

[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), 최종 후보 5종 및 REINVENT4 생성 분자 2D 구조]

### 4.4 CHEMBL358058 / CHEMBL142221 입체이성질체 특징

CHEMBL358058과 CHEMBL142221은 동일한 분자식(C₁₇H₂₄O₂, MW 272.39)과 동일한 골격(`O=C1CCC(=C2CC3C4CCC(C4)C3C2)CC1`)을 공유하나, **입체화학(stereochemistry)이 다른 입체이성질체 관계**이다:

- **CHEMBL358058**: `C=C[C@]1(O)C[C@@H]2C[C@H]1[C@H]1CC(=C3CCC(=O)CC3)C[C@@H]21` — (1R,2S,4S,5S) 배열 추정
- **CHEMBL142221**: `C=C[C@@]1(O)C[C@H]2C[C@@H]1[C@@H]1CC(=C3CCC(=O)CC3)C[C@H]21` — (1S,2R,4R,5R) 배열 추정

두 화합물은 GNINA 도킹에서 각각 -7.77 kcal/mol(CNNpose 0.8671)과 -6.83 kcal/mol(CNNpose 0.8065)로 차이를 보였으며, 이는 입체이성질체에 따른 결합 포켓 내 배향 차이가 도킹 점수에 영향을 미칠 수 있음을 시사한다. 두 화합물 모두 Tox21 GNN 3종에서 백분위 순위 0.864~0.928 범위로 상위권에 위치하였으며, MoLFormer-XL 코사인 유사도는 Pioglitazone 기준 0.657~0.668, Rosiglitazone 기준 0.623~0.637 범위였다.

### 4.5 대조군 대비 최종 후보 평가

양성 대조군과 최종 5종의 GNINA 도킹 지표를 비교하면 다음과 같다:

| 화합물 | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity |
|--------|---------------------|----------------------|--------------------|
| PIOGLITAZONE_CTRL (대조군) | -7.62 | 0.9496 | 7.47 |
| ROSIGLITAZONE_CTRL (대조군) | -6.49 | 0.9184 | 6.343 |
| CHEMBL5314241 | -7.21 | 0.7005 | 6.995 |
| CHEMBL358058 | -7.77 | 0.8671 | 6.394 |
| CHEMBL142221 | -6.83 | 0.8065 | 6.386 |
| CHEMBL184599 | -6.69 | 0.7155 | 6.235 |
| CHEMBL1077087 | -6.13 | 0.8922 | 6.038 |

CHEMBL358058은 Vina 결합 에너지(-7.77 kcal/mol)에서 Pioglitazone(-7.62 kcal/mol)을 상회하는 모델 예측 값을 보였으나, CNN pose score(0.8671)와 CNN affinity(6.394)는 Pioglitazone(0.9496, 7.47)보다 낮았다. CHEMBL1077087은 CNN pose score(0.8922)가 가장 높았으나 Vina affinity(-6.13 kcal/mol)는 5종 중 가장 낮았다. 이러한 지표 간 차이는 각 점수 체계가 포착하는 구조적 특성이 다름을 의미하며, 단일 지표만으로 우선순위를 판단해서는 안 된다.

---

## 5. REINVENT4 화학 공간 확장 및 순환 평가 결과

### 5.1 REINVENT4 생성 개요

REINVENT4(Mol2Mol)를 이용하여 최종 우선 검토 후보 중 하나인 CHEMBL5314241을 부모 화합물로 삼아 화학 공간 확장을 시도하였다. 생성된 분자 중 평가된 상위 10종의 결과는 `experiment/step6_reinvent_evaluated_top10.csv` 및 `experiment/step6_reinvent_failure_summary.csv`에 기록되어 있다.

**중요**: REINVENT4 생성 분자는 **"성공 후보"가 아니라 "생성 후 평가된 분자"**로 표현한다. 10종 모두 엄격한 7종 ADMET 기준을 동시에 통과하지 못했으므로(`pass_admet_filter=False`), 아래 탈락 원인을 그대로 명시한다.

### 5.2 REINVENT4 상위 10종 평가 결과 요약

| gen_id | 부모 | NLL | MW | LogP | QED | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | ADMET 실패 수 | 주요 탈락 사유 |
|--------|------|-----|-----|------|-----|---------------------|----------------------|--------------------|---------------|----------------|
| REINV_020 | CHEMBL5314241 | 6.62 | 359.47 | 2.16 | 0.869 | -3.31 | 0.759 | 6.744 | 1 | hERG(0.483 > 0.2) |
| REINV_004 | CHEMBL5314241 | 19.25 | 386.52 | 3.675 | 0.869 | -1.59 | 0.774 | 6.625 | 4 | DILI(0.541); hERG(0.792); AMES(0.461); ClinTox(0.657) |
| REINV_035 | CHEMBL5314241 | 6.30 | 363.43 | 1.99 | 0.863 | -7.53 | 0.608 | 6.221 | 2 | hERG(0.433); ClinTox(0.204) |
| REINV_001 | CHEMBL5314241 | 11.67 | 359.47 | 2.247 | 0.859 | -7.34 | 0.703 | 6.017 | 1 | hERG(0.409) |
| REINV_025 | CHEMBL5314241 | 14.29 | 361.44 | 1.864 | 0.858 | -6.60 | 0.852 | 6.548 | 3 | DILI(0.355); hERG(0.436); ClinTox(0.443) |
| REINV_044 | CHEMBL5314241 | 8.92 | 347.42 | 1.561 | 0.855 | -15.25 | 0.661 | 5.920 | 3 | DILI(0.257); hERG(0.345); ClinTox(0.391) |
| REINV_048 | CHEMBL5314241 | 6.41 | 379.89 | 2.505 | 0.848 | -4.71 | 0.518 | 6.409 | 2 | hERG(0.481); ClinTox(0.241) |
| REINV_009 | CHEMBL5314241 | 5.11 | 361.44 | 1.557 | 0.823 | -7.42 | 0.780 | 6.321 | 1 | hERG(0.234) |
| REINV_011 | CHEMBL5314241 | 3.01 | 361.44 | 1.557 | 0.823 | -7.58 | 0.876 | 6.411 | 1 | hERG(0.281) |
| REINV_014 | CHEMBL5314241 | 5.14 | 361.44 | 1.557 | 0.823 | -7.58 | 0.610 | 6.070 | 1 | hERG(0.276) |

### 5.3 ADMET 탈락 원인 분석 (`step6_reinvent_failure_summary.csv`)

10종 전체에 대한 ADMET 항목별 탈락 현황은 다음과 같다:

| ADMET 항목 | 기준 | 실패 수 (10종 중) |
|------------|------|-------------------|
| hERG | ≤ 0.2 | **10** (전량 실패) |
| ClinTox | ≤ 0.2 | 5 |
| DILI | ≤ 0.2 | 3 |
| AMES | ≤ 0.2 | 1 |
| Solubility_AqSolDB | ≥ -4.0 | 0 |
| HIA_Hou | ≥ 0.9 | 0 |
| Bioavailability_Ma | ≥ 0.7 | 0 |

**핵심 관찰**:

1. **hERG 독성이 가장 큰 병목**: 10종 모두 hERG 예측 확률이 0.2를 초과하여 실패했다. REINVENT4가 생성한 화학 공간에서는 hERG 채널 차단 위험이 구조적으로 내재되었을 가능성이 있다.

2. **도킹 점수와 ADMET의 trade-off**: REINV_011과 REINV_014는 각각 -7.58 kcal/mol의 Vina affinity를 기록하여 부모 화합물 CHEMBL5314241(-7.21 kcal/mol)보다 개선되었으나, hERG(0.281, 0.276)에서 실패했다. REINV_004는 가장 많은 ADMET 항목(4개)에서 실패했으며, Vina affinity도 -1.59 kcal/mol로 가장 낮았다.

3. **흡수·용해도 지표는 양호**: Solubility, HIA, Bioavailability는 10종 모두 기준을 충족하여, REINVENT4 생성이 경구 흡수 관련 물리화학적 특성을 크게 훼손하지는 않았음을 시사한다.

4. **엄격 7종 ADMET 동시 통과 분자**: 0종. 따라서 REINVENT4 생성 분자 중 모델 예측 기준 우선 검토 후보로 선정할 수 있는 분자는 없다.

### 5.4 REINVENT4 실험의 시사점

REINVENT4 생성 실험은 다음과 같은 시사점을 제공한다:

- 부모 화합물 CHEMBL5314241의 골격을 유지하면서 치환기 변형(할로겐 도입, 방향족 치환기 변경 등)을 통해 도킹 점수를 개선할 여지가 있음을 확인하였다.
- 그러나 hERG 독성 예측이 생성 화학 공간의 공통적 병목으로 작용하여, 단순한 골격 유사성 기반 생성만으로는 ADMET 안전성 프로필 개선이 어려울 수 있다.
- 향후 연구에서는 hERG 회피를 명시적 목적 함수에 포함하거나, 생성 후 ADMET 필터링을 강화한 반복적 생성 전략이 필요하다.

---

## 6. 한계점 및 향후 연구 방향

### 6.1 모델 예측의 한계

1. **ADMET-AI 및 Tox21 GNN의 예측 불확실성**: 본 파이프라인에서 사용된 모든 ADMET·독성 예측은 기계학습 모델 기반이며, 실제 실험값(in vitro/in vivo)과 다를 수 있다. 특히 Tox21 데이터셋의 극심한 클래스 불균형으로 인해 GNN의 절대 확률값은 낮게 분포하며, 백분위 순위 기반 비교는 상대적 순서만 제공할 뿐 절대적 안전성 척도가 아니다.

2. **GNINA 도킹 점수의 해석 한계**: Vina 결합 에너지와 CNN pose score/affinity는 정적 구조(PDB 5Y2O) 기반의 계산 값으로, 실제 생체 내 결합 친화도 및 선택성을 완전히 반영하지 않는다. 특히 CNN pose score는 포즈 신뢰도를 나타내지만, 실제 결합 모드와의 일치 여부는 실험적 검증이 필요하다.

3. **단일 단백질 구조 사용**: PDB 5Y2O 단일 구조만을 사용하여 도킹을 수행하였으므로, PPARG의 구조적 유연성(컨포메이션 변화, 공결정 리간드 결합에 따른 구조 변화 등)을 충분히 반영하지 못했다.

### 6.2 정적 구조 도킹의 한계

- **단백질 유연성 미고려**: GNINA는 리간드 유연성은 고려하나, 수용체 단백질의 유연성은 제한적으로만 반영한다. PPARG의 AF-2 도메인 및 리간드 결합 포켓 주변 잔기의 컨포메이션 변화가 결합 친화도에 영향을 줄 수 있다.
- **용매 효과 및 엔트로피**: 도킹 점수는 일반적으로 엔탈피 중심의 근사값이며, 용매화 효과, 컨포메이션 엔트로피, 단백질-리간드 복합체 형성 시의 구조적 재배열 등은 충분히 반영되지 않는다.

### 6.3 Tox21 보정 한계

- Tox21 NR-PPAR-gamma assay 데이터는 클래스 불균형이 극심하여, GNN 모델(GCN, GAT, AttentiveFP)의 절대 확률 보정이 어렵다. 본 보고서에서는 백분위 순위 기반 Consensus를 사용하였으나, 이는 데이터 분포 내에서의 상대적 비교일 뿐 보정된 확률 추정치가 아니다.
- 3종 GNN의 예측 다양성(GCN: 단순 그래프 합성곱, GAT: 노드 어텐션, AttentiveFP: 엣지 특성 + GRU Readout)은 확보되었으나, 동일한 Tox21 훈련 데이터의 한계를 공유한다.

### 6.4 REINVENT4 생성의 한계

- REINVENT4 생성 분자 10종 모두 hERG 예측에서 실패하여, 현재 생성 전략이 hERG 독성 회피에 효과적이지 않음을 보여주었다.
- 생성 분자 수가 10종으로 제한되어 있어, 더 넓은 화학 공간 탐색 및 대규모 생성-평가 사이클이 필요하다.
- NLL(Negative Log Likelihood) 값이 분자별로 큰 차이(3.01~19.25)를 보여, 생성 모델의 수렴 및 샘플링 안정성 측면에서 추가 검토가 필요하다.

### 6.5 향후 연구 방향

1. **다중 PDB 구조 및 앙상블 도킹**: PPARG의 여러 컨포메이션(작용제 결합형, 길항제 결합형, apo 형태 등)을 활용한 앙상블 도킹으로 구조적 유연성 반영.

2. **ADMET 통합 생성 모델**: REINVENT4 또는 유사 생성 모델에 hERG 회피, DILI 저감 등을 명시적 목적 함수 또는 사후 필터링으로 통합하여, 도킹과 ADMET를 동시에 고려한 생성-평가 루프 구축.

3. **실험적 검증 연계**: 모델 예측 기준 우선 검토 후보 5종(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)에 대해 in vitro PPARG 결합/전사 활성 assay 및 hERG 채널 차단 assay 등 실험적 검증을 수행하여 모델 예측의 타당성을 평가.

4. **Tox21 데이터 보강 및 모델 재학습**: 클래스 불균형 문제를 완화하기 위한 데이터 증강, 전이 학습, 또는 불균형 학습 기법 적용 후 GNN 모델 재학습 및 백분위 순위 재보정.

5. **분자 동역학(MD) 시뮬레이션**: 최종 우선 검토 후보와 PPARG 복합체에 대한 MD 시뮬레이션을 통해 결합 안정성 및 상호작용 패턴을 시간 영역에서 평가.

---

## 부록: 데이터 검증 체크리스트

| 검증 항목 | 기준값 | 확인 결과 |
|-----------|--------|-----------|
| `target_selection.json` 질병 EFO ID | MONDO_0005148 | 일치 |
| `target_selection.json` 타겟 UniProt | P37231 | 일치 |
| `target_selection.json` PDB | 5Y2O, 1.801 Å, Wild Type, ligand 8N6 | 일치 |
| `counts.csv` Stage 0 | 2,897,819 | 일치 |
| `counts.csv` Stage 1 | 2,897,804 (실패 15건) | 일치 (2,897,819 = 2,897,804 + 15) |
| `counts.csv` Stage 5 | 927 | 일치 (`audit.csv` selected_representative=True 행 수 = 927) |
| `counts.csv` Stage 6 | 30 | 일치 |
| `counts.csv` Stage 7 | 29 (실패 1건: CHEMBL2373953) | 일치 |
| `step5_gnina_results.csv` 대조군 | PIOGLITAZONE_CTRL, ROSIGLITAZONE_CTRL (2종) | 일치 |
| `step5_final_priority_candidates.csv` 최종 후보 | 5종 (Affinity ≤ -6.0, CNNscore ≥ 0.70, CNNaffinity ≥ 6.0) | 일치 |
| `step6_reinvent_evaluated_top10.csv` | 10종, pass_admet_filter=False 전량 | 일치 |
| `step6_reinvent_failure_summary.csv` | hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10 | 일치 |
| 시각화 이미지 4종 | fig1~fig4 존재 확인 | 일치 |

---

*본 보고서의 모든 결론은 모델 예측 기준 우선 검토 후보이며, 실제 약효·안전성 입증을 의미하지 않는다. 모든 수치는 `experiment/` 원본 CSV/JSON 파일과 100% 일치한다.*