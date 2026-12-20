# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

제2형 당뇨병(MONDO_0005148)의 PPARgamma(PPARG, P37231) 표적을 대상으로 ChEMBL 37의 2,897,819개 화합물에서 출발하여 선별·평가 6개 모델(ADMET-AI Chemprop D-MPNN, Tox21 GNN 3종인 GCN·GAT·AttentiveFP, IBM MoLFormer-XL, GNINA v1.3.3)과 생성 1개 모델(REINVENT4 Mol2Mol, 총 7개)로 구성된 비합산 다단계 가상 스크리닝 파이프라인을 구축하였다. 저독성·흡수 필터를 거쳐 927개 Bemis–Murcko 골격 대표로 축소한 뒤 백분위 Consensus로 상위 30종을 선별하고, PDB 5Y2O(1.801 Å, 공결정 리간드 8N6) 및 PDB 2XKW(2.02 Å) 강체 도킹으로 최종 우선 검토 후보 5종(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)을 도출하였다.

REINVENT4 Mol2Mol 샘플링을 통한 화학 공간 확장에서는 1차 3종 Seed 49종 생성 시 CHEMBL5314241 파생 편중으로 상위 10종 전원 hERG > 0.2 탈락(0/10)을 기록했으나, 2차 5종 전체 Seed 184종 확장 후 전수 ADMET-AI 선스크리닝으로 7종 ADMET 기준 통과 60/184(32.6%)를 확보하고, 이 중 QED 상위 10종에 한하여 Tox21 GNN 3종·MoLFormer-XL·GNINA 5Y2O 도킹을 재평가하여 ADMET 통과 10/10 및 재평가 완료 10/10을 기록하였으며, 동일 3중 도킹 필터 통과는 5/10(통과 ID: REINVX_081, REINVX_035, REINVX_096, REINVX_173, REINVX_140)이다. 927종 백분위 Consensus는 생성물에 재적용하지 않았다. 모든 결론은 실험 검증 이전의 모델 예측 기준 우선 검토 후보 범위이며, 양성 대조군으로 Pioglitazone(PDB 5Y2O 공결정 리간드 8N6, 임상 승인 TZD 계열 PPARG 작용제)과 Rosiglitazone(동일 TZD 계열 임상 승인 PPARG 작용제)을 사용하였다(Zdrazil et al., 2024; Swanson et al., 2024; Li et al., 2021; Ross et al., 2022; McNutt et al., 2021; Loeffler et al., 2024).

## 2. 질병, 표적 단백질 및 3D 구조 선정 근거

### 2.1. Open Targets 기반 GCK 대 PPARG 비교

제2형 당뇨병(MONDO_0005148)에 대한 Open Targets 종합 연관 점수(overall association score) 상위 표적 중 소분자 표적 적합성과 리간드 결합 3D 구조 확보 가능성을 비교 기준으로 삼아 후보군을 구성하였다. 더 높은 순위의 KCNJ11(0.877)과 ABCC8(0.876)은 대형 막관통 이온 채널 복합체로, 본 프로젝트의 GNINA 소분자 도킹 워크플로우에 적합하지 않아 비교군에서 제외하였다. 이후 소분자 표적 적합성과 리간드 결합 3D 구조 확보 기준을 충족하는 상위 두 표적인 GCK(0.868, 3위)와 PPARG(0.861, 4위)를 비교군으로 설정하였다.

Open Targets 종합 연관 점수 0.861(PPARG)과 0.868(GCK)은 유전학·약물·문헌 등 다중 근거를 통합한 연관도 지표이다. 해당 점수와 순위는 2026-12-04 Open Targets 선택 기록이며, 원 API 응답은 보존되지 않았다. GCK의 종합 연관 점수 0.868이 PPARG의 0.861보다 수치상 근소하게 높으나, PPARG는 임상 승인된 양성 대조군 약물(Pioglitazone, Rosiglitazone)이 존재하고 공결정 리간드가 포함된 고해상도 3D 구조(PDB 5Y2O)가 확보되어 도킹 검증의 직접 기준점을 제공할 수 있다는 점에서 최종 표적으로 선정하였다. GCK의 인간 야생형 리간드 결합 구조는 PDB 1V4S로 존재하나, 동일 조건에서 GCK 구조·ChEMBL 활성 데이터·승인 약물 수를 집계하지 않아 표 1의 GCK 관련 비교 항목은 미집계 상태로 둔다. 기존 TZD 계열 PPARG 작용제는 체액 저류·울혈성 심부전 위험(Nesto et al., 2003)과 골절 위험 증가(Loke et al., 2009) 등 부작용 프로필이 알려져 있어, 본 프로젝트는 비-TZD 계열 골격의 신규 후보 탐색을 목표로 한다.

[TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교]
| 비교 항목 | PPARG | GCK |
|---|---|---|
| 유전자 기호 | PPARG | GCK |
| Ensembl ID | ENSG00000132170 | ENSG00000106633 |
| UniProt ID | P37231 | P35557 |
| Open Targets 종합 연관 점수 | 0.861 | 0.868 |
| Open Targets 순위 | 4위 | 3위 |
| 질병 식별자 | MONDO_0005148 | MONDO_0005148 |
| 소분자 표적 적합성 | 적합 (핵 수용체 LBD) | 적합 (효소) |
| 리간드 결합 3D 구조 | PDB 5Y2O (1.801 Å, 8N6) | PDB 1V4S 존재 (비교 건수 미집계) |
| 임상 승인 양성 대조군 | Pioglitazone, Rosiglitazone (TZD) | 미집계 |
| ChEMBL 활성 데이터 규모 | 본 연구 사용 범위 내 | 미집계 |
| 최종 선정 사유 | 승인 대조군·3D 구조 활용성 | 수치상 근소 우위이나 대조군·구조 비교 미집계 |

### 2.2. PDB 5Y2O 주 구조와 PDB 2XKW 교차 구조 선정 근거

주 수용체로 선정한 PDB 5Y2O는 인간 PPARgamma 리간드 결합 도메인(LBD)과 Pioglitazone(8N6)의 공결정 구조로, X선 회절법 1.801 Å 해상도, 야생형(wild type, 돌연변이 0건), 생물종 Homo sapiens 조건을 충족한다. 결합 포켓 중심 좌표는 체인 A 기준 (-48.350, -2.169, 78.208)이며, 포켓과 결정 리간드 8N6의 3D 구조 시각화는 4.2절 그림 4(a)에서 Pioglitazone 재도킹 포즈와 함께 제시한다. 교차 검증 보조 구조로 PDB 2XKW(2.02 Å, 인간 PPARgamma LBD-Pioglitazone 복합체)를 함께 사용하여 강체 수용체 도킹의 구조 간 친화도 일관성을 평가하였다. 강체 도킹은 측쇄 유연성과 수용체 구조 변화를 명시적으로 모델링하지 않으므로, 결합 포켓 형태가 유사한 두 구조 간 교차 도킹 일관성 확인에 적용 범위를 둔다.

## 3. Virtual Screening 파이프라인 및 모델 선정 근거

### 3.1. 모델 사양 및 계산 제약

REINVENT 구성은 CPU 샘플링을 사용하고 GNINA 코드는 GPU를 요청하므로, GNN/MoLFormer 평가를 927종으로 제한하고 도킹을 30종으로 제한하여 계산을 관리하였다. 원래 하드웨어 사양과 실행 시간은 확립되지 않았다.

대규모 화합물 라이브러리의 다단계 가상 스크리닝은 단일 모델로 모든 물성·독성·결합 지표를 동시에 평가하기 어려우므로, 예측 대상과 출력 척도가 서로 다른 선별·평가 6개 모델과 생성 1개 모델(총 7개)을 파이프라인 각 단계에 배치하였다. ADMET-AI는 Chemprop 방향성 메시지 전달 신경망(D-MPNN)에 RDKit 기술자를 결합한 MLP로 흡수·독성 확률을 예측하고(Swanson et al., 2024), Tox21 GNN 3종(GCN, GAT, AttentiveFP)은 그래프 신경망으로 NR-PPAR-gamma 활성 확률을 출력하며(Li et al., 2021), IBM MoLFormer-XL은 화학 언어 트랜스포머로 768차원 임베딩 기반 대조군 코사인 유사도를 제공하고(Ross et al., 2022), GNINA v1.3.3은 3D CNN 구조 기반 도킹으로 결합 포즈와 친화도를 평가한다(McNutt et al., 2021). REINVENT4는 시퀀스 기반 생성 사전학습 모델(Mol2Mol 유사도 샘플링)이다(Loeffler et al., 2024). ChEMBL 37 화합물 데이터를 기반으로 하였으며, 데이터베이스 참조는 Zdrazil et al. (2024)이다.

[TABLE_TITLE: 표 2. 가상 스크리닝 파이프라인 구성 모델 사양 및 선정 근거]
| 모델 | 아키텍처 유형 | 주요 출력 지표 | 학습 기반 | 파이프라인 역할 및 선정 근거 |
|---|---|---|---|---|
| ADMET-AI | Chemprop D-MPNN + RDKit 기술자 MLP | HIA, Bioavailability, DILI, hERG, AMES, ClinTox 확률 및 Solubility(logS) 예측 | 대규모 화합물 ADMET 데이터 | Stage 1~4 흡수·저독성 필터; 대규모 라이브러리 사전 스크리닝에 적합(Swanson et al., 2024) |
| Tox21 GCN | 그래프 합성곱 신경망(GCN) | NR-PPAR-gamma 활성 확률 | Tox21 그래프 데이터 | Stage 6 Consensus 3종 중 하나; PPARG 활성 확률 추정(Li et al., 2021) |
| Tox21 GAT | 그래프 주의 신경망(GAT) | NR-PPAR-gamma 활성 확률 | Tox21 그래프 데이터 | Stage 6 Consensus 3종 중 하나; 이웃 노드 가중치 기반 활성 추정(Li et al., 2021) |
| Tox21 AttentiveFP | 주의 기반 지문 신경망(AttentiveFP) | NR-PPAR-gamma 활성 확률 | Tox21 그래프 데이터 | Stage 6 Consensus 3종 중 하나; 분자 지문 주의 가중 활성 추정(Li et al., 2021) |
| IBM MoLFormer-XL | 화학 언어 트랜스포머 (768차원 임베딩) | Pioglitazone·Rosiglitazone 대비 코사인 유사도 | 대규모 SMILES 코퍼스 | Stage 6 Consensus; 대조군과의 구조적 유사도 기준 외부 참조(Ross et al., 2022) |
| GNINA v1.3.3 | 3D CNN 구조 기반 도킹 | Vina Affinity, CNN Pose Score, CNN Affinity | 단백질-리간드 복합체 구조 | Stage 7 3D 도킹·교차 검증; 결합 포즈 및 친화도 평가(McNutt et al., 2021) |
| REINVENT4 (Mol2Mol) | 시퀀스 기반 생성 사전학습 모델 (Mol2Mol 유사도 샘플링) | 생성 분자 SMILES, NLL | PubChem ECFP4 기반 사전학습 | 5절 화학 공간 확장; Seed 기반 유도체 생성(Loeffler et al., 2024) |

물리량과 단위가 다른 모델 출력(예: GNN 활성 확률 0~1과 MoLFormer-XL 코사인 유사도)을 단순 합산하면 척도·분포 차이로 특정 모델이 순위를 지배할 위험이 있어, 927종 내 모델별 백분위 순위(0~1, 높을수록 우수, 상위 30% = pct_rank ≥ 0.70) 기반 비합산 Consensus 규칙을 설계하였다. 이 원칙은 4.1절에서 상세히 다룬다.

[FIGURE: fig1_screening_funnel.png | 그림 1. (a) 선별·평가 6개 모델과 생성 1개 모델(총 7개) 가상 스크리닝 워크플로 모식도 및 (b) ChEMBL 원시 데이터부터 최종 우선 후보까지의 단계별 로그 축소 funnel.]

그림 1(a)는 선별·평가 6개 모델과 생성 1개 모델(총 7개)이 Stage 1 ADMET-AI 사전 필터링부터 Stage 7 GNINA 3D 도킹까지 단계별로 배치되는 워크플로를 보여준다. 그림 1(b)의 로그 스케일 funnel은 Stage 0 2,897,819개에서 Stage 4 저독성 1,720개까지 99.94%가 압축되고(직전 Stage 3 532,797개 대비 통과율 0.32%), 이후 골격 대표화·Consensus·3D 도킹을 거쳐 최종 5종으로 축소되는 정량 흐름을 나타낸다. Stage 4 저독성 병목이 전체 축소의 가장 큰 분수이며, 이는 흡수·용해도 필터를 통과한 532,797종 중 독성 기준(DILI, hERG, AMES, ClinTox 각 ≤ 0.2)을 모두 만족하는 분자가 1,720종에 불과함을 의미한다.

### 3.2. 단계별 후보 수·실패 기록

[TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약]
| 단계 | 후보 수 | 주요 필터 규칙 | 통과율 | 실패·제외 기록 |
|---|---|---|---|---|
| Stage 0: ChEMBL ADMET-AI Raw | 2,897,819 | ADMET-AI 580 chunk 추론 | — | 원시 데이터 전체 |
| Stage 1: Valid ADMET-AI (status=ok) | 2,897,804 | status == 'ok' | 99.9995% | invalid_smiles 15건 (육플루오린화 인산염 F[PH](F)(F)(F)(F)F, 아르신 F[AsH](F)(F)(F)(F)F 등 RDKit 원자가 파싱 불가) |
| Stage 2: Ro5 + MW + QED | 1,150,333 | Lipinski == 4, 200 ≤ MW ≤ 500, QED ≥ 0.6 | 39.70% | Ro5·MW·QED 미충족 탈락 |
| Stage 3: Oral Absorption & Solubility | 532,797 | HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility_AqSolDB ≥ -4.0 | 46.32% | 흡수·용해도 기준 미충족 탈락 |
| Stage 4: Low Toxicity (DILI/hERG/AMES/ClinTox) | 1,720 | DILI ≤ 0.2, hERG ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2 (중복 제거) | 0.32% | 독성 기준 1개 이상 초과 탈락; Stage 1 대비 Stage 4 저독성 단계까지의 누적 제거율 99.94%(직전 단계 대비 통과율 0.32%) |
| Stage 5: Bemis-Murcko 골격 대표 | 927 | 골격별 QED 상위 2종 (747개 고유 골격) | — | 골격 대표화; 747개 고유 골격 |
| Stage 6: Multi-Model Consensus Top 30 | 30 | Tox21 GNN 3종 + MoLFormer-XL 백분위 Consensus (비합산) | — | 4개 모델 모두 상위 30% 7종, 3개 이상 168종 포함 |
| Stage 7: GNINA GPU Docking 완료 (PDB 5Y2O) | 29 | GNINA v1.3.3 GPU (--autobox_ligand 8N6, exhaustiveness=8, seed=42) | — | 총 32종(후보 30 + 대조군 2) 중 31종 완료(후보 29 + 대조군 2); CHEMBL2373953 1종 RDKit 3D 컨포머 임베딩 실패(embed_failed); 완료 29종 중 입체 충돌(Aff > 0) 10종 |

[FIGURE: fig2_scaffold_diversity.png | 그림 2. (a) Stage 4–5 분자량 대 LogP 화학 공간 분포(747개 고유 골격) 및 (b) 최종 후보의 청록색 Bemis–Murcko 골격 강조와 추출 골격 구조.]

Stage 3에서 Stage 4로의 통과율 0.32%는 흡수·용해도 기준을 통과한 532,797종 중 단 1,720종만이 4종 독성 기준을 모두 충족함을 보여주며, 이 단계가 파이프라인 전체 축소의 결정적 병목이다. Stage 1의 invalid_smiles 15건은 육플루오린화 인산염(F[PH](F)(F)(F)(F)F)과 아르신(F[AsH](F)(F)(F)(F)F) 등 RDKit 원자가 파싱이 불가능한 무기·착염 SMILES로, 전처리 단계에서 별도 실패 행으로 분리 보존하여 Stage 0(2,897,819) = Stage 1 유효(2,897,804) + 실패(15)의 산술 일치를 유지하였다. Stage 7에서는 총 32종(후보 30 + 양성 대조군 2) 중 31종이 정상 완료되었고, CHEMBL2373953 1종이 RDKit 3D 컨포머 임베딩 실패(embed_failed)로 제외되었으며, 완료된 후보 29종 중 10종에서 포켓 입체 충돌(Aff > 0)이 관찰되었다.

그림 2(a)는 Stage 4 1,720종(회색)과 Stage 5 대표 927종(하늘색)의 분자량–LogP 화학 공간 분포를 보여주며, 747개 고유 골격이 분자량 200~500, LogP 약 -1.81~4.38 범위에 분포한다. 그림 2(b)는 최종 5종의 청록색 Bemis–Murcko 골격을 강조하여 추출 코어 골격을 비교한다. CHEMBL5314241은 methoxy-hydroxypyridine 및 bicyclic diamine carboxylic acid 골격, CHEMBL184599는 cyanopyrazoline-hydroxyadamantane 골격, CHEMBL1077087은 hexahydronaphthalene carboxylic acid 골격을 가지며, CHEMBL358058과 CHEMBL142221은 cyclohexanone과 bridged tricyclic alcohol 구조를 가진 거울상 입체이성질체 쌍(enantiomeric pair)으로 Murcko 코어는 중원자 17개이며 carboxylic acid는 포함하지 않는다.

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

### 4.1. 927개 골격 대표 백분위 Consensus 규칙

Stage 5의 927개 골격 대표에 대해 Tox21 GNN 3종(GCN, GAT, AttentiveFP)의 NR-PPAR-gamma 활성 확률과 IBM MoLFormer-XL의 대조군(Pioglitazone, Rosiglitazone) 최대 코사인 유사도를 각각 모델별 백분위 순위(0~1, 높을수록 우수)로 변환하였다. 상위 30% 진입 기준(pct_rank ≥ 0.70)에서 4개 모델 모두 상위 30%에 진입한 분자는 7종, 3개 이상 진입한 분자는 168종이었다. 정렬 규칙은 (models_in_top30pct 내림차순, min_pct_rank 내림차순, median_pct_rank 내림차순, chembl_id 오름차순)으로 상위 30종을 선별하였으며, 30종 전원이 4개 모델 모두 상위 30%인 것은 아니다.

[FIGURE: fig3_multimodel_consensus.png | 그림 3. (a) 927종 골격 대표의 Tox21 GNN 중앙 백분위 대 MoLFormer-XL 유사도 산점도와 (b) 상위 후보의 모델별 백분위 순위 히트맵.]

그림 3(a)의 산점도는 927종 골격 대표의 Tox21 GNN 중앙 백분위(가로축)와 MoLFormer-XL 대조군 최대 코사인 유사도(세로축) 분포를 보여주며, 파란 원 25종과 주황 별표 5종을 합쳐 Consensus 상위 30종을 나타낸다. 세로 점선만 x=0.70에서 상위 30% 기준을 표시하며, y축은 MoLFormer 원시 코사인 유사도이다. 최종 5종의 4개 모델 백분위 범위는 반올림하여 0.61–0.93이다. 그림 3(b)의 히트맵은 상위 후보의 4개 모델별 백분위 순위를 보여주며, MoLFormer-XL 유사도는 대조군 약물과의 구조적 임베딩 유사도를 나타내는 지표이므로 PPARG 활성 확률과 의미를 분리하여 해석한다.

### 4.2. 양성 대조군 재도킹, 3D 포켓 도킹 포즈 및 교차 도킹 검증

양성 대조군으로 Pioglitazone과 Rosiglitazone을 선정하였다. Pioglitazone은 임상 승인된 thiazolidinedione (TZD) 계열 PPARG 완전 작용제이자 PDB 5Y2O의 공결정 리간드(8N6)이므로, 결정 포즈 재현성 검증의 직접 기준점이 된다. Rosiglitazone은 동일 TZD 계열의 두 번째 임상 승인 PPARG 작용제로서 MoLFormer-XL 임베딩 유사도와 5Y2O·2XKW 도킹 점수의 외부 기준점을 제공한다. GNINA 도킹 대상은 후보 30종 + 양성 대조군 2종(PIOGLITAZONE_CTRL, ROSIGLITAZONE_CTRL) 총 32종이며, 이 중 총 31종(후보 29종 + 대조군 2종)이 정상 완료되었다. 후보 30종 중 CHEMBL2373953 1종은 도킹 전 RDKit 3D 컨포머 임베딩 실패(embed_failed)로 제외되었고, 완료된 후보 29종 중 10종에서 입체 충돌(Aff > 0)이 관찰되었다.

Pioglitazone 재도킹 결과, 결정 리간드 8N6 대비 재도킹 포즈 각 중원자에서 결정 리간드의 최근접 중원자까지 잰 거리들의 제곱평균제곱근(one-way nearest-heavy-atom RMS)은 0.95 Å으로, 원자 일대일 대응과 대칭성을 보정한 표준 RMSD와 구분되는 단방향 지표이다. 재도킹 포즈에서는 SER289, TYR327, HIS449, TYR473 주변의 극성 접촉도 관찰되며, Vina Affinity -7.62 kcal/mol, CNN Pose Score 0.9496, CNN Affinity 7.470을 기록하였다.

[FIGURE: fig4_3d_docking_poses.png | 그림 4. py3Dmol로 렌더링한 PDB 5Y2O 결합 포켓 3D 도킹 포즈: (a) 결정 리간드 8N6과 재도킹 Pioglitazone(단방향 최근접 중원자 거리 RMS 0.95 Å), (b) 거울상 쌍 CHEMBL358058·CHEMBL142221, (c) CHEMBL5314241, (d) 최종 후보 CHEMBL184599.]

그림 4(a)는 PDB 5Y2O 결합 포켓에서 결정 리간드 8N6(회색)과 재도킹 Pioglitazone(초록)의 3D 포즈를 py3Dmol로 렌더링한 것으로, 단방향 최근접 중원자 거리 RMS 0.95 Å의 포즈 재현성을 시각적으로 확인한다. 그림 4(b)는 거울상 입체이성질체 쌍 CHEMBL358058(청록)과 CHEMBL142221(주황)의 포즈를, 그림 4(c)는 CHEMBL5314241(마젠타)의 포즈를, 그림 4(d)는 최종 후보 CHEMBL184599(주황)의 포즈를 각각 보여준다. CHEMBL358058과 CHEMBL142221은 실험적 광학회전 측정값이 없는 거울상 입체이성질체 쌍이므로 임의의 (+)/(-) 부호를 부여하지 않는다.

[TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교]
| ID | 5Y2O / 2XKW Aff (kcal/mol) | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG |
|---|---|---|---|---|---|
| PIOGLITAZONE_CTRL | -7.62 / -7.69 | 0.9496 | 7.470 | — | — |
| ROSIGLITAZONE_CTRL | -6.49 / -7.03 | 0.9184 | 6.343 | — | — |
| CHEMBL5314241 | -7.21 / -5.24 | 0.7005 | 6.995 | 0.823 | 0.082 / 0.183 |
| CHEMBL358058 | -7.77 / -6.73 | 0.8671 | 6.394 | 0.743 | 0.048 / 0.130 |
| CHEMBL142221 | -6.83 / -7.95 | 0.8065 | 6.386 | 0.743 | 0.044 / 0.146 |
| CHEMBL184599 | -6.69 / -6.75 | 0.7155 | 6.235 | 0.806 | 0.162 / 0.146 |
| CHEMBL1077087 | -6.13 / -6.51 | 0.8922 | 6.038 | 0.757 | 0.168 / 0.169 |

표 4의 최종 우선 검토 후보 5종은 5Y2O 도킹에서 Vina Affinity ≤ -6.0 kcal/mol, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0의 3중 필터를 누적 적용하여 통과한 집합이다(13종, 11종, 5종 순차 축소). 세 기준(Vina Affinity, CNN Pose Score, CNN Affinity)을 순차적으로 누적 적용하여 통과한 집합이며, 각 기준의 개별 통과 건수를 합한 값이 아니다. 대조군 2종의 QED 및 DILI/hERG 열은 파이프라인에서 측정되지 않은 항목이므로 —로 표기한다. CHEMBL5314241은 5Y2O Affinity -7.21 kcal/mol, CNN Affinity 6.995로 3중 필터를 통과하였으나 2XKW 교차 도킹 Affinity -5.24 kcal/mol로 해당 기준에 미달하였다. CHEMBL358058은 5Y2O Affinity -7.77 kcal/mol로 가장 강한 Vina 결합 친화도를 보였고 2XKW에서도 통과 기준을 충족하였다. CHEMBL142221은 2XKW 교차 도킹에서 -7.95 kcal/mol로 5Y2O(-6.83)보다 강한 친화도를 보여 두 구조 간 차이를 보였다. 최종 5종은 5Y2O의 3중 기준으로 선정하였으며, 선정 후 수행한 2XKW 교차 도킹에서는 동일 기준 통과가 2/5종(CHEMBL358058, CHEMBL142221)이다. CHEMBL5314241·CHEMBL184599·CHEMBL1077087은 각각 Affinity·CNN Pose Score·CNN Affinity 기준에서 2XKW에 미달하였다.

[FIGURE: fig5_gnina_docking_comparison.png | 그림 5. (a) PDB 5Y2O 주 구조 대 PDB 2XKW 교차 도킹 친화도 일관성 비교 및 (b) 5Y2O 3D CNN Affinity·CNN Pose Score 비교.]

그림 5(a)는 양성 대조군 2종과 최종 5종의 PDB 5Y2O(진파랑) 대 PDB 2XKW(하늘색) -Vina Affinity를 비교하며, 주황 점선(-6.0 kcal/mol)이 3중 필터의 Affinity 기준을 표시한다. Pioglitazone은 두 구조에서 모두 -7.6 kcal/mol 내외로 가장 일관된 강한 친화도를 보였고, CHEMBL358058과 CHEMBL142221은 5Y2O와 2XKW 간 친화도 차이(각각 -7.77 vs -6.73, -6.83 vs -7.95)를 보여 거울상 쌍이 포켓 내에서 서로 다른 결합 방향을 취할 가능성을 시사한다. 교차 도킹은 5Y2O로 최종 5종을 선정한 후 구조 민감성을 평가하기 위해 수행되었으며, 2XKW에서 3중 기준을 모두 충족한 것은 2/5종이다. 그림 5(b)는 동일한 대조군·최종 후보의 5Y2O 3D CNN Affinity(실선 막대)와 CNN Pose Score × 10(빗금 막대)을 비교하며, Pioglitazone이 CNN Pose Score 0.9496으로 가장 높은 포즈 신뢰도를, CHEMBL1077087이 CNN Pose Score 0.8922로 최종 후보 중 가장 높은 포즈 점수를 기록하였다.

[FIGURE: fig6_pocket_residue_contacts.png | 그림 6. 양성 대조군과 최종 후보 5종이 PDB 5Y2O 포켓의 주요 아미노산 잔기 19개에 대해 보이는 최소 중원자 접촉 거리 행렬(6.0 Å 미만 값만 표기하고 상한으로 제한된 칸은 비움).]

그림 6의 접촉 거리 행렬은 양성 대조군과 최종 5종이 PDB 5Y2O 포켓의 주요 아미노산 잔기 19개에 대해 보이는 최소 중원자 접촉 거리(6.0 Å 미만 값만 표기, 상한으로 제한된 칸은 비움)를 보여준다. Pioglitazone은 SER289(2.6 Å), TYR327(2.7 Å), HIS449(2.8 Å), TYR473(2.9 Å)의 TZD 전형적 극성 네트워크에 결합한다. CHEMBL5314241도 SER289(2.98 Å), TYR327(2.84 Å), HIS449(3.37 Å) 주변에 근접 접촉을 보이며, 나머지 네 후보의 CYS285, ILE341, LEU330, GLU259, SER342, ARG280 중심 arm II/β-sheet 서브포켓 접촉과 구분된다. 최소 중원자 접촉 거리만으로는 수소결합 형성, 작용제 활성, 또는 부모 결합 모드 보존을 확정할 수 없다.

### 4.3. 최종 5종 후보별 핵심 지표 및 ADMET 안전성 프로파일

[FIGURE: fig7_final_structures.png | 그림 7. 양성 대조군 Pioglitazone과 최종 우선 검토 후보 5종의 2D 화학 구조 및 핵심 지표(5Y2O Affinity, CNN Pose Score, QED) 카드.]

그림 7은 양성 대조군 Pioglitazone과 최종 우선 검토 후보 5종의 2D 화학 구조 및 핵심 지표(5Y2O Affinity, CNN Pose Score, QED) 카드를 2×3 배열로 제시한다. REINVENT4 생성 유도체는 이 그림에 포함하지 않고 5절에서 방법과 결과를 소개한 뒤 다룬다.

- **CHEMBL5314241**: methoxy-hydroxypyridine 및 bicyclic diamine carboxylic acid 골격을 가지며, 5Y2O Affinity -7.21 kcal/mol, CNN Pose Score 0.7005, CNN Affinity 6.995로 3중 도킹 필터를 통과하였다. QED 0.823으로 최종 5종 중 가장 높고, Solubility_AqSolDB -2.02 logS로 수용해도가 CHEMBL184599(-1.94 logS)와 함께 양호한 편이다. hERG 0.183은 0.20 기준에 근접하여 5.1절에서 REINVENT4 1차 탐색 시 이 부모에서 파생된 분자들이 hERG 탈락에 집중된 원인이 되었다.

- **CHEMBL358058**: cyclohexanone과 bridged tricyclic alcohol 구조를 가진 거울상 입체이성질체 쌍 중 하나로, 5Y2O Affinity -7.77 kcal/mol로 최종 5종 중 가장 강한 Vina 결합 친화도를 기록하였다. CNN Pose Score 0.8671, CNN Affinity 6.394로 3중 필터를 통과하였고, QED 0.743, Solubility_AqSolDB -3.22 logS, hERG 0.130으로 예측 hERG 위험도가 최종 5종 중 가장 낮다. CHEMBL142221과 거울상 쌍이며 실험적 광학회전 측정값이 없어 (+)/(-) 부호를 부여하지 않는다.

- **CHEMBL142221**: CHEMBL358058과 cyclohexanone·bridged tricyclic alcohol 구조의 거울상 입체이성질체 쌍으로, 5Y2O Affinity -6.83 kcal/mol, CNN Pose Score 0.8065, CNN Affinity 6.386으로 3중 필터를 통과하였다. 2XKW 교차 도킹에서 -7.95 kcal/mol로 5Y2O(-6.83)보다 강한 친화도를 보여, 거울상 쌍이 구조 간에 서로 다른 결합 선호도를 가질 수 있음을 시사한다. Solubility_AqSolDB -3.36 logS로 최종 5종 중 수용해도가 가장 낮고, hERG 0.146, DILI 0.044이다.

- **CHEMBL184599**: cyanopyrazoline-hydroxyadamantane 골격을 가지며, 5Y2O Affinity -6.69 kcal/mol, CNN Pose Score 0.7155, CNN Affinity 6.235로 3중 필터를 통과하였다. QED 0.806으로 CHEMBL5314241 다음으로 높고, Solubility_AqSolDB -1.94 logS로 최종 5종 중 수용해도가 가장 우수하다. hERG 0.146, DILI 0.162, AMES 0.103으로 독성 지표는 중간 수준이며, 2XKW 교차 도킹 Affinity는 -6.75 kcal/mol로 5Y2O(-6.69)와 유사한 친화도를 보였으나 CNN Pose Score 0.6202로 3중 기준(CNN Pose Score ≥ 0.70)에는 미달하였다.

- **CHEMBL1077087**: hexahydronaphthalene carboxylic acid 골격을 가지며, 5Y2O Affinity -6.13 kcal/mol로 3중 필터의 Affinity 기준(-6.0)에 근접하지만 통과하였다. CNN Pose Score 0.8922로 최종 5종 중 가장 높은 포즈 신뢰도, CNN Affinity 6.038로 3중 필터를 통과하였다. QED 0.757, Solubility_AqSolDB -2.94 logS, hERG 0.169, DILI 0.168이다.

[FIGURE: fig8_admet_safety_profile.png | 그림 8. (a) 최종 후보 5종의 QED 및 6개 ADMET-AI 흡수·저독성 프로파일 예측과 (b) 동일한 최종 후보 5종의 예측 수용해도(logS) 대 hERG 위험도 안전 마진 분포.]

그림 8(a)는 최종 후보 5종의 QED(계산 기술자)와 6개 ADMET-AI 흡수·저독성 프로파일(HIA_Hou, Bioavailability_Ma, DILI, hERG, AMES, ClinTox) 예측을 보여주며, 주황 점선(0.20)이 독성 상한 기준이다. 5종 모두 7개 기준을 통과하여 Stage 4 저독성 필터를 충족한 집단임을 확인할 수 있다. 그림 8(b)는 동일한 최종 후보 5종의 ADMET-AI 예측 수용해도(logS) 대 hERG 위험도 안전 마진 분포를 보여주며, CHEMBL184599(-1.94 logS)와 CHEMBL5314241(-2.02 logS)이 수용해도 측면에서 양호하고, CHEMBL358058(-3.22 logS)과 CHEMBL142221(-3.36 logS)이 상대적으로 낮은 수용해도를 보인다. hERG 예측 위험도는 CHEMBL358058(0.130)이 가장 낮아 0.20 기준 대비 안전 마진이 가장 넓고, CHEMBL5314241(0.183)이 0.20 기준에 가장 근접한다. 용해도는 실험 측정값이 아니라 ADMET-AI 예측 logS이다.

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

### 5.1. 1차 hERG 탈락 원인 진단 및 2차 5종 Seed 확장 대비

REINVENT4는 시퀀스 기반 생성 사전학습 모델(Mol2Mol 유사도 샘플링)이다(Loeffler et al., 2024). 1차 탐색은 3종 Seed(CHEMBL5314241 17종, CHEMBL358058 16종, CHEMBL142221 16종)로 49종을 생성한 뒤 QED 상위 10종을 사후 평가하였다. 평가 결과 상위 10종 전원이 부모 hERG 0.183이던 CHEMBL5314241 파생에 편중되었고, 10/10 전원 hERG > 0.2로 탈락하였다. 항목별 탈락은 hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10이며, 도킹 범위는 -7.58~+15.25 kcal/mol(REINV_044 입체 충돌 +15.25 kcal/mol 1건 포함)이다. 이 편중은 QED가 구조적 유사성이 높은 CHEMBL5314241 파생을 우선 선발하였고, 해당 부모의 hERG가 이미 경계값(0.183)에 가까워 파생 분자에서 hERG 기준 초과가 집중된 데 기인한다.

[TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교]
| 비교 항목 | 1차 탐색 | 2차 확장 탐색 |
|---|---|---|
| Seed 구성 | 3종 (CHEMBL5314241, CHEMBL358058, CHEMBL142221) | 5종 전체 (최종 후보 5종) |
| 생성 메커니즘 | RL 미적용 Mol2Mol 유사도 샘플링 | RL 미적용 Mol2Mol 유사도 샘플링 (5종 Seed 확장) |
| 생성 수 | 49종 | 184종 |
| 평가 방식 | QED 상위 10종 사후 평가 | 184종 전수 ADMET-AI 선스크리닝 후 ADMET 통과 60종 중 QED 상위 10종 선발 |
| ADMET 통과율 | 0/10 전원 hERG > 0.2 탈락 | 7종 ADMET 기준 통과 60/184 (32.6%) |
| 항목별 탈락 (1차 Top 10) | hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10 | — (전수 선스크리닝으로 사전 필터링) |
| 도킹 범위 | -7.58~+15.25 kcal/mol (REINV_044 입체 충돌 1건) | 입체 충돌 0건 |
| 상위 10종 재평가 범위 | 해당 없음 (사후 평가만 수행) | ADMET 통과 10/10, QED 상위 10종 재평가 완료 10/10, 동일 3중 도킹 필터 통과 5/10 |

[FIGURE: fig9_reinvent_tradeoff.png | 그림 9. (a) REINVENT4 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(hERG 10/10) 대 2차 전수 스크리닝 통과율(60/184) 및 (b) 5Y2O 도킹 친화도 대 hERG 안전성 분포.]

그림 9(a)는 REINVENT4 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10)와 2차 전수 ADMET-AI 스크리닝 통과율(60/184, 32.6%)을 대비한다. 1차 탈락의 핵심 원인은 QED 상위 10종이 모두 CHEMBL5314241 파생에 편중되었고, 이 부모의 hERG가 0.183으로 0.20 기준에 근접하여 파생 분자에서 hERG 기준 초과가 집중된 데 있다. 그림 9(b)는 5Y2O -Vina Affinity 대 hERG 위험도 분포를 보여주며, 2차 확장에서는 184종 전수에 ADMET-AI 스크리닝을 선적용하여 hERG 편중을 사전에 완화하였다.

### 5.2. 2차 ADMET 통과 대표 6종 도킹·GNN·MoLFormer 상위 10종 재평가 순환 검증

2차 확장은 RL 최적화 추가 없이 5종 전체 Seed로 Mol2Mol 샘플링을 184종으로 확장한 뒤, 184종 전수에 ADMET-AI 스크리닝을 선적용하여 7종 ADMET 기준 통과 60/184(32.6%)를 확보하였다. 이후 ADMET 통과 60종 중 QED 상위 10종에 한하여 Tox21 GNN 3종, MoLFormer-XL, GNINA 5Y2O 도킹을 재평가하는 순환 검증을 통해 상위 10종 ADMET 통과 10/10 및 재평가 완료 10/10을 기록하였고, 동일 3중 도킹 필터(Vina Affinity ≤ -6.0, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0) 통과는 5/10으로, 통과 ID는 REINVX_081, REINVX_035, REINVX_096, REINVX_173, REINVX_140이다. 927종 백분위 Consensus는 생성물에 재적용하지 않았다. 대표 6종의 결과는 다음과 같다.

[TABLE_TITLE: 표 6. REINVENT4 2차 확장 ADMET 통과 분자 대표 6종의 추가 모델 평가 결과]
| 신규 생성 ID | 부모 후보 | QED / logS | DILI / hERG | GAT / AFP / MF | 5Y2O Aff / CNN Score |
|---|---|---|---|---|---|
| REINVX_096 | CHEMBL358058 | 0.784 / -3.613 | 0.047 / 0.132 | 0.043 / 0.060 / 0.676 | -7.66 / 0.9095 |
| REINVX_173 | CHEMBL358058 | 0.783 / -3.548 | 0.079 / 0.132 | 0.066 / 0.064 / 0.697 | -7.40 / 0.9004 |
| REINVX_140 | CHEMBL184599 | 0.776 / -1.824 | 0.182 / 0.147 | 0.039 / 0.043 / 0.652 | -7.30 / 0.8247 |
| REINVX_081 | CHEMBL184599 | 0.806 / -1.993 | 0.154 / 0.123 | 0.038 / 0.048 / 0.615 | -6.99 / 0.8295 |
| REINVX_035 | CHEMBL358058 | 0.784 / -3.734 | 0.048 / 0.136 | 0.043 / 0.060 / 0.666 | -6.78 / 0.7184 |
| REINVX_128 | CHEMBL5314241 | 0.827 / -1.839 | 0.071 / 0.110 | 0.054 / 0.046 / 0.672 | -5.79 / 0.5935 |

표 6의 REINVX_096과 REINVX_173은 부모 CHEMBL358058(5Y2O Affinity -7.77, CNN Pose Score 0.8671, CNN Affinity 6.394) 대비 Vina Affinity가 각각 -7.66, -7.40으로 소폭 약화되었으나, CNN Pose Score(0.9095, 0.9004 vs 부모 0.8671)와 CNN Affinity(6.756, 6.706 vs 부모 6.394)가 향상된 사례이다. REINVX_140은 부모 CHEMBL184599(5Y2O Affinity -6.69, CNN Pose Score 0.7155, CNN Affinity 6.235) 대비 세 도킹 지표 모두 개선되었다(-7.30 / 0.8247 / 6.845). REINVX_081도 CHEMBL184599 대비 Vina(-6.99 vs -6.69)와 CNN Pose Score(0.8295 vs 0.7155)가 개선되었다. QED/logS 열에서 QED는 RDKit 계산값이며, logS는 Solubility_AqSolDB의 ADMET-AI 예측값으로, REINVX_140(-1.824 logS)과 REINVX_081(-1.993 logS)이 수용해도 측면에서 양호하다.

[FIGURE: fig10_reinvent_parent_derivative.png | 그림 10. (a) 부모 후보(CHEMBL358058, CHEMBL184599)에서 유도체(REINVX_096, REINVX_140)로의 2D 구조 변환 및 (b) 재평가 핵심 지표 변화량 비교.]

그림 10(a)는 부모 후보 CHEMBL358058과 CHEMBL184599에서 REINVENT4 유도체 REINVX_096과 REINVX_140으로의 2D 구조 변환을 비교한다. 그림 10(b)는 유도체 3종(REINVX_096, REINVX_173, REINVX_140)의 부모 대비 재평가 5대 지표 변화량(유도체 − 부모, > 0 개선)을 막대 차트로 보여준다. REINVX_096과 REINVX_173은 Vina Affinity 변화량이 음수(소폭 약화)이나 CNN Pose Score와 CNN Affinity 변화량이 양수(향상)이며, REINVX_140은 세 도킹 지표 모두 양수 변화를 보였다.

## 6. 종합 결론

제2형 당뇨병(MONDO_0005148)의 PPARG(P37231, PDB 5Y2O/2XKW) 표적에 대해 ChEMBL 37의 2,897,819종 화합물로부터 선별·평가 6개 모델(ADMET-AI Chemprop D-MPNN, Tox21 GNN 3종인 GCN·GAT·AttentiveFP, IBM MoLFormer-XL, GNINA v1.3.3)과 생성 1개 모델(REINVENT4 Mol2Mol, 총 7개)로 구성된 비합산 다단계 가상 스크리닝 파이프라인을 적용하여 비-TZD 계열 골격의 최종 우선 검토 후보 5종(CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087)을 도출하였다. 이 5종은 927개 골격 대표 백분위 Consensus(상위 30종)를 거쳐 5Y2O 도킹 3중 필터(Vina Affinity ≤ -6.0, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0)를 모두 통과하였고, Pioglitazone 재도킹 단방향 최근접 중원자 거리 RMS 0.95 Å의 포즈 재현성 확인을 수행하였다. 2XKW 교차 도킹은 5Y2O로 최종 5종을 선정한 후 구조 민감성 평가 목적으로 수행되었으며, 3중 기준을 모두 통과한 것은 2/5종이다.

5종 전체 Seed 기반 REINVENT4 2차 확장(Mol2Mol 유사도 샘플링, RL 미적용)에서는 184종 생성 후 전수 ADMET-AI 선스크리닝으로 7종 ADMET 기준 통과 60/184(32.6%)를 확보하고, ADMET 통과 60종 중 QED 상위 10종에 한하여 Tox21 GNN 3종·MoLFormer-XL·GNINA 5Y2O 도킹을 재평가하는 순환 검증을 통해 상위 10종 ADMET 통과 10/10 및 재평가 완료 10/10을 기록하였으며, 동일 3중 도킹 필터 통과는 5/10(REINVX_081, REINVX_035, REINVX_096, REINVX_173, REINVX_140)이다. 특히 REINVX_096, REINVX_173, REINVX_140은 부모 대비 3D CNN 결합 지표(CNN Pose Score, CNN Affinity)에서 개선을 보여, 시퀀스 기반 생성 모델이 포즈 품질과 친화도를 미세 조정할 수 있음을 보여주었다. 모든 결과는 모델 예측 기준 우선 검토 후보로서의 의의이며, 실제 결합 친화도와 생물학적 활성은 후속 실험 검증이 필요하다.

## 7. 반복 개선 이력, 한계점 및 후속 검토 제안

### 7.1. 오류·한계 해결 이력

파이프라인 구축과 검증 과정에서 발생한 주요 시행착오를 원인 진단과 개선 조치 중심으로 정리하였다.

[TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력]
| 오류·시행착오 항목 | 발생 단계 | 원인 진단 | 개선 조치 | 적용 결과 |
|---|---|---|---|---|
| 육플루오린화 인산염 등 무기·착염 SMILES 파싱 실패 | Stage 1 | F[PH](F)(F)(F)(F)F, F[AsH](F)(F)(F)(F)F 등 RDKit 원자가 파싱 불가 사례 15건 발생 | 무기·착염 SMILES 파싱 실패 건을 별도 실패 행으로 분리 보존하는 전처리 검증 규칙 도입 | 실패 15건 분리 보존, Stage 0 = Stage 1 유효 + 실패 산술 일치 검증 고정 |
| Tox21 GNN(GCN) 추론 중단 | Stage 6 | DGL-LifeSci 사전학습 GCN_canonical_Tox21 실행 시 고립 원자 노드 진입 차수 0 오류 | 분자 그래프 생성 시 사전학습 가중치 규격에 맞춰 자기 루프(add_self_loop=True) 명시 | 골격 대표 927종 + 양성 대조군 2종(총 929종) 전수 NR-PPAR-gamma 활성 확률 추론 완료 |
| 다중 모델 점수 단순 합산 위험 | Stage 6 | GNN 활성 확률(0~1)과 MoLFormer-XL 코사인 유사도의 척도·분포 차이로 특정 모델 순위 지배 위험 | 물리량이 다른 원시 점수 합산 배제, 927종 내 모델별 백분위 순위 기반 비합산 Consensus 규칙 설계 | 4개 모델 모두 상위 30% 7종, 3개 이상 168종 포함 다중 모델 일관성 확보 상위 30종 선별 |
| CHEMBL2373953 3D 컨포머 임베딩 실패 및 입체 충돌 | Stage 7 | 후보 30종 중 1종 다중 고리 변형으로 RDKit 3D 컨포머 임베딩 실패(embed_failed), 완료 29종 중 10종 포켓 입체 충돌(Aff > 0) | 임베딩 실패와 포즈 탐색 입체 충돌 분리 기록, 3중 도킹 필터 및 2XKW 교차 도킹 적용 | 임베딩 실패 1종과 입체 충돌 10종 제외, 5Y2O로 5종 선정, 2XKW 교차 도킹에서 동일 3중 기준 2/5종 통과 |
| REINVENT4 사전학습 모델 로드 실패 | 5절 1차 | 기본 mol2mol_medium_similarity.prior 아카이브 손상 | 실행 전 체크포인트 아카이브 무결성 검증, 호환 가능한 PubChem ECFP4 기반 REINVENT4 사전학습 가중치 번들 교체 | Mol2Mol 유사도 샘플링 파이프라인 정상 초기화, 시드 기반 유도체 생성 안정적 가동 |
| REINVENT4 1차 hERG 편중 탈락 | 5절 1차 | 3종 Seed 49종 생성 후 QED 상위 10종이 모두 CHEMBL5314241 파생에 편중, 부모 hERG 0.183 경계로 10/10 전원 hERG > 0.2 탈락 | 2차 탐색에서 최종 5종 전체로 Seed 확대, 184종 샘플링 후 전수 ADMET-AI 선스크리닝 적용 | 7종 ADMET 기준 통과 60/184(32.6%) 확보, 단일 부모 골격 편중과 hERG 탈락 병목 해소 |
| REINVENT4 2차 후보 검증 범위 일관성 | 5절 2차 | 생성 분자를 도킹 점수로만 평가 시 초기 후보 선별 다중 모델 기준과 일관성 결여 | 2차 ADMET 통과 60종 중 QED 상위 10종에 한하여 Tox21 GNN 3종, MoLFormer-XL, GNINA 5Y2O 도킹 재평가, Vina와 3D CNN 지표 변화 분리 평가 | 상위 10종 ADMET 통과 10/10 및 재평가 완료 10/10, 동일 3중 도킹 필터 통과 5/10, REINVX_096·REINVX_173·REINVX_140 부모 대비 3D CNN 지표 개선 확인 |
| Solar Pro 4 장문 보고서 생성 및 게이트 검증 | 보고서 생성 | 높은 추론 강도 설정 시 추론 토큰 소진으로 본문 잘림, 축약 과정에서 1·2차 생성 조건 혼동 등 미세 사실 오류 발생 | reasoning_effort: low(max_tokens ≥ 32768) 고정, 22-Point 자동 품질·팩트·수치·인용 실재성 검증 루프 통합 | 본문 잘림 없이 원자료 CSV/JSON과 수치·인용·서식 정합하는 20쪽 이하 재현 보고서 생성 체계 확립 |

### 7.2. 한계점 및 후속 검토 제안

파이프라인에서 도출된 결과는 모델 예측 기준 우선 검토 후보이며, 각 모델·방법이 실제로 다루는 물리·생물학적 범위와 후속 검증이 필요한 지점을 다음과 같이 정리한다.

- **모델 예측 출력의 해석 범위**: ADMET-AI의 흡수·독성 확률, Tox21 GNN의 NR-PPAR-gamma 활성 확률, MoLFormer-XL의 대조군 코사인 유사도, GNINA의 Vina Affinity·CNN Pose Score·CNN Affinity는 각각 서로 다른 학습 데이터와 출력 척도를 가진 예측값이다. 이 지표들은 결합 친화도의 절대적 물리량이 아니라 상대적 순위·패턴 해석을 위한 모델 출력이며, 실제 결합 자유 에너지와 생물학적 활성은 실험 측정이 필요하다.

- **학습 데이터 분포와 화학 공간 범위**: ADMET-AI와 Tox21 GNN은 공개된 실험 데이터 분포에 기반하여 학습되었으므로, 학습 데이터에 충분히 반영되지 않은 화학 공간 영역에서는 예측 불확실성이 커질 수 있다. 본 파이프라인이 탐색한 비-TZD 골격 중 일부는 기존 TZD 계열과 구조적 차이가 크므로, 모델 예측의 신뢰 구간이 넓을 가능성을 고려하여 해석한다.

- **강체 수용체 도킹의 구조적 범위**: GNINA 도킹은 PDB 5Y2O와 2XKW의 정적 구조에 대한 강체(rigid-body) 수용체 도킹으로, 측쇄 유연성과 수용체 구조 변화를 명시적으로 모델링하지 않는다. PPARG LBD는 리간드 결합 시 헬릭스 12의 위치 변화 등 구조적 재배열이 알려져 있으므로, 강체 도킹 결과는 결합 모드의 초기 가설로 해석하고 측쇄 유연성·수용체 구조 변화를 고려한 후속 분석이 필요하다.

- **분자 동역학(MD) 및 합성 접근성(SA) 후속 검토 제안**: 최종 후보와 REINVENT4 유도체의 결합 안정성을 평가하려면 PPARG LBD와의 복합체에 대한 분자 동역학 시뮬레이션으로 포즈 안정성과 결합 자유 에너지 추정이 후속 검토될 수 있다. 또한 생성 분자의 실제 합성 가능성을 평가하기 위해 합성 접근성 점수(SA score)와 Retrosynthesis 분석이 병행될 수 있으며, 이는 계산 기반 우선 검토 후보를 실험 합성 후보로 전환하는 단계에서 중요하다.

- **실험 검증 제안**: 모델 예측 기준 우선 검토 후보 5종과 REINVENT4 유도체의 PPARG 결합 및 기능적 활성은 생체외(in vitro) 결합 assay, 세포 기반 PPARG 전사 활성 assay, 그리고 필요한 경우 구조 생물학적 검증(예: 공동 결정화 또는 결합 포켓 돌연변이 분석)으로 후속 검증될 수 있다. ADMET 예측에서 hERG 경계값을 보인 CHEMBL5314241과 그 유도체는 실험적 hERG 채널 차단 assay로 안전성 프로필을 직접 확인하는 것이 바람직하다.

## 8. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (MONDO_0005148) and PPARG (ENSG00000132170) overall association evidence. https://platform.opentargets.org/disease/MONDO_0005148 (Association score documentation: https://platform-docs.opentargets.org/associations; Accessed 2026-12-04)
2. UniProt Consortium. Peroxisome proliferator-activated receptor gamma (PPARG_HUMAN, P37231). https://www.uniprot.org/uniprotkb/P37231 (Accessed 2026-12-04)
3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (5Y2O, 1.801 Å) and Ligand binding domain of human PPAR-gamma in complex with pioglitazone (2XKW, 2.02 Å). https://www.rcsb.org/structure/5Y2O; https://www.rcsb.org/structure/2XKW (Accessed 2026-12-04)
4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Research, 52(D1), D1180–D1192. https://doi.org/10.1093/nar/gkad1004 (PMID:37933841)
5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics, 40(7), btae416. https://doi.org/10.1093/bioinformatics/btae416 (PMID:38913862)
6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. ACS Omega, 6(41), 27233–27238. https://doi.org/10.1021/acsomega.1c04017 (PMID:34693143)
7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties. Nature Machine Intelligence, 4, 1256–1264. https://doi.org/10.1038/s42256-022-00580-7
8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. Journal of Cheminformatics, 13, 43. https://doi.org/10.1186/s13321-021-00522-2 (PMID:34108002)
9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. Journal of Cheminformatics, 16, 20. https://doi.org/10.1186/s13321-024-00812-5 (PMID:38383444)
10. Nesto, R. W. et al. (2003). Thiazolidinedione use, fluid retention, and congestive heart failure: a consensus statement from the American Heart Association and American Diabetes Association. Circulation, 108(23), 2941–2948. https://doi.org/10.1161/01.CIR.0000103683.99399.7E (PMID:14662691)
11. Loke, Y. K., Singh, S., & Furberg, C. D. (2009). Long-term use of thiazolidinediones and fractures in type 2 diabetes: a meta-analysis. CMAJ, 180(1), 32–39. https://doi.org/10.1503/cmaj.080486 (PMID:19073651)