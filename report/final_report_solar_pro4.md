# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

본 프로젝트는 제2형 당뇨병(Type 2 Diabetes Mellitus, MONDO_0005148) [1]의 핵수용체 표적인 PPARG(Peroxisome proliferator-activated receptor gamma, P37231) [2]를 대상으로, 계산 자원 제약 하에서 4종 딥러닝 아키텍처 7개 모델을 활용한 다단계 가상 스크리닝 파이프라인을 구축하고 신규 저분자 후보를 도출하였다. ChEMBL 데이터베이스(2023년판) [4]에서 ADMET-AI 플랫폼 [5]으로 예측한 2,897,819종의 원시 예측값에서 출발하여, Lipinski 규칙·물리화학적 필터·저독성 조건을 단계적으로 적용한 결과 Bemis-Murcko 골격 대표 분자 927종으로 축소하였다. 이 927종에 대해 Tox21 GNN 3종(GCN, GAT, AttentiveFP)과 IBM MoLFormer-XL의 4개 모델 백분위 순위를 기반으로 Consensus 선별을 수행하여 상위 30종을 GNINA 도킹 [8] 대상으로 선정하였다.

PDB 5Y2O(Homo sapiens PPARG 리간드 결합 도메인, 1.801 Å 분해능, X-선 회절법) [3]를 주 도킹 구조로 사용하고, PDB 2XKW(2.02 Å)를 교차 검증 구조로 활용하였다. 양성 대조군으로 Pioglitazone과 Rosiglitazone을 포함하여 총 32종(후보 30종 + 대조군 2종)을 도킹한 결과, 후보 30종 중 29종이 정상 완료되었고 1종(CHEMBL2373953)은 RDKit 3D 컨포머 임베딩 단계에서 실패하였다. 대조군 2종은 모두 정상 완료되었다. 최종 3중 도킹 필터(Vina Affinity ≤ -6.0 kcal/mol, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0)를 통과한 5종(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)을 우선 검토 후보로 선정하였으며, 이 중 CHEMBL358058과 CHEMBL142221은 거울상 입체이성질체 쌍이다. 2XKW 교차 도킹에서도 5종 모두 정상 완료되었다.

REINVENT4 [9]를 이용한 화학 공간 확장에서는 1차 탐색(3종 Seed, 49종 생성, QED 상위 10종 평가)에서 생성 분자 10종 전원이 hERG 확률 0.2 초과로 탈락하였고, 도킹 범위는 -7.58~+15.25 kcal/mol로 넓은 분포를 보였다. 2차 확장에서는 5종 전체 Seed로 Mol2Mol 유사도 샘플링을 184종까지 확장한 후 ADMET-AI 전수 스크리닝을 선적용하여 60/184(32.6%)를 확보하였고, 상위 10종을 풀 파이프라인(ADMET + Tox21 GNN 3종 + MoLFormer-XL + GNINA 도킹)으로 순환 검증하였다. 본 보고서의 모든 결론은 모델 예측값에 기반한 우선 검토 후보 수준이며, 실험적 검증은 향후 과제로 남는다.

## 2. 질병, 표적 단백질 및 3D 구조 선정 근거

### 2.1. Open Targets 기반 GCK 대 PPARG 비교 및 ADMET 개선 명분

제2형 당뇨병은 인슐린 저항성과 상대적 인슐린 결핍을 특징으로 하는 대사 질환이다. Open Targets Platform [1]에서 제2형 당뇨병(MONDO_0005148)과 연관된 표적을 검토한 결과, GCK(glucokinase)와 PPARG가 모두 높은 종합 연관 점수를 보였다. 그러나 GCK는 승인된 양성 대조군 약물이 상대적으로 적고 ChEMBL 내 활성 데이터셋 규모가 PPARG보다 작아, 가상 스크리닝 파이프라인의 검증과 신규 scaffold 발굴에 불리하다고 판단하여 PPARG를 최종 표적으로 선정하였다. PPARG의 Open Targets 종합 연관 점수는 0.861이며, GCK는 0.868이다. 이 수치는 여러 근거 유형을 통합한 종합 연관 점수(overall association score)로, 특정 근거 유형의 신뢰도를 단독으로 의미하지 않는다 [1].

PPARG는 핵수용체 슈퍼패밀리에 속하는 전사 인자로, 인슐린 감수성 조절에 핵심적인 역할을 한다 [2]. 기존 PPARG 작용제인 Pioglitazone과 Rosiglitazone은 임상에서 널리 사용되었으나, 체액 저류·심혈관 위험·체중 증가 등의 부작용과 함께 hERG 채널 저해 및 간독성 우려가 보고되어 있다. 따라서 본 프로젝트의 명분은 PPARG 작용 활성을 유지하면서도 ADMET 안전성 프로필(hERG, DILI, AMES, ClinTox)이 개선된 신규 scaffold를 발굴하는 데 있다. 표 1에 두 표적의 비교 정보를 정리하였다.

[TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교 (출처: experiment/target_selection.json, Open Targets Platform [1], UniProt [2])]
| 비교 항목 | PPARG (선정) | GCK (비교) |
|---|---|---|
| 유전자 기호 | PPARG | GCK |
| Ensembl ID | ENSG00000132170 | ENSG00000106633 |
| UniProt ID | P37231 | — |
| Open Targets 종합 연관 점수 | 0.861 | 0.868 |
| 질병 식별자 (MONDO ID) | MONDO_0005148 | MONDO_0005148 |
| 선정 사유 | 승인된 양성 대조군 다수, ChEMBL 활성 데이터셋 풍부, ADMET 개선 여지 큼 | 승인 약물 적음, ChEMBL 데이터셋 규모 작음 |

PPARG의 UniProt 등록 정보는 P37231이며, 핵수용체 전사 인자로서의 기능과 인슐린 감수성 조절 역할이 기술되어 있다 [2]. 본 프로젝트에서 목표로 하는 작용제(agonist) 방향은 인슐린 감수성 개선이며, 기존 약물과 차별화된 scaffold에서 ADMET 안전성을 개선하는 것을 전제로 한다.

### 2.2. PDB 5Y2O 주 도킹 구조와 PDB 2XKW 교차 검증 구조 선정 근거 및 강체 한계

PPARG 리간드 결합 도메인(LBD)의 3차원 구조로는 PDB 5Y2O를 주 도킹 구조로 선정하였다. 5Y2O는 Homo sapiens 유래 야생형 PPARG LBD에 Pioglitazone 유사체(8N6, (S)-Pioglitazone)가 결합된 복합체 구조로, X-선 회절법 1.801 Å 분해능을 가지며 돌연변이가 없는 야생형이다 [3]. 분해능이 높고 야생형이라는 점은 도킹 예측의 구조적 신뢰도를 높이는 요소이다. 리간드 결합 포켓 중심은 사슬 A 기준으로 x = -48.350, y = -2.169, z = 78.208로 설정하였다.

교차 검증용 구조로는 PDB 2XKW를 사용하였다. 2XKW 역시 Homo sapiens PPARG LBD에 Pioglitazone이 결합된 복합체이며, 분해능 2.02 Å의 X-선 회절 구조이다 [3]. 5Y2O와 2XKW는 동일한 표적·종·리간드 계열을 공유하면서도 결정학적 조건과 분해능이 달라, 주 도킹 결과의 강건성(robustness)을 평가하는 교차 검증 수단으로 적합하다. 다만 두 구조 모두 강체(rigid) 수용체로 취급하였으므로, 결합 시 유도 적합(induced fit)이나 수용체 유연성 효과는 반영되지 않았다는 한계가 있다. 이 한계는 6.2절에서 다시 논의한다.

## 3. Virtual Screening 파이프라인 및 모델 선정 근거

### 3.1. 계산 자원 제약과 4종 아키텍처 7개 모델 사양

본 프로젝트는 제한된 계산 자원 환경에서 운영되었으므로, 단일 모델에 의존하기보다 상호 보완적인 4종 아키텍처 7개 모델을 조합하여 다중 모델 Consensus 접근법을 채택하였다. 표 2에 각 모델의 사양과 파이프라인 내 역할을 정리하였다. 모든 모델의 원시 점수(raw score)는 척도가 서로 다르므로 절대 합산하지 않았으며, 백분위 순위 기반 Consensus로 통합하였다.

[TABLE_TITLE: 표 2. Virtual Screening 파이프라인 구성 모델 사양 및 선정 근거 (출처: scripts/step3_filter_admet_scaffold.py, scripts/step4a_tox21_gnn_pparg.py, scripts/step4b_molformer_pparg.py, scripts/step5b_run_gnina_gpu.py, scripts/step6d_reinvent_expanded_admet_gnina.py)]
| 모델 구분 | 아키텍처 | 출력 유형 | 파이프라인 역할 | 선정 근거 |
|---|---|---|---|---|
| ADMET-AI | MLP 기반 예측 | DILI, hERG, AMES, ClinTox, HIA, 용해도 등 확률 | Stage 1~4 필터링 | 대규모 라이브러리 사전 스크리닝용, 추론 속도 우수 [5] |
| Tox21 GNN-GCN | 그래프 합성곱 네트워크 | NR-PPAR-gamma 활성 확률 | Stage 5 Consensus 구성 | 분자 그래프 구조 반영, PPAR-gamma 표적 활성 예측 [6] |
| Tox21 GNN-GAT | 그래프 주의 네트워크 | NR-PPAR-gamma 활성 확률 | Stage 5 Consensus 구성 | 주의 메커니즘으로 중요 부분구조 가중 [6] |
| Tox21 GNN-AttentiveFP | 주의 기반 지문 FP | NR-PPAR-gamma 활성 확률 | Stage 5 Consensus 구성 | 분자 지문 수준 주의 가중치 반영 [6] |
| IBM MoLFormer-XL | 트랜스포머 기반 화학 언어 모델 | Pioglitazone·Rosiglitazone 대비 코사인 유사도 | Stage 5 Consensus 구성 | 대규모 사전 학습 화학 표현, 대조군 유사도 평가 [7] |
| GNINA v1.3.3 | CNN 기반 분자 도킹 | Vina Affinity, CNN Pose Score, CNN Affinity | Stage 7 3D 도킹 검증 | 딥러닝 점수 함수 포함 도킹, GPU 가속 [8] |
| REINVENT4 | 시퀀스 기반 생성 사전학습 모델 + Mol2Mol 샘플링 | 신규 분자 구조 생성 | Stage 8 화학 공간 확장 | 조건부 분자 생성, Seed 기반 유사도 샘플링 [9] |

ADMET-AI [5]는 대규모 화학 라이브러리에 대한 ADMET 속성 예측을 빠르게 수행할 수 있어 Stage 1부터 Stage 4까지의 필터링에 적합하다. Tox21 GNN 3종 [6]은 분자 그래프 구조를 직접 입력으로 받아 NR-PPAR-gamma 활성 확률을 예측하므로, 표적 활성 측면에서 보완적 정보를 제공한다. IBM MoLFormer-XL [7]은 대규모 화학 언어 모델로 사전 학습된 임베딩을 통해 대조 약물과의 구조적 유사도를 코사인 유사도로 평가할 수 있다. GNINA [8]은 CNN 기반 점수 함수를 포함한 도킹 도구로, GPU 가속을 통해 30종 규모의 도킹을 실용적 시간 내에 수행할 수 있다. REINVENT4 [9]는 조건부 분자 생성이 가능한 시퀀스 기반 생성 사전학습 모델로, Seed 분자 기반 Mol2Mol 샘플링을 통해 화학 공간을 확장하는 데 사용하였다.

### 3.2. 단계별 후보 수 변화 및 실패 기록

파이프라인의 단계별 후보 수 변화는 그림 1에, 단계별 통과율과 실패 기록은 표 3에 정리하였다. ChEMBL 데이터베이스(2023년판) [4]에서 ADMET-AI로 예측한 2,897,819종의 원시 예측값에서 출발하여, 상태(status)가 'ok'인 2,897,804종을 Stage 1 유효 집합으로 삼았다. 실패한 15종은 원본 SMILES 자체가 RDKit에서 파싱되지 않은 invalid_smiles 상태로서, 전량 Stage 1에서 제외되었다. 이 중 일부는 원본 SMILES 자체도 파싱 불가능한 것으로 재확인되었다.

[TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약 (출처: experiment/counts.csv, experiment/audit.csv, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv)]
| 단계 | 설명 | 후보 수 | 통과율(직전 단계 대비) | 주요 실패 유형 |
|---|---|---|---|---|
| Stage 0 | ChEMBL ADMET-AI 원시 예측 | 2,897,819 | — | — |
| Stage 1 | 유효 ADMET-AI(status=ok) | 2,897,804 | 99.9995% | invalid_smiles 15건(RDKit 파싱 불가) |
| Stage 2 | Ro5 + MW + QED | 1,150,333 | 39.7% | Lipinski 규칙 미충족, MW 범위 이탈, QED 미달 |
| Stage 3 | 경구 흡수·용해도 | 532,797 | 46.3% | HIA_Hou < 0.9, Bioavailability_Ma < 0.7, Solubility_AqSolDB < -4.0 |
| Stage 4 | 저독성(DILI/hERG/AMES/ClinTox) | 1,720 | 0.32% | DILI > 0.2, hERG > 0.2, AMES > 0.2, ClinTox > 0.2 |
| Stage 5 | Bemis-Murcko 골격 대표 | 927 | — | Scaffold당 QED 상위 2종 선정(747개 고유 골격) |
| Stage 6 | Multi-Model Consensus Top 30 | 30 | — | 4개 모델 백분위 순위 기반 Consensus 선별 |
| Stage 7 | GNINA GPU 도킹 완료(5Y2O) | 29 | 96.7%(30종 중) | 1건 embed_failed(RDKit 3D 컨포머 임베딩 실패) |

Stage 4의 저독성 필터(DILI ≤ 0.2, hERG ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2)를 통과한 1,720종은 Stage 3 대비 0.32%에 불과하여, ADMET 안전성 조건이 파이프라인에서 가장 강력한 축소 요인임을 보여준다. Stage 5에서는 1,720종을 Bemis-Murcko 골격으로 군집화하고 각 골격에서 QED 기준 상위 2종을 대표 분자로 선정하여 927종(747개 고유 골격)으로 축소하였다. 이는 scaffold 다양성 유지와 계산 비용 절감 사이의 절충이다.

Stage 7 GNINA 도킹에서는 30종 중 29종이 정상 완료되었고, 1종 CHEMBL2373953은 도킹 자체 실패가 아니라 도킹 전 RDKit 3D 컨포머 임베딩 단계에서 embed_failed가 발생하였다. 이는 분자의 2D 구조를 3D 컨포머로 변환하는 과정에서 RDKit이 유효한 컨포머를 생성하지 못한 사례로, GNINA의 포즈 탐색 알고리즘과는 무관한 전처리 실패이다. 또한 도킹 완료 29종 중 10종에서 Vina Affinity가 0보다 큰 입체 충돌(steric clash) 사례가 관찰되었으나, 이는 도킹 점수 함수의 특성상 포켓 내 심각한 충돌이 있는 포즈에서 나타나는 현상으로, 최종 3중 필터에서 자연스럽게 배제되었다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL ADMET-AI 원시 예측 2,897,819종에서 시작하여 Stage 1~7을 거쳐 GNINA 도킹 완료 29종까지의 단계별 축소 funnel. Stage 4 저독성 필터에서 가장 큰 축소가 발생하며, Stage 5에서 Bemis-Murcko 골격 대표 선정으로 927종으로 정리된다.]

그림 1의 funnel은 파이프라인 각 단계의 축소 규모를 직관적으로 보여준다. Stage 0에서 Stage 1로의 감소는 미미하나(15건 제외), Stage 2에서 물리화학적 필터로 약 60%가 제거되고, Stage 3에서 흡수·용해도 조건으로 추가 축소된다. Stage 4의 저독성 필터는 1,720종만을 남겨 가장 극적인 축소를 일으키며, 이는 hERG·DILI·AMES·ClinTox 동시 충족이 얼마나 제한적인 조건인지를 정량적으로 보여준다. Stage 5의 골격 대표 선정은 1,720종을 927종으로 줄이면서도 scaffold 다양성을 보존하는 역할을 한다.

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

### 4.1. 927개 골격 대표 백분위 순위 기반 Consensus 규칙

927종의 골격 대표 분자에 대해 Tox21 GNN 3종(GCN, GAT, AttentiveFP)과 IBM MoLFormer-XL의 4개 모델 점수를 모델별 백분위 순위(0~1, 높을수록 우수)로 환산하였다. 상위 30% 기준을 pct_rank ≥ 0.70으로 설정하고, 4개 모델 모두 상위 30%에 진입한 종은 7종, 3개 이상 진입한 종은 168종이었다. Consensus 선별 규칙은 models_in_top30pct(4개 모두 진입 시 4, 3개 진입 시 3)의 내림차순, min_pct_rank 내림차순, median_pct_rank 내림차순, chembl_id 오름차순 순으로 정렬하여 상위 30종을 선정하는 방식이다. 중요한 점은 상위 30종 모두가 4개 모델 전부 상위 30%인 것은 아니며, 3개 모델 이상 상위 30%인 종들 중에서 min_pct_rank와 median_pct_rank가 높은 종을 우선 선정한 결과이다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927종 골격 대표에 대한 4개 모델(Tox21 GCN, GAT, AttentiveFP, MoLFormer-XL) 백분위 순위 분포와 Consensus 선별 결과. 4개 모델 모두 상위 30%(pct_rank ≥ 0.70)에 진입한 7종과 3개 이상 진입한 168종의 분포, 그리고 최종 선정된 상위 30종의 min_pct_rank·median_pct_rank 기반 정렬 결과를 보여준다.]

그림 2는 4개 모델 간 예측 일치도를 시각화한다. 4개 모델 모두 상위 30%에 진입한 7종은 모델 간 합의가 가장 강한 종들이며, 이 종들은 도킹 검증에서 대체로 우수한 성능을 보였다. 반면 3개 모델만 상위 30%에 진입한 종들 중에서도 median_pct_rank가 높은 경우 최종 30종에 포함될 수 있었다. 이는 단일 모델 점수의 절대적 크기보다 모델 간 상대적 일치도를 중시하는 접근법으로, 특정 모델의 편향(bias)을 완화하는 효과가 있다. 다만 백분위 순위 기반 접근법은 모델별 점수 분포의 형태 차이에 민감할 수 있으며, 4개 모델 모두 유사한 실패 모드를 공유할 경우 Consensus가 과도하게 낙관적인 결과를 낳을 수 있다는 한계가 있다.

### 4.2. 양성 대조군 검증, 입체 충돌 제외, 5Y2O·2XKW 비교

양성 대조군으로 Pioglitazone과 Rosiglitazone을 포함하여 총 32종(후보 30종 + 대조군 2종)을 GNINA로 5Y2O에 도킹하였다. 도킹 결과 후보 30종 중 29종이 정상 완료되었고, 1종 CHEMBL2373953은 RDKit 3D 컨포머 임베딩 실패(embed_failed)로 도킹 단계에 도달하지 못하였다. 대조군 2종은 모두 정상 완료되었다. 도킹 완료 29종 중 10종에서 Vina Affinity가 0보다 큰 입체 충돌 사례가 발생하였으며, 이는 포켓 내 심각한 공간 충돌이 있는 포즈에서 나타나는 현상이다. 최종 3중 도킹 필터는 Vina Affinity ≤ -6.0 kcal/mol, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0의 세 조건을 모두 충족하는 기준으로, 이 필터를 통과한 종은 5종이었다. 단계별 통과 건수는 Vina Affinity ≤ -6.0이 13종, 여기에 CNN Pose Score ≥ 0.70을 추가하면 11종, 마지막으로 CNN Affinity ≥ 6.0을 모두 충족하면 5종으로 축소된다.

표 4에 양성 대조군 2종과 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 결과와 핵심 ADMET 지표를 정리하였다. 2XKW 교차 도킹에서도 5종 모두 정상 완료되었다.

[TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교 (출처: experiment/step5_final_priority_candidates.csv, experiment/step5_cross_docking_2xkw.csv, experiment/step5_gnina_results.csv)]
| ID | 5Y2O / 2XKW Aff | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG |
|---|---|---|---|---|---|
| Pioglitazone(대조) | -7.62 / -7.69 | 0.9496 | 7.470 | — | — |
| Rosiglitazone(대조) | -6.49 / -7.03 | 0.9184 | 6.343 | — | — |
| CHEMBL5314241 | -7.21 / -5.24 | 0.7005 | 6.995 | 0.823 | 0.082 / 0.183 |
| CHEMBL358058 | -7.77 / -6.73 | 0.8671 | 6.394 | 0.743 | 0.048 / 0.130 |
| CHEMBL142221 | -6.83 / -7.95 | 0.8065 | 6.386 | 0.743 | 0.044 / 0.146 |
| CHEMBL184599 | -6.69 / -6.75 | 0.7155 | 6.235 | 0.806 | 0.162 / 0.146 |
| CHEMBL1077087 | -6.13 / -6.51 | 0.8922 | 6.038 | 0.757 | 0.168 / 0.169 |

표 4에서 Pioglitazone은 5Y2O에서 -7.62 kcal/mol, 2XKW에서 -7.69 kcal/mol로 두 구조에서 일관된 강한 친화도를 보였으며, CNN Pose Score 0.9496, CNN Affinity 7.470으로 모든 도킹 지표에서 가장 우수하였다. 이는 5Y2O와 2XKW가 모두 Pioglitazone 결합 구조로 해결된 점을 반영한다. Rosiglitazone은 5Y2O -6.49 kcal/mol, 2XKW -7.03 kcal/mol로 Pioglitazone보다 다소 낮았으나 여전히 안정적인 결합 친화도를 보였다.

최종 5종 후보 중 CHEMBL358058은 5Y2O에서 -7.77 kcal/mol로 Pioglitazone(-7.62)보다 오히려 높은 Vina Affinity를 기록하였으며, CNN Pose Score 0.8671, CNN Affinity 6.394로 모든 도킹 지표에서 대조군에 근접한 성능을 보였다. CHEMBL142221은 5Y2O -6.83 kcal/mol, 2XKW -7.95 kcal/mol로 2XKW에서 오히려 더 강한 친화도를 보여 구조 간 일관성이 주목할 만하다. CHEMBL5314241은 5Y2O -7.21 kcal/mol로 양호하였으나 2XKW에서는 -5.24 kcal/mol로 약화되어, 두 구조 간 친화도 차이가 가장 큰 후보이다. CHEMBL184599와 CHEMBL1077087은 5Y2O에서 각각 -6.69, -6.13 kcal/mol로 3중 필터 경계선 근처의 친화도를 보였으며, CNN Affinity도 6.235, 6.038로 필터 기준(6.0)에 근접한다.

[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. (a) 5Y2O 주 도킹에서 양성 대조군과 최종 5종 후보의 Vina Affinity 및 CNN Pose Score 비교, (b) 2XKW 교차 도킹에서 동일 후보군의 친화도 변화와 5Y2O 대비 차이. Pioglitazone은 두 구조에서 가장 일관된 강한 친화도를 보이며, CHEMBL358058은 5Y2O에서 Pioglitazone을 상회하는 Vina Affinity를 기록한다.]

그림 3의 (a)는 5Y2O 도킹에서 대조군과 후보 5종의 Vina Affinity와 CNN Pose Score를 나란히 비교한다. CHEMBL358058의 Vina Affinity -7.77 kcal/mol은 Pioglitazone의 -7.62 kcal/mol을 상회하며, CNN Pose Score 0.8671도 Rosiglitazone의 0.9184에 근접한 수준이다. (b)는 2XKW 교차 도킹 결과를 5Y2O와 비교한 것으로, CHEMBL142221이 2XKW에서 -7.95 kcal/mol로 5Y2O(-6.83)보다 오히려 강한 친화도를 보인 점이 특징적이다. 반면 CHEMBL5314241은 2XKW에서 -5.24 kcal/mol로 5Y2O(-7.21) 대비 큰 폭의 친화도 감소를 보여, 이 후보의 결합 모드가 수용체 구조 미세 차이에 민감할 가능성을 시사한다. 이러한 구조 간 차이는 강체 도킹의 한계와 관련하여 6.2절에서 논의한다.

### 4.3. 최종 5종 후보별 구조·장점·주의점 해설

최종 3중 도킹 필터를 통과한 5종 후보에 대해 구조와 장점, 주의점을 후보별로 서술한다. 모든 후보는 모델 예측 기준 우선 검토 후보이며, 실험적 활성·안전성 검증은 이루어지지 않았다.

- **CHEMBL5314241**: 메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산 골격으로, QED 0.823으로 5종 중 가장 높은 약물 유사성을 보인다. 5Y2O 도킹에서 Vina Affinity -7.21 kcal/mol, CNN Pose Score 0.7005, CNN Affinity 6.995로 3중 필터를 충족하였다. ADMET 측면에서 DILI 0.082, hERG 0.183으로 안전성 임계치(0.2) 이내이나 hERG가 경계에 가깝다. MoLFormer-XL 코사인 유사도는 Pioglitazone 대비 0.642, Rosiglitazone 대비 0.670이다. 주의점으로는 hERG 확률이 0.183으로 안전 마진(safety margin)이 크지 않으며, 2XKW 교차 도킹에서 친화도가 -5.24 kcal/mol로 약화되어 수용체 구조 민감성이 의심된다. 수용해도(Solubility_AqSolDB -2.02)는 5종 중 가장 양호한 편이다.

- **CHEMBL358058**: 시클로헥센 고리계와 하이드록시기를 포함하는 골격으로, 5Y2O Vina Affinity -7.77 kcal/mol로 Pioglitazone(-7.62)을 상회하는 가장 강한 도킹 친화도를 기록하였다. CNN Pose Score 0.8671, CNN Affinity 6.394로 모든 도킹 지표가 우수하다. ADMET 측면에서 DILI 0.048, hERG 0.130으로 안전성 프로필이 5종 중 가장 양호하다. QED는 0.743이다. CHEMBL142221과 거울상 입체이성질체 관계이며, 실험적 광학회전 데이터 없이 2D 구조만으로는 (+)/(-) 표기를 부여하지 않는다. 주의점으로는 LogP 3.41로 소수성이 다소 높아 경구 생체이용률에는 유리하나 대사 안정성 측면에서 모니터링이 필요하며, 수용해도(Solubility_AqSolDB -3.22)는 중간 수준이다.

- **CHEMBL142221**: CHEMBL358058과 거울상 입체이성질체 쌍으로, 2D 구조는 동일하나 3D 입체 배치가 반대이다. 5Y2O Vina Affinity -6.83 kcal/mol, CNN Pose Score 0.8065, CNN Affinity 6.386으로 3중 필터를 충족하였다. 2XKW 교차 도킹에서는 -7.95 kcal/mol로 5Y2O보다 오히려 강한 친화도를 보여, 두 구조 간 친화도 경향이 CHEMBL358058과 반대 방향이다. 이는 입체이성질체에 따른 수용체 결합 모드 차이를 시사하나, 강체 도킹만으로는 입체화학적 효과를 확정적으로 해석할 수 없다. ADMET 프로필은 DILI 0.044, hERG 0.146으로 CHEMBL358058과 유사하다. 주의점으로는 두 거울상 이성질체 간 도킹 친화도 차이가 수용체 유연성이나 물 분자 매개 상호작용의 차이에서 비롯될 수 있으므로, 분자 동역학 시뮬레이션을 통한 추가 검증이 필요하다.

- **CHEMBL184599**: 시아노피라졸린(cyanopyrazoline)-하이드록시아다만탄 골격으로, PPARG 작용제에서 흔히 관찰되는 골격과는 구조적으로 구별되는 신규 scaffold이다. QED 0.806으로 약물 유사성이 높으며, 5Y2O Vina Affinity -6.69 kcal/mol, CNN Pose Score 0.7155, CNN Affinity 6.235로 3중 필터를 충족하였다. ADMET 측면에서 DILI 0.162, hERG 0.146으로 안전 임계치 이내이나 DILI가 5종 중 두 번째로 높다. MoLFormer-XL 코사인 유사도는 Pioglitazone 대비 0.626, Rosiglitazone 대비 0.669이다. 주의점으로는 시아노기(-CN)의 대사 안정성과 하이드록시아다만탄 부분의 입체 부피가 합성 접근성(synthetic accessibility)에 영향을 줄 수 있으며, DILI 확률이 0.162로 안전 마진이 크지 않다. 수용해도(Solubility_AqSolDB -1.94)는 5종 중 가장 우수하다.

- **CHEMBL1077087**: 작은 고리계 골격으로 분자량 250.34 Da의 저분자이며, QED 0.757이다. 5Y2O Vina Affinity -6.13 kcal/mol로 5종 중 가장 낮으나 CNN Pose Score 0.8922는 5종 중 가장 높고, CNN Affinity 6.038로 3중 필터를 근소하게 충족하였다. ADMET 측면에서 DILI 0.168, hERG 0.169로 두 지표 모두 5종 중 가장 높아 안전성 마진이 가장 작다. MoLFormer-XL 코사인 유사도는 Pioglitazone 대비 0.691, Rosiglitazone 대비 0.791로 대조군과의 유사도가 5종 중 가장 높다. 주의점으로는 분자량이 작아 결합 친화도의 절대값은 낮을 수 있으며, DILI와 hERG 모두 0.16 이상으로 안전 마진이 제한적이다. 반면 작은 분자량은 구조 최적화 시 추가 치환기 도입의 여지가 크다는 장점도 있다.

[FIGURE: fig4_final_structures.png | 그림 4. 최종 우선 검토 후보 5종(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)의 2D 화학 구조와 Bemis-Murcko 골격. CHEMBL358058과 CHEMBL142221은 거울상 입체이성질체 쌍으로 2D 구조는 동일하나 3D 입체 배치가 반대이다. CHEMBL184599는 시아노피라졸린(cyanopyrazoline)-하이드록시아다만탄 골격으로, PPARG 작용제에서 흔히 관찰되는 골격과는 구조적으로 구별되는 신규 scaffold이다.]

그림 4는 최종 5종의 2D 구조와 Bemis-Murcko 골격을 보여준다. CHEMBL358058과 CHEMBL142221은 2D 구조가 동일하나 3D 입체 배치가 반대인 거울상 이성질체 쌍으로, 2D 구조만으로는 두 종을 구별할 수 없다. 이는 가상 스크리닝에서 2D 골격 기반 대표 선정 후 3D 도킹 단계에서 입체화학적 차이가 결합 친화도 차이로 나타날 수 있음을 보여주는 사례이다. CHEMBL184599의 시아노피라졸린-하이드록시아다만탄 골격은 시아노피라졸린(cyanopyrazoline) 골격으로, 기존 PPARG 작용제에서 흔히 관찰되는 골격과는 구조적으로 구별되며, 신규 scaffold로서의 가치가 있다.

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 5종 후보와 양성 대조군의 ADMET 안전성 프로필 비교. DILI, hERG, AMES, ClinTox 확률과 경구 흡수·용해도 관련 지표를 함께 보여주며, 모든 후보가 hERG 0.2 이하 임계치를 충족하나 CHEMBL1077087의 hERG 0.169와 CHEMBL184599의 DILI 0.162는 안전 마진이 상대적으로 작다.]

그림 5는 최종 5종과 대조군의 ADMET 안전성 프로필을 종합적으로 비교한다. 모든 후보가 hERG ≤ 0.2, DILI ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2의 Stage 4 저독성 필터를 충족한 상태이나, 후보별 안전 마진은 차이가 있다. CHEMBL358058과 CHEMBL142221은 DILI 0.048, 0.044 및 hERG 0.130, 0.146으로 가장 양호한 안전성 프로필을 보인다. 반면 CHEMBL1077087은 hERG 0.169, DILI 0.168로 두 지표 모두 안전 임계치에 가장 근접하며, CHEMBL184599는 DILI 0.162로 다소 높다. 경구 흡수 관련 지표(HIA_Hou, Bioavailability_Ma)는 5종 모두 임계치를 충족하였으며, 수용해도(Solubility_AqSolDB)는 CHEMBL184599(-1.94)와 CHEMBL5314241(-2.02)이 상대적으로 우수하다.

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

### 5.1. 1차 hERG 탈락 원인 진단 및 2차 5종 Seed 확장 대비

REINVENT4 [9]를 이용한 화학 공간 확장은 1차와 2차로 구분하여 수행하였다. 두 탐색은 생성 메커니즘과 평가 방식이 근본적으로 다르므로 결과를 분리하여 해석해야 한다.

1차 탐색에서는 3종 Seed(CHEMBL5314241, CHEMBL358058, CHEMBL142221)로 총 49종을 생성하였다. Seed별 생성 수는 CHEMBL5314241 17종, CHEMBL358058 16종, CHEMBL142221 16종이다. 생성된 49종 중 QED 기준 상위 10종을 선정하여 사후 ADMET-AI 평가 및 GNINA 도킹을 수행하였다. 평가 결과, 상위 10종 전원이 hERG 확률 0.2 초과로 ADMET 필터를 통과하지 못하였다. 이는 상위 10종이 모두 CHEMBL5314241의 파생 분자였기 때문이며, CHEMBL5314241의 부모 분자 hERG 확률이 0.183으로 안전 임계치 0.2에 이미 근접한 상태였던 점이 생성 분자에서도 계승된 것으로 해석된다. 도킹 결과는 -7.58~+15.25 kcal/mol의 넓은 범위를 보였으며, REINV_044에서 +15.25 kcal/mol의 입체 충돌이 1건 포함되었다. 1차 탐색의 ADMET 탈락 내역은 표 5에 정리하였다.

[TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교 (출처: experiment/step6_reinvent_evaluated_top10.csv, experiment/step6_reinvent_failure_summary.csv, experiment/step6_reinvent_expanded_all.csv)]
| 비교 항목 | 1차 탐색 | 2차 확장 탐색 |
|---|---|---|
| Seed 수 및 구성 | 3종(CHEMBL5314241, CHEMBL358058, CHEMBL142221) | 5종(위 3종 + CHEMBL184599, CHEMBL1077087) |
| 생성 메커니즘 | REINVENT4 기본 생성(3종 Seed) | 5종 전체 Seed Mol2Mol 유사도 샘플링(RL 미적용) |
| 총 생성 수 | 49종 | 184종 |
| 평가 대상 | QED 상위 10종(사후 평가) | 184종 전수 ADMET-AI 스크리닝 후 상위 10종 |
| ADMET 통과율 | 0/10(0%, 전원 hERG 탈락) | 60/184(32.6%, 엄격 7종 ADMET 기준) |
| 주요 탈락 원인 | hERG 10/10, ClinTox 5/10, DILI 3/10 | —(상위 10종은 전원 ADMET 통과) |
| 도킹 범위(5Y2O) | -7.58~+15.25 kcal/mol | -7.66~-4.99 kcal/mol(10종 기준) |
| 대표 특징 | CHEMBL5314241 파생 집중, hERG 경계 계승 | Seed 다양성 확보, ADMET 사전 필터링으로 안전성 개선 |

1차 탐색의 핵심 문제는 Seed 선택과 평가 방식의 불일치이다. QED 상위 10종이 모두 CHEMBL5314241 파생에 집중되었고, 이 부모의 hERG 확률이 이미 0.183으로 경계에 있었기 때문에 생성 분자에서도 hERG 상승이 나타났다. 이는 약물 유사성(QED)만을 최적화 목표로 삼을 경우 ADMET 안전성, 특히 hERG 저독성이 희생될 수 있음을 보여준다.

2차 확장 탐색에서는 생성 모델 내부에 강화 학습(RL) 최적화를 추가한 것이 아니라, 5종 전체 Seed(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)로 Mol2Mol 유사도 샘플링을 184종까지 확장한 후, 184종 전체에 ADMET-AI 사후 전수 스크리닝을 선적용하였다. 그 결과 엄격 7종 ADMET 기준(HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility_AqSolDB ≥ -4.0, DILI ≤ 0.2, hERG ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2)을 통과한 분자는 60/184(32.6%)였다. 이 60종 중에서 상위 10종을 선정하여 풀 파이프라인 순환 검증(ADMET + Tox21 GNN 3종 + MoLFormer-XL + GNINA 도킹)을 수행하였다. 2차 탐색의 핵심 개선은 Seed 다양성 확보와 ADMET 사전 필터링의 선적용이며, RL 기반 목적 함수 최적화는 사용하지 않았다.

### 5.2. 2차 ADMET 통과 상위 10종 풀 파이프라인 순환 검증

2차 확장 탐색에서 엄격 ADMET 7종 기준을 통과한 60종 중 상위 10종을 풀 파이프라인으로 순환 검증한 결과를 표 6에 정리하였다. 표 6에는 REINVX_096, REINVX_173, REINVX_140을 포함한 대표 6종을 기재하였다. 표 6의 도킹 열은 5Y2O Vina Affinity(kcal/mol)와 CNN Pose Score(0~1)를 구분하여 표시하며, CNN Affinity 값은 본문에서 별도로 서술한다.

[TABLE_TITLE: 표 6. REINVENT4 2차 확장 엄격 ADMET 통과 분자 상위 6종의 풀 파이프라인 순환 검증 결과 (출처: experiment/step6_reinvent_full_pipeline_top10.csv)]
| 신규 생성 ID | 부모 후보 | QED | DILI / hERG | GAT / AFP / MF | 5Y2O Vina Aff / CNN Pose Score |
|---|---|---|---|---|---|
| REINVX_096 | CHEMBL358058 | 0.784 | 0.047 / 0.132 | 0.043 / 0.060 / 0.676 | -7.66 / 0.910 |
| REINVX_173 | CHEMBL358058 | 0.783 | 0.079 / 0.132 | 0.066 / 0.064 / 0.697 | -7.40 / 0.900 |
| REINVX_140 | CHEMBL184599 | 0.776 | 0.182 / 0.147 | 0.039 / 0.043 / 0.652 | -7.30 / 0.825 |
| REINVX_081 | CHEMBL184599 | 0.806 | 0.154 / 0.123 | 0.038 / 0.048 / 0.615 | -6.99 / 0.830 |
| REINVX_035 | CHEMBL358058 | 0.784 | 0.048 / 0.136 | 0.043 / 0.060 / 0.666 | -6.78 / 0.718 |
| REINVX_029 | CHEMBL1077087 | 0.757 | 0.176 / 0.160 | 0.045 / 0.038 / 0.711 | -6.58 / 0.825 |

표 6의 6종은 모두 ADMET 7종 기준을 통과하고 Tox21 GNN 3종 및 MoLFormer-XL 평가를 거친 후 GNINA 도킹까지 완료된 분자들이다. 여기서 5Y2O Vina Aff는 GNINA의 Vina 점수 함수가 산출한 결합 친화도(kcal/mol)이며, CNN Pose Score는 CNN 기반 포즈 평가 점수(0~1)로, 두 지표는 서로 다른 점수 함수에서 산출되므로 직접 합산하거나 동일 척도로 해석해서는 안 된다. CNN Affinity는 별도의 CNN 점수 함수가 산출한 친화도 유사 값(kcal/mol 척도)으로, 표 6에는 지면 제약상 기재하지 않았으나 본문에서 부모 분자와의 비교에 사용한다.

REINVX_096과 REINVX_173은 부모 CHEMBL358058의 Mol2Mol 유사도 샘플링 결과물로, CHEMBL358058의 5Y2O Vina Affinity -7.77 kcal/mol 대비 각각 -7.66, -7.40 kcal/mol로 Vina Affinity는 소폭 약화되었다. 그러나 CNN Pose Score는 0.9095, 0.9004로 부모(0.8671)보다 향상되었고, CNN Affinity도 6.756, 6.706으로 부모(6.394)보다 향상되었다. 이는 Vina 점수 함수와 CNN 점수 함수가 포착하는 결합 포즈의 특성이 다르며, REINVX_096과 REINVX_173이 CNN 관점에서 더 우수한 포즈를 형성하였음을 의미한다. 세 도킹 지표(Vina Affinity, CNN Pose Score, CNN Affinity)가 모두 부모 대비 개선된 것은 REINVX_140과 그 부모 CHEMBL184599의 비교에서 나타난다. REINVX_140은 Vina Affinity -7.30 kcal/mol(부모 -6.69), CNN Pose Score 0.8247(부모 0.7155), CNN Affinity 6.845(부모 6.235)로 세 지표 모두 개선되었다.

REINVX_081은 CHEMBL184599의 파생으로 QED 0.806을 유지하여 약물 유사성이 높으며, Vina Affinity -6.99 kcal/mol, CNN Pose Score 0.8295로 안정적인 도킹 성능을 보였다. REINVX_035는 CHEMBL358058 파생으로 DILI 0.048, hERG 0.136의 양호한 안전성을 유지하였으나 Vina Affinity -6.78 kcal/mol, CNN Pose Score 0.7184로 도킹 성능은 6종 중 가장 낮았다. REINVX_029는 CHEMBL1077087 파생으로 MoLFormer-XL 코사인 유사도 0.711로 대조군과의 유사도가 가장 높았으나, Vina Affinity -6.58 kcal/mol로 결합 친화도는 중간 수준이다.

[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. (a) REINVENT4 1차 탐색에서 QED 상위 10종의 hERG 확률 분포와 전원 탈락 원인 분석, 부모 CHEMBL5314241의 hERG 0.183이 생성 분자에 계승된 양상. (b) 2차 확장 탐색에서 엄격 ADMET 통과 60종의 부모 Seed별 분포와 상위 6종의 Vina Affinity·CNN Pose Score 절충 관계. REINVX_096과 REINVX_173은 Vina Affinity 소폭 약화 대비 CNN 점수 향상, REINVX_140은 세 지표 모두 개선.]

그림 6의 (a)는 1차 탐색의 실패 원인을 시각화한다. QED 상위 10종의 hERG 확률이 모두 0.2를 초과하였으며, 이는 부모 CHEMBL5314241의 hERG 0.183이 생성 과정에서 더욱 상승한 결과이다. QED 최적화와 hERG 저독성은 상충 관계(trade-off)에 있을 수 있으며, 단일 목적 함수 기반 생성의 한계를 보여준다. (b)는 2차 확장 탐색에서 ADMET 사전 필터링을 통해 이러한 문제를 완화한 결과를 보여준다. 60종의 ADMET 통과 분자 중 상위 6종의 Vina Affinity와 CNN Pose Score는 -7.66~-6.58 kcal/mol 범위에 분포하며, CNN Pose Score는 0.718~0.910으로 비교적 넓은 범위를 보인다. REINVX_096과 REINVX_173은 Vina Affinity가 부모 대비 소폭 약화되었으나 CNN Pose Score가 향상된 절충 사례로, REINVX_140은 Vina Affinity, CNN Pose Score, CNN Affinity 세 지표 모두 개선된 사례로서 각각 다른 유형의 구조 최적화 방향을 제시한다.

2차 확장 탐색의 생성 분자에서 주목할 구조적 변화는 REINVX_096과 REINVX_173의 경우 부모 CHEMBL358058의 시클로헥센 고리계를 유지하면서도 입체 배치가 조정된 점, REINVX_140은 CHEMBL184599의 시아노피라졸린(cyanopyrazoline) 골격에서 치환기 위치가 변경된 점이다. 이러한 구조 변화는 합성 접근성 측면에서 평가되어야 하며, 특히 시클로헥센 고리계의 입체중심 다수 포함 구조는 합성 경로 설계 시 입체 선택성 확보가 필요할 수 있다. REINVX_140의 경우 시아노기와 아미드 결합이 포함된 구조로, 시아노기의 대사 안정성과 아미드 결합의 가수분해 민감성을 고려한 추가 평가가 바람직하다.

## 6. 반복 개선 이력, 한계점 및 향후 연구 방향

### 6.1. 프로젝트 수행 중 오류·한계 해결 이력

파이프라인 구축 및 검증 과정에서 발생한 주요 오류와 해결 이력을 표 7에 정리하였다. 모든 오류는 원본 experiment/ 데이터를 손상시키지 않는 범위에서 해결되었으며, 임의 수치 대체나 게이트 우회는 수행하지 않았다.

[TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력 (출처: experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv, experiment/step6_reinvent_failure_summary.csv)]
| 오류 유형 | 발생 단계 | 영향 범위 | 진단 내용 | 해결 방법 |
|---|---|---|---|---|
| invalid_smiles(RDKit 파싱 불가) | Stage 1 | 15종 제외 | 원본 SMILES 자체가 RDKit에서 파싱 불가, 일부 육플루오린화 인산염(F[PH](F)(F)(F)(F)F)·아르신 화합물 포함 | 실패 records 파일에 기록 후 Stage 1에서 제외, 재시도해도 동일 실패 확인 |
| RDKit 3D 컨포머 임베딩 실패(embed_failed) | Stage 7(GNINA 전처리) | CHEMBL2373953 1종 | GNINA 도킹 전 RDKit 3D 컨포머 생성 단계에서 실패, 도킹 알고리즘 문제 아님 | 해당 종을 도킹 결과에서 제외하고 실패 원인으로 명시, 최종 30종 통계에서 분리 |
| 1차 REINVENT hERG 전원 탈락 | Stage 8(1차 평가) | 평가 대상 10종 전원 | QED 상위 10종이 모두 CHEMBL5314241 파생, 부모 hERG 0.183이 생성 분자에 계승·상승 | 2차 탐색에서 Seed 5종으로 다양화 + ADMET 사전 전수 스크리닝 선적용으로 대응 |
| 도킹 범위 과다(1차) | Stage 8(1차 도킹) | -7.58~+15.25 kcal/mol | REINV_044 입체 충돌 +15.25 kcal/mol 포함, 1차 생성 분자의 포즈 품질 편차 큼 | 2차에서 ADMET 통과 분자로 도킹 대상 제한, 범위 -7.66~-4.99 kcal/mol로 안정화 |
| Consensus 상위 30종 해석 오해 위험 | Stage 6 | 30종 선정 논리 | 30종 모두가 4개 모델 전부 상위 30%인 것으로 오해 가능 | min_pct_rank·median_pct_rank 기반 정렬 규칙을 명시하고 3개 이상 상위 30% 종 중에서 선별되었음을 문서화 |

invalid_smiles 오류는 ChEMBL 원본 데이터의 SMILES 품질 문제에서 기인하며, RDKit 파싱이 불가능한 SMILES는 ADMET-AI 예측 자체가 불가능하므로 파이프라인 초기 단계에서 제외하는 것이 타당하다. 15건 중 일부는 육플루오린화 인산염(F[PH](F)(F)(F)(F)F)이나 아르신(AsH) 화합물과 같이 RDKit의 원소 처리 범위와 충돌하는 사례를 포함한다. CHEMBL2373953의 embed_failed는 GNINA의 문제가 아니라 RDKit의 3D 컨포머 생성 단계에서 발생한 전처리 실패로, 도킹 알고리즘 자체의 실패와 구분하여 기록하였다.

1차 REINVENT의 hERG 전원 탈락은 Seed 선택과 평가 지표 간의 정합성 부족에서 비롯된 구조적 문제로 진단되었다. QED만을 기준으로 상위 10종을 선정하면 ADMET 안전성, 특히 hERG 저독성이 희생될 수 있음을 실제 데이터로 확인한 사례이다. 2차 탐색에서는 이 교훈을 반영하여 Seed를 5종으로 다양화하고, 생성 분자 전체에 ADMET-AI 스크리닝을 선적용한 후 상위 10종을 선정하는 방식으로 개선하였다.

### 6.2. 예측치 경계, 데이터 불균형·강체 도킹 한계, MD·SA score·실험 검증 계획

본 프로젝트의 모든 결론은 모델 예측값에 기반한 우선 검토 후보 수준이며, 다음과 같은 한계를 명시한다.

- **예측치 경계**: ADMET-AI [5], Tox21 GNN 3종 [6], MoLFormer-XL [7], GNINA [8]의 모든 출력은 계산 모델 예측값이다. 특히 hERG, DILI, AMES, ClinTox 확률은 in vitro/in vivo 실험 결과와 정량적으로 일치하지 않을 수 있으며, 모델 훈련 데이터의 화학적 공간 편향(bias)이 예측값에 영향을 줄 수 있다. 최종 5종과 REINVENT 2차 6종은 모두 "모델 예측 기준 우선 검토 후보"로 표기하며, 실험적 활성·안전성 검증이 완료되기 전까지는 후보 물질로 간주한다.

- **데이터 불균형**: ChEMBL 데이터베이스(2023년판) [4]는 공개된 생물활성 데이터의 집합이나, PPARG에 대한 활성 데이터가 풍부한 반면 다른 표적이나 특정 화학 공간에 대한 데이터는 상대적으로 sparse할 수 있다. ADMET-AI와 Tox21 GNN의 훈련 데이터 구성도 모델별 차이가 있어, 특정 화학 scaffold에 대한 예측 신뢰도가 다를 수 있다. 927종 골격 대표 선정은 이러한 데이터 불균형 하에서 scaffold 다양성을 유지하기 위한 절충이다.

- **강체 도킹 한계**: 5Y2O와 2XKW 모두 강체 수용체로 도킹을 수행하였으므로, 리간드 결합 시 수용체의 유도 적합(induced fit) 효과, 사이드체인 유연성, 결합 포켓 내 물 분자의 재배열 등은 반영되지 않았다. CHEMBL5314241의 5Y2O(-7.21)와 2XKW(-5.24) 간 친화도 차이, CHEMBL142221의 5Y2O(-6.83)와 2XKW(-7.95) 간 반대 방향 차이는 강체 가정의 한계를 시사할 수 있다. 또한 거울상 입체이성질체인 CHEMBL358058과 CHEMBL142221의 도킹 친화도 차이도 수용체 유연성이나 물 매개 상호작용의 차이에서 비롯될 수 있어, 강체 도킹만으로 입체화학적 효과를 확정적으로 해석하기 어렵다.

- **MD·SA score·실험 검증 계획**: 향후 연구 방향으로는 (1) 최종 후보 5종과 REINVENT 2차 우수 분자에 대한 분자 동역학(MD) 시뮬레이션을 통해 강체 도킹에서 포착하지 못한 수용체 유연성 효과와 결합 안정성을 평가하고, (2) 합성 접근성 점수(SA score) 또는 유사 지표를 계산하여 신규 scaffold의 합성 실현 가능성을 사전 평가하며, (3) in vitro PPARG 결합 활성 assay(예: 형광 기반 결합 실험 또는 전사 활성 reporter assay)와 hERG 패치 클램프 실험, 간세포 독성 실험을 통한 실험적 검증을 계획한다. 특히 CHEMBL358058/CHEMBL142221 거울상 이성질체 쌍은 입체선택적 합성 또는 분리 후 개별 활성 비교가 필요하다.

- **REINVENT 생성 메커니즘의 한계**: 2차 확장 탐색은 RL 최적화 없이 Mol2Mol 유사도 샘플링과 ADMET 사후 스크리닝에 의존하였으므로, 생성된 분자의 화학적 공간이 Seed 분자의 국소적 주변(local neighborhood)에 제한될 수 있다. 보다 광범위한 화학 공간 탐색을 위해서는 목적 함수 기반 RL 최적화 또는 다른 생성 아키텍처와의 비교가 향후 과제로 남는다.

## 7. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (MONDO_0005148) and PPARG (ENSG00000132170) overall association evidence. https://platform.opentargets.org/disease/MONDO_0005148 (Association score documentation: https://platform-docs.opentargets.org/associations)

2. UniProt Consortium. Peroxisome proliferator-activated receptor gamma (PPARG_HUMAN, P37231). https://www.uniprot.org/uniprotkb/P37231

3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (5Y2O, 1.801 Å) and Ligand binding domain of human PPAR-gamma in complex with pioglitazone (2XKW, 2.02 Å). https://www.rcsb.org/structure/5Y2O

4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Research, 52(D1), D1180–D1192.

5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics, 40(7), btae416.

6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. ACS Omega, 6(41), 27233–27238.

7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties. Nature Machine Intelligence, 4, 1256–1264.

8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. Journal of Cheminformatics, 13, 43.

9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. Journal of Cheminformatics, 16, 20.