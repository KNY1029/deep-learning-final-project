# 딥러닝 기말 프로젝트 진행 현황 및 전 단계 검증 보고서 (Step 1 ~ Step 5)

> **작성일**: 2026-12-06  
> **프로젝트**: AI딥러닝 기초 기말 프로젝트 (`deep-learning-final-project`)  
> **검증 스크립트**: `scripts/verify_pipeline_all.py` → **`OVERALL VERIFICATION: ALL PASS` (7/7 항목 통과)**

---

## 1. 프로젝트 주제 및 타겟 요약 (Step 1–2 완료)

* **질병**: 제2형 당뇨병 (Type 2 Diabetes Mellitus, `MONDO_0005148`)
* **타겟 단백질**: `PPARG` (UniProt `P37231`, Open Targets Score `0.861`)
* **3D 구조**: RCSB PDB **`5Y2O`** (X-ray `1.801 Å`, *Homo sapiens*, **Wild Type / 변이 0개**, 공결정 리간드 `8N6` = *(S)-Pioglitazone*)
* **상세 근거 문서**: `docs/deep-learning_step1_target_selection.md`, `experiment/target_selection.json`

---

## 2. 전 단계 정합성 자동 검증 결과 (`verify_pipeline_all.py`)

| # | 검증 항목 | 결과 | 검증 상세 |
|---:|---|---|---|
| 1 | 타겟/PDB 메타데이터 및 파일 | **PASS** | `MONDO_0005148` / `PPARG` / `5Y2O.pdb` (WT=True) |
| 2 | Stage 0 = Stage 1 + 실패 행 | **PASS** | `2,897,819 == 2,897,804 + 15` (`failed_admet_rows.csv`) |
| 3 | `audit.csv` == Step 3 대표 == `counts.csv` | **PASS** | `927 == 927 == 927` (`747`개 고유 Bemis–Murcko 골격) |
| 4 | Step 4 GNN & MoLFormer-XL 행 수 | **PASS** | `929`행 (`927` 후보 + `2` 대조군), 병합 `927`행 일치 |
| 5 | 전 단계 `chembl_id` 중복 여부 | **PASS** | 중복 0개 (100% 고유 ID 보존) |
| 6 | Step 5 GNINA 도킹 수 및 실패 기록 | **PASS** | 후보 `30` (`ok=29`, `failed=1: CHEMBL2373953`) + 대조군 `2` (`ok=2`) |
| 7 | 최종 통합표 생성 및 품질 필터 | **PASS** | `step5_final_priority_candidates.csv` (`30`행, 엄격 도킹 통과 **`5`종**) |

---

## 3. 단계별 후보 축소 흐름 (`experiment/counts.csv`)

1. **Stage 0 (ChEMBL ADMET-AI 원본)**: `2,897,819`개 *(D드라이브 580개 청크)*
2. **Stage 1 (유효성 검증 `status=ok`)**: `2,897,804`개 *(실패 `15`개 별도 기록)*
3. **Stage 2 (물성: Ro5 위반 0개 + `200≤MW≤500` + `QED≥0.6`)**: `1,150,333`개
4. **Stage 3 (경구 흡수·용해도: `HIA≥0.9`, `Bioavail≥0.7`, `logS≥-4.0`)**: `532,797`개
5. **Stage 4 (저독성: `DILI/hERG/AMES/ClinTox ≤ 0.2`)**: `1,720`개
6. **Stage 5 (Bemis–Murcko 골격별 Top 2 대표 선택)**: `927`개 *(747개 고유 골격)*
7. **Stage 6 (다중 모델 일치 Consensus Top 30)**: `30`개 *(Tox21 GNN 3종 + IBM `MoLFormer-XL` 백분위 순위 기반, raw score 임의 합산 없음)*
8. **Stage 7 (GNINA v1.3.3 GPU 3D 도킹 완료)**: `29`개 성공 *(1개 `CHEMBL2373953` 3D 임베딩 실패 기록)* → 입체 충돌 제외 엄격 기준 통과 **최종 우선 검토 후보 `5`종**

---

## 4. 최종 우선 검토 후보 5종 (`experiment/step5_final_priority_candidates.csv`)

> **해석 원칙**: 아래 결과는 모델 예측 기준의 우선 검토 후보이며, 실제 생물학적 효능·안전성의 확정 증거가 아닙니다.  
> **양성 대조군 참고**: `PIOGLITAZONE_CTRL` (Aff `-7.62`, CNNscore `0.9496`, CNNaff `7.470`), `ROSIGLITAZONE_CTRL` (Aff `-6.49`, CNNscore `0.9184`, CNNaff `6.343`)

| 순위 | ChEMBL ID | Vina Aff (kcal/mol) | CNN Score | CNN Aff | QED | DILI | hERG | MoLFormer 유사도 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **1** | **`CHEMBL5314241`** | -7.21 | 0.7005 | **6.995** | 0.823 | 0.082 | 0.183 | 0.670 |
| **2** | **`CHEMBL358058`** | **-7.77** | 0.8671 | 6.394 | 0.743 | 0.048 | 0.130 | 0.657 |
| **3** | **`CHEMBL142221`** | -6.83 | 0.8065 | 6.386 | 0.743 | **0.044** | 0.146 | 0.668 |
| **4** | **`CHEMBL184599`** | -6.69 | 0.7155 | 6.235 | 0.806 | 0.162 | 0.146 | 0.669 |
| **5** | **`CHEMBL1077087`** | -6.13 | **0.8922** | 6.038 | 0.757 | 0.168 | 0.169 | 0.691 |

---

## 5. 남은 작업

- [ ] *(선택 — 가산점 20점)* **REINVENT4 (Mol2Mol)**로 최상위 후보 기반 신규 유사 분자 생성 및 재검증
- [ ] **`matplotlib` + RDKit 시각화** (깔때기 차트, 다중 모델 산점도, 도킹 점수 비교, 최종 후보 5종 2D 분자 구조도)
- [ ] **`skill/screening-report/SKILL.md` 작성** 및 **OpenCode (Solar Pro 4)**로 최종 보고서(`report/final.docx`, `final.pdf`) 재생성·검산
- [ ] GitHub 최종 Commit & Push
