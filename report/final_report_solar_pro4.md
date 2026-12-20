# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

본 보고서는 제2형 당뇨병(Type 2 Diabetes Mellitus, MONDO_0005148)의 핵수용체 표적인 PPARG(Peroxisome proliferator-activated receptor gamma, P37231)를 대상으로, ChEMBL 37의 2,897,819개 저분자 후보로부터 4종 아키텍처 7개 모델을 활용한 다단계 가상 스크리닝을 수행한 결과를 정리한다. Open Targets 종합 연관 점수 0.861을 근거로 PPARG를 선정하고, 결정 구조 PDB 5Y2O(1.801 Å, 리간드 8N6)와 교차 검증용 PDB 2XKW(2.02 Å)를 함께 사용하였다[1][2][3]. ADMET-AI 안전성 필터, Tox21 GNN 3종 및 IBM MoLFormer-XL의 다중 모델 Consensus, GNINA GPU 도킹을 순차적으로 적용하여 최종 5종의 우선 검토 후보를 도출하였으며, REINVENT4 1차 탐색의 hERG 전원 탈락 문제를 2차 5종 Seed Mol2Mol 확장으로 보완하여 184종 중 60종(32.6%)의 엄격 ADMET 통과 분자를 확보하였다[5][7][8][9].

모든 결론은 모델 예측 기준에 근거한 우선 검토 후보이며, 실험적 활성 측정이나 결합 친화도 검증이 수반되지 않은 예측 단계의 결과임을 명시한다. 특히 도킹 친화도(Vina Affinity), 3D CNN Pose Score, CNN Affinity는 서로 다른 물리량을 나타내므로 임의 합산하지 않았고, Tox21 GNN 출력은 NR-PPAR-gamma 활성 확률, MoLFormer-XL 출력은 대조 약물과의 코사인 유사도로 해석하였다[6][7]. 아래 본문은 그림 10종과 표 7종이 보여주는 수치 패턴을 짧게 해설하는 방식으로 구성한다. 완결된 소규모 표 1과 2는 제목만 제시하였으며, 발췌 및 요약 표 3부터 7까지는 캡션 괄호에 원본 산출물 출처를 병기하였다.

## 2. 질병, 표적 단백질 및 3D 구조 선정 근거

### 2.1. Open Targets 기반 GCK 대 PPARG 비교

제2형 당뇨병(Type 2 Diabetes Mellitus, MONDO_0005148)의 저분자 약물 표적 후보로 PPARG와 GCK(Glucokinase)를 Open Targets 플랫폼에서 비교하였다. 두 표적 모두 종합 연관 점수가 0.861과 0.868로 높았으나, GCK는 승인된 양성 대조군 약물 수와 ChEMBL 활성 데이터 규모가 PPARG보다 작아 가상 스크리닝의 참조 기준이 부족하였다. 이에 PPARG를 주 표적으로 선정하고, 인슐린 감수성 개선 방향의 신규 골격 탐색을 목표로 삼았다[1].

**[TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교]**

| 비교 항목 | PPARG | GCK |
|---|---|---|
| 표적 기호 | PPARG | GCK |
| Ensembl ID | ENSG00000132170 | ENSG00000106633 |
| Open Targets 종합 연관 점수 | 0.861 | 0.868 |
| 선정 방향 / 제외 사유 | Agonist; 인슐린 감수성 개선 및 ADMET 안전성 개선 신규 골격 | 승인 양성 대조군 약물 및 ChEMBL 활성 데이터 규모가 PPARG보다 작음 |
| 참조 URL | https://platform.opentargets.org/target/ENSG00000132170 | https://platform.opentargets.org/target/ENSG00000106633 |

PPARG의 Open Targets 종합 연관 점수 0.861은 여러 근거 유형을 통합한 값이며, 특정 유전학적 근거의 신뢰도 점수로 해석하지 않는다[1]. GCK의 점수 0.868이 수치상 근소하게 높음에도 불구하고, 본 파이프라인이 요구하는 양성 대조군 대비 도킹 검증과 ChEMBL 기반 활성 데이터의 풍부함을 고려하여 PPARG를 선택하였다.

### 2.2. PDB 5Y2O 주 구조와 PDB 2XKW 교차 구조 선정 근거

PPARG 리간드 결합 도메인(LBD)의 주 구조로는 인간 야생형(human wild-type) X선 결정 구조 PDB 5Y2O(분해능 1.801 Å, 돌연변이 0건)를 사용하였다. 결합 포켓 중심은 사슬 A의 x=-48.350, y=-2.169, z=78.208이며, 결정 리간드는 (S)-Pioglitazone(8N6)이다[3]. 강체(rigid-body) 도킹의 한계를 보완하기 위해 두 번째 Human WT 구조인 PDB 2XKW(2.02 Å)를 교차 도킹 대상으로 함께 사용하여, 주 구조에서 선별된 후보가 다른 결정 환경에서도 일관된 결합 모드를 보이는지 확인하였다[3].

PDB 5Y2O와 2XKW는 모두 인간 야생형 PPARG LBD이지만, 결정화 조건과 리간드 결합 형태에 따라 포켓 잔기의 배열과 유연성이 다를 수 있다. 따라서 2XKW 교차 도킹 결과는 주 구조 도킹과 함께 결합 친화도 추정의 구조적 강건성을 점검하는 보조 지표로 해석한다.

## 3. Virtual Screening 파이프라인 및 모델 선정 근거

### 3.1. 계산 자원 제약과 4종 아키텍처 7개 모델 사양

ChEMBL 37의 2,897,819개 분자에 대해 ADMET-AI 예측을 580개 청크로 나누어 수행한 뒤, 4종 아키텍처 7개 모델로 다단계 스크리닝을 구성하였다. Tox21 GNN 계열 3종(GCN, GAT, AttentiveFP)은 NR-PPAR-gamma 활성 확률을 예측하고, IBM MoLFormer-XL은 Pioglitazone 및 Rosiglitazone과의 코사인 유사도를 산출하며, GNINA 1.3.3은 GPU 기반 3D 도킹을 담당한다[5][6][7][8]. ADMET-AI는 흡수·분포·대사·배설·독성(ADMET) 프로파일을 일괄 예측한다[5].

**[TABLE_TITLE: 표 2. 가상 스크리닝 파이프라인 구성 모델 사양 및 선정 근거]**

| 모델 | 아키텍처 유형 | 예측 과제 | 학습·참조 데이터 | 선정 근거 |
|---|---|---|---|---|
| ADMET-AI | Chemprop 방향성 메시지 전달 신경망(D-MPNN) 및 RDKit 기술자 결합 MLP | HIA, 생체이용률, 수용해도, DILI, hERG, AMES, ClinTox | 대규모 화합물 ADMET 데이터셋[5] | 초기 대규모 필터로 안전성·흡수 불량 분자 조기 제거 |
| Tox21 GNN-GCN | 그래프 합성곱 신경망 | NR-PPAR-gamma 활성 확률 | Tox21 계열 핵수용체 활성 데이터[6] | PPARG 활성 예측 3종 중 하나로 골격 대표 백분위 Consensus 구성 |
| Tox21 GNN-GAT | 그래프 주의 신경망 | NR-PPAR-gamma 활성 확률 | Tox21 계열 핵수용체 활성 데이터[6] | GCN·AttentiveFP와 상호 보완적인 그래프 주의 기반 예측 |
| Tox21 GNN-AttentiveFP | 어텐티브 핑거프린트 GNN | NR-PPAR-gamma 활성 확률 | Tox21 계열 핵수용체 활성 데이터[6] | 분자 그래프의 장거리 의존성에 민감한 PPARG 활성 추정 |
| IBM MoLFormer-XL | 시퀀스 기반 트랜스포머 사전학습 모델 | Pioglitazone·Rosiglitazone 대비 코사인 유사도 | 대규모 화합물 시퀀스 사전학습[7] | 대조 약물과의 화학적 유사도를 임베딩 공간에서 정량화 |
| GNINA 1.3.3 | 3D CNN 기반 분자 도킹 | Vina Affinity, CNN Pose Score, CNN Affinity | PDB 5Y2O 리간드 8N6 기준 자동 박스[8] | GPU 가속 도킹으로 결합 포즈·친화도 추정 및 교차 도킹 검증 |
| REINVENT4 | 시퀀스 기반 생성 모델(Mol2Mol) | Seed 분자 기반 유사도 샘플링 및 ADMET 최적화 탐색 | Seed 5종의 ChEMBL 분자[9] | 1차 hERG 탈락 이후 5종 Seed 확장으로 화학 공간 보완 |

각 모델의 원시 점수(raw score)는 물리량과 척도가 서로 다르므로 임의 합산하지 않았다. Consensus 단계에서는 모델별 점수를 백분위(0~1, 높을수록 우수)로 환산하고, 상위 30%(pct_rank ≥ 0.70) 진입 모델 수를 기준으로 정렬하였다. 이 원칙은 3.2절과 4.1절에서 다시 적용한다.

**[FIGURE: fig1_screening_funnel.png | 그림 1. (a) 4종 아키텍처 7개 모델 가상 스크리닝 워크플로 모식도 및 (b) ChEMBL 원시 데이터부터 최종 우선 후보까지의 단계별 로그 축소 funnel.]**

그림 1(a)는 ADMET-AI 초기 필터에서 Tox21 GNN 3종과 MoLFormer-XL의 Consensus, GNINA 도킹, REINVENT4 생성 확장으로 이어지는 4종 아키텍처 7개 모델의 흐름을 보여준다. 그림 1(b)의 funnel은 Stage 0의 2,897,819개에서 Stage 7의 도킹 완료 29개까지 각 단계가 로그 스케일로 후보를 축소하는 모습을 나타낸다. Stage 1 대비 Stage 4 저독성 단계까지의 누적 제거율 99.94%(직전 단계 대비 통과율 0.32%)로 초기 ADMET-AI 필터가 전체 후보를 크게 압축하고, 저독성·골격 대표화·Consensus 단계가 추가로 압축하는 구조가 두드러진다.

### 3.2. 단계별 후보 수·실패 기록

Stage 0에서 Stage 7까지의 후보 수 변화와 실패 기록을 정리한다. Stage 1에서는 RDKit이 SMILES를 파싱하지 못한 15건이 실패 행으로 기록되었고, Stage 4의 저독성 필터(DILI·hERG·AMES·ClinTox 모두 0.2 이하)를 통과한 1,720건에서 중복을 제거한 뒤 Stage 5에서 골격당 QED 상위 2종씩 927종의 골격 대표를 선정하였다. Stage 6 Consensus로 30종을 선별하고, Stage 7에서 GNINA GPU 도킹을 수행하여 29종이 완료되었으며 1종(CHEMBL2373953)은 RDKit 3D 컨포머 임베딩 실패로 도킹 전 제외되었다.

**[TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약 (출처: experiment/counts.csv, experiment/audit.csv, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv)]**

| 단계 | 후보 수 | 주요 필터 규칙 | 통과율 | 실패·제외 기록 |
|---|---|---|---|---|
| Stage 0: ChEMBL ADMET-AI Raw | 2,897,819 | 580개 청크 ADMET-AI 예측 | — | — |
| Stage 1: Valid ADMET-AI | 2,897,804 | status = ok | 99.9995% | 15건 invalid_smiles(RDKit 파싱 실패) |
| Stage 2: Ro5 + MW + QED | 1,150,333 | Lipinski 4건 충족, 200 ≤ MW ≤ 500, QED ≥ 0.6 | 39.7% | — |
| Stage 3: 경구 흡수·수용해도 | 532,797 | HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility_AqSolDB ≥ -4.0 | 46.3% | — |
| Stage 4: 저독성 | 1,720 | DILI ≤ 0.2, hERG ≤ 0.2, AMES ≤ 0.2, ClinTox ≤ 0.2 (중복 제거) | 0.32% | — |
| Stage 5: Bemis–Murcko 골격 대표 | 927 | 골격당 QED 상위 2종(747개 고유 골격) | 53.9% | — |
| Stage 6: 다중 모델 Consensus 상위 30종 | 30 | Tox21 GNN 3종 + MoLFormer-XL 백분위 Consensus | 3.2% | — |
| Stage 7: GNINA GPU 도킹 완료 | 29 | PDB 5Y2O 자동 박스, exhaustiveness=8, seed=42 | 96.7%(30종 중) | CHEMBL2373953 embed_failed(RDKit 3D 컨포머 임베딩 실패) |

Stage 7의 도킹 대상은 후보 30종과 양성 대조군 2종(Pioglitazone, Rosiglitazone)을 합한 총 32종이며, 이 중 29종이 정상 완료되고 1종이 RDKit 3D 컨포머 임베딩 단계에서 실패하였다. 입체 충돌(Aff > 0 kcal/mol)은 ChEMBL 상위 30종 도킹 내역에서 10건 관찰되었으며, 이는 Stage 7의 5Y2O·2XKW 도킹 결과에 해당한다. REINVENT4 1차 탐색에서 보고된 REINV_044의 +15.25 kcal/mol 입체 충돌은 5.1절의 별도 내역으로, Stage 7 ChEMBL 도킹과는 구분된다.

**[FIGURE: fig2_scaffold_diversity.png | 그림 2. (a) Stage 4–5 분자량 대 LogP 화학 공간 분포(747개 고유 골격) 및 (b) 최종 후보의 청록색 Bemis–Murcko 골격 강조와 추출 골격 구조.]**

그림 2(a)는 Stage 4 저독성 통과 분자와 Stage 5 골격 대표의 분자량·LogP 분포를 함께 보여준다. 747개 고유 골격이 200~500 Da, LogP 0~4 구간에 비교적 밀집되어 있으며, 이는 Lipinski 규칙과 경구 흡수 필터를 동시에 통과한 화학 공간의 특성을 반영한다. 그림 2(b)는 최종 5종 우선 검토 후보의 Bemis–Murcko 골격을 청록색으로 강조하고, 각 골격 구조를 추출하여 비교한다. CHEMBL358058과 CHEMBL142221은 거울상 입체이성질체 쌍으로 동일 골격을 공유하고, CHEMBL5314241은 메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산 구조, CHEMBL184599는 시아노피라졸린-하이드록시아다만탄 골격, CHEMBL1077087은 바이사이클릭 옥타하이드로나프탈렌(데칼린계) 골격으로 서로 다른 화학 공간을 점유한다.

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

### 4.1. 927개 골격 대표 백분위 Consensus 규칙

Stage 5의 927종 골격 대표에 대해 Tox21 GNN 3종(GCN, GAT, AttentiveFP)과 IBM MoLFormer-XL의 4개 모델 점수를 각각 백분위(0~1, 높을수록 우수)로 환산하였다. 상위 30%(pct_rank ≥ 0.70)에 4개 모델 모두 진입한 분자는 7종, 3개 이상 진입한 분자는 168종이었다. 이 중 models_in_top30pct(내림차순), min_pct_rank(내림차순), median_pct_rank(내림차순), chembl_id(오름차순) 순으로 정렬하여 상위 30종을 GNINA 도킹 대상으로 선별하였다. 30종 모두가 4개 모델 전부 상위 30%인 것은 아니며, 모델 간 일치도가 높은 골격을 우선한 선별이다.

**[FIGURE: fig3_multimodel_consensus.png | 그림 3. (a) 927종 골격 대표의 Tox21 GNN 중앙 백분위 대 MoLFormer-XL 유사도 산점도와 (b) 상위 후보의 모델별 백분위 순위 히트맵.]**

그림 3(a)는 927종 골격 대표의 Tox21 GNN 3종 중앙 백분위와 MoLFormer-XL 최대 대조 유사도(cos_max_ctrl)의 산점도이다. 우상단(높은 PPARG 활성 백분위 + 높은 대조 약물 유사도)에 위치한 골격일수록 다중 모델 일치도가 높으며, 최종 5종이 이 영역에 집중되어 있다. 그림 3(b)의 히트맵은 상위 후보들의 모델별 백분위 순위를 색으로 나타내며, CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087이 4개 모델 전반에서 비교적 높은 백분위를 기록했음을 보여준다. 다만 MoLFormer-XL 유사도는 대조 약물과의 코사인 유사도이므로, PPARG 활성 자체를 직접 예측하는 지표가 아님에 유의한다[7].

### 4.2. 양성 대조군 재도킹, 3D 포켓 도킹 포즈 및 교차 도킹 검증

양성 대조군인 Pioglitazone(결정 리간드 8N6)과 Rosiglitazone을 PDB 5Y2O에 재도킹하여 도킹 파이프라인의 재현성을 확인하였다. Pioglitazone 재도킹의 중원자 최근접 RMS는 0.98 Å로, 결정 포즈를 잘 재현하였으며 SER289, TYR327, HIS449, TYR473과의 수소결합 네트워크를 복원하였다. 이 결과를 근거로 GNINA 자동 박스(--autobox_ligand 8N6)와 도킹 파라미터(exhaustiveness=8, seed=42)의 적정성을 판단하였다[8].

**[FIGURE: fig4_3d_docking_poses.png | 그림 4. py3Dmol로 렌더링한 PDB 5Y2O 결합 포켓 3D 도킹 포즈: (a) 결정 리간드 8N6 대 재도킹 Pioglitazone(RMS 0.98 Å), (b) 거울상 쌍 CHEMBL358058·CHEMBL142221, (c) CHEMBL5314241, (d) 부모 CHEMBL358058과 REINVX_096 중첩.]**

그림 4(a)는 PDB 5Y2O 결합 포켓에서 결정 리간드 8N6과 재도킹된 Pioglitazone의 중첩을 보여주며, RMS 0.98 Å로 포즈 재현이 우수함을 시각화한다. 그림 4(b)는 거울상 입체이성질체 쌍인 CHEMBL358058과 CHEMBL142221의 도킹 포즈를 나란히 보여주며, 두 분자가 동일 골격에서 입체중심 배열만 다른 관계를 나타낸다. 그림 4(c)는 CHEMBL5314241의 포즈, 그림 4(d)는 부모 CHEMBL358058과 REINVENT4 유도체 REINVX_096의 중첩을 보여준다. CHEMBL358058과 그 유도체들은 TZD(Thiazolidinedione) 대조군과 달리 CYS285, ILE341, LEU330, GLU259, SER342 중심의 arm II/β-sheet 소수성·극성 서브포켓을 점유하는 경향을 보인다.

**[TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교 (출처: experiment/step5_final_priority_candidates.csv, experiment/step5_cross_docking_2xkw.csv, experiment/step5_gnina_results.csv)]**

| ID | 5Y2O Aff / 2XKW Aff (kcal/mol) | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG |
|---|---|---|---|---|---|
| PIOGLITAZONE_CTRL | -7.62 / -7.69 | 0.9496 | 7.470 | — | — / — |
| ROSIGLITAZONE_CTRL | -6.49 / -7.03 | 0.9184 | 6.343 | — | — / — |
| CHEMBL5314241 | -7.21 / -5.24 | 0.7005 | 6.995 | 0.823 | 0.082 / 0.183 |
| CHEMBL358058 | -7.77 / -6.73 | 0.8671 | 6.394 | 0.743 | 0.048 / 0.130 |
| CHEMBL142221 | -6.83 / -7.95 | 0.8065 | 6.386 | 0.743 | 0.044 / 0.146 |
| CHEMBL184599 | -6.69 / -6.75 | 0.7155 | 6.235 | 0.806 | 0.162 / 0.146 |
| CHEMBL1077087 | -6.13 / -6.51 | 0.8922 | 6.038 | 0.757 | 0.168 / 0.169 |

표 4의 대조군 2종(Pioglitazone, Rosiglitazone)은 실험적으로 확립된 양성 대조군으로, 본 파이프라인의 QED 및 DILI/hERG 예측 값을 비교하는 대상이 아니므로 해당 열을 '—'로 표기하였다. 최종 5종 중 CHEMBL358058은 5Y2O Aff -7.77 kcal/mol로 가장 강한 Vina Affinity를 보였고, CHEMBL142221은 2XKW 교차 도킹에서 -7.95 kcal/mol로 가장 강한 교차 친화도를 나타냈다. CHEMBL5314241은 2XKW Aff -5.24 kcal/mol로 교차 도킹 친화도가 상대적으로 낮아, 주 구조와 교차 구조 간 결합 모드 민감도가 큰 후보로 분류된다.

최종 5종의 도킹 필터 통과 기준은 Vina Aff ≤ -6.0(13종 통과), CNN Score ≥ 0.70(11종 통과), CNN Aff ≥ 6.0(5종 통과)의 3중 조건을 모두 충족하는 것이다. 이 3중 기준을 모두 통과한 5종이 표 4의 최종 우선 검토 후보이며, CHEMBL2373953은 RDKit 3D 컨포머 임베딩 실패(embed_failed)로 도킹 대상에서 제외되었다.

**[FIGURE: fig5_gnina_docking_comparison.png | 그림 5. (a) PDB 5Y2O 주 구조 대 PDB 2XKW 교차 도킹 친화도 일관성 비교 및 (b) 5Y2O 3D CNN Affinity·CNN Pose Score 비교.]**

그림 5(a)는 PDB 5Y2O와 2XKW의 도킹 친화도를 쌍으로 비교하여, 주 구조에서 선별된 후보가 다른 결정 환경에서도 유사한 친화도 순위를 유지하는지 보여준다. Pioglitazone과 Rosiglitazone은 두 구조에서 모두 강한 친화도를 유지하였고, CHEMBL142221은 2XKW에서 오히려 5Y2O보다 강한 친화도(-7.95 kcal/mol)를 보였다. 반면 CHEMBL5314241은 2XKW에서 친화도가 크게 약화(-5.24 kcal/mol)되어, 포켓 배열 차이에 민감한 결합 모드를 시사한다. 그림 5(b)는 5Y2O 도킹의 3D CNN Affinity와 CNN Pose Score를 비교하여, CNN Score가 높은 포즈가 반드시 CNN Affinity도 높은 것은 아님을 보여준다. CHEMBL1077087은 CNN Score 0.8922로 가장 높았으나 CNN Aff는 6.038로 5종 중 가장 낮았다.

**[FIGURE: fig6_pocket_residue_contacts.png | 그림 6. PDB 5Y2O 결합 포켓 핵심 아미노산 19개 잔기와의 최소 중원자 접촉 거리 행렬(4.2 Å 이하 수치 표기; TZD 극성 네트워크 SER289·HIS323·TYR473 대 신규 후보의 CYS285·ILE341·GLU259·SER342 접촉 비교).]**

그림 6의 접촉 거리 행렬은 PDB 5Y2O 결합 포켓의 핵심 아미노산 19개 잔기와 각 리간드 간 최소 중원자 접촉 거리(Å)를 4.2 Å 이하 수치로 표기한다. Pioglitazone과 Rosiglitazone은 SER289, HIS323, TYR473을 중심으로 한 TZD 극성 네트워크에 결합하는 반면, CHEMBL358058, CHEMBL142221, CHEMBL184599, REINVX_096, REINVX_140은 CYS285, ILE341, LEU330, GLU259, SER342 중심의 arm II/β-sheet 소수성·극성 서브포켓을 점유한다. 이 차이는 TZD 계열 부분작용제와 신규 골격 간 결합 모드 차이를 구조적으로 뒷받침하며, PPARG 부분작용제형 포켓 점유가 인슐린 감수성 개선 방향에서 유리할 수 있음을 시사한다.

### 4.3. 최종 5종 후보별 핵심 지표 및 ADMET 안전성 프로파일

그림 7은 양성 대조군 Pioglitazone, 최종 우선 검토 후보 5종, 그리고 REINVENT4 대표 유도체 2종(REINVX_096, REINVX_140)의 2D 화학 구조와 핵심 지표 카드를 보여준다. 이어서 후보별 장점과 주의점을 불릿 카드로 정리한다.

**[FIGURE: fig7_final_structures.png | 그림 7. 양성 대조군 Pioglitazone, 최종 우선 검토 후보 5종 및 REINVENT4 대표 유도체 2종(REINVX_096, REINVX_140)의 2D 화학 구조 및 핵심 지표 카드.]**

그림 7의 2D 구조 카드는 각 분자의 골격 특징과 핵심 수치(QED, DILI, hERG, 5Y2O Aff, CNN Score)를 한 화면에 요약한다. Pioglitazone은 TZD 골격의 참조 구조로, 최종 5종과는 결합 포켓 점유 양상이 다르다. REINVX_096과 REINVX_140은 각각 CHEMBL358058과 CHEMBL184599에서 파생된 REINVENT4 유도체로, 5.2절에서 상세히 다룬다.

- **CHEMBL5314241**: 메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산 구조로, QED 0.823과 CNN Aff 6.995가 최종 5종 중 가장 높다. NR-PPAR-gamma GNN 확률도 GCN 0.054, GAT 0.054, AttentiveFP 0.048로 비교적 높고, MoLFormer-XL 최대 대조 유사도는 0.670이다. 다만 hERG 0.183은 0.20 경계에 근접하고, 2XKW 교차 도킹 친화도(-5.24 kcal/mol)가 약해 포켓 민감도가 큰 후보이므로 교차 구조에서의 결합 안정성을 추가 검토할 필요가 있다. 수용해도(Solubility_AqSolDB -2.02)는 최종 5종 중 비교적 양호한 편이다.

- **CHEMBL358058**: 5Y2O Vina Affinity -7.77 kcal/mol로 최종 5종 중 가장 강한 도킹 친화도를 보이며, CNN Score 0.8671, CNN Aff 6.394로 3중 도킹 필터를 충족한다. hERG 0.130, DILI 0.048로 ADMET 안전성도 우수하다. 거울상 입체이성질체인 CHEMBL142221과 동일 골격을 공유하므로, 입체중심에 따른 결합 모드 차이를 2XKW 교차 도킹 결과(-6.73 대 -7.95 kcal/mol)와 함께 해석해야 한다. 수용해도(Solubility_AqSolDB -3.22)는 상대적으로 낮은 편이다.

- **CHEMBL142221**: CHEMBL358058의 거울상 입체이성질체 쌍으로, 2XKW 교차 도킹 친화도 -7.95 kcal/mol이 최종 5종 중 가장 강하다. 5Y2O Aff -6.83 kcal/mol, CNN Score 0.8065, CNN Aff 6.386으로 3중 필터를 통과하며, hERG 0.146, DILI 0.044로 안전성도 양호하다. 실험적 광학회전 표기 없이 거울상 쌍으로 서술하며, 두 입체이성질체의 포켓 점유 차이는 그림 4(b)와 그림 6의 접촉 행렬에서 확인할 수 있다. 수용해도(Solubility_AqSolDB -3.36)는 상대적으로 낮은 편이다.

- **CHEMBL184599**: 시아노피라졸린-하이드록시아다만탄 골격으로, QED 0.806, CNN Score 0.7155, CNN Aff 6.235로 3중 필터를 충족한다. hERG 0.146, DILI 0.162이며, MoLFormer-XL 최대 대조 유사도 0.669로 대조 약물과의 화학적 근접성이 비교적 높다. 수용해도(Solubility_AqSolDB -1.94)는 최종 5종 중 가장 양호한 편이며, hERG 경계(0.146)를 함께 고려할 필요가 있다.

- **CHEMBL1077087**: 바이사이클릭 옥타하이드로나프탈렌(데칼린계) 카복실산 골격으로, CNN Score 0.8922가 최종 5종 중 가장 높아 포즈 신뢰도가 우수하다. Vina Aff -6.13 kcal/mol, CNN Aff 6.038로 3중 필터를 통과하며, hERG 0.169, DILI 0.168이다. 다만 Vina Affinity와 CNN Aff가 5종 중 가장 낮고, 분자량 250.34 Da로 작은 편이므로 결합 친화도 강화 여지가 있다.

**[FIGURE: fig8_admet_safety_profile.png | 그림 8. (a) 최종 후보 5종의 7개 ADMET 안전성·흡수 프로파일과 (b) 최종 5종 및 REINVENT4 유도체의 수용해도(logS) 대 hERG 안전 마진 분포.]**

그림 8(a)는 최종 5종의 7개 ADMET-AI 프로파일(HIA_Hou, Bioavailability_Ma, Solubility_AqSolDB, DILI, hERG, AMES, ClinTox)을 한눈에 비교한다. 5종 모두 HIA_Hou ≥ 0.9, Bioavailability_Ma ≥ 0.7, Solubility_AqSolDB ≥ -4.0을 충족하여 경구 흡수·용해도 기준을 통과하였고, DILI·hERG·AMES·ClinTox도 0.2 이하이다. 그림 8(b)는 수용해도(logS)와 hERG 안전 마진의 분포를 보여주며, CHEMBL184599(-1.94)와 CHEMBL5314241(-2.02)이 수용해도가 가장 양호한 편에 위치하고, CHEMBL358058(-3.22), CHEMBL142221(-3.36), REINVX_096(-3.61)은 상대적으로 낮은 수용해도 영역에 분포한다. hERG 측면에서는 CHEMBL358058과 CHEMBL142221이 0.13~0.15 범위로 비교적 안전한 영역에 위치하며, CHEMBL5314241은 hERG 0.183으로 경계에 가깝다.

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

### 5.1. 1차 hERG 탈락 원인 진단 및 2차 5종 Seed 확장 대비

REINVENT4 1차 탐색은 3종 Seed(CHEMBL5314241, CHEMBL358058, CHEMBL142221)로 49종을 생성한 뒤 QED 기준 상위 10종을 평가하였다. 상위 10종은 모두 부모 CHEMBL5314241(hERG 0.183)에서 파생된 분자였으며, 평가 결과 10종 전원이 hERG > 0.2 기준에서 탈락하였다. 도킹 범위는 -7.58~+15.25 kcal/mol이었고, REINV_044는 +15.25 kcal/mol의 입체 충돌을 포함하였다. 이는 1차 탐색이 CHEMBL5314241 골격에 과도하게 집중하면서 hERG 경계가 부모보다 더 악화되는 방향으로 분자가 생성되었음을 보여준다[9].

**[TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교 (출처: experiment/step6_reinvent_evaluated_top10.csv, experiment/step6_reinvent_failure_summary.csv, experiment/step6_reinvent_expanded_all.csv)]**

| 비교 항목 | 1차 탐색 | 2차 확장 탐색 |
|---|---|---|
| Seed 구성 | 3종(CHEMBL5314241, CHEMBL358058, CHEMBL142221) | 5종(위 3종 + CHEMBL184599, CHEMBL1077087) |
| 생성 메커니즘 | 시퀀스 기반 생성 사전학습 모델 + Mol2Mol 샘플링 | 5종 전체 Seed Mol2Mol 유사도 샘플링(RL 미적용) |
| 생성 분자 수 | 49종 | 184종 |
| Seed별 생성 분포 | CHEMBL5314241 17종, CHEMBL358058 16종, CHEMBL142221 16종 | 5종 Seed 전체 분산 샘플링 |
| 평가 대상 | QED 상위 10종(모두 CHEMBL5314241 파생) | ADMET-AI 전수 스크리닝 통과 60종 중 상위 10종 |
| hERG ≤ 0.2 통과 | 0/10(전원 탈락) | 60/184(32.6%) 엄격 7종 ADMET 통과 |
| 도킹 범위 | -7.58~+15.25 kcal/mol(REINV_044 입체 충돌 포함) | 상위 10종 모두 도킹 완료, 입체 충돌 없음 |
| 주요 탈락 원인 | hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10 | 1차 대비 hERG·ClinTox·DILI 탈락이 크게 감소 |
| 대응 전략 | CHEMBL5314241 편중 생성으로 hERG 경계 악화 | 5종 Seed 확장 + 184종 전수 ADMET-AI 사전 스크리닝 |

1차 탐색의 hERG 전원 탈락은 생성 모델이 CHEMBL5314241 골격에 집중하면서 hERG 경계가 부모(0.183)보다 더 높은 값으로 이동하는 방향으로 분자가 생성되었기 때문이다. 2차 확장에서는 RL 최적화를 생성 모델 내부에 추가한 것이 아니라, 5종 전체 Seed로 Mol2Mol 유사도 샘플링을 184종으로 확장한 뒤 184종 전체에 ADMET-AI 사후 전수 스크리닝을 선적용하여 60/184(32.6%)의 엄격 ADMET 통과 분자를 확보하였다. 이 중 상위 10종을 풀 파이프라인 순환 검증한 결과, 모두 ADMET·Tox21 GNN 3종·MoLFormer-XL·GNINA 도킹을 통과하였다[9].

**[FIGURE: fig9_reinvent_tradeoff.png | 그림 9. (a) REINVENT4 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(hERG 10/10) 대 2차 전수 스크리닝 통과율(60/184) 및 (b) 5Y2O 도킹 친화도 대 hERG 안전성 분포.]**

그림 9(a)는 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수와 2차 전수 스크리닝 통과율을 대비한다. 1차에서는 hERG 10/10, ClinTox 5/10, DILI 3/10, AMES 1/10이 탈락한 반면, 2차에서는 184종 중 60종이 엄격 7종 ADMET를 통과하여 32.6%의 통과율을 기록하였다. 그림 9(b)는 5Y2O 도킹 친화도와 hERG 안전성의 트레이드오프 분포를 보여주며, 2차 확장 분자들이 1차보다 hERG 0.2 이하 영역에 더 많이 분포하면서도 도킹 친화도 -6 kcal/mol 이상을 유지하는 경향을 보인다. 다만 도킹 친화도와 hERG 안전성 사이에 단순한 선형 상충 관계가 성립하는 것은 아니며, 분자별 편차가 크다.

### 5.2. 2차 ADMET 통과 상위 6종 풀 파이프라인 순환 검증

2차 확장 184종 중 엄격 7종 ADMET를 통과한 60종에서 상위 10종을 선정하여, ADMET-AI·Tox21 GNN 3종·MoLFormer-XL·GNINA 도킹을 순환 검증하였다. 표 6은 이 중 대표 6종의 결과를 보여준다. REINVX_096, REINVX_173, REINVX_140은 각각 부모 CHEMBL358058, CHEMBL358058, CHEMBL184599에서 파생된 유도체로, 풀 파이프라인 전 지표를 충족한다.

**[TABLE_TITLE: 표 6. REINVENT4 2차 확장 엄격 ADMET 통과 분자 상위 6종의 풀 파이프라인 순환 검증 결과 (출처: experiment/step6_reinvent_full_pipeline_top10.csv)]**

| 신규 생성 ID | 부모 후보 | QED | DILI / hERG | GAT / AFP / MF | 5Y2O Aff / CNN Score |
|---|---|---|---|---|---|
| REINVX_096 | CHEMBL358058 | 0.784 | 0.047 / 0.132 | 0.043 / 0.060 / 0.676 | -7.66 / 0.9095 |
| REINVX_173 | CHEMBL358058 | 0.783 | 0.079 / 0.132 | 0.066 / 0.064 / 0.697 | -7.40 / 0.9004 |
| REINVX_140 | CHEMBL184599 | 0.776 | 0.182 / 0.147 | 0.039 / 0.043 / 0.652 | -7.30 / 0.8247 |
| REINVX_081 | CHEMBL184599 | 0.806 | 0.154 / 0.123 | 0.038 / 0.048 / 0.615 | -6.99 / 0.8295 |
| REINVX_035 | CHEMBL358058 | 0.784 | 0.048 / 0.136 | 0.043 / 0.060 / 0.666 | -6.78 / 0.7184 |
| REINVX_128 | CHEMBL5314241 | 0.827 | 0.071 / 0.110 | 0.054 / 0.046 / 0.672 | -5.79 / 0.5935 |

표 6의 GAT/AFP/MF 열은 각각 Tox21 GNN-GAT의 NR-PPAR-gamma 확률, Tox21 GNN-AttentiveFP의 NR-PPAR-gamma 확률, MoLFormer-XL의 최대 대조 약물 코사인 유사도를 나타낸다. REINVX_096과 REINVX_173은 부모 CHEMBL358058(5Y2O Aff -7.77, CNN Score 0.8671, CNN Aff 6.394) 대비 Vina Affinity가 각각 -7.66, -7.40 kcal/mol로 소폭 약화되었으나, CNN Pose Score(0.9095, 0.9004)와 CNN Affinity(6.756, 6.706)가 향상되었다. 즉 Vina Affinity와 3D CNN 지표 사이에 지표별 차이가 존재하며, 포즈 신뢰도와 CNN 기반 친화도 추정이 개선된 방향으로 유도체가 생성되었음을 보여준다. REINVX_140은 부모 CHEMBL184599(5Y2O Aff -6.69, CNN Score 0.7155, CNN Aff 6.235) 대비 세 도킹 지표(Vina Aff -7.30, CNN Score 0.8247, CNN Aff 6.845)가 모두 개선되었다. REINVX_128은 QED 0.827로 가장 높으나 5Y2O Aff -5.79 kcal/mol로 도킹 친화도가 6종 중 가장 낮아, 결합 친화도 강화가 필요한 후보이다.

**[FIGURE: fig10_reinvent_parent_derivative.png | 그림 10. (a) 부모 후보(CHEMBL358058, CHEMBL184599)에서 유도체(REINVX_096, REINVX_140)로의 2D 구조 변환 및 (b) 풀 파이프라인 핵심 지표 변화량 비교.]**

그림 10(a)는 CHEMBL358058에서 REINVX_096으로, CHEMBL184599에서 REINVX_140으로의 2D 구조 변환을 비교하여, Mol2Mol 유사도 샘플링이 골격 유사성을 유지하면서 입체중심과 치환기를 어떻게 변화시켰는지 보여준다. 그림 10(b)는 풀 파이프라인 핵심 지표의 변화량(Δ)을 비교하며, REINVX_096과 REINVX_173은 Vina Affinity 소폭 감소에도 CNN Score·CNN Aff가 증가하고, REINVX_140은 세 도킹 지표가 모두 개선되는 패턴을 나타낸다. 이 차이는 부모 골격의 특성과 유도체화 방향에 따라 지표별 개선 양상이 달라짐을 보여준다.

## 6. 반복 개선 이력, 한계점 및 향후 연구 방향

### 6.1. 오류·한계 해결 이력

파이프라인 구축·검증 과정에서 발생한 주요 오류와 해결 이력을 정리한다. SMILES 파싱 실패, RDKit 3D 컨포머 임베딩 실패, REINVENT4 1차 hERG 전원 탈락, 도킹 입체 충돌 등이 주요 이슈였으며, 각 단계에서 필터 규칙 조정, Seed 확장, 전수 스크리닝 도입 등으로 대응하였다.

**[TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력 (출처: experiment/attempt_log.md, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv, experiment/step6_reinvent_failure_summary.csv)]**

| 오류·시행착오 항목 | 발생 단계 | 원인 진단 | 교훈 (Lesson Learned) | 적용 해결책 |
|---|---|---|---|---|
| invalid_smiles(RDKit 파싱 실패) | Stage 1 | 원본 SMILES가 RDKit으로 파싱 불가, 육플루오린화 인산염(F[PH](F)(F)(F)(F)F) 등 비표준 표기 포함 | 대규모 공개 화합물 DB에는 표준 유기화학 원자가 규칙을 벗어나는 무기·착염 SMILES가 소수 포함되므로 침묵 누락 대신 명시적 실패 분리가 필수임 | 15건 전원을 실패 기록으로 별도 보존하고 Stage 0 (2,897,819) = Stage 1 유효 (2,897,804) + 실패 (15) 수식이 항상 성립하도록 검증 게이트에 고정함 |
| embed_failed(RDKit 3D 컨포머 임베딩 실패) | Stage 7 | GNINA 도킹 전 RDKit 3D 컨포머 생성 실패 | 2D 물성·그래프 통과 분자라도 3D 포켓 내 입체 적합성은 별개이며, 도킹 전처리 실패와 포즈 탐색 충돌을 구분해 기록해야 함 | 임베딩 실패 1종을 분리 기록하고 Vina Aff ≤ -6.0, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0의 3중 도킹 필터와 PDB 2XKW 교차 도킹을 결합해 최종 5종을 확정함 |
| 입체 충돌(Aff > 0 kcal/mol) | Stage 7 / 5.1절 | 생성된 분자의 포즈가 결합 포켓과 입체 충돌 | 도킹 전처리 실패와 포즈 탐색 충돌을 구분해 기록해야 하며, 1차 REINVENT4 생성 분자의 입체 충돌은 ChEMBL 도킹과 별도 내역으로 관리 | 도킹 결과 기록 및 3중 필터에서 자동 제외, 2차에서 Seed 다양화로 완화. 1차 REINV_044 +15.25 kcal/mol은 5.1절 별도 내역, Stage 7 ChEMBL 도킹 10건과 구분 |
| REINVENT4 1차 hERG 10/10 탈락 | 5.1절 | 3종 Seed 중 CHEMBL5314241(hERG 0.183) 파생에 QED 상위 10종 집중, hERG 경계 악화 | 약물 유사성(QED) 단일 기준 정렬은 부모 골격의 경계 독성 위험을 증폭시킬 수 있어 Seed 다양화와 ADMET 선스크리닝이 필수적임 | 2차에서 5종 전체 Seed로 184종 확장 + 184종 전수 ADMET-AI 사전 스크리닝. 1차 0/10에서 2차 60/184(32.6%) 엄격 ADMET 통과로 개선 |
| 2XKW 교차 도킹 친화도 편차 | 4.2절 | 주 구조 5Y2O와 교차 구조 2XKW 간 포켓 배열 차이 | 교차 도킹 결과는 주 구조 도킹 결과를 독립적으로 입증하는 것이 아니라, 결합 친화도 추정의 구조적 강건성을 점검하는 보조 지표로 해석 | 교차 도킹 결과를 보조 지표로 해석, 주 구조 도킹과 분리하여 평가. CHEMBL5314241의 구조적 민감도 확인, 후보 우선순위 해석 시 고려 |

표 7의 오류들은 대부분 필터 규칙과 데이터 전처리 단계에서 포착되었으며, 파이프라인의 최종 결론인 5종 우선 검토 후보와 2차 REINVENT4 60종 통과 결과에 결정적 영향을 주지 않았다. 다만 CHEMBL5314241의 2XKW 교차 도킹 친화도 약화와 1차 hERG 탈락은 후보 해석 시 구조적 민감도와 ADMET 경계 관리가 중요함을 보여준다.

### 6.2. 예측치 경계, 데이터 불균형·강체 도킹 한계, MD·SA score·실험 검증 계획

본 보고서의 모든 결론은 모델 예측 기준에 근거한 우선 검토 후보이며, 실험적 활성 측정이나 결합 친화도 검증이 수반되지 않았다. 주요 한계와 향후 계획은 다음과 같다.

- **모델 예측 경계**: Tox21 GNN 3종의 NR-PPAR-gamma 확률은 분류 모델의 출력이며, 실제 결합 친화도나 전사 활성 조절 효과를 직접 측정하지 않는다. MoLFormer-XL의 코사인 유사도는 대조 약물과의 화학적 근접성을 나타낼 뿐, PPARG 활성의 정량적 예측이 아니다. ADMET-AI의 DILI·hERG·AMES·ClinTox 예측도 실험적 독성 평가를 대체하지 않는다[5][6][7].

- **데이터 불균형과 화학 공간 커버리지**: ChEMBL 37의 PPARG 활성 데이터는 TZD 계열에 편중되어 있을 가능성이 있으며, 이로 인해 Consensus 상위 골격이 TZD와 유사한 화학 공간에 집중될 수 있다. 747개 고유 골격 중 927종 대표를 선정하였으나, 전체 ChEMBL 화학 공간을 고르게 샘플링한 것은 아니다[4].

- **강체 도킹 한계**: GNINA 도킹은 수용체 구조를 강체로 고정하고 리간드 유연성만 고려하므로, PPARG LBD의 헬릭스 12 재배열이나 팔(arm) 서브포켓의 유도 적합(induced fit)을 반영하지 못한다. PDB 5Y2O와 2XKW의 교차 도킹은 구조적 강건성을 점검하는 보조 수단이며, 두 구조 간 포켓 배열 차이가 친화도 편차로 나타날 수 있다[3][8].

- **분자 동역학(MD) 및 합성 접근성(SA) 점수 검토 계획**: 최종 5종과 REINVENT4 유도체에 대해 PPARG LBD와의 분자 동역학 시뮬레이션을 수행하여 강체 도킹 포즈의 시간적 안정성을 검증하고, 합성 접근성 점수를 평가하여 실제 합성 가능성을 검토할 계획이다. 특히 CHEMBL358058/CHEMBL142221의 입체중심과 CHEMBL184599의 시아노피라졸린-하이드록시아다만탄 골격은 합성 경로 설계가 필요한 부분이다.

- **실험 검증 계획**: 모델 예측 기준 우선 검토 후보 5종과 REINVENT4 유도체 2종에 대해, PPARG 결합 친화도 측정(예: 형광 기반 결합 분석, 표면 플라즈몬 공명)과 세포 기반 인슐린 감수성 개선 assays를 단계적으로 수행할 계획이다. hERG 경계가 0.13~0.183 범위인 후보들은 실험적 hERG 채널 차단 assay로 우선 검증할 필요가 있다.

## 7. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (MONDO_0005148) and PPARG (ENSG00000132170) overall association evidence. https://platform.opentargets.org/disease/MONDO_0005148 (Association score documentation: https://platform-docs.opentargets.org/associations; Accessed 2026-12-04)
2. UniProt Consortium. Peroxisome proliferator-activated receptor gamma (PPARG_HUMAN, P37231). https://www.uniprot.org/uniprotkb/P37231 (Accessed 2026-12-04)
3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (5Y2O, 1.801 Å) and Ligand binding domain of human PPAR-gamma in complex with pioglitazone (2XKW, 2.02 Å). https://www.rcsb.org/structure/5Y2O (Accessed 2026-12-04)
4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Research, 52(D1), D1180–D1192. https://doi.org/10.1093/nar/gkad1004 (PMID:37933841)
5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. Bioinformatics, 40(7), btae416. https://doi.org/10.1093/bioinformatics/btae416 (PMID:38913862)
6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. ACS Omega, 6(41), 27233–27238. https://doi.org/10.1021/acsomega.1c04017 (PMID:34693143)
7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties. Nature Machine Intelligence, 4, 1256–1264. https://doi.org/10.1038/s42256-022-00580-7
8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. Journal of Cheminformatics, 13, 43. https://doi.org/10.1186/s13321-021-00522-2 (PMID:34108002)
9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. Journal of Cheminformatics, 16, 20. https://doi.org/10.1186/s13321-024-00812-5 (PMID:38383444)
