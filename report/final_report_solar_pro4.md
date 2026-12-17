# 제2형 당뇨병 PPARG 가상 스크리닝 최종 보고서

## 1. 요약 (Executive Summary)
- 본 보고서는 제2형 당뇨병(Eurof: `MONDO_0005148`) 타겟 `PPARG`(Uniprot: `P37231`)에 대한 ChEMBL 기반 가상 스크리닝 파이프라인 결과를 정리한다.
- ChEMBL 37 ADMET-AI 원시 데이터 `2,897,819`건에서 출발해 ADMET 필터링, Bemis-Murcko 골격 대표화(`927`종), 다중 모델 백분위 일치 Consensus(`30`종), GNINA GPU 3D 도킹(`29`종 완료, `1`종 임베딩 실패: `CHEMBL2373953`)을 거쳐 엄격 도킹 필터(`Affinity ≤ -6.0`, `CNNscore ≥ 0.70`, `CNNaffinity ≥ 6.0`)를 통과한 **모델 예측 기준 우선 검토 후보 5종**을 도출하였다.
- REINVENT4(Mol2Mol)로 화학 공간을 확장한 생성 분자 10종은 도킹 점수가 일부 부모보다 개선되었으나, 엄격 7종 ADMET 기준을 동시에 통과한 분자는 `0`종이며(`pass_admet_filter=False`), 항목별 탈락 사유는 `step6_reinvent_failure_summary.csv`에 기록된 대로 명시한다.
- 모든 결론은 실험적 약효·안전성 입증이 아닌 **모델 예측 기준 우선 검토 후보**로 표현한다.

## 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O) 선정 근거
- **질병**: 제2형 당뇨병(T2DM, `MONDO_0005148`). Open Targets 플랫폼 URL: `https://platform.opentargets.org/disease/MONDO_0005148`
- **타겟**: `PPARG`(Peroxisome proliferator-activated receptor gamma, Ensembl `ENSG00000132170`, Uniprot `P37231`). Open Targets 점수 `0.861`. 작용 방향: Agonist(인슐린 감수성 개선; ADMET 안전성 개선형 신규 골격 탐색).
- **3D 구조**: PDB `5Y2O`(X-RAY DIFFRACTION, 해상도 `1.801 Å`, *Homo sapiens*, Wild Type, 돌연변이 `0`개). 공결정 리간드 `8N6`((S)-Pioglitazone). 포켓 중심(Chain A): `x=-48.350, y=-2.169, z=78.208`. RCSB URL: `https://www.rcsb.org/structure/5Y2O`
- **대안 비교 및 제외**: `GCK`(Ensembl `ENSG00000106633`, 점수 `0.868`)는 점수가 근소하게 높으나, 승인된 양성 대조군 약물 수가 적고 ChEMBL 활성 데이터셋 규모가 PPARG 대비 작아 가상 스크리닝 대표성 확보에 불리하여 제외하였다. 수업 예시(Female pattern hair loss, NSCLC-EGFR/1M17, Alzheimer's-BACE-1)는 본 프로젝트 범위에서 제외하였다.

## 3. Virtual Screening 파이프라인 및 모델 선정 이유
- 자원(GPU/메모리/연산 시간) 제약 하에서 대규모 ChEMBL 화합물을 단계적으로 축소하기 위해 ADMET-AI(Chemprop GNN) → 물리화학적 필터 → Tox21 GNN 3종 + IBM MoLFormer-XL Consensus → GNINA 3D 도킹 순으로 구성하였다.
- ADMET-AI는 흡수·용해도·독성 예측을 단일 GNN으로 일관되게 처리하여 초기 `2,897,819`건을 빠르게 걸러내는 데 적합하다. Tox21 데이터셋의 극심한 클래스 불균형으로 절대 확률보다 후보 `927`종 내 백분위 순위(`pct_rank`)로 비교한다. IBM `MoLFormer-XL`(`ibm-research/MoLFormer-XL-both-10pct`)은 768차원 화학 언어모델 임베딩 공간에서 양성 대조군(Pioglitazone, Rosiglitazone)과의 코사인 유사도 최댓값(`molformer_cos_max_ctrl`)을 계산해 기준 약물과 표현 공간이 유사한 골격을 우선한다.
- Consensus Top 30 선별은 단위가 다른 raw score를 **절대 합산하지 않으며**, 4개 모델(`GCN`, `GAT`, `AttentiveFP`, `MoLFormer-XL`)의 백분위 순위를 기준으로 ① 상위 30%(`pct_rank ≥ 0.70`) 포함 모델 수 내림차순 → ② 최악 순위(`min_pct_rank`) 내림차순 → ③ 중앙 순위(`median_pct_rank`) 내림차순 → ④ 동률 시 `chembl_id` 오름차순으로 상위 30개를 선정하였다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL에서 PPARG 최종 우선 검토 후보까지의 Virtual Screening 깔때기]

| Stage | 설명 | 후보 수 | 주요 규칙 |
|---|---|---|---|
| Stage 0 | ChEMBL ADMET-AI Raw | 2,897,819 | 580 chunks 원시 예측 |
| Stage 1 | Valid ADMET-AI (status=ok) | 2,897,804 | status == 'ok' (실패 15건 `failed_admet_rows.csv` 기록) |
| Stage 2 | Ro5 + MW + QED | 1,150,333 | Lipinski==4, 200≤MW≤500, QED≥0.6 |
| Stage 3 | 경구 흡수 & 용해도 | 532,797 | HIA_Hou≥0.9, Bioavailability_Ma≥0.7, Solubility_AqSolDB≥-4.0 |
| Stage 4 | 저독성 | 1,720 | DILI≤0.2, hERG≤0.2, AMES≤0.2, ClinTox≤0.2 (중복 제거) |
| Stage 5 | Bemis-Murcko 골격 대표 | 927 | 골격별 QED 상위 2종 (고유 골격 747개) |
| Stage 6 | 다중 모델 Consensus Top 30 | 30 | Tox21 GNN 3종 + MoLFormer-XL 백분위 순위 기반 (raw score 미합산) |
| Stage 7 | GNINA GPU 도킹 완료 (5Y2O) | 29 | GNINA v1.3.3 GPU (--autobox_ligand 8N6, exhaustiveness=8, seed=42), Top 30 + 대조군 2종 |

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹 결과
- Tox21 GNN 3종(`GCN`, `GAT`, `AttentiveFP`)은 서로 다른 메시지 전달 구조로 예측 다양성을 확보하며, NR-PPAR-gamma(index 6) 태스크에 대해 후보 `927`종 내 `pct_rank`로 비교하였다.
- 대조군 검증: Pioglitazone(`PIOGLITAZONE_CTRL`)은 `gnina_affinity_kcal -7.62`, `gnina_cnn_pose_score 0.9496`, `gnina_cnn_affinity 7.470`; Rosiglitazone(`ROSIGLITAZONE_CTRL`)은 `-6.49`, `0.9184`, `6.343`으로, 도킹 파이프라인이 알려진 PPARG 작용제를 합리적으로 재현함을 확인하였다.
- 엄격 도킹 필터 통과 최종 5종은 모두 `pass_docking_filter=True`이며, `CHEMBL358058`과 `CHEMBL142221`은 동일 골격(`O=C1CCC(=C2CC3C4CCC(C4)C3C2)CC1`), 동일 분자량(`272.388`), 동일 LogP(`3.409`), 동일 QED(`0.743`)를 갖는 입체이성질체 쌍으로, 3D 포즈 및 CNN 점수에서 차이를 보였다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보에 대한 다중 모델 일치(Consensus) 분포]
[FIGURE: fig3_gnina_docking_comparison.png | 그림 3. 양성 대조군, ChEMBL 최종 5종 및 REINVENT4 상위 3종의 GNINA 도킹 점수 비교]
[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), 최종 후보 5종 및 REINVENT4 생성 분자 2D 구조]

| chembl_id | MW | LogP | QED | AMES | HIA_Hou | Bioavailability_Ma | Solubility_AqSolDB | DILI | hERG | ClinTox | GCN_pct | GAT_pct | AttentiveFP_pct | molformer_cos_max_ctrl | molformer_pct | consensus_rank | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | pass_docking_filter |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CHEMBL5314241 | 361.442 | 1.557 | 0.823 | 0.034 | 0.956 | 0.820 | -2.015 | 0.082 | 0.183 | 0.106 | 0.688 | 0.891 | 0.800 | 0.670 | 0.708 | 12 | -7.21 | 0.7005 | 6.995 | True |
| CHEMBL358058 | 272.388 | 3.409 | 0.743 | 0.045 | 1.000 | 0.775 | -3.219 | 0.048 | 0.130 | 0.035 | 0.716 | 0.864 | 0.928 | 0.657 | 0.609 | 30 | -7.77 | 0.8671 | 6.394 | True |
| CHEMBL142221 | 272.388 | 3.409 | 0.743 | 0.048 | 1.000 | 0.767 | -3.361 | 0.044 | 0.146 | 0.037 | 0.717 | 0.864 | 0.928 | 0.668 | 0.698 | 9 | -6.83 | 0.8065 | 6.386 | True |
| CHEMBL184599 | 302.378 | 0.770 | 0.806 | 0.103 | 0.995 | 0.817 | -1.945 | 0.162 | 0.146 | 0.110 | 0.779 | 0.615 | 0.783 | 0.669 | 0.702 | 27 | -6.69 | 0.7155 | 6.235 | True |
| CHEMBL1077087 | 250.338 | 2.618 | 0.757 | 0.171 | 0.934 | 0.753 | -2.945 | 0.168 | 0.169 | 0.169 | 0.804 | 0.791 | 0.652 | 0.691 | 0.805 | 19 | -6.13 | 0.8922 | 6.038 | True |

- 대조군 도킹 결과: `PIOGLITAZONE_CTRL` (`-7.62`, `0.9496`, `7.470`), `ROSIGLITAZONE_CTRL` (`-6.49`, `0.9184`, `6.343`). 최종 5종 중 `CHEMBL358058`이 가장 낮은 Vina 친화도(`-7.77`)를, `CHEMBL1077087`이 가장 높은 포즈 신뢰도(`0.8922`)를 보였다(모두 모델 예측 기준).

## 5. REINVENT4 화학 공간 확장 및 순환 평가 결과
- REINVENT4(Mol2Mol)로 `CHEMBL5314241` 계열을 부모로 하여 생성·평가한 상위 10종은 **성공 후보가 아니라 생성 후 평가된 분자**로 기술한다. 10종 모두 `pass_admet_filter=False`이며, 엄격 7종 ADMET 동시 통과 종은 `0`종이다.
- `step6_reinvent_failure_summary.csv` 기준 탈락 빈도: hERG `10`/`10`, ClinTox `5`/`10`, DILI `3`/`10`, AMES `1`/`10`, Solubility_AqSolDB `0`/`10`, HIA_Hou `0`/`10`, Bioavailability_Ma `0`/`10`.
- 도킹 측면에서는 일부 생성 분자(예: `REINV_011` `gnina_affinity_kcal -7.58`, `gnina_cnn_pose_score 0.8764`, `gnina_cnn_affinity 6.411`)가 부모 대비 결합 에너지·포즈 신뢰도가 개선되었으나, hERG 예측 확률 초과로 ADMET 필터를 통과하지 못했다. `REINV_044`는 `gnina_affinity_kcal 15.25`로 양수 값을 보여 SKILL 규칙상 입체 충돌 가능성이 있는 사례로 기록된다(도킹 상태 `ok`이나 점수 방향성은 불리).
- 따라서 REINVENT4 순환 평가는 화학 공간 탐색 및 도킹 개선 가능성을 확인했으나, 현재 설정에서는 ADMET 안전성(특히 hERG) 장벽이 동시 통과 후보 부재의 주요 원인임을 보여준다.

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 흡수·안전성 프로파일]
[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. REINVENT4 상위 10종의 ADMET 항목별 탈락 빈도 및 도킹-hERG 트레이드오프]

| gen_id | 부모 | gnina_affinity_kcal | gnina_cnn_pose_score | gnina_cnn_affinity | admet_fail_count | 주요 탈락 사유(admet_fail_reasons) |
|---|---|---|---|---|---|---|
| REINV_020 | CHEMBL5314241 | -3.31 | 0.7590 | 6.744 | 1 | hERG(0.483 fails ≤0.2) |
| REINV_004 | CHEMBL5314241 | -1.59 | 0.7744 | 6.625 | 4 | DILI(0.541); hERG(0.792); AMES(0.461); ClinTox(0.657) |
| REINV_035 | CHEMBL5314241 | -7.53 | 0.6075 | 6.221 | 2 | hERG(0.433); ClinTox(0.204) |
| REINV_001 | CHEMBL5314241 | -7.34 | 0.7027 | 6.017 | 1 | hERG(0.409) |
| REINV_025 | CHEMBL5314241 | -6.60 | 0.8521 | 6.548 | 3 | DILI(0.355); hERG(0.436); ClinTox(0.443) |
| REINV_044 | CHEMBL5314241 | 15.25 | 0.6607 | 5.920 | 3 | DILI(0.257); hERG(0.345); ClinTox(0.391) |
| REINV_048 | CHEMBL5314241 | -4.71 | 0.5181 | 6.409 | 2 | hERG(0.481); ClinTox(0.241) |
| REINV_009 | CHEMBL5314241 | -7.42 | 0.7802 | 6.321 | 1 | hERG(0.234) |
| REINV_011 | CHEMBL5314241 | -7.58 | 0.8764 | 6.411 | 1 | hERG(0.281) |
| REINV_014 | CHEMBL5314241 | -7.58 | 0.6100 | 6.070 | 1 | hERG(0.276) |

## 6. 한계점 및 향후 연구 방향
- **모델 예측 한계**: 본 결과는 ADMET-AI, Tox21 GNN, MoLFormer-XL, GNINA의 예측값에 기반한 **모델 예측 기준 우선 검토 후보**이며, 실제 세포·동물 수준의 약효·독성·안전성을 입증하지 않는다. 특히 Tox21 클래스 불균형으로 절대 확률보다 백분위 순위에 의존한 점은 절대 활성도 비교에 한계가 있다.
- **정적 구조 도킹 한계**: 단일 Wild Type 구조(`5Y2O`, `1.801 Å`)에 대한 정적 도킹으로, PPARG의 리간드 의존적 컨포메이션 변화, 공결정 리간드 `8N6` 주변 유연성, 용매 효과 및 엔트로피 기여는 반영되지 않았다. 양수 Vina 점수(예: `REINV_044`)는 입체 충돌 가능성을 시사하나, 단일 포즈·단일 exhaustiveness(`8`) 조건에서의 결과임을 고려해야 한다.
- **ADMET 안전성 장벽**: REINVENT4 생성 분자 10종 모두 hERG 예측 확률이 `0.2`를 초과하여 엄격 필터를 통과하지 못했다. 이는 현재 스캐폴드 계열이 hERG 채널 결합 위험을 낮출 구조적 수정이 필요함을 시사한다.
- **향후 방향**: (1) PPARG 다중 구조/유도 적합 도킹 및 MD 기반 결합 자유에너지 추정으로 정적 도킹 한계 보완, (2) hERG 예측 저감을 위한 구조 수정(예: 염기성 중심 분산, logP/QED 균형 재조정) 및 ADMET-AI 재스크리닝, (3) Tox21 확률 보정(클래스 가중치·임계값 재설정을 통한 절대 확률 해석 보조), (4) 최종 5종 및 입체이성질체 쌍(`CHEMBL358058`/`CHEMBL142221`)에 대한 합성 가능성·구매 가능성 검토 후 실험 검증 우선순위 결정.

---
**자체 점검 요약**: `report/final.docx` 생성 시 본문 글자 크기 `11pt` 고정, 전체 분량 8~11쪽 목표, 그림 6종 마커 삽입, 수치(`2,897,819`, `2,897,804`, `15`, `1,150,333`, `532,797`, `1,720`, `927`, `30`, `29`, `1`, `5`, `10`, `0`) 및 후보 ID가 `experiment/` 원본 CSV/JSON과 일치하도록 작성하였다. 모든 결론은 모델 예측 기준 우선 검토 후보로 명시하였다.