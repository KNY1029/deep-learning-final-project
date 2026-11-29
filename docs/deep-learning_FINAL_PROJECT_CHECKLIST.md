# 딥러닝 기말 프로젝트 단계별 할 일 및 체크리스트

> **작성일**: 2026-11-27  
> **기준 자료**: `W13_기말프로젝트_실습_개선판2.pptx`, `PROJECT_HANDOFF_AND_GUIDE.md`, `OPERATIONS_RUNBOOK.md`  
> **프로젝트 목표**: 특정 질병의 타겟 단백질에 결합할 가능성이 높은 후보 분자를 ChEMBL(약 289만 개)에서 모델 기반으로 단계별 선별(Virtual Screening)하고, 재현 가능한 증거(`experiment/`), 지침(`skill/`), 최종 보고서(`report/`)를 완성한다.

---

## 0. 이미 준비 완료된 자산 (다시 설치·계산할 필요 없음)

- [x] **ChEMBL 전체 ADMET-AI 예측 완료**: `D:\dee-lerning\chembl_37_id_smiles\admet_results\chunks` (580개 chunk, 약 2,897,819행 / 실패 12행 별도 확인 필요)
- [x] **ADMET 병렬화·전처리·검증 파이프라인**: `prep_input.py`, `preflight_check.py`, `W10_GNN_ADMET\run_admet_parallel.py`, `merge_chunks.py`, `verify_outputs.py`
- [x] **BACE GNN 3종 환경 및 공식 가중치**: `dgl-bace` env + `GCN`/`GAT`/`AttentiveFP` `.pth` 가중치 + 배치 추론 스크립트(`bace_batched_inference.py`)
- [x] **GNINA GPU 도킹 환경**: `gnina/gnina:v1.3.3` Docker 이미지 + RTX 4060 GPU 실행 검증 + `gnina_gpu_run.ps1`
- [x] **보조 모델 환경**: `ChemBERTa` (`W09_ChemBERTa`), `REINVENT4` (`C:\Users\DS\REINVENT4`, `reinvent4` env)

---

## 1. 핵심 원칙 (항상 지킬 것)

1. **역할 분담**:
   - **사람(나)**: 질병·타겟·필터 기준 결정 → 출력 숫자/ID 검산 → 보고서가 어긋나면 본문이 아니라 **`SKILL.md`를 수정**해 재생성.
   - **에이전트(AI)**: 검색, 코드 작성·실행, 대량 계산, 표/그래프 생성, 보고서 작성.
2. **해석 및 기록 규칙**:
   - 결과는 *"실제 약효가 있다/안전하다"*가 아니라 **"모델 기준 우선 검토 후보"**로만 표현한다.
   - 단위가 다른 점수(활성, ADMET, 도킹 점수)를 **임의로 합산하지 않고** 별도 열로 보존한다.
   - 실패·제외된 분자도 지우지 않고 `status`/`error` 및 제외 사유를 기록한다.
   - 기존 원본 데이터(`D:\dee-lerning\chembl_37_id_smiles\admet_results`) 및 기존 conda 환경(`admet-ai`, `reinvent4`, `dgl-bace`)은 덮어쓰거나 수정하지 않는다.

---

## 2. 단계별 할 일 (Step 1 ~ Step 6)

### Step 1. 질병(하위유형) 및 타겟 단백질 확정
- [ ] 다룰 질병(하위유형까지 구체적으로) 결정 *(예: 알츠하이머병 - BACE-1을 선택하면 기존 BACE GNN 3종을 바로 활용 가능 / 또는 관심 있는 다른 질환 선택)*
- [ ] 에이전트에게 Open Targets, NCI, UniProt 기반 후보 타겟 단백질 2개 비교 및 근거 URL 수집 요청
- [ ] 최종 타겟 단백질 1개 확정 및 한 줄 요약 확인:
  > `질병·하위유형 › 단백질·역할 › 조절 방향(억제/활성) › 근거 URL › 구조 ID`

### Step 2. 단백질 3D 구조(PDB) 확정
- [ ] 에이전트에게 RCSB PDB에서 타겟 단백질 구조 검색 요청
- [ ] 선정된 PDB 구조의 아래 3가지 확인 후 승인:
  - [ ] 사람(Human) 단백질 및 **Wild Type(WT)** 여부 (또는 의도한 변이 여부)
  - [ ] **공결정 리간드(co-crystallized ligand)** 존재 여부
  - [ ] 결합 포켓(binding pocket) 좌표 확인

### Step 3. ChEMBL 후보 물질 줄이기 (필터링 & 골격 대표 선택)
- [ ] ChEMBL 전체(2,897,819행)에 대해 아래 필터 규칙 확정 및 실행:
  - [ ] **구조 정리**: invalid SMILES 및 중복 제거 (제외 사유 기록)
  - [ ] **물성 필터 (Lipinski Ro5)**: MW ≤ 500, LogP ≤ 5, HBD ≤ 5, HBA ≤ 10 (허용 위반 수 기준 결정)
  - [ ] **골격별 대표 선택 (Bemis–Murcko Scaffold)**: 동일 골격 그룹당 상위 2~3개 선택 및 대표 선택 규칙 기록
- [ ] 단계별 후보 수 변화(`experiment/counts.csv`)와 후보별 제외 이유(`experiment/audit.csv`)가 일치하는지 확인

### Step 4. 예측 모델 실행 (활성 예측 + ADMET-AI + 용해도 등)
- [ ] **ADMET-AI 매칭**: 기존 계산된 `D:\dee-lerning\chembl_37_id_smiles\admet_results`에서 Step 3 통과 후보 ID의 ADMET 결과 매칭 (필요 시 누락/실패 행만 새 폴더에 보완 계산)
- [ ] **Target-specific Activity Predictor 실행**:
  - BACE-1 타겟인 경우: 기존 `bace_batched_inference.py`로 3종 모델(GCN, GAT, AttentiveFP) 추론
  - 다른 타겟인 경우: 해당 타겟에 맞는 공개 모델/체크포인트 또는 QSAR 모델 선정 및 추론
- [ ] **1차 우선 후보 선별 기준 확정**: 활성 점수 + 주요 ADMET 지표(흡수, 독성 hERG/AMES/DILI 등) 필터 규칙을 정해 도킹 대상 소수 후보(예: 10~50개) 선별
- [ ] 각 모델의 raw 값과 판정이 별도 열로 보존되었는지, 실패 행이 기록되었는지 확인

### Step 5. 최종 소수 후보 GNINA 도킹 (& 선택적 REINVENT 확장)
- [ ] Docker Desktop 실행 상태 및 GPU(`--gpus all`) 동작 확인
- [ ] Step 4 선별 후보에 대해 **GNINA 도킹** 실행 (새 출력 폴더에 저장, 실패 ID 기록)
- [ ] *(W13 권장)* 소수 후보(예: 12개)로 직렬 vs 병렬(2작업자) 경과시간·메모리·실패 수 비교 기록 남기기
- [ ] *(선택 — 확장/가산점)* 최상위 후보를 **REINVENT4 (Mol2Mol)**로 변형 생성 → 기존 후보와 provenance 분리 후 동일 파이프라인(구조 검증 → 활성 → ADMET → GNINA)으로 재평가
- [ ] 최종 후보 분자 구조 이미지(`matplotlib`/RDKit) 및 통합 비교표 생성 확인

### Step 6. 스킬(`SKILL.md`) 작성 및 최종 보고서 재생성·검산
- [ ] `skill/screening-report/SKILL.md` 작성:
  - 읽을 `experiment/` 파일의 상대경로 명시
  - `audit.csv` 대표 수와 `counts.csv` 마지막 수 대조 규칙 (불일치 시 중단)
  - 파일 누락 시 중단 규칙, 과장 해석 금지 및 한계 문장 필수 규칙 포함
- [ ] 프로젝트 루트에 `opencode.json` (`"skills": { "paths": ["./skill"] }`) 설정 확인
- [ ] **OpenCode (Solar Pro 4)** 새 세션(이전 대화 기록 없음)에서 `SKILL.md`를 실행하여 `report/`에 최종 보고서(`.docx` / `.pdf`) 생성
- [ ] 보고서 검산:
  - [ ] 질병·타겟·PDB 근거 URL 정확성
  - [ ] `experiment/` 원본 CSV와 보고서 내 후보 수·ID·예측값 100% 일치 여부
  - [ ] 모델 선정 이유, 단계별 후보 수 변화, 최종 후보 구조 그림, 한계점 포함 여부
  - [ ] 오류가 있으면 보고서를 직접 고치지 말고 **`SKILL.md`를 수정한 뒤 재생성**

---

## 3. 최종 제출물 폴더 구조 체크리스트

프로젝트 루트 폴더(GitHub 업로드 기준)에 아래 3개 폴더가 완비되어 있어야 합니다.

- [ ] **`experiment/`** (계산 증거)
  - `counts.csv` (단계별 후보 수)
  - `audit.csv` (후보별 필터 통과/제외 사유)
  - 모델 예측 결과(활성, ADMET, 용해도 등) 및 GNINA 도킹 결과 CSV/SDF
  - 실패/오류 기록 파일
  - 시각화 그래프 및 최종 후보 분자 구조 이미지
- [ ] **`skill/`** (재현 지침)
  - `skill/screening-report/SKILL.md`
- [ ] **`report/`** (최종 보고서)
  - `final.docx` 및/또는 `final.pdf` (Solar Pro 4로 `SKILL.md` 기반 재생성 및 검산 완료본)
