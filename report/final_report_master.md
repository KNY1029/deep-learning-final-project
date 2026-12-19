# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

본 연구는 제2형 당뇨병(Type 2 Diabetes Mellitus, `MONDO_0005148`)의 핵심 대사 조절 핵수용체인 PPARG(Peroxisome Proliferator-Activated Receptor Gamma, `UniProt P37231`)를 표적으로 설정하고, 대규모 공공 화합물 라이브러리인 ChEMBL(`2,897,819`개 화합물)에서 모델 예측 기준의 우선 검토 후보를 선별하는 다단계 딥러닝 가상 스크리닝(Virtual Screening)을 수행하였다 [1–4]. 기존 PPARG 작용제 계열(thiazolidinedione, TZD) 약물은 인슐린 감수성 개선 효능을 보이나 약물유발 간독성(DILI)과 심혈관 부작용 한계가 지속적으로 보고되어 왔다. 이에 본 연구는 경구 흡수성과 수용해도를 만족하면서 간독성(DILI), 심장독성(hERG), 변이원성(AMES), 임상독성(ClinTox) 예측 위험이 모두 낮은 비-TZD 신규 골격 후보를 우선순위화하는 데 집중하였다.

계산 자원 제약 아래 289만 개 화합물 전체에 고비용 3D 도킹을 직접 적용할 수 없으므로, ADMET-AI(Chemprop 그래프 신경망), RDKit Bemis–Murcko 골격 대표 선택, DGL-LifeSci Tox21 GNN 3종(`GCN`, `GAT`, `AttentiveFP`), IBM `MoLFormer-XL`(Transformer), 그리고 GPU 기반 GNINA v1.3.3(3D CNN 도킹)을 단계적으로 결합하였다 [5–8]. 그 결과 엄격한 안전성, 골격 다양성, 다중 모델 일치 및 물리적 도킹 기준을 모두 충족한 최종 우선 검토 후보 `5`종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`)을 도출하였으며, 두 개의 독립된 사람 Wild-Type 결정 구조(`PDB 5Y2O`, `2XKW`) 교차 도킹으로 결합 일관성을 확인하였다 [3]. 나아가 생성 모델 REINVENT4(`Mol2Mol`)로 최종 후보 5종 주변 화학 공간을 확장하여 `184`종의 신규 분자를 생성하고 전수 ADMET 평가(`60/184`종 통과) 및 전체 파이프라인 순환 검증을 거쳐 신규 우선 검토 후보(`REINVX_096`, `REINVX_173`, `REINVX_140`)를 확보하였다 [9]. 본 보고서의 모든 수치는 계산 모델 예측치이며 실험적 효능이나 임상 안전성의 확증이 아님을 전제한다.

---

## 2. 질병, 표적 단백질 및 3D 구조 선정 근거

### 2.1. 질환 선정 배경 및 Open Targets 기반 후보 표적 비교

제2형 당뇨병(`MONDO_0005148`)은 만성 고혈당 조절을 위해 장기간 매일 복용하는 경구용 저분자 치료제가 요구되는 대표적 대사 질환이다 [1]. 경구 장기 복용이라는 임상적 조건은 Lipinski Rule of Five(Ro5) 기반 약물 유사성, 장 흡수율(HIA) 및 경구 생체이용률, 그리고 장기 투여 독성(DILI, hERG) 회피를 핵심 필터로 삼는 가상 스크리닝 설계와 직접적으로 맞닿아 있다.

Open Targets 플랫폼(`MONDO_0005148`)에서 제2형 당뇨병 연관 상위 표적을 조회한 결과, 1~2위인 `KCNJ11`(연관 점수 `0.877`)과 `ABCC8`(`0.876`)은 대형 막관통 이온채널 복합체로 단일 소분자 도킹 포켓 정의에 제약이 컸다. 따라서 저분자 약물 적합성과 공결정 리간드 3D 구조가 모두 확인된 단일 가용성 도메인 상위 후보 `GCK`(Glucokinase)와 `PPARG`를 표 1에 대조하였다.

[TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교 (출처: Open Targets, UniProt)]
| 비교 항목 | 후보 1: `GCK` (Glucokinase) | 후보 2: `PPARG` (최종 선정) |
|---|---|---|
| Ensembl / UniProt ID | `ENSG00000106633` / `P35557` | `ENSG00000132170` / `P37231` |
| Open Targets Score | `0.868` (전체 3위) | `0.861` (전체 4위) |
| 생물학적 조절 방향 | 포도당 센서 알로스테릭 활성제 | 인슐린 감수성 핵수용체 작용제 |
| 기존 승인 대조 약물 | FDA 미승인 (중국 `Dorzagliatin` 1종) | `Pioglitazone`, `Rosiglitazone` 등 다수 |
| 데이터 및 ADMET 연계성 | FDA 승인 대조군·Tox21 사전학습 모델 부재 | FDA 승인 대조군·Tox21 `NR-PPAR-gamma` 모델 및 DILI·hERG 개선 명분 명확 |

표 1에서 Open Targets 점수는 여러 유형의 근거를 통합 집계한 종합 연관 점수(overall association score)로서 개별 유전적 근거의 신뢰도 확률로 해석하지 않는다 [1]. `GCK`(`0.868`)가 종합 연관 점수는 소폭 높으나, `PPARG`(`P37231`, `0.861`)는 FDA 승인 약물(`Pioglitazone`, `Rosiglitazone`)이 존재해 활성 모델과 3D 도킹 포켓의 양성 대조군(Positive Control)을 확보할 수 있고, 공개 Tox21 `NR-PPAR-gamma` 사전학습 GNN 모델과 초고해상도 Wild-Type 복합체(`5Y2O`, `2XKW`)가 모두 갖춰져 있다 [1–3, 6]. 동시에 과거 승인된 TZD 계열 약물 `Troglitazone`이 간독성으로 퇴출되었고 기존 작용제의 심혈관 및 부종 부작용 한계가 잘 알려져 있어, ADMET 안전성 필터로 간·심장 독성 위험이 낮은 비-TZD 신규 골격을 탐색하는 과학적 질문이 명확하므로 `PPARG`를 최종 표적으로 확정하였다.

### 2.2. 주 도킹 구조(`PDB 5Y2O`) 및 교차 검증 구조(`PDB 2XKW`) 선정

RCSB Protein Data Bank에서 사람(`Homo sapiens`, `P37231`) 유래 `PPARG` 리간드 결합 도메인(LBD)의 X-ray 결정 구조 중 해상도 `2.2 Å` 이하, 변이 `0`개(Wild Type), 승인 약물 공결정 리간드 포함 조건을 만족하는 구조를 탐색하였다 [3]. 이 조건을 모두 충족하는 `5Y2O`(해상도 `1.801 Å`, 변이 `0`개)를 주 도킹 수용체로 선정하였다. `5Y2O`는 승인 약물 *(S)-Pioglitazone*(리간드 ID `8N6`, 중원자 `25`개)이 Chain A 결합 포켓(중심 좌표 `x = -48.350`, `y = -2.169`, `z = 78.208`)에 결합된 고해상도 복합체로, 결합 부위 탐색 박스를 객관적으로 정의할 수 있다.

단일 정적 결정 구조에만 도킹할 경우 특정 곁사슬 배향에 편향될 수 있으므로, 독립적으로 결정된 사람 Wild-Type `PPARG`–`Pioglitazone` 복합체 `2XKW`(해상도 `2.02 Å`, Chain A, 공결정 리간드 `P1B`)를 추가 확보해 최종 후보군의 교차 도킹(Cross-Docking) 검증에 사용하였다 [3]. 다만 두 구조 모두 강체(rigid) 수용체 결정 상태이므로 생리적 환경의 동적 유연성은 여전히 한계로 남는다.

---

## 3. Virtual Screening 파이프라인 및 모델 선정 근거

### 3.1. 계산 자원 제약을 고려한 다중 아키텍처 깔때기 설계

본 연구의 워크스테이션(Intel i7-14700 20코어, RAM 31.7 GB, NVIDIA RTX 4060 8 GB VRAM) 환경에서 `2,897,819`개 화합물 전체에 3D CNN 도킹(리간드당 3~5초 소요)을 직접 수행하면 100일 이상의 연산 시간이 필요하다. 이러한 자원 제약을 해결하기 위해 연산 비용이 낮은 1차 필터링과 사전 계산된 물성·ADMET 예측에서 출발해, 그래프 신경망(GNN), 화학 언어모델(Transformer), 3D CNN 도킹, 생성 모델로 순차 연결하는 4종 아키텍처 깔때기 파이프라인을 설계하였다. 표 2는 각 단계에 투입된 모델의 구조, 입출력 단위 및 선정 근거를 요약한다.

[TABLE_TITLE: 표 2. Virtual Screening 파이프라인 구성 모델 사양, 출력 단위 및 자원 제약 고려 근거 (출처: scripts/step4a_tox21_gnn_pparg.py, scripts/step4b_molformer_pparg.py, scripts/step5b_run_gnina_gpu.py, scripts/step6_run_reinvent4_mol2mol.py)]
| 단계 | 모델 / 도구명 | 아키텍처 유형 | 입력 및 주요 출력 (단위) | 계산 자원 고려 및 선정 근거 |
|---|---|---|---|---|
| Stage 1–4 | ADMET-AI [5] | Chemprop MPNN (GNN) | SMILES; 물성(`MW`, `logP`, `QED`)·흡수·독성 확률(`0–1`), `logS` | 580개 청크 사전 계산 결과 스트리밍 필터링(17초)으로 289만 건을 1,720건으로 압축 |
| Stage 5 | RDKit Murcko | 화학정보학 규칙 | SMILES; Bemis–Murcko 골격 | 1,720건에만 적용(1초 미만)해 동일 골격 편중을 줄이고 747개 고유 골격 대표 추출 |
| Stage 6a | DGL-LifeSci Tox21 [6] | `GCN`, `GAT`, `AttentiveFP` | 2D 분자 그래프; `NR-PPAR-gamma` logit 및 sigmoid 확률(`0–1`) | 3종의 상이한 그래프 집계 구조로 CPU 배치 추론(6.7초), 단일 아키텍처 편향 완화 |
| Stage 6b | IBM `MoLFormer-XL` [7] | RoPE Transformer | SMILES; 768차원 임베딩 및 대조군 코사인 유사도(`-1–1`) | 대규모 사전학습 화학 언어모델로 2D 그래프와 상보적인 1D 표현 유사도 평가(12.8초) |
| Stage 7 | GNINA v1.3.3 [8] | 3D CNN + Vina 도킹 | 3D PDB + 3D SDF; `Vina Aff`(kcal/mol), `CNNscore`(`0–1`), `CNNaff` | RTX 4060 GPU로 상위 30종만 정밀 도킹(118초) 및 `2XKW` 교차 검증 수행 |
| 확장 | REINVENT4 [9] | `Mol2Mol` 생성 모델 | 부모 SMILES; 신규 유사 SMILES (PubChem Prior) | 최종 5종 주변 화학 공간 탐색(184종 생성) 후 전체 파이프라인 동일 순환 검증 |

각 모델의 출력은 물리적 의미와 분포가 다르다. 독성 확률(`DILI`, `hERG`, `AMES`, `ClinTox`)은 낮을수록 유리하고, `Vina Affinity`는 음수로 작을수록 유리하며, `CNNscore`와 `MoLFormer-XL` 코사인 유사도는 높을수록 유리하다. 또한 Tox21 `NR-PPAR-gamma` 모델은 학습 데이터의 양성 비율이 매우 낮아 절대 확률값이 작게 분포한다. 따라서 본 연구는 단위가 다른 raw score를 임의로 합산하는 오류를 피하고, 명시적 안전성 컷오프와 모델별 백분위 순위 기반 일치(Consensus) 선별을 적용하였다.

### 3.2. 단계별 후보 축소 흐름 및 원본 실패 기록

그림 1은 ChEMBL 전체 화합물에서 최종 우선 검토 후보 5종까지 로그 스케일로 축소되는 전체 흐름을 보여주며, 표 3은 각 단계의 후보 수, 직전 단계 대비 통과율 및 구체적 필터 기준을 제시한다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL 원본(2,897,819개)에서 ADMET, Bemis–Murcko 골격 대표, 다중 모델 일치, GNINA 도킹을 거쳐 PPARG 최종 우선 검토 후보(5종)에 이르는 단계별 후보 수 변화(로그 스케일).]

[TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패·제외 기록 요약 (출처: experiment/counts.csv, experiment/audit.csv, experiment/failed_admet_rows.csv)]
| 단계 | 남은 후보 수 | 직전 대비 통과율 | 적용 기준 및 실패·제외 기록 |
|---|---:|---:|---|
| Stage 0: ChEMBL 원본 | 2,897,819 | 100.0% | ChEMBL 전체 ADMET-AI 580개 청크 원본 |
| Stage 1: 유효성 검증 | 2,897,804 | 99.9995% | 유효 파싱 완료 (`invalid_smiles` 실패 `15`건 별도 기록) |
| Stage 2: 물성 필터 | 1,150,333 | 39.7% | `Lipinski == 4`(위반 0), `200 ≤ MW ≤ 500`, `QED ≥ 0.6` |
| Stage 3: 경구 흡수·용해도 | 532,797 | 46.3% | `HIA_Hou ≥ 0.9`, `Bioavailability_Ma ≥ 0.7`, `logS ≥ -4.0` |
| Stage 4: 저독성 (ADMET) | 1,720 | 0.32% | `DILI`, `hERG`, `AMES`, `ClinTox ≤ 0.2` (중복 제거 완료) |
| Stage 5: 골격 대표 선택 | 927 | 53.9% | Bemis–Murcko 골격(`747`개)당 `QED` 상위 2개 대표 선별 |
| Stage 6: 다중 모델 일치 | 30 | 3.2% | Tox21 GNN 3종 + `MoLFormer-XL` 백분위 순위 Consensus Top 30 |
| Stage 7: GNINA GPU 도킹 | 29 | 96.7% | `5Y2O` 도킹 성공 `29`건 (3D 임베딩 실패 `1`건: `CHEMBL2373953`) |
| Final: 우선 검토 후보 | 5 | 17.2% | 입체 충돌(`Aff > 0`, 10건) 제외, `Aff ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaff ≥ 6.0` |

Stage 1의 `invalid_smiles` `15`건을 개별 확인한 결과, `13`건은 헥사플루오로포스페이트(`PF6⁻`) 또는 `AsF6⁻` 반대이온이 ChEMBL 원본에 음전하 없는 중성 `F[PH](F)(F)(F)(F)F` 형태로 기록되어 인(P)·비소(As) 원자가 규칙에 위배된 사례였고, 나머지 `2`건은 비활성 기체 `[Ar]` 결합 표기(`CHEMBL5828057`)와 방향족 원자가 오류(`CHEMBL4080644`)였다. 전체의 `0.0005%`에 불과한 원본 표기 오류를 임의로 보정하지 않고 제외·기록하여 원본 ID 일관성을 보존하였다. Stage 7에서 RDKit ETKDGv3 3D 좌표 생성에 실패한 `CHEMBL2373953` `1`건도 실패 상태로 별도 보존하였다.

---

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

### 4.1. 927개 골격 대표에 대한 다중 모델 일치(Consensus) 선별

Stage 5를 통과한 `927`개 골격 대표 후보와 양성 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`)에 DGL-LifeSci Tox21 GNN 3종과 IBM `MoLFormer-XL`을 병렬 적용하였다. 양성 대조군의 `NR-PPAR-gamma` 출력 확률은 `Pioglitazone`(`GCN 0.1059`, `GAT 0.0815`, `AttentiveFP 0.0765`)과 `Rosiglitazone`(`GCN 0.0726`, `GAT 0.0836`, `AttentiveFP 0.0681`)으로, 절대 확률값은 클래스 불균형으로 낮지만 후보군 대비 일관되게 상위권에 위치하였다.

그림 2는 927개 후보의 Tox21 GNN 3종 중앙 백분위 순위(가로축)와 IBM `MoLFormer-XL` 코사인 유사도(세로축) 분포를 보여준다. 선별은 ① 4개 모델 중 상위 30%(`pct_rank ≥ 0.70`) 포함 모델 수 내림차순, ② 최악 백분위 순위 내림차순, ③ 중앙 백분위 순위 내림차순, ④ 동률 시 `chembl_id` 오름차순 규칙을 적용하였다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보의 Tox21 GNN 3종 중앙 백분위 순위(가로축, 점선 0.70)와 IBM MoLFormer-XL 대조군 최대 코사인 유사도(세로축) 산점도. 파란 원은 Consensus Top 30, 붉은 별표는 최종 우선 검토 후보 5종.]

집계 결과 4개 모델 모두에서 상위 30%에 진입한 후보는 `7`종, 3개 이상 모델에서 상위 30%에 진입한 후보는 `168`종이었으며, 이 순위 규칙에 따라 상위 `30`종을 GNINA 3D 도킹 대상으로 선정하였다. 그림 2에서 최종 5종(붉은 별표)은 모두 우측 상단(GNN 중앙 백분위 `0.70` 이상, `MoLFormer-XL` 유사도 `0.65` 이상)에 밀집해 다중 아키텍처 일치성을 뒷받침한다. 다만 두 축 모두 학습 데이터 분포에 의존하는 사전 선별 지표이므로, 실제 결합 가능성은 다음 절의 3D 구조 도킹으로 별도 검증하였다.

### 4.2. `PDB 5Y2O` 도킹 및 `PDB 2XKW` 교차 검증

`PDB 5Y2O` 결합 포켓에 대한 GNINA v1.3.3 GPU 도킹에서 양성 대조군 `PIOGLITAZONE_CTRL`(`Aff -7.62 kcal/mol`, `CNNscore 0.9496`, `CNNaff 7.470`)과 `ROSIGLITAZONE_CTRL`(`Aff -6.49 kcal/mol`, `CNNscore 0.9184`, `CNNaff 6.343`) 모두 높은 포즈 신뢰도와 안정적인 결합 에너지를 보여 탐색 박스 설정이 정상 작동함을 확인하였다. 도킹에 성공한 후보 `29`종 중 `10`종은 `Vina Affinity > 0`(양수)으로 포켓 내 입체 충돌(steric clash)이 발생하여 제외하였다. 예컨대 `CHEMBL5277162`는 `CNNaff 7.060`으로 높았으나 `Vina Affinity +0.76 kcal/mol`로 물리적 반발이 커 탈락시켰다. 이후 `Vina Affinity ≤ -6.0`(`13`종), `CNNscore ≥ 0.70`(`11`종), `CNNaffinity ≥ 6.0` 기준을 순차 적용해 최종 우선 검토 후보 `5`종을 확정하고, 독립된 구조 `PDB 2XKW`로 교차 도킹을 수행하였다. 표 4와 그림 3은 두 구조에서의 도킹 점수와 대조군 대비 비교를 제시한다.

[TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교 (출처: experiment/step5_gnina_results.csv, experiment/step5_final_priority_candidates.csv, experiment/step5_cross_docking_2xkw.csv)]
| ID | 5Y2O / 2XKW Aff | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG |
|---|---|---|---|---:|---|
| `PIOGLITAZONE_CTRL` | -7.62 / -7.69 | 0.9496 | 7.470 | - | 대조군 |
| `ROSIGLITAZONE_CTRL` | -6.49 / -7.03 | 0.9184 | 6.343 | - | 대조군 |
| `CHEMBL5314241` | -7.21 / -5.24 | 0.7005 | 6.995 | 0.823 | 0.082 / 0.183 |
| `CHEMBL358058` | -7.77 / -6.73 | 0.8671 | 6.394 | 0.743 | 0.048 / 0.130 |
| `CHEMBL142221` | -6.83 / -7.95 | 0.8065 | 6.386 | 0.743 | 0.044 / 0.146 |
| `CHEMBL184599` | -6.69 / -6.75 | 0.7155 | 6.235 | 0.806 | 0.162 / 0.146 |
| `CHEMBL1077087` | -6.13 / -6.51 | 0.8922 | 6.038 | 0.757 | 0.168 / 0.169 |

[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. (a) PDB 5Y2O(1.80 Å)와 2XKW(2.02 Å) 간 교차 도킹 결합 에너지(-Vina Affinity) 비교, (b) 5Y2O에서의 대조군, 최종 5종 및 REINVENT4 통과 상위 3종의 3D CNN Affinity와 Pose Score(x10) 비교.]

표 4와 그림 3에서 최종 5종 모두 두 결정 구조에서 음수의 결합 에너지를 유지하며 입체 충돌 없는 안정적 포즈를 형성하였다. 다만 `CHEMBL5314241`은 `5Y2O`(`-7.21`) 대비 `2XKW`(`-5.24`)에서 Vina 결합 에너지가 약화되어 수용체 곁사슬 배향 변화에 상대적으로 민감함을 보였고, 반대로 `CHEMBL142221`은 `2XKW`에서 `-7.95 kcal/mol`로 `Pioglitazone`(`-7.69`)을 상회하였다.

### 4.3. 최종 우선 검토 후보 5종의 화학 구조 및 ADMET 안전성 해설

그림 4는 양성 대조군 `Pioglitazone`, ChEMBL 최종 후보 5종, 그리고 다음 절에서 도출된 REINVENT4 상위 2종의 2D 화학 구조를 나란히 비교하며, 그림 5는 최종 5종의 경구 흡수 및 4종 독성 프로파일을 시각화한다.

[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), ChEMBL 최종 우선 검토 후보 5종 및 REINVENT4 ADMET 통과 상위 2종(REINVX_096, REINVX_173)의 2D 화학 구조와 주요 도킹·독성 지표.]

최종 후보 5종의 구조적 특징과 개별 주의점은 다음과 같다.

- **CHEMBL358058 및 CHEMBL142221 (거울상 입체이성질체 쌍)**: 두 분자는 동일한 분자량(`272.39 Da`), 지용성(`logP 3.409`), 수소결합 수(`HBD 1`, `HBA 2`)를 지닌 다환식 케톤–하이드록시 골격의 거울상 이성질체이다. 2D 그래프 기반 GNN 3종(`GCN 0.0145`, `GAT 0.0496`, `AttentiveFP 0.0593`)에서는 동일한 예측치를 받았으나, 3D 도킹에서는 `5Y2O`에서 `CHEMBL358058`(`Aff -7.77`, `CNNscore 0.8671`)이, `2XKW`에서는 `CHEMBL142221`(`Aff -7.95`, `CNNscore 0.8170`)이 우세하여 3D 구조 모델의 입체화학 변별력을 실증하였다. 두 분자 모두 `DILI`(`0.044–0.048`)와 `ClinTox`(`0.035–0.037`) 예측치가 5종 중 가장 낮으나, 수용해도(`logS -3.219`, `-3.361`)는 상대적으로 낮은 편에 속해 지용성 관리가 필요하다.
- **CHEMBL5314241 (카복실산 피리딘–스피로아민 유도체)**: 분자량 `361.44 Da`, `logP 1.557`, `QED 0.823`(5종 중 최고), `logS -2.016`의 균형 잡힌 물성을 갖추고 있으며, 기존 TZD 산성 헤드그룹을 카복실산으로 대체한 구조로 `5Y2O`(`CNNaff 6.995`)와 `2XKW`(`CNNaff 6.635`) 모두에서 최상위 3D CNN 친화도를 보였다. 그러나 `hERG`(`0.183`)가 설정 컷오프(`0.200`)에 근접해 구조 변형 시 심장독성 상승 위험이 크며, 실제로 1차 생성 확장 단계에서 이 취약점이 그대로 드러났다.
- **CHEMBL184599 (아다만탄–피라졸린–니트릴 유도체)**: 분자량 `302.38 Da`, `logP 0.770`, `QED 0.806`으로 5종 중 가장 높은 수용해도(`logS -1.945`)와 우수한 경구 생체이용률(`0.817`)을 기록했고, `5Y2O`(`-6.69`)와 `2XKW`(`-6.75`)에서 일관된 결합 에너지를 보였다. 다만 `2XKW`에서의 `CNNscore`(`0.6202`)가 `5Y2O`(`0.7155`)보다 낮아 결합 포즈 안정성에 대한 추가 동역학 확인이 요구된다.
- **CHEMBL1077087 (저분자 카복실산 이환식 골격)**: 분자량 `250.34 Da`, `logP 2.618`의 간결한 구조로 `5Y2O`(`CNNscore 0.8922`, 5종 중 최고)와 `2XKW`(`Aff -6.51`, `CNNscore 0.7970`) 양쪽에서 높은 포즈 신뢰도를 보였다. 분자량이 작아 치환기 도입 여지가 크지만, 4종 독성 지표가 `0.168–0.171`로 5종 중에서는 상대적으로 컷오프에 가까운 수준이다.

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 경구 흡수(QED, HIA, Bioavailability; 높을수록 유리) 및 4종 독성(DILI, hERG, AMES, ClinTox; 점선 0.20 이하 유리) 프로파일 비교.]

그림 5에서 확인되듯 최종 5종은 모두 높은 장 흡수율(`HIA ≥ 0.934`)과 경구 생체이용률(`≥ 0.753`)을 유지하면서 4개 독성 지표가 일제히 `0.20` 컷오프 아래에 놓여 있다. 이는 ADMET 예측치 기준으로 경구용 장기 투여 후보에 적합한 균형 프로파일을 갖추었음을 보여주나, 실제 임상 안전성 검증을 대체할 수는 없다.

---

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

### 5.1. 1차 소규모 샘플링의 `hERG` 탈락 원인 진단과 2차 확장 개선

ChEMBL 기존 라이브러리 바깥의 화학 공간을 탐색하기 위해 생성 모델 REINVENT4(`Mol2Mol`, PubChem Prior)를 적용하고, 생성 분자와 원본 후보의 출처(provenance)를 분리한 뒤 동일한 평가 파이프라인으로 순환 검증하였다 [9]. 1차 탐색에서는 상위 3종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`)을 Seed로 `49`종(`49/49` Ro5 통과)을 생성해 `QED` 상위 10종을 평가하였다. 그 결과 `REINV_011`(`Aff -7.58`, `CNNscore 0.8764`)과 `REINV_009`(`Aff -7.42`, `CNNscore 0.7802`)은 부모(`CHEMBL5314241`)보다 도킹 점수가 향상되었으나, 10종 모두 엄격 7종 ADMET 동시 기준에서 탈락(`0/10`)하였다. 탈락 항목을 집계한 결과 경구 흡수·용해도는 `10/10` 전원 통과한 반면 `hERG > 0.2`가 `10/10` 전원 탈락의 공통 원인(`ClinTox` 5건, `DILI` 3건, `AMES` 1건)으로 밝혀졌다. 이는 1차 상위 10종이 모두 `hERG = 0.183`으로 컷오프 경계에 있던 `CHEMBL5314241`에서 파생되었기 때문이다.

이 진단에 따라 2차 확장에서는 `hERG` 여유가 충분한 `CHEMBL358058`(`0.130`), `CHEMBL142221`(`0.146`), `CHEMBL184599`(`0.146`)을 포함한 최종 5종 전체를 Seed로 `184`개 신규 유효 분자를 대량 생성하고 184종 전수에 ADMET-AI를 실행하였다. 표 5는 1차와 2차 탐색의 설계 변화와 개선 결과를 대비한다.

[TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교 (출처: experiment/step6_reinvent_evaluated_top10.csv, experiment/step6_reinvent_failure_summary.csv, experiment/step6_reinvent_expanded_all.csv)]
| 비교 항목 | 1차 탐색 (Round 1) | 2차 확장 탐색 (Round 2) |
|---|---|---|
| 입력 Seed 및 생성 규모 | 상위 3종 Seed; 신규 유효 `49`종 | 최종 5종 전체 Seed; 신규 유효 `184`종 (`184/184` Ro5 통과) |
| ADMET 평가 범위 | `QED` 상위 10종 평가 | `184`종 전수 ADMET-AI 평가 |
| 엄격 7종 ADMET 통과 | `0 / 10` (`0.0%`, 전원 `hERG > 0.2`) | `60 / 184` (`32.6%`) 엄격 7종 기준 통과 |
| 풀 파이프라인 순환 검증 | ADMET + GNINA 평가 (탈락 확인) | 통과 상위 10종에 ADMET + GNN 3종 + `MoLFormer` + GNINA 완수 |

### 5.2. 2차 확장 풀 파이프라인 순환 검증 및 구조 최적화 해석

2차 확장에서 엄격 7종 ADMET 필터를 통과한 `60`종 중 `QED` 상위 10종에 대해 Tox21 GNN 3종, IBM `MoLFormer-XL`, GNINA `5Y2O` 도킹까지 기존 ChEMBL 후보와 동일한 전체 파이프라인을 순환 적용하였다. 표 6은 도킹 상위 6종의 전체 평가 지표를 요약하며, 그림 6은 1차 대비 2차의 ADMET 통과율 개선과 도킹–`hERG` 분포 이동을 보여준다.

[TABLE_TITLE: 표 6. REINVENT4 2차 확장 엄격 ADMET 통과 분자 상위 6종의 풀 파이프라인 순환 검증 결과 (출처: experiment/step6_reinvent_full_pipeline_top10.csv)]
| 신규 생성 ID | 부모 후보 | QED | DILI / hERG | GAT / AFP / MF | 5Y2O Aff / CNN Score |
|---|---|---:|---|---|---|
| `REINVX_096` | `CHEMBL358058` | 0.784 | 0.047 / 0.132 | 0.043 / 0.060 / 0.676 | -7.66 / 0.9095 |
| `REINVX_173` | `CHEMBL358058` | 0.782 | 0.079 / 0.132 | 0.066 / 0.064 / 0.697 | -7.40 / 0.9004 |
| `REINVX_140` | `CHEMBL184599` | 0.776 | 0.182 / 0.147 | 0.039 / 0.043 / 0.652 | -7.30 / 0.8247 |
| `REINVX_081` | `CHEMBL184599` | 0.806 | 0.154 / 0.123 | 0.038 / 0.048 / 0.615 | -6.99 / 0.8295 |
| `REINVX_035` | `CHEMBL358058` | 0.784 | 0.048 / 0.136 | 0.043 / 0.060 / 0.666 | -6.78 / 0.7184 |
| `REINVX_029` | `CHEMBL1077087` | 0.757 | 0.176 / 0.160 | 0.045 / 0.038 / 0.711 | -6.58 / 0.8249 |

[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. (a) REINVENT4 1차(0/10) 대비 2차 확장(60/184, 32.6%)의 엄격 7종 ADMET 통과율 개선, (b) 1차 탈락군(붉은 x), 2차 통과군(녹색 원) 및 부모 5종(파란 별표)의 결합 에너지 대 hERG 분포.]

표 6과 그림 6을 종합하면 `REINVX_096`은 부모 `CHEMBL358058`의 비닐기(`C=C-`)가 알릴기(`C=CC-`, `MW 286.41 Da`)로 연장되면서 `QED`가 `0.743`에서 `0.784`로 높아졌고, 초저독성(`DILI 0.047`, `hERG 0.132`, `AMES 0.040`, `ClinTox 0.033`)을 유지하였다. 도킹 지표별로 구분하면 `REINVX_096`(`Aff -7.66`, `CNNscore 0.9095`, `CNNaff 6.756`)과 `REINVX_173`(`Aff -7.40`, `CNNscore 0.9004`, `CNNaff 6.706`)은 부모 `CHEMBL358058`(`Aff -7.77`, `CNNscore 0.8671`, `CNNaff 6.394`) 대비 `Vina Affinity`는 소폭 약화되었으나(`REINVX_096`은 대조군 `Pioglitazone -7.62`를 소폭 상회), 3D CNN 포즈 신뢰도(`CNNscore`)와 `CNNaff`가 뚜렷하게 향상되었다. 특히 `REINVX_173`은 고리 내 이중결합이 공액 엔온으로 재배열(`MW 270.37 Da`)되면서 Tox21 GNN 3종(`GCN 0.026`, `GAT 0.066`, `AttentiveFP 0.064`)과 `MoLFormer-XL` 대조군 유사도(`0.697`)도 함께 상승하였다. 반면 `REINVX_140`은 부모 `CHEMBL184599`(`Aff -6.69`, `CNNscore 0.7155`, `CNNaff 6.235`)에 메톡시기가 도입되면서 수용해도(`logS -1.824`)와 세 도킹 지표(`Aff -7.30`, `CNNscore 0.8247`, `CNNaff 6.845`)가 모두 개선되었다. 다만 `REINVX_096`과 `REINVX_173`은 다환식 입체중심을 다수 포함하므로 향후 실제 합성 가능성(SA score 및 역합성 경로) 검토가 필수적이다.

---

## 6. 반복 개선 이력, 한계점 및 향후 연구 방향

### 6.1. 프로젝트 수행 중 확인된 오류 및 개선 이력

본 가상 스크리닝 파이프라인을 구축·검증하는 과정에서 발생한 기술적 오류와 분석 한계, 그리고 이를 해결하기 위해 적용한 수정 조치는 표 7에 정리하였다.

[TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력 (출처: docs/deep-learning_progress_and_verification.md, docs/deep-learning_OPERATIONS_RUNBOOK.md, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv, experiment/step6_reinvent_failure_summary.csv, scripts/step4a_tox21_gnn_pparg.py, scripts/step5b_run_gnina_gpu.py, scripts/step6_run_reinvent4_mol2mol.py, scripts/step6b_validate_reinvent_top10.py)]
| # | 단계 | 확인된 오류 또는 한계 | 원인 진단 | 적용된 해결 조치 및 결과 |
|---:|---|---|---|---|
| 1 | Stage 1 (ADMET) | ChEMBL 원본 `15`건 `invalid_smiles` | `PF6⁻`/`AsF6⁻` 중성 `[PH]` 표기(`13`건) 등 원자가 오류 | 임의 보정 금지 원칙에 따라 제외 및 별도 실패 기록 보존 |
| 2 | Stage 6a (Tox21) | `GCN_canonical_Tox21` 0-in-degree 오류 | 일부 염·고립 원자 노드의 입력 차수 `0` 발생 | 전 그래프 `add_self_loop=True` 적용 후 `929/929` 추론 완료 |
| 3 | Stage 7 (GNINA) | 3D 임베딩 `1`건 실패 및 입체 충돌 `10`건 | `CHEMBL2373953` 좌표 생성 실패; 포켓 반발(`Aff > 0`) | 실패 ID 명시 기록; `Aff ≤ -6.0` 물리 기준 및 `2XKW` 교차 도킹 추가 |
| 4 | 확장 (REINVENT4) | `mol2mol_medium_similarity.prior` 로드 실패 | 체크포인트 아카이브 손상 오류 | 정상 `pubchem_ecfp4` Prior 전환으로 1·2차 정상 샘플링 완료 |
| 5 | 확장 (ADMET) | 1차 상위 10종 `hERG > 0.2` 전원 탈락(`0/10`) | `hERG 0.183` 경계 부모(`CHEMBL5314241`) 편중 | 최종 5종 전체 Seed 확장(`184`종) 및 전수 ADMET로 `60`종 통과 확보 |

### 6.2. 과학적 한계점 및 향후 연구 방향

- **계산 예측치와 실험 검증의 경계**: 본 연구의 ADMET, Tox21 활성, `MoLFormer-XL` 유사도, GNINA 도킹 수치는 모두 계산 모델 예측치이다. 따라서 ChEMBL 최종 5종 및 REINVENT4 생성 후보(`REINVX_096`, `REINVX_173`, `REINVX_140`)는 모델 예측 기준의 우선 검토 후보일 뿐 실제 생물학적 PPARG 효능이나 임상 안전성을 입증하지 않는다.
- **데이터 불균형 및 강체 도킹의 구조적 한계**: Tox21 `NR-PPAR-gamma` 데이터셋의 클래스 불균형으로 인해 절대 확률 보정에 제약이 있어 백분위 순위 기반 비교를 사용하였다. 또한 `PDB 5Y2O`와 `2XKW` 교차 도킹으로 단일 결정 구조 편향을 일부 완화했으나, 강체 수용체 도킹은 단백질 포켓의 유도 적합(induced fit)과 수화 효과를 반영하지 못한다.
- **향후 연구 계획**: 우선 검토 후보(`CHEMBL358058`, `CHEMBL142221`, `REINVX_096`, `REINVX_173`)를 대상으로 명시적 용매 분자동역학(MD) 시뮬레이션과 MM-GBSA 결합 자유에너지 계산을 수행하여 결합 안정성을 동적으로 검증할 필요가 있다. 이어서 합성 접근성(SA score) 및 역합성 경로 평가를 거친 뒤, *in vitro* PPARG 전사활성 분석(luciferase reporter assay)과 hERG 패치클램프 독성 시험으로 단계적 실험 검증을 진행할 계획이다.

---

## 7. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (`MONDO_0005148`) and PPARG (`ENSG00000132170`). https://platform.opentargets.org/disease/MONDO_0005148
2. UniProt Consortium. Peroxisome proliferator-activated receptor gamma (`PPARG_HUMAN`, `P37231`). https://www.uniprot.org/uniprotkb/P37231
3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (`5Y2O`, 1.801 Å) and Ligand binding domain of human PPAR-gamma with pioglitazone (`2XKW`, 2.02 Å). https://www.rcsb.org/structure/5Y2O
4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. *Nucleic Acids Research*, 52(D1), D1180–D1192.
5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. *Bioinformatics*, 40(7), btae416.
6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. *ACS Omega*, 6(41), 27233–27238.
7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties (MoLFormer-XL). *Nature Machine Intelligence*, 4, 1256–1264.
8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. *Journal of Cheminformatics*, 13, 43.
9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. *Journal of Cheminformatics*, 16, 20.
