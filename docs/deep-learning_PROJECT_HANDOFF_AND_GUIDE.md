# 딥러닝·분자 계산 실습 전체 정리

작성 목적: 다른 Codex/AGY 세션이나 다른 컴퓨터에서 지금까지의 작업을 이어가고, 본인이 무엇을 했는지 쉽게 다시 확인하기 위한 인계 문서입니다.

## 1. 지금까지 한 일을 한 문장으로 요약

교수자가 제공한 분자·설치 파일을 이용해 Docker/GNINA, Img2Mol, REINVENT4, ChemBERTa, ADMET-AI를 설치하고 작은 예제로 확인했습니다. 현재는 ChEMBL 분자 목록 전체에 ADMET-AI 예측을 5,000개씩 나누어 계산하고 있습니다.

## 2. 중요한 폴더와 파일

경로는 이 컴퓨터 기준입니다. 다른 컴퓨터에서는 실제 복사된 위치로 바꿔야 합니다.

### GNINA

- 실습 폴더: `D:\GNINA실습`
- Docker 이미지: `gnina/gnina:v1.3.3`
- 주요 입력: `protein.pdb`, `ligand.sdf`
- docking 결과: `D:\GNINA실습\docked.sdf`
- 점수 결과: `D:\GNINA실습\gnina-run-results.txt`
- 확인된 버전: GNINA v1.3.3
- 예제 점수: Affinity `-6.67189 kcal/mol`, CNNscore `0.90042`, CNNaffinity `4.82365`

### Img2Mol

- 오프라인 설치 폴더: `D:\dee-lerning\Img2Mol-Offline-Windows-x64\Img2Mol-Offline-Windows`
- 자체 점검과 이미지 예측을 완료했습니다.
- 이미지 30개를 처리했고 실패는 0개였습니다.
- `image_04`, `image_05`는 사람이 예상한 구조와 모델 예측이 달라 별도로 확인했습니다.

### REINVENT4

- 설치 폴더: `C:\Users\DS\REINVENT4`
- Conda 환경: `reinvent4`
- 확인 버전: REINVENT 4.8.24, CPU PyTorch, RDKit 2026.09.1
- PubChem prior bundle: `D:\dee-lerning\REINVENT4_PubChem_Prior_Bundle`
- CCO를 입력한 Mol2Mol 테스트를 했습니다.
- 결과에는 원래 CCO와 생성된 유효 분자 2개가 남았습니다. 일부 생성 결과는 유효한 SMILES가 아니어서 제외했습니다.

### ChemBERTa

- 작업 폴더: `C:\Users\DS\NY\deep-learning\W09_ChemBERTa`
- 모델: `DeepChem/ChemBERTa-77M-MLM`
- 사용 revision: `ed8a5374f2024ec8da53760af91a33fb8f6a15ff`
- 모델은 `AutoModel`로 불러오고 MLM head나 학습은 사용하지 않았습니다.
- CCO를 넣어 tokens, input_ids, hidden states, token 평균 벡터를 확인했습니다.
- 마지막 hidden vector는 384차원입니다.
- 결과 파일: `CCO-ChemBERTa-features.xlsx`, `CCO-hidden-states.txt`
- CCO는 에탄올 구조를 나타내는 SMILES입니다.

### ADMET-AI

- 작업 폴더: `C:\Users\DS\NY\deep-learning\W10_GNN_ADMET`
- Conda 환경: `admet-ai`
- 모델은 공식 가중치로 추론만 했고 새로 학습하지 않았습니다.
- 작은 예제 CCO 계산과 열 설명 문서를 만들었습니다.
- 열 설명서: `D:\dee-lerning\chembl_37_id_smiles\admet_results\ADMET-AI-모든-열-설명서.docx`

## 3. GNINA를 쉽게 설명하면

Docker는 프로그램과 필요한 실행 환경을 하나의 상자처럼 묶어 실행하는 도구입니다. GNINA Docker 이미지는 GNINA, Linux 실행 환경, CUDA 관련 라이브러리 등을 포함하므로 용량이 큽니다.

GNINA는 단백질 구조와 작은 분자 구조를 받아 결합 가능성과 점수를 계산하는 분자 도킹 프로그램입니다. `--score_only`는 새로운 자세를 찾지 않고 이미 주어진 자세를 평가합니다. `--no_gpu`는 GPU 없이 CPU로 실행합니다.

예제 명령의 핵심은 다음과 같습니다.

```powershell
Set-Location -LiteralPath 'D:\GNINA실습'
docker run --pull=never --rm -v "${PWD}:/data" gnina/gnina:v1.3.3 gnina -r /data/protein.pdb -l /data/ligand.sdf --score_only --no_gpu
```

`/data`는 컨테이너 안에서 실습 폴더를 보는 이름입니다. 명령에 `/ data/protein.pdb`처럼 `/`와 경로 사이에 공백이 들어가면 오류가 납니다.

## 4. ChemBERTa를 쉽게 설명하면

ChemBERTa는 SMILES를 글처럼 읽는 Transformer 모델입니다. CCO를 토큰으로 나누고 각 토큰을 384개 숫자로 표현합니다. 이 숫자 묶음을 embedding 또는 feature라고 부릅니다.

예를 들어 여러 분자의 384차원 벡터를 표로 저장하면 다음과 같은 형태입니다.

```text
smi | 1 | 2 | ... | 384
CCO |   |   | ... |
```

이 벡터는 그 자체로 약효를 확정하는 값이 아닙니다. 이후 분류기나 회귀 모델의 입력 feature로 사용할 수 있습니다.

## 5. ADMET-AI를 쉽게 설명하면

ADMET는 약물이 몸 안에서 어떻게 움직이는지와 안전성에 관한 성질입니다.

- A: 흡수(Absorption)
- D: 분포(Distribution)
- M: 대사(Metabolism)
- E: 배설(Excretion)
- T: 독성(Toxicity)

ADMET-AI는 SMILES를 입력받아 분자량, LogP, 수용해도, 장 흡수, 혈액-뇌 장벽, CYP 대사, hERG·AMES·DILI 같은 독성 관련 예측을 출력합니다. 출력은 실험 측정값이 아니라 모델 예측값입니다.

Lipinski 관련 열은 분자량 500 이하, LogP 5 이하, HBD 5 이하, HBA 10 이하라는 경험칙과 관련됩니다. 규칙을 만족해도 약효나 안전성이 보장되는 것은 아닙니다.

## 6. ChEMBL 전체 계산 상태

### 입력

```text
D:\dee-lerning\chembl_37_id_smiles\chembl_37_id_smiles.txt
```

파일은 `chembl_id`와 `smiles`를 탭으로 구분한 텍스트 파일입니다.

### 결과

```text
D:\dee-lerning\chembl_37_id_smiles\admet_results\chunks
```

결과는 `chunk_00000.csv`처럼 5,000개 단위로 저장됩니다. 전체를 한 번에 메모리에 올리지 않아도 되며, 중간에 꺼져도 완료된 묶음은 남습니다.

### 마지막 확인 상태

- 저장·검증 완료: 460,000개 (2026-11-16 13:50 기준)
- 원본 ID와 SMILES를 비교한 전체 검증: 기존 390,000개 모두 정상
- 확인된 원본 전체 행 수: 2,897,819개(파일 상태에 따라 달라질 수 있으므로 재개 전에 다시 확인)
- 새 계산은 460,001번째 이후부터 재개
- 실패가 기록된 행은 별도 상태값으로 남습니다.

### 실행 스크립트

`C:\Users\DS\NY\deep-learning\W10_GNN_ADMET\run_chembl_admet_checkpoints.py`

재개 명령:

```powershell
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\W10_GNN_ADMET\run_chembl_admet_checkpoints.py `
  --input 'D:\dee-lerning\chembl_37_id_smiles\chembl_37_id_smiles.txt' `
  --output-dir 'D:\dee-lerning\chembl_37_id_smiles\admet_results' `
  --chunk-size 5000 `
  --deadline '2026-11-14T08:00:00+09:00'
```

실행 시 이미 정상 저장된 묶음은 `SKIP verified`로 건너뜁니다. 문제가 있는 묶음만 다시 계산합니다.

## 7. W11-2 수업 내용: 코드와 체크포인트

W11-2에서는 모델을 설치했다는 말과 실제로 예측을 실행했다는 말을 구분했습니다.

- `.py`: 모델 구조와 실행 코드
- `.pt`·`.pth`: 학습된 가중치·체크포인트
- `load`: 체크포인트의 학습값을 모델 구조에 복원
- `predict` 또는 inference: 입력 분자에 대한 실제 계산
- log와 output CSV: 실제 실행을 증명하는 기록

ADMET-AI는 설치·가중치 준비·추론·CSV 저장을 한 패키지 흐름으로 사용했습니다. BACE GNN 실습에서는 DGL-LifeSci의 공식 `load_pretrained()`를 사용해 `GCN_canonical_BACE`, `GAT_canonical_BACE`, `AttentiveFP_canonical_BACE`를 CPU 추론합니다. 입력 예시는 `CCO`, `CC(=O)O`, `c1ccccc1`입니다. BACE의 raw logit과 sigmoid score는 구분해야 하며, ADMET 값과 BACE score를 같은 의미로 비교하면 안 됩니다.

## 8. 기말 프로젝트에서 하려는 일

1. ChEMBL 화합물 목록에서 후보 물질을 준비합니다.
2. GNINA로 타겟 단백질과 결합 점수를 계산합니다.
3. 물리화학 성질과 ADMET 예측으로 가능성이 낮은 분자를 제거합니다.
4. ChemBERTa 같은 Transformer feature와 GNN 모델을 추가로 활용할 수 있습니다.
5. 최종 후보의 구조, 점수, ADMET 특성을 비교합니다.
6. REINVENT로 선별된 구조에서 새로운 구조를 생성해 탐색 범위를 넓힐 수 있습니다.
7. 새로 만든 분자도 다시 ADMET와 GNINA 단계로 보내 순환 검증할 수 있습니다.

보고서에는 질병·타겟 단백질 선정, 모델 선택 이유, 후보 구조, 필터링 과정, 구조 탐색 확장 방법을 넣습니다. GitHub에는 `experiment`, `skill`, `report` 폴더를 둡니다.

## 9. 다음 세션에서 반드시 확인할 것

1. 입력 파일의 실제 경로를 확인합니다.
2. `admet_results\run.log` 마지막 줄을 확인합니다.
3. `chunks`의 마지막 파일 번호를 확인합니다.
4. 실행 중인 Python 프로세스가 있는지 확인합니다.
5. 정상 완료 묶음은 다시 계산하지 않습니다.
6. 마지막에 모든 chunk를 합친 전체 CSV와 실패 목록을 별도로 만듭니다.
7. 결과 열 설명서와 실행 메타데이터를 `experiment` 폴더에 복사합니다.

## 10. 지금까지의 중요한 답변 요약

- Docker 이미지는 프로그램과 실행 환경을 묶은 패키지라서 용량이 큽니다.
- GNINA는 단백질-리간드 결합을 평가하거나 도킹하는 프로그램입니다.
- `--score_only`는 새 도킹 탐색이 아니라 현재 자세 점수 계산입니다.
- `What's next: Debug this container error...` 문구는 Docker의 일반적인 안내이며, 실제 오류가 없다는 뜻은 아닙니다. GNINA 점수와 종료 프롬프트가 나오면 실행은 성공한 것입니다.
- py3Dmol HTML은 구조를 보여주는 시각화 도구이며, GNINA 점수 파일만으로 움직이는 애니메이션이 생기는 것은 아닙니다.
- REINVENT Mol2Mol은 입력 SMILES를 바탕으로 변형 분자를 생성하는 작업이며, 입력 없이 임의의 분자를 만든 것과 구분해야 합니다.
- ChemBERTa embedding은 분자를 설명하는 숫자 feature이고, 약효 점수 자체는 아닙니다.
- ADMET 예측 확률은 높다고 항상 좋은 것이 아닙니다. 독성 관련 열은 낮은 값이 유리할 수 있습니다.

## 11. 주의

이 문서는 연구·수업용 계산 기록입니다. ADMET와 GNINA 결과는 후보 우선순위를 정하는 데 쓰는 예측값이지 실제 약효·안전성의 확정 증거가 아닙니다.
## 12. W12 Virtual Screening 및 타겟 선정 상태

### W12 자료에서 확인한 내용

- `W12.pptx`는 4장짜리 Virtual Screening Pipeline 자료입니다.
- 공통 후보 library → 구조 정리·중복 제거·invalid 기록 → target-specific activity predictor → ADMET 보완 검토 → 필요할 때만 소수 후보 GNINA docking/scoring → 우선순위 표 작성의 흐름을 제시합니다.
- ChEMBL 후보에 대해 BACE 활성 예측, ADMET 예측, 선택적 GNINA score, 필요하면 REINVENT 추가 탐색을 연결하는 예시가 있습니다.
- 모든 팀이 모든 도구를 사용할 필요는 없으며, 질문과 타겟에 맞는 predictor와 보완 단계만 선택합니다.
- pIC50, logS, 분류 score, docking score는 단위와 의미가 다르므로 raw 값을 근거 없이 합산하지 않습니다.
- invalid SMILES와 중복은 먼저 정리하고, 값이 없는 endpoint는 0이 아니라 NA로 기록합니다.
\n+### 현재 타겟 단백질 결정 상태
\n+- 기말 프로젝트의 질병·타겟 단백질·PDB ID는 아직 확정하지 않았습니다.
- 현재 GNINA의 `protein.pdb`는 예제 입력으로 기록되어 있을 뿐, 실제 기말 프로젝트 타겟의 이름이나 PDB 구조가 아닙니다.
- `GCN_canonical_BACE`, `GAT_canonical_BACE`, `AttentiveFP_canonical_BACE`는 BACE benchmark에 대한 분자 분류 모델입니다. 이것을 사용했다고 해서 GNINA의 타겟 단백질이 BACE-1로 확정된 것은 아닙니다.
- 타겟을 정하려면 질병 또는 생물학적 질문, 표적 단백질, 사용할 endpoint, 후보 데이터와 PDB 구조를 함께 결정해야 합니다.
\n+### 다음에 결정할 항목
\n+1. 질병 또는 생물학적 질문
2. 타겟 단백질 및 PDB ID
3. target-specific activity predictor와 label/endpoint
4. ChEMBL 후보 필터 및 ranking 기준
5. ADMET endpoint와 선택적 GNINA 설정
\n+타겟이 정해지기 전에는 GNINA docking 결과를 최종 후보 선정 근거로 확장하지 않습니다. 서로 다른 score를 임의로 합산하지 말고, 각 모델·타겟·단위·전처리·한계를 우선순위 표에 함께 기록합니다.
## 13. 기말 프로젝트 workflow 보완 메모

### Virtual screening 전제

- 기말 프로젝트의 질환과 target protein은 아직 확정하지 않았습니다.
- Docking에는 단백질 3D 구조(PDB), ligand 또는 small-molecule 구조, 결합 부위 또는 docking search box가 필요합니다.
- ChEMBL의 약 2M개 분자는 후보 화합물 library로 사용할 수 있지만, invalid SMILES·중복·염/용매·stereochemistry·3D conformer 준비를 별도로 확인해야 합니다.
- 결합 부위는 공동결정 ligand가 있으면 그 위치를 참고하고, 없으면 문헌·유사 단백질·binding-pocket 분석 등으로 근거를 마련합니다.
- BACE GNN 모델은 BACE benchmark 분류 모델이며, GNINA docking의 target protein을 자동으로 결정해 주지 않습니다.

### 후보 선별 원칙

- 기본 흐름은 ChEMBL 후보 → 구조 검증/중복 제거 → target-specific activity predictor → ADMET → 물성 필터 → 소수 후보 GNINA docking → 우선순위 표입니다.
- 모든 도구를 반드시 사용할 필요는 없으며, 질환·target·endpoint에 맞는 모델만 선택합니다.
- GitHub나 Hugging Face의 모델은 target·endpoint·학습 데이터·검증 방법이 맞는지 확인한 뒤 사용합니다. ChemBERTa embedding 자체를 임의 target activity predictor로 해석하지 않습니다.
- docking score, ADMET score, pIC50, logS, 분류 score는 의미와 단위가 다르므로 raw 값을 임의로 합산하지 않습니다.
- Lipinski Rule of Five는 분자량 ≤500, LogP ≤5, HBD ≤5, HBA ≤10의 4개 기준입니다. 4개 중 3개 이상 만족하는 후보를 1차 우선 검토할 수 있지만, 경구 흡수·안전성을 보장하는 규칙은 아닙니다.
- RDKit으로 Lipinski 물성을 계산할 수 있으며, 현재 ChEMBL ADMET 결과에는 molecular weight, logP, HBD, HBA 열이 이미 포함되어 있습니다.

### GNINA 실행 전 Docker 확인

- GNINA docking을 실행하기 전 Docker Desktop이 실행 중이고 Docker Engine이 정상인지 먼저 확인합니다.
- Docker가 꺼져 있으면 실행을 시도합니다.
- Docker Desktop이 실행되지 않거나 권한·로그인·Engine 오류가 발생하면 GNINA를 실행하지 말고 사용자에게 원문 오류와 함께 Docker Desktop을 켜거나 문제를 해결하도록 알립니다.
- Docker가 정상 작동하는지 확인한 뒤에만 gnina/gnina:v1.3.3 컨테이너를 실행합니다.
- --score_only는 이미 주어진 pose를 평가하는 옵션이며, 새로운 결합 자세를 탐색하는 docking과 구분합니다.
### 기말 프로젝트의 분석 범위

- 이번 프로젝트의 목표는 후보 분자를 모델 예측 기준으로 선별하고 우선순위를 만드는 것까지입니다.
- 모델이 좋다고 평가한 후보를 정리하는 것이 결과이며, 실제 생물학적 의미가 있는지, 실험에서 작동하는지, 임상적으로 안전한지는 이번 범위에서 검증하지 않습니다.
- ADMET 예측값과 GNINA docking score는 모델 기반 후보 선별 근거로만 사용하고, 실제 효능·결합·안전성의 증거로 표현하지 않습니다.
- 보고서의 결론도 “모델 기준으로 우선 검토할 후보”라고 쓰며, “실제 약효가 있다” 또는 “안전하다”라고 확대 해석하지 않습니다.
### 다중 모델 일치 기반 후보 선별

- 예측 모델은 항상 오류 가능성이 있으므로 한 가지 모델의 결과만으로 후보를 확정하지 않습니다.
- 같은 target과 질문에 대해 target-specific activity predictor, ADMET-AI, 선택적 GNINA docking 등 여러 계산 근거를 함께 기록하고, 사전에 정한 기준에서 결과가 일치하거나 모두 우선순위가 높은 후보를 먼저 검토합니다.
- 후보 통합표에는 최소한 molecule_id 또는 chembl_id, SMILES, BACE 또는 target activity score, ADMET-AI 주요 endpoint, docking score, 각 필터 통과 여부와 최종 우선순위를 기록합니다.
- Excel 또는 CSV에서 각 기준을 별도 열로 보존한 뒤, 물성·활성·ADMET·docking 기준을 순차적으로 필터링하여 후보 수를 줄입니다. 서로 다른 score를 임의로 더하지 않고 필터 규칙과 모델명을 함께 기록합니다.

### REINVENT를 이용한 추가 탐색

- 1차 virtual screening이 끝난 뒤 탐색 범위를 넓히고 싶으면 REINVENT로 우선 후보의 구조를 변형하거나 유사 구조를 생성할 수 있습니다.
- 새로 생성된 분자는 원래 후보와 구분하여 기록하고, 다시 구조 검증 → target activity predictor → ADMET → 필요 시 GNINA 순서로 screening합니다.
- REINVENT 생성 결과도 자동으로 유효하거나 우수한 약물이 되는 것은 아니며, 기존 후보와 생성 후보의 provenance와 필터 결과를 분리해 보존합니다.
### 분석 항목의 확장성과 타겟 선정 범위

- molecule_id, SMILES, BACE, ADMET-AI, docking 등의 열은 기본 예시일 뿐 고정된 목록이 아닙니다.
- 질환과 질문에 따라 물성, QED, Lipinski, PAINS/BRENK alert, target-specific activity, 여러 ADMET endpoint, 구조 유사도, novelty, docking 설정과 score 등 필요한 분석을 추가할 수 있습니다.
- 타겟 단백질 선정은 가산점 요소이지만, 타겟을 정하는 데 과도한 시간을 쓰지 않습니다. 충분한 근거와 공개 구조·데이터를 찾을 수 있는 타겟이 있으면 그것을 사용하고, 찾지 못하면 가능한 범위의 후보 선별 분석을 진행합니다.
- 어떤 분석을 했는지뿐 아니라 왜 그 분석을 선택했는지, 어떤 필터·모델·endpoint를 사용했는지, 결과의 한계가 무엇인지 보고서에 설명합니다.
### Scaffold 기반 중복 축소

- ChEMBL에는 같은 주요 골격(scaffold)을 공유하는 분자가 많이 포함될 수 있습니다.
- 후보를 그대로 모두 비교하면 특정 scaffold 계열이 결과를 과도하게 대표할 수 있으므로, Bemis–Murcko scaffold 등 사전에 정한 기준으로 그룹화하고 그룹별 대표 후보를 선택하는 방법을 사용할 수 있습니다.
- scaffold 중복 제거는 후보 수와 계산량을 줄이고 화학적 다양성을 확보하는 데 도움이 되지만, 너무 강하게 적용하면 유망한 치환기 차이와 구조-활성 관계를 놓칠 수 있습니다.
- 따라서 원본 후보 수, scaffold 그룹 수, 대표 선택 규칙, 제거된 중복 후보를 기록하고, 필요하면 최종 shortlist에서는 scaffold별로 최소 1개 이상 남깁니다.
### ChEMBL ADMET 전체 계산 소요 기록

- ChEMBL 입력 약 2,897,819개 분자에 대해 ADMET-AI 예측을 5,000행 단위 checkpoint chunk로 나누어 수행했습니다.
- 최초 결과 생성 시각은 2026-11-09 14:32, 전체 완료 시각은 2026-11-17 07:22입니다.
- 중단·재개를 포함한 전체 wall-clock 기간은 약 7일 16시간 50분입니다.
- 마지막 연속 실행 구간은 약 14시간 48분이었습니다.
- 총 580개 chunk가 저장되었고, 최종 progress 기록에는 12개 실패 행이 표시되어 실패 행의 별도 확인이 필요합니다.
- 이 시간 기록은 Methods의 Computational workflow 또는 실행 환경·재현성 항목에 기록할 수 있습니다.
