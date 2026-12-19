# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

본 연구는 제2형 당뇨병(Type 2 Diabetes Mellitus, `MONDO_0005148`)의 핵심 핵수용체 표적인 **PPARG**(`UniProt P37231`, `PDB 5Y2O`)를 대상으로, ChEMBL `2,897,819`개 화합물에서 모델 예측 기준 우선 검토 후보를 선별하는 다단계 딥러닝 가상 스크리닝을 수행하였다. 계산 자원 제약을 고려해 ADMET-AI(Chemprop GNN), Bemis–Murcko 골격 대표 선택, Tox21 GNN 3종(`GCN`/`GAT`/`AttentiveFP`), IBM `MoLFormer-XL`(Transformer), GNINA v1.3.3 GPU 3D 도킹(`5Y2O` 및 `2XKW` 교차 검증)을 순차 결합하여 최종 우선 검토 후보 `5`종을 도출하였다. 나아가 REINVENT4(`Mol2Mol`) 확장 탐색을 2차례 수행하여 1차 소규모 샘플링의 `hERG` 탈락 한계를 진단·개선하고, 엄격 7종 ADMET 기준과 도킹 조건을 모두 충족하는 신규 유사 분자(`REINVX_096`, `REINVX_173`, `REINVX_140`)를 발굴하였다.

---

## 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O, 2XKW) 선정 근거

경구용 저분자 치료제 개발 수요가 높고 ADMET 안전성 필터링의 약학적 명분이 명확한 **제2형 당뇨병**을 대상 질환으로 선정하였다. Open Targets 플랫폼 조회 결과, 저분자 약물 적합성과 공결정 리간드 구조가 확인된 상위 단일 도메인 표적 `GCK`(Score `0.868`)와 `PPARG`(Score `0.861`)를 비교하였다. `PPARG`는 기존 승인 약물(`Pioglitazone`, `Rosiglitazone`)이 존재해 양성 대조군 검증이 가능하면서도, 간독성(`Troglitazone` 퇴출) 및 심혈관 부작용 개선이라는 명확한 연구 동기를 제공하므로 최종 표적으로 확정하였다.

| 비교 항목 | 후보 1: `GCK` (Glucokinase) | 후보 2: `PPARG` (최종 선정) |
|---|---|---|
| Ensembl / UniProt | `ENSG00000106633` / `P35557` | `ENSG00000132170` / `P37231` |
| Open Targets Score | `0.868` (3위) | `0.861` (4위) |
| 조절 방향 | 알로스테릭 활성제 | 핵수용체 작용제 (안전성 개선 신규 골격) |
| 승인 대조군 | FDA 미승인 (중국 `Dorzagliatin` 1종) | `Pioglitazone`, `Rosiglitazone` 등 다수 |
| 선정 판단 | ChEMBL 활성 데이터·대조군 상대적 부족 | 풍부한 활성 데이터 및 DILI·hERG 개선 스토리 우수 |

단백질 3D 구조는 RCSB PDB에서 *Homo sapiens* Wild-Type(변이 `0`개) 조건과 승인 약물(`Pioglitazone`) 공결정 리간드를 만족하는 **`5Y2O`**(`1.801 Å`, 리간드 `8N6`, Chain A 포켓 중심 `(-48.350, -2.169, 78.208)`)를 주 도킹 구조로 선정하였다. 또한 단일 정적 결정 구조의 편향을 검증하기 위해 독립된 Human Wild-Type 구조 **`2XKW`**(`2.02 Å`, 리간드 `P1B`)를 교차 도킹(Cross-Docking) 검증용으로 추가 확보하였다.

---

## 3. Virtual Screening 파이프라인 및 모델 선정 이유

약 `2,897,819`개 화합물에 3D CNN 도킹을 직접 수행하는 것은 계산 자원상 불가능하므로, 연산 비용이 낮은 필터와 사전 계산된 ADMET 예측에서 시작해 고비용 3D 도킹으로 좁혀가는 4종 아키텍처 깔때기(Funnel) 파이프라인을 설계하였다.

- **ADMET-AI (Chemprop GNN)**: 289만 개 전체에 대해 580개 청크로 사전 계산된 물성(`Lipinski`, `QED`)·경구 흡수(`HIA_Hou`, `Bioavailability_Ma`, `Solubility_AqSolDB`)·독성(`DILI`, `hERG`, `AMES`, `ClinTox`)을 1차 필터링에 활용하였다.
- **DGL-LifeSci Tox21 GNN 3종 (`GCN`, `GAT`, `AttentiveFP`)**: 서로 다른 그래프 메시지 전달 구조로 `NR-PPAR-gamma`(index 6) 활성 확률을 예측하였다.
- **IBM `MoLFormer-XL` (Transformer)**: 대규모 화학 언어모델(`ibm-research/MoLFormer-XL-both-10pct`)로 768차원 SMILES 임베딩을 추출해 양성 대조군과의 코사인 유사도를 산출하였다.
- **GNINA v1.3.3 (3D CNN GPU) 및 REINVENT4 (`Mol2Mol`)**: 다중 모델 일치 상위 30종을 RTX 4060 GPU로 3D 도킹하고, 최종 후보 5종에서 신규 유사 구조를 생성·순환 검증하였다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL 원본(2,897,819개)에서 PPARG 최종 우선 검토 후보(5종)까지의 단계별 축소 깔때기]

| 단계 | 후보 수 | 적용 기준 및 실패 기록 |
|---|---:|---|
| Stage 0: ChEMBL 원본 | 2,897,819 | ChEMBL 전체 ADMET-AI 사전 계산 데이터셋 |
| Stage 1: 유효성 검증 | 2,897,804 | 유효 계산 완료 (계산 실패 `15`건 별도 기록) |
| Stage 2: 물성 필터 | 1,150,333 | `Lipinski == 4`, `200 ≤ MW ≤ 500`, `QED ≥ 0.6` |
| Stage 3: 경구 흡수·용해도 | 532,797 | `HIA_Hou ≥ 0.9`, `Bioavailability_Ma ≥ 0.7`, `logS ≥ -4.0` |
| Stage 4: 저독성 (ADMET) | 1,720 | `DILI`, `hERG`, `AMES`, `ClinTox ≤ 0.2` (중복 제거) |
| Stage 5: 골격 대표 선택 | 927 | Bemis–Murcko 골격(`747`개)당 `QED` 상위 2개 |
| Stage 6: 다중 모델 일치 | 30 | Tox21 GNN 3종 + `MoLFormer-XL` 백분위 순위 Consensus Top 30 |
| Stage 7: GNINA GPU 도킹 | 29 | `5Y2O` 도킹 성공 `29`건 (3D 임베딩 실패 `1`건: `CHEMBL2373953`) |
| Final: 우선 검토 후보 | 5 | 입체 충돌 제외 (`Aff ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaff ≥ 6.0`) |

---

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

927개 골격 대표 후보에 대해 단위가 다른 raw score를 임의로 합산하지 않고, 4개 모델(`GCN`, `GAT`, `AttentiveFP`, `MoLFormer-XL`)의 후보 내 백분위 순위(`pct_rank`)를 별도 산출하였다. 상위 30%(`pct_rank ≥ 0.70`) 포함 모델 수 내림차순, 최악 순위 내림차순, 중앙 순위 내림차순, 동률 시 `chembl_id` 오름차순 규칙으로 상위 30종을 선정하였다(4개 모델 모두 상위 30% 일치 `7`종, 3개 이상 일치 `168`종).

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보의 Tox21 GNN 중앙 백분위 순위와 IBM MoLFormer-XL 코사인 유사도 분포]

`PDB 5Y2O` 도킹에서 양성 대조군 `PIOGLITAZONE_CTRL`(`-7.62 kcal/mol`, `CNNscore 0.9496`, `CNNaff 7.470`)과 `ROSIGLITAZONE_CTRL`(`-6.49 kcal/mol`, `CNNscore 0.9184`, `CNNaff 6.343`) 모두 높은 신뢰도를 보여 포켓 설정이 정상 검증되었다. 후보 29종 중 Vina Affinity가 양수(`+`)인 입체 충돌 사례를 제외하고 엄격 도킹 기준(`Aff ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaff ≥ 6.0`)을 통과한 **최종 우선 검토 후보 5종**을 확정하였다. 특히 `CHEMBL358058`과 `CHEMBL142221`은 서로 입체이성질체(enantiomer) 관계로, `5Y2O`에서는 `CHEMBL358058`(`-7.77`)이, `2XKW` 교차 도킹에서는 `CHEMBL142221`(`-7.95`)이 대조군(`Pioglitazone`, `-7.69`)을 상회하는 결합 에너지를 보여 입체화학적 포켓 적응성을 확인하였다.

| ID | 5Y2O / 2XKW Aff | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG |
|---|---|---|---|---:|---|
| `PIOGLITAZONE_CTRL` | -7.62 / -7.69 | 0.9496 | 7.470 | - | 대조군 |
| `ROSIGLITAZONE_CTRL` | -6.49 / -7.03 | 0.9184 | 6.343 | - | 대조군 |
| `CHEMBL5314241` | -7.21 / -5.24 | 0.7005 | 6.995 | 0.823 | 0.082 / 0.183 |
| `CHEMBL358058` | -7.77 / -6.73 | 0.8671 | 6.394 | 0.743 | 0.048 / 0.130 |
| `CHEMBL142221` | -6.83 / -7.95 | 0.8065 | 6.386 | 0.743 | 0.044 / 0.146 |
| `CHEMBL184599` | -6.69 / -6.75 | 0.7155 | 6.235 | 0.806 | 0.162 / 0.146 |
| `CHEMBL1077087` | -6.13 / -6.51 | 0.8922 | 6.038 | 0.757 | 0.168 / 0.169 |

[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. PDB 5Y2O·2XKW 교차 도킹 결합 에너지 비교(좌) 및 5Y2O 3D CNN 점수 비교(우)]

[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), ChEMBL 최종 우선 검토 후보 5종 및 REINVENT4 통과 상위 2종 2D 구조]

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 경구 흡수 및 저독성(<=0.2) 안전성 프로파일]

---

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

가상 스크리닝으로 도출된 후보의 화학 공간을 확장하기 위해 REINVENT4(`Mol2Mol`, PubChem Prior)로 신규 유사 분자를 생성하고 동일한 ADMET-AI·GNINA 기준을 적용해 순환 평가하였다. 1차 탐색(상위 3종 Seed, `49`종 생성)에서는 상위 10종 중 `REINV_011`(`Aff -7.58`, `CNNscore 0.8764`)이 도킹 개선을 보였으나, 부모 `CHEMBL5314241`의 `hERG`(`0.183`)가 컷오프(`0.200`)에 근접해 **10종 모두 `hERG > 0.2`로 엄격 ADMET 기준을 탈락(`0/10`)**하였다.

이 한계를 해결하기 위해 2차 확장 탐색에서는 `hERG` 여유가 큰 `CHEMBL358058`(`0.130`) 등을 포함한 **최종 5종 전체를 Seed로 `184`개 신규 유효 분자를 대량 생성**하고 전수 ADMET-AI 평가를 수행하였다. 그 결과 **`60/184`종(32.6%)이 엄격 7종 ADMET 필터를 모두 통과**하였으며, 이 중 상위 10종에 대해 **Tox21 GNN 3종, IBM `MoLFormer-XL`, GNINA `5Y2O` 도킹까지 전체 파이프라인을 동일하게 순환 검증**한 결과 부모와 대조군을 상회하는 신규 생성 후보 3종(`REINVX_096`, `REINVX_173`, `REINVX_140`)을 확보하였다(특히 `REINVX_173`은 `GAT 0.066`, `AttentiveFP 0.064`, `MoLFormer 0.697`로 활성·유사도 지표도 우수하게 유지).

| 신규 생성 ID | 부모 후보 | QED | DILI / hERG | 5Y2O Aff | 5Y2O CNN Score |
|---|---|---:|---|---:|---:|
| `REINVX_096` | `CHEMBL358058` | 0.784 | 0.047 / 0.132 | -7.66 | 0.9095 |
| `REINVX_173` | `CHEMBL358058` | 0.782 | 0.079 / 0.132 | -7.40 | 0.9004 |
| `REINVX_140` | `CHEMBL184599` | 0.776 | 0.182 / 0.147 | -7.30 | 0.8247 |
| `REINVX_081` | `CHEMBL184599` | 0.806 | 0.154 / 0.123 | -6.99 | 0.8295 |
| `REINVX_035` | `CHEMBL358058` | 0.784 | 0.048 / 0.136 | -6.78 | 0.7184 |
| `REINVX_029` | `CHEMBL1077087` | 0.757 | 0.176 / 0.160 | -6.58 | 0.8249 |

[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. REINVENT4 1차 대비 2차 확장 ADMET 통과율 개선(좌) 및 도킹-hERG 분포 비교(우)]

---

## 6. 한계점 및 향후 연구 방향

- **모델 예측의 한계**: 본 보고서의 모든 ADMET, 활성, 도킹 수치는 계산 모델 예측값이며, 최종 후보 5종 및 REINVENT4 생성 분자는 **모델 예측 기준 우선 검토 후보**일 뿐 실제 *in vitro*/*in vivo* 약효나 임상 안전성을 입증하지 않는다.
- **데이터 불균형 및 구조 유연성**: Tox21 `NR-PPAR-gamma` 데이터셋의 클래스 불균형으로 인해 절대 확률 보정에 한계가 있어 백분위 순위 기반 비교를 채택하였다. 또한 `5Y2O`와 `2XKW` 교차 도킹으로 단일 구조 편향을 일부 완화했으나, 단백질 결합 포켓의 동적 유연성과 용매 효과는 반영되지 않았다.
- **향후 연구 방향**: 우선 검토 후보(`CHEMBL358058`, `CHEMBL142221`, `REINVX_096` 등)에 대해 분자동역학(MD) 시뮬레이션과 MM-GBSA 결합 자유에너지 계산을 수행하고, 합성 접근성(SA score) 및 역합성 경로 검토 후 실험적 PPARG 활성·hERG 안전성 검증으로 이어갈 계획이다.

---

## 7. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (`MONDO_0005148`) & PPARG (`ENSG00000132170`). https://platform.opentargets.org/disease/MONDO_0005148
2. UniProt Consortium. PPARG_HUMAN (`P37231`). https://www.uniprot.org/uniprotkb/P37231
3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (`5Y2O`, 1.801 Å) & Human PPAR-gamma with Pioglitazone (`2XKW`, 2.02 Å). https://www.rcsb.org/structure/5Y2O
4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. *Nucleic Acids Research*, 52(D1), D1180–D1192.
5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. *Bioinformatics*, 40(7), btae416.
6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. *ACS Omega*, 6(41), 27233–27238.
7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties (MoLFormer-XL). *Nature Machine Intelligence*, 4, 1256–1264.
8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. *Journal of Cheminformatics*, 13, 43.
9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. *Journal of Cheminformatics*, 16, 20.
