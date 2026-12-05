# Step 1–2: 질병·타겟 단백질 및 PDB 구조 선정 기록

> **작성일**: 2026-12-04  
> **프로젝트**: AI딥러닝 기초 기말 프로젝트 (`deep-learning-final-project`)  
> **최종 한 줄 요약 (W13 규격)**:  
> `제2형 당뇨병 (Type 2 Diabetes Mellitus, MONDO_0005148)` › `PPARG (UniProt P37231, 인슐린 감수성 조절 핵수용체)` › `작용제(Agonist) / 안전성 개선 신규 골격 탐색` › `Open Targets (Score 0.861) · UniProt P37231` › `RCSB PDB 5Y2O (1.801 Å, Human WT, 공결정 리간드 8N6 = (S)-Pioglitazone)`

---

## 1. 수업 예시 제외 원칙 (차별화 기준)

본 프로젝트는 수업 슬라이드·실습·LMS 공지에 직접 등장한 주제를 제외하고 새로운 질환과 타겟을 처음부터 선정했습니다.

- ❌ **여성 탈모 치료제** — LMS 기말고사 공지 예시
- ❌ **비소세포폐암 (NSCLC) — EGFR (`1M17`)** — W13 기말 프로젝트 실습 예시
- ❌ **알츠하이머병 — BACE-1 (`dgl-bace`)** — W11-2 / W12 실습 기본 모델 예시

---

## 2. 질병 선정 이유: 제2형 당뇨병 (Type 2 Diabetes Mellitus)

- **질환 ID**: `MONDO_0005148` (`https://platform.opentargets.org/disease/MONDO_0005148`)
- **선정 이유**:
  1. 기존 수업 예시와 완전히 구분되는 대표적인 만성 대사 질환.
  2. **경구용(먹는) 저분자 치료제** 개발이 핵심이므로, **Lipinski Rule of Five(Ro5)** 및 **ADMET-AI(경구 흡수율·간독성 DILI·심장독성 hERG 회피)** 필터링의 의학적·약학적 명분이 매우 명확함.

---

## 3. Open Targets 기반 후보 타겟 탐색 및 비교

Open Targets GraphQL API(`https://api.platform.opentargets.org/api/v4/graphql`)로 `MONDO_0005148`의 상위 연관 타겟을 조회한 결과, 저분자 약물(Small Molecule) 적합성과 공결정 리간드 3D 구조가 모두 확인된 상위 단일 도메인 후보 2종을 비교했습니다.  
*(참고: 1~2위인 `KCNJ11`(0.877)과 `ABCC8`(0.876)은 대형 막단백질 이온채널 복합체이므로 소분자 GNINA 도킹 안정성을 고려해 제외함.)*

| 항목 | 후보 1: **`GCK`** (Glucokinase) | 후보 2: **`PPARG`** (최종 선정 ✅) |
|---|---|---|
| **Ensembl ID** | `ENSG00000106633` | `ENSG00000132170` |
| **UniProt ID** | `P35557` | `P37231` |
| **Open Targets Score** | `0.868` (3위) | `0.861` (4위) |
| **조절 방향** | 알로스테릭 활성제 (Activator) | 핵수용체 작용제 (Agonist) |
| **기존 승인 약물** | FDA 미승인 (2022년 중국 `Dorzagliatin` 1종만 승인) | `Pioglitazone`, `Rosiglitazone` 등 승인 약물 다수 |
| **장점 및 과제 적합성** | 최신 타겟이라는 장점이 있으나 상대적으로 승인 대조군·활성 데이터가 적음 | **1) ChEMBL 활성 데이터 최상위권(활성 예측 모델 학습·검증 유리)**<br>**2) 기존 약물의 간독성(Troglitazone 퇴출)·심혈관 이슈 → ADMET-AI 독성 회피 스토리 최상**<br>**3) 초고해상도 Human WT + 승인 약물 공결정 PDB 구조 풍부** |

### 최종 타겟 확정: **`PPARG`**
- **공식 근거 URL**:
  - Open Targets Disease: `https://platform.opentargets.org/disease/MONDO_0005148`
  - Open Targets Target: `https://platform.opentargets.org/target/ENSG00000132170`
  - UniProt: `https://www.uniprot.org/uniprotkb/P37231`
- **선별 목표**: 기존 승인 약물(`Pioglitazone` 등)을 기준점(Positive Control)으로 삼아, ChEMBL 화합물 중 **기존 약물과 다른 골격(Scaffold)을 가지면서 ADMET 독성(DILI·hERG 등) 위험이 낮고 높은 결합 가능성이 예측되는 모델 기준 우선 검토 후보**를 도출하고, REINVENT4로 화학 공간을 확장한다.

---

## 4. 3D 구조(RCSB PDB) 선정: **`5Y2O`**

RCSB PDB API에서 Human `PPARG`(`P37231`)의 X-ray 결정 구조(해상도 ≤ 2.2 Å, 공결정 리간드 포함)를 조회한 결과, 임상 승인 약물 **Pioglitazone**이 결합된 초고해상도 Wild-Type 구조를 최종 선정했습니다.

- **PDB ID**: **`5Y2O`** (`https://www.rcsb.org/structure/5Y2O`)
- **제목**: *Structure of PPARgamma ligand binding domain-pioglitazone complex*
- **실험 방법 및 해상도**: X-RAY DIFFRACTION, **1.801 Å** (초고해상도)
- **생물종 및 변이 여부**: `Homo sapiens` (UniProt `P37231`), **Mutation count = 0 (Wild Type)**
- **공결정 리간드**:
  - **Ligand ID**: `8N6`
  - **화학명**: `(5S)-5-[[4-[2-(5-ethylpyridin-2-yl)ethoxy]phenyl]methyl]-1,3-thiazolidine-2,4-dione` *(S-Pioglitazone)*
- **결합 포켓 중심 좌표 (Chain A, 25 heavy atoms 기준)**:
  - `x = -48.350`, `y = -2.169`, `z = 78.208`
- **로컬 저장 경로**: `experiment/pdb/5Y2O.pdb`
