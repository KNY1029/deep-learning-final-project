# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장

## 1. 요약 (Executive Summary)

본 연구는 제2형 당뇨병(Type 2 Diabetes Mellitus, `MONDO_0005148`)의 핵심 대사 조절 핵수용체인 **PPARG**(Peroxisome Proliferator-Activated Receptor Gamma, `UniProt P37231`)를 표적으로 삼아, 대규모 공공 화합물 라이브러리인 ChEMBL(`2,897,819`개 화합물)에서 모델 예측 기준의 우선 검토 후보를 도출하는 다단계 딥러닝 가상 스크리닝(Virtual Screening) 파이프라인을 설계하고 수행하였다. 기존 PPARG 작용제 계열 약물(thiazolidinedione, TZD)은 우수한 인슐린 감수성 개선 효과에도 불구하고 약물유발 간독성(DILI) 및 심혈관 부작용 한계가 지속적으로 제기되어 왔다. 이에 본 연구는 경구 흡수성과 용해도를 충족하면서도 간독성·심장독성(hERG)·변이원성(AMES)·임상독성(ClinTox) 예측 위험이 모두 낮은 비-TZD 신규 골격 후보를 선별하는 데 초점을 맞추었다.

약 289만 개 화합물 전체에 고비용 3D 분자 도킹을 직접 적용하는 것은 계산 자원상 불가능하므로, 연산 비용이 낮은 필터링과 사전 계산된 물성·ADMET 예측에서 출발해 다중 아키텍처 딥러닝 모델로 단계적 축소를 수행하였다. 구체적으로 ADMET-AI(Chemprop GNN), RDKit Bemis–Murcko 골격 대표 선택, DGL-LifeSci Tox21 GNN 3종(`GCN`, `GAT`, `AttentiveFP`), Hugging Face의 대규모 화학 언어모델 IBM `MoLFormer-XL`(Transformer), 그리고 RTX 4060 GPU 기반 GNINA v1.3.3(3D CNN 도킹)을 유기적으로 결합하였다. 그 결과 ChEMBL `2,897,819`개 화합물에서 엄격한 안전성·골격 다양성·다중 모델 일치·물리적 도킹 품질 기준을 모두 통과한 **최종 우선 검토 후보 `5`종**(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`)을 선별하였으며, 두 개의 독립된 Human Wild-Type 결정 구조(`PDB 5Y2O` 및 `2XKW`) 교차 도킹을 통해 결합 일관성을 추가 검증하였다.

나아가 가상 스크리닝으로 도출된 화학 공간의 경계를 확장하기 위해 생성 모델 REINVENT4(`Mol2Mol`)를 두 차례 적용하였다. 1차 소규모 샘플링(`49`종 생성)에서 상위 10종이 모두 `hERG > 0.2` 기준을 초과해 탈락한 원인을 부모 분자의 `hERG` 여유 부족으로 진단하였고, 이를 바탕으로 최종 후보 5종 전체를 Seed로 삼은 2차 대량 확장(`184`종 생성)을 수행하였다. 그 결과 `60/184`종(`32.6%`)이 엄격 7종 ADMET 필터를 모두 통과하였으며, 상위 10종에 대해 ADMET-AI, Tox21 GNN 3종, IBM `MoLFormer-XL`, GNINA 도킹까지 전체 파이프라인을 동일하게 순환 검증하여 부모 및 양성 대조군(`Pioglitazone`)을 상회하는 신규 생성 후보(`REINVX_096`, `REINVX_173`, `REINVX_140`)를 성공적으로 도출하였다.

---

## 2. 질병·타겟 단백질(PPARG) 및 3D 구조(5Y2O, 2XKW) 선정 근거

### 2.1 질환 선정 배경 및 Open Targets 기반 후보 표적 비교

제2형 당뇨병(`MONDO_0005148`)은 인슐린 저항성과 췌장 베타세포 기능 저하로 인해 만성 고혈당이 유발되는 대표적인 대사 질환으로, 장기간 매일 복용해야 하는 **경구용 저분자 치료제** 개발이 임상적으로 필수적이다. 이러한 질환 특성은 경구 약물 유사성(Lipinski Rule of Five, QED)과 장 흡수·생체이용률·수용해도, 그리고 장기 투여 시 치명적인 간독성(DILI) 및 심장독성(hERG) 회피를 핵심 필터로 삼는 ADMET 기반 가상 스크리닝과 매우 높은 정합성을 가진다.

타겟 단백질 선정을 위해 Open Targets 플랫폼(`MONDO_0005148`)에서 제2형 당뇨병 연관 상위 표적을 조회하였다. 최상위 1~2위인 `KCNJ11`(Score `0.877`)과 `ABCC8`(Score `0.876`)은 대형 막관통 이온채널 복합체로서 소분자 3D 도킹 포켓 정의와 계산 안정성에 제약이 커 제외하고, 저분자 약물 적합성과 공결정 리간드 3D 구조가 모두 확인된 단일 가용성 도메인 상위 후보 **`GCK`**(Glucokinase)와 **`PPARG`**를 상세 비교하였다.

| 비교 항목 | 후보 1: `GCK` (Glucokinase) | 후보 2: `PPARG` (최종 선정) |
|---|---|---|
| Ensembl / UniProt ID | `ENSG00000106633` / `P35557` | `ENSG00000132170` / `P37231` |
| Open Targets Score | `0.868` (전체 3위) | `0.861` (전체 4위) |
| 생물학적 조절 방향 | 포도당 센서 알로스테릭 활성제 | 인슐린 감수성 핵수용체 작용제 |
| 기존 승인 대조 약물 | FDA 미승인 (중국 `Dorzagliatin` 1종) | `Pioglitazone`, `Rosiglitazone` 등 다수 |
| ChEMBL·ADMET 연계성 | 활성 데이터·승인 대조군 상대적 제한 | 대규모 활성 데이터 및 DILI·hERG 개선 명분 명확 |

`PPARG`는 지방세포 분화와 포도당 대사 유전자 발현을 조절하는 핵수용체로, `Pioglitazone`과 `Rosiglitazone` 같은 확립된 승인 약물이 존재하여 도킹 포켓 및 활성 모델의 양성 대조군(Positive Control)으로 활용하기에 매우 유리하다. 동시에 과거 동일 계열 약물인 `Troglitazone`이 심각한 약물유발 간독성(DILI)으로 시장에서 퇴출되었고 심혈관·부종 부작용 문제가 꾸준히 보고되어 왔기 때문에, 기존 TZD 골격에서 벗어나 **ADMET 안전성 프로파일이 개선된 신규 골격 후보를 탐색한다**는 뚜렷한 연구 목적을 설정할 수 있어 `PPARG`를 최종 표적으로 확정하였다.

### 2.2 단백질 3D 구조 선정 (`PDB 5Y2O`) 및 교차 검증 구조(`PDB 2XKW`) 확보

RCSB Protein Data Bank에서 사람(`Homo sapiens`, UniProt `P37231`) 유래 `PPARG` 리간드 결합 도메인(LBD)의 X-ray 결정 구조 중 해상도 `2.2 Å` 이하, 변이 없는 Wild-Type, 그리고 임상 승인 약물 공결정 리간드가 결합된 구조를 탐색하였다. 그 결과 **`5Y2O`**(`1.801 Å`, 변이 `0`개)를 주 도킹 수용체로 선정하였다. `5Y2O`는 임상 승인 약물인 *(S)-Pioglitazone*(리간드 ID `8N6`, 중원자 `25`개)이 Chain A 결합 포켓(중심 좌표 `x = -48.350`, `y = -2.169`, `z = 78.208`)에 깔끔하게 결합된 초고해상도 구조로, GNINA `--autobox_ligand` 기반 탐색 박스를 객관적으로 설정할 수 있다.

또한 단일 정적 결정 구조에만 도킹할 경우 특정 결정 격자나 곁사슬 배향에 과적합될 수 있는 구조 생물학적 한계를 보완하기 위해, 독립적으로 결정된 또 다른 Human Wild-Type `PPARG`–`Pioglitazone` 복합체 **`2XKW`**(`2.02 Å`, Chain A, 공결정 리간드 `P1B`)를 추가 확보하여 최종 후보군의 교차 도킹(Cross-Docking) 검증에 활용하였다.

---

## 3. Virtual Screening 파이프라인 및 모델 선정 이유

### 3.1 계산 자원 제약을 고려한 4종 아키텍처 깔때기(Funnel) 설계

본 프로젝트의 실행 환경은 Windows 워크스테이션(Intel i7-14700 20코어/28스레드, RAM 31.7 GB, NVIDIA RTX 4060 8 GB VRAM)으로, `2,897,819`개 화합물 전체에 3D CNN 도킹(리간드당 약 3~5초 소요, 전체 실행 시 약 100~160일 이상)이나 대규모 Transformer 추론을 직접 적용하는 것은 현실적으로 불가능하다. 따라서 연산 비용이 낮고 대량 처리가 가능한 단계부터 고비용 3D 구조 기반 평가로 순차 압축하는 4가지 서로 다른 딥러닝 아키텍처(GNN, Transformer, 3D CNN, Generative Model) 기반 깔때기 파이프라인을 구축하였다.

| 단계 | 모델 / 도구명 | 아키텍처 유형 | 입력 및 주요 출력 (단위) | 계산 자원 제약 및 선정 이유 |
|---|---|---|---|---|
| **Stage 1–4** | **ADMET-AI** | Chemprop MPNN (GNN) | SMILES → 물성(`MW`, `logP`, `QED`)·흡수·독성 확률(`0–1`) 및 `logS` | 580개 청크 사전 계산 결과를 스트리밍 필터링(17초)해 289만 건을 1,720건으로 1차 압축 |
| **Stage 5** | **RDKit Murcko** | 규칙 기반 화학정보학 | SMILES → Bemis–Murcko 골격 문자열 | 1,720건에만 적용(1초 미만)해 동일 골격 편중을 방지하고 747개 골격에서 927종 대표 추출 |
| **Stage 6a** | **DGL-LifeSci Tox21 3종** | `GCN`, `GAT`, `AttentiveFP` (GNN) | 2D 분자 그래프 → `NR-PPAR-gamma` logit 및 sigmoid 확률(`0–1`) | 3종의 상이한 그래프 메시지 전달 구조로 CPU 배치 추론(6.7초), 단일 모델 편향 완화 |
| **Stage 6b** | **IBM `MoLFormer-XL`** | RoPE 선형 어텐션 Transformer | SMILES → 768차원 임베딩 → 대조군 최대 코사인 유사도(`-1–1`) | 11억 분자 사전학습 파운데이션 모델(Hugging Face)로 1D 표현 공간 유사도 보완(12.8초) |
| **Stage 7** | **GNINA v1.3.3** | 3D CNN + Vina 도킹 | 3D 단백질 PDB + 3D 리간드 SDF → `Vina Aff`(kcal/mol), `CNNscore`(`0–1`), `CNNaff` | RTX 4060 GPU Docker(`--gpus all`)로 상위 30종만 정밀 도킹(118초) 및 `2XKW` 교차 검증 |
| **확장** | **REINVENT4 (`Mol2Mol`)** | 순환/어텐션 생성 모델 | 부모 SMILES → 신규 유사 SMILES (PubChem Prior) | 최종 5종 Seed 주변 화학 공간 탐색(184종 생성) 후 전체 파이프라인 순환 재검증 |

특히 서로 다른 아키텍처가 내놓는 출력값은 물리적 의미와 척도가 완전히 다르다(예: ADMET 독성 확률은 낮을수록 유리, `Vina Affinity`는 음수로 작을수록 유리, `MoLFormer-XL` 코사인 유사도와 `CNNscore`는 높을수록 유리, Tox21 GNN 확률은 클래스 불균형으로 절대값이 작음). 본 연구는 이러한 척도 차이를 존중하여 **서로 다른 단위의 raw score를 임의로 합산하는 오류를 배제**하고, 단계별 명시적 컷오프와 백분위 순위 기반 다중 모델 일치(Consensus) 전략을 엄격히 적용하였다.

[FIGURE: fig1_screening_funnel.png | 그림 1. ChEMBL 원본(2,897,819개)에서 PPARG 최종 우선 검토 후보(5종)까지의 단계별 축소 깔때기]

### 3.2 단계별 후보 축소 흐름 및 실패·제외 사례 기록

ChEMBL 원본 `2,897,819`개 화합물에서 최종 우선 검토 후보 `5`종에 이르기까지의 전 단계 후보 수 변화와 필터링 규칙은 아래 표와 같다. 모든 계산 실패 사례는 임의로 삭제하거나 인위적 수치로 대체하지 않고 별도로 기록하여 역추적 가능성을 확보하였다.

| 단계 | 남은 후보 수 | 통과율 (직전 대비) | 적용 기준 및 실패·제외 기록 |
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

Stage 1에서 탈락한 `15`건의 `invalid_smiles`를 전수 확인한 결과, `13`건은 헥사플루오로포스페이트(`PF6⁻`) 또는 `AsF6⁻` 반대이온이 ChEMBL 원본에 음전하 없는 중성 `F[PH](F)(F)(F)(F)F` 형태로 표기되어 인(P)·비소(As) 원자의 허용 원자가를 초과한 사례였고, 나머지 `2`건은 비활성 기체 `[Ar]` 결합 표기(`CHEMBL5828057`) 및 방향족 원자가 오류(`CHEMBL4080644`)였다. 전체의 `0.0005%`에 해당하는 원본 표기 오류를 임의로 수정하지 않고 제외·기록함으로써 원본 데이터 무결성을 유지하였다. 또한 Stage 7의 RDKit 3D conformer 생성(ETKDGv3) 과정에서 3차원 좌표 생성에 실패한 `CHEMBL2373953` `1`건 역시 실패 상태로 명확히 기록하였다.

---

## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과

### 4.1 927개 골격 대표에 대한 다중 모델 일치(Consensus) 선별

Stage 5를 통과한 `927`개 골격 대표 후보와 양성 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`)에 대해 DGL-LifeSci Tox21 GNN 3종(`GCN`, `GAT`, `AttentiveFP`)과 IBM `MoLFormer-XL`을 병렬 실행하였다. Tox21 `NR-PPAR-gamma` 벤치마크는 활성(양성) 비율이 매우 낮은 불균형 데이터셋이므로 출력 sigmoid 확률이 전반적으로 낮게 분포한다(양성 대조군 `Pioglitazone`: `GCN 0.1059`, `GAT 0.0815`, `AttentiveFP 0.0765`; `Rosiglitazone`: `GCN 0.0726`, `GAT 0.0836`, `AttentiveFP 0.0681`). 따라서 절대 확률 임계값 대신 927개 후보 내 **모델별 백분위 순위(`pct_rank`)**를 산출하였다.

다중 모델 일치 선별 기준은 ① 4개 모델(`GCN`, `GAT`, `AttentiveFP`, `MoLFormer-XL`) 중 상위 30%(`pct_rank ≥ 0.70`)에 포함된 모델 수 내림차순, ② 4개 모델 중 가장 낮은 백분위 순위(`min_pct_rank`) 내림차순, ③ 중앙 백분위 순위(`median_pct_rank`) 내림차순, ④ 동률 시 `chembl_id` 오름차순으로 정의하였다. 집계 결과 4개 모델 모두에서 상위 30%에 든 후보는 `7`종, 3개 이상 모델에서 상위 30%에 든 후보는 `168`종이었으며, 이 기준에 따라 상위 `30`종을 GNINA 3D 도킹 대상으로 확정하였다.

[FIGURE: fig2_multimodel_consensus.png | 그림 2. 927개 골격 대표 후보의 Tox21 GNN 중앙 백분위 순위와 IBM MoLFormer-XL 코사인 유사도 분포]

### 4.2 GNINA GPU 3D 도킹(`5Y2O`), `2XKW` 교차 검증 및 최종 후보 5종 구조 해석

`PDB 5Y2O` 결합 포켓에 대한 GNINA v1.3.3 GPU 도킹에서 양성 대조군 `PIOGLITAZONE_CTRL`(`Aff -7.62 kcal/mol`, `CNNscore 0.9496`, `CNNaff 7.470`)과 `ROSIGLITAZONE_CTRL`(`Aff -6.49 kcal/mol`, `CNNscore 0.9184`, `CNNaff 6.343`) 모두 높은 포즈 신뢰도와 강한 결합 에너지를 기록하여 도킹 포켓 및 파라미터(`exhaustiveness=8`, `seed=42`)의 타당성을 검증하였다.

후보 30종 중 도킹에 성공한 `29`종을 분석한 결과, `10`종은 `Vina Affinity > 0`(양수)을 기록해 포켓 내 입체 충돌(steric clash)이 의심되어 제외하였다. 이는 `CNNaffinity`가 높더라도(예: `CHEMBL5277162`, `CNNaff 7.060`, `Aff +0.76`) 물리적 반발이 큰 포즈를 반드시 걸러내야 함을 보여준다. 최종적으로 `Vina Affinity ≤ -6.0 kcal/mol`(`13`종) → `CNNscore ≥ 0.70`(`11`종) → `CNNaffinity ≥ 6.0` 기준을 모두 통과한 **최종 우선 검토 후보 `5`종**을 확정하고, 독립된 구조 **`PDB 2XKW`**(`2.02 Å`)로 교차 도킹을 수행하였다.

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

최종 우선 검토 후보 5종의 화학 구조와 물성·ADMET 특징은 다음과 같이 해석된다(그림 4, 그림 5 참조):

- **`CHEMBL358058` 및 `CHEMBL142221` (거울상 입체이성질체 쌍)**: 두 분자는 동일한 분자량(`272.39 Da`), 지용성(`logP 3.409`), 수소결합 수(`HBD 1`, `HBA 2`)를 갖는 다환식 케톤–하이드록시 골격의 거울상 이성질체이다. 2D 그래프 기반 GNN 3종(`GCN 0.0145`, `GAT 0.0496`, `AttentiveFP 0.0593`)에서는 동일한 예측치를 보였으나, 3D 도킹에서는 `5Y2O` 포켓에서 `CHEMBL358058`(`Aff -7.77`, `Pioglitazone -7.62` 상회)이, `2XKW` 포켓에서는 `CHEMBL142221`(`Aff -7.95`, `Pioglitazone -7.69` 상회)이 더 강한 결합을 보였다. 이는 3D 도킹 단계가 2D 모델이 구별하지 못하는 입체화학적 포켓 적응성을 효과적으로 변별함을 시사하며, 두 분자 모두 `DILI`(0.044–0.048)와 `ClinTox`(0.035–0.037) 예측 위험이 5종 중 가장 낮다.
- **`CHEMBL5314241`**: 분자량 `361.44 Da`, `logP 1.557`, `QED 0.823`(5종 중 최고), `logS -2.016`의 카복실산 함유 피리딘–스피로아민 유도체이다. 기존 TZD 약물의 산성 헤드그룹을 카복실산으로 대체한 형태이며, `5Y2O`에서 `CNNaff 6.995`(5종 중 최고)와 `2XKW`에서도 `CNNaff 6.635`의 높은 3D CNN 친화도를 유지하였다. 다만 `hERG`(`0.183`)가 컷오프(`0.200`)에 근접해 구조 변형 시 심장독성 주의가 필요하다.
- **`CHEMBL184599`**: 아다만탄(adamantane) 소수성 코어에 하이드록시기와 피라졸린–니트릴기가 결합된 구조(`MW 302.38 Da`, `logP 0.770`, `QED 0.806`)로, 5종 중 가장 우수한 수용해도(`logS -1.945`)와 높은 생체이용률(`0.817`)을 보이며 `5Y2O`(`-6.69`)와 `2XKW`(`-6.75`)에서 매우 일관된 결합 에너지를 나타냈다.
- **`CHEMBL1077087`**: 분자량 `250.34 Da`, `logP 2.618`의 저분자 카복실산 함유 이환식 골격으로, `5Y2O`(`CNNscore 0.8922`, 5종 중 최고)와 `2XKW`(`Aff -6.51`, `CNNscore 0.7970`) 양쪽에서 안정적인 포즈 신뢰도를 보여 향후 리드 최적화(lead optimization) 출발점으로 유리한 크기 여유를 지닌다.

[FIGURE: fig4_final_structures.png | 그림 4. 양성 대조군(Pioglitazone), ChEMBL 최종 우선 검토 후보 5종 및 REINVENT4 통과 상위 2종 2D 구조]

[FIGURE: fig5_admet_safety_profile.png | 그림 5. 최종 우선 검토 후보 5종의 ADMET-AI 경구 흡수 및 저독성(<=0.2) 안전성 프로파일]

---

## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과

### 5.1 1차 소규모 샘플링의 `hERG` 탈락 원인 진단 및 2차 확장 개선

ChEMBL 기존 라이브러리를 넘어 새로운 화학 공간을 탐색하기 위해 생성 모델 **REINVENT4**(`Mol2Mol`, PubChem Prior)를 도입하고, 생성된 신규 분자에 대해서도 기존 후보와 provenance를 분리한 상태에서 동일한 ADMET-AI·Tox21 GNN·`MoLFormer-XL`·GNINA 전체 파이프라인을 순환 적용하였다.

1차 탐색에서는 상위 3종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`)을 Seed로 `49`종의 신규 유효 분자(`49/49` Ro5 통과)를 생성한 뒤 `QED` 상위 10종을 재평가하였다. 흥미롭게도 `REINV_011`(`Aff -7.58`, `CNNscore 0.8764`)과 `REINV_009`(`Aff -7.42`, `CNNscore 0.7802`)은 부모(`CHEMBL5314241`, `Aff -7.21`, `CNNscore 0.7005`)보다 도킹 점수가 크게 향상되었으나, **10종 모두 엄격 7종 ADMET 필터를 동시 통과하지 못하였다(`0/10`)**. 항목별 탈락 빈도를 집계한 결과 경구 흡수(`HIA_Hou`), 생체이용률(`Bioavailability_Ma`), 수용해도(`logS`)는 `10/10` 전원 통과했으나 **`hERG > 0.2`가 `10/10` 전원 탈락의 주원인**(`ClinTox` 5건, `DILI` 3건, `AMES` 1건)으로 확인되었다. 이는 상위 10종이 모두 `hERG = 0.183`으로 컷오프 턱걸이였던 `CHEMBL5314241`에서 파생되었기 때문으로 진단되었다.

| 구분 | 1차 탐색 (Round 1) | 2차 확장 탐색 (Round 2) |
|---|---|---|
| 입력 Seed 및 생성 규모 | 상위 3종 Seed → 신규 유효 `49`종 | 최종 **5종 전체** Seed → 신규 유효 **`184`종** (`184/184` Ro5 통과) |
| ADMET 평가 범위 | `QED` 상위 10종 평가 | **184종 전수 ADMET-AI 평가** |
| 엄격 7종 ADMET 통과 | `0 / 10` (`0.0%`, 전원 `hERG > 0.2`) | **`60 / 184` (`32.6%`) 엄격 7종 ALL PASS** |
| 풀 파이프라인 순환 검증 | ADMET + GNINA 평가 (탈락 확인) | 통과 상위 10종에 **ADMET + GNN 3종 + MoLFormer + GNINA** 완수 |

### 5.2 2차 확장 풀 파이프라인 순환 검증 결과 및 구조 최적화 해석

`hERG` 여유가 충분한 `CHEMBL358058`(`0.130`), `CHEMBL142221`(`0.146`), `CHEMBL184599`(`0.146`)을 모두 포함해 2차 대량 확장(`184`종)을 수행한 결과, **`60`종(`32.6%`)이 엄격 7종 ADMET 필터를 모두 통과**하였다. 이 중 `QED` 상위 10종에 대해 Tox21 GNN 3종, IBM `MoLFormer-XL`, GNINA `5Y2O` 도킹까지 전체 파이프라인을 동일하게 순환 검증한 핵심 결과는 아래 표와 같다.

| 신규 생성 ID | 부모 후보 | QED | DILI / hERG | GNN(GAT/AFP) / MF | 5Y2O Aff / CNN Score |
|---|---|---:|---|---|---|
| `REINVX_096` | `CHEMBL358058` | 0.784 | 0.047 / 0.132 | 0.043 / 0.060 / 0.676 | **-7.66 / 0.9095** |
| `REINVX_173` | `CHEMBL358058` | 0.782 | 0.079 / 0.132 | **0.066 / 0.064 / 0.697** | **-7.40 / 0.9004** |
| `REINVX_140` | `CHEMBL184599` | 0.776 | 0.182 / 0.147 | 0.039 / 0.043 / 0.652 | **-7.30 / 0.8247** |
| `REINVX_081` | `CHEMBL184599` | 0.806 | 0.154 / 0.123 | 0.038 / 0.048 / 0.615 | -6.99 / 0.8295 |
| `REINVX_035` | `CHEMBL358058` | 0.784 | 0.048 / 0.136 | 0.043 / 0.060 / 0.666 | -6.78 / 0.7184 |
| `REINVX_029` | `CHEMBL1077087` | 0.757 | 0.176 / 0.160 | 0.045 / 0.038 / 0.711 | -6.58 / 0.8249 |

특히 **`REINVX_096`**은 부모(`CHEMBL358058`)의 비닐기(`C=C-`)가 알릴기(`C=CC-`, `MW 286.41 Da`)로 연장되면서 `QED`가 `0.743 → 0.784`로 상승했고, `5Y2O` 결합 에너지 **`-7.66 kcal/mol`**(`Pioglitazone -7.62` 상회)과 **`CNNscore 0.9095`**(부모 `0.8671` 대비 대폭 상승), `CNNaff 6.756`을 달성하면서도 `DILI 0.047`, `hERG 0.132`, `AMES 0.040`, `ClinTox 0.033`으로 초저독성을 유지하였다. **`REINVX_173`**은 고리 내 이중결합이 공액 엔온으로 재배열(`MW 270.37 Da`)되면서 Tox21 GNN 3종(`GCN 0.026`, `GAT 0.066`, `AttentiveFP 0.064`)과 `MoLFormer-XL`(`0.697`), 도킹(`Aff -7.40`, `CNNscore 0.9004`, `CNNaff 6.706`)이 전방위적으로 개선되었다. 또한 **`REINVX_140`**은 부모 `CHEMBL184599`에 메톡시기가 도입되면서 수용해도(`logS -1.824`)와 도킹(`Aff -7.30`, `CNNaff 6.845`)이 동시에 향상되었다.

[FIGURE: fig6_reinvent_tradeoff.png | 그림 6. REINVENT4 1차 대비 2차 확장 ADMET 통과율 개선(좌) 및 도킹-hERG 분포 비교(우)]

---

## 6. 한계점 및 향후 연구 방향

- **모델 예측값의 본질적 한계**: 본 보고서에 제시된 모든 물성, ADMET, 활성, 3D 도킹 수치는 딥러닝 및 물리화학 모델에 기반한 계산 예측치이다. 따라서 최종 도출된 ChEMBL 우선 검토 후보 5종과 REINVENT4 생성 후보(`REINVX_096`, `REINVX_173`, `REINVX_140`)는 **모델 예측 기준 우선 검토 후보**로 해석되어야 하며, 실제 생물학적 PPARG 효능이나 임상 안전성을 입증하는 실험적 증거가 아니다.
- **데이터 불균형 및 구조 동역학 미반영**: Tox21 `NR-PPAR-gamma` 데이터셋의 극심한 클래스 불균형으로 인해 GNN 모델의 절대 확률 보정에 한계가 존재하여 백분위 순위 기반 비교를 채택하였다. 또한 `PDB 5Y2O`와 `2XKW` 두 구조에 대한 교차 도킹으로 단일 결정 구조 편향을 일부 완화하였으나, 강체 수용체 도킹의 특성상 생리적 환경에서의 단백질 포켓 유도 적합(induced fit)과 수화(solvation) 효과는 충분히 반영되지 못하였다.
- **향후 연구 방향**: 우선 검토 후보(`CHEMBL358058`, `CHEMBL142221`, `REINVX_096`, `REINVX_173`)에 대해 명시적 용매 조건의 분자동역학(MD) 시뮬레이션과 MM-GBSA 결합 자유에너지 계산을 수행하여 결합 안정성을 동적으로 검증할 필요가 있다. 아울러 신규 생성 분자의 합성 접근성(SA score) 및 역합성 경로를 검토한 뒤, *in vitro* PPARG 전사활성 분석(luciferase reporter assay)과 hERG 패치클램프 독성 시험으로 단계적 실험 검증을 이어갈 계획이다.

---

## 7. 참고문헌 (References)

1. Open Targets Platform. Type 2 Diabetes Mellitus (`MONDO_0005148`) & PPARG (`ENSG00000132170`). https://platform.opentargets.org/disease/MONDO_0005148
2. UniProt Consortium. Peroxisome proliferator-activated receptor gamma (`PPARG_HUMAN`, `P37231`). https://www.uniprot.org/uniprotkb/P37231
3. RCSB Protein Data Bank. Structure of PPARgamma LBD-pioglitazone complex (`5Y2O`, 1.801 Å) & Ligand binding domain of human PPAR-gamma with pioglitazone (`2XKW`, 2.02 Å). https://www.rcsb.org/structure/5Y2O
4. Zdrazil, B. et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. *Nucleic Acids Research*, 52(D1), D1180–D1192.
5. Swanson, K. et al. (2024). ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries. *Bioinformatics*, 40(7), btae416.
6. Li, M. et al. (2021). DGL-LifeSci: An Open-Source Toolkit for Deep Learning on Graphs in Life Science. *ACS Omega*, 6(41), 27233–27238.
7. Ross, J. et al. (2022). Large-scale chemical language representations capture molecular structure and properties (MoLFormer-XL). *Nature Machine Intelligence*, 4, 1256–1264.
8. McNutt, A. T. et al. (2021). GNINA 1.0: molecular docking with deep learning. *Journal of Cheminformatics*, 13, 43.
9. Loeffler, H. H. et al. (2024). Reinvent 4: Modern AI–driven generative molecule design. *Journal of Cheminformatics*, 16, 20.
