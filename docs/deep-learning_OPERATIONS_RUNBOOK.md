# 실행 설명서 (Operations Runbook)

> 목적: 다음에 BACE / ADMET / GNINA / ChemBERTa / REINVENT 계산을 다시 할 때
> **바로 복붙해서 돌리고, 실수를 줄이기 위한 문서.**
> 이 문서는 기록용이며, 여기 적힌 명령을 자동 실행하지 않습니다.

---

## 0. 황금 규칙 (꼭 지킬 것)

1. **기존 ADMET 결과는 덮어쓰지 않는다.**
   - 원본: `D:\dee-lerning\chembl_37_id_smiles\admet_results`
   - 새 계산은 항상 **새 폴더**(예: `..._parallel`, `..._run2`)에 저장.
2. **기존 conda 환경(`admet-ai`, `reinvent4`)의 패키지를 수정하지 않는다.**
   - GPU가 필요하면 **새 env**를 만든다. (5장 참고)
3. **실패는 실패로 기록한다.** 값을 만들어 넣지 않는다. (status/error 열)
4. **원본 row_id·chembl_id·SMILES를 보존한다.**
5. 결과는 **"모델 기준 우선 검토 후보"**로만 표현한다. 실험적 효능·안전성의 증거가 아니다.

---

## 1. 환경 인벤토리 (2026-11 기준)

| env | Python | torch | 비고 |
|-----|--------|-------|------|
| `dgl-bace` | 3.11.18 | 2.0.0+cpu | DGL 1.1.2, dgllife 0.3.1, rdkit 2026.09.2 (BACE용) |
| `admet-ai` | 3.11.18 | 2.15.0+cpu | admet_ai 2.0.1, pandas 3.1.1 (ADMET용) |
| `reinvent4` | 3.11.18 | 2.12.0+cpu | reinvent 4.8.24, transformers 5.22.1, rdkit 2026.09.1 |
| `adcnet` | 3.9.23 | 2.8.0+cpu | rdkit 2025.03.5 |
| `aizynth-env` | 3.12.16 | 2.5.1+cpu | retrosynthesis |
| `parrot-env` | 3.10.22 | 1.13.1 | transformers 4.35.2 |
| `rxn-yields-env` | 3.8.20 | 1.13.1+cpu | transformers 4.18.0 |

**모든 env가 CPU 전용 torch (`torch.cuda.is_available() == False`).**

### 하드웨어
- GPU: NVIDIA RTX 4060 8GB (드라이버 610.88, CUDA UMD 13.3)
- CPU: i7-14700, 20코어 / 28스레드
- RAM: 31.7GB

---

## 2. BACE GNN (완료, 배치 적용)

- 스크립트: `C:\Users\DS\NY\deep-learning\bace_batched_inference.py`
- 입력: `bace_input.csv` (`row_id,smiles`)
- 출력: `bace_results_batched.csv`, `bace_run_batched.log`

```powershell
C:\Users\DS\miniforge3\envs\dgl-bace\python.exe C:\Users\DS\NY\deep-learning\bace_batched_inference.py
```

- `dgl.batch`로 묶어 **분자당 0.04~0.07ms** (낱개 대비 117~191배). GPU 불필요.
- 배치 결과 = 낱개 결과 검증 완료 (`compare_batch_vs_loop.py`, 18개 셀 전부 일치).
- 주의: `DGL_REPO`는 스크립트 안에서 S3 엔드포인트로 자동 설정됨.

### 가중치 (재다운로드 금지, 이미 보관됨)
경로: `C:\Users\DS\NY\deep-learning\`

| 모델 | 파일 | SHA256 |
|------|------|--------|
| GCN | `GCN_canonical_BACE_pre_trained.pth` | `9ff55bae07cba78d4a071f9c1b17042d1d85fd7d224d662cdb4177b866751e4a` |
| GAT | `GAT_canonical_BACE_pre_trained.pth` | `2cc13afc8f48a31c64735c6e89e230733751dc2d17dfa9938926da7ae0cb646f` |
| AttentiveFP | `AttentiveFP_canonical_BACE_pre_trained.pth` | `5c052f981c8edf69b7f966ff8833778d29c08586405b17c85b53ca857fd009ba` |

---

## 3. ADMET-AI 병렬 (준비 완료)

- 스크립트: `C:\Users\DS\NY\deep-learning\W10_GNN_ADMET\run_admet_parallel.py`
- 기존 낱개 스크립트(참고): `run_chembl_admet_checkpoints.py` (재실행 금지)

### 실제 대량 실행 (새 폴더로)
```powershell
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\W10_GNN_ADMET\run_admet_parallel.py `
  --input "D:\dee-lerning\chembl_37_id_smiles\chembl_37_id_smiles.txt" `
  --output-dir "D:\dee-lerning\chembl_37_id_smiles\admet_results_parallel" `
  --chunk-size 5000 --workers 6 --threads-per-worker 4
```

- **권장: 워커 6 × 스레드 4 = 24** (28스레드 이내). 그 이상은 스레드 과점으로 오히려 느려질 수 있음.
- 중간에 끊겨도 **같은 명령 재실행** → 완료된 청크는 `SKIP verified`로 건너뜀.
- 안전장치: 이 스크립트가 만든 표식(`parallel_run.json`)이 없는 폴더에 `chunks/`가 있으면 **중단**(원본 보호).
- 출력 구조:
  ```
  결과폴더\
  ├─ parallel_run.json     (설정 표식)
  ├─ parallel_run.log      (전체 로그)
  ├─ parallel_status.json  (최종 요약: exit코드, rows_saved, rows_failed)
  ├─ progress_shard_XX.json
  ├─ worker_shard_XX.log
  └─ chunks\shard_00\chunk_00000.csv ...
  ```
- 상태값: `ok`, `invalid_smiles`, `prediction_error` (+ `error` 열)

---

## 4. GNINA 도킹 (GPU 사용 가능 확인)

- 실습 폴더: `D:\GNINA실습`
- 이미지: `gnina/gnina:v1.3.3` (61.6GB)
- Docker Desktop이 **켜져 있어야** 함. `nvidia-container-runtime` 등록됨.

```powershell
Set-Location -LiteralPath 'D:\GNINA실습'
docker run --pull=never --rm --gpus all -v "${PWD}:/data" gnina/gnina:v1.3.3 `
  gnina -r /data/protein.pdb -l /data/ligand.sdf --score_only
```

- **`--gpus all`** 를 붙여야 GPU 사용. 없으면 CPU로 떨어지며 경고가 뜸.
- `--no_gpu` 는 CPU 강제 → GPU 쓸 땐 **빼기**.
- GPU/CPU 결과 값 일치 확인됨 (CNNscore 0.9004, Affinity -6.67189).
- 8GB VRAM이라 큰 단백질은 메모리 부족 주의.
- 출력은 항상 **새 파일명**으로 저장(기존 `gnina-run-results.txt` 덮어쓰기 금지).

---

## 5. GPU(새 CUDA 환경) — 필요할 때만, 명령만 기록

> 기존 env 수정 금지. 새 env를 만든 뒤 그 안에서만 GPU 사용.

```powershell
# (예시, 실제 실행은 필요할 때)
conda create -n gpu-torch python=3.11 -y
conda activate gpu-torch
# PyTorch CUDA 휠 (download.pytorch.org 접근 확인됨, cu124)
pip install torch --index-url https://download.pytorch.org/whl/cu124
# 확인
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

- **주의:** DGL의 CUDA 휠은 `data.dgl.ai`(SSL 장애)·S3(403)로 확보 불가 → **BACE는 계속 CPU가 현실적**.
- GPU 이득이 큰 대상: GNINA(이미 가능), ChemBERTa featurization, REINVENT 생성.

---

## 6. ChemBERTa / REINVENT4 / Img2Mol (향후)

| 항목 | 현재 상태 | 다음 할 일 |
|------|-----------|------------|
| ChemBERTa | `W09_ChemBERTa\extract_chemberta_features.py` (CCO 1개 데모) | 대량 featurization 스크립트(청크·재개) 작성 필요 |
| REINVENT4 | `C:\Users\DS\REINVENT4`, env `reinvent4`, prior `D:\dee-lerning\REINVENT4_PubChem_Prior_Bundle` | 설정 파일로 Mol2Mol/생성 실행, GPU는 새 env |
| Img2Mol | `D:\dee-lerning\Img2Mol-Offline-Windows-x64\Img2Mol-Offline-Windows` (CPU 번들) | 30장 ≈ 7분. 대량이면 프로세스 여러 개 |

---

## 7. 결과 검증 (verify_outputs.py)

- 스크립트: `C:\Users\DS\NY\deep-learning\verify_outputs.py`
- 계산 후 **행 수·ID 보존·status 분포·필수 열**을 자동 점검. (값을 만들지 않고 읽기만 함)

```powershell
# ADMET 병렬 결과 검증
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\verify_outputs.py admet `
  --input "입력.tsv" --output-dir "결과폴더"

# BACE 결과 검증
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\verify_outputs.py bace `
  --results "bace_results.csv" --input "bace_input.csv"
```

- 통과 기준: 행 수 일치, ID 누락·중복 없음, SMILES 보존, `ok` 행에 예측값 존재.
- 종료 코드: `0` = 통과, `1` = 실패.

---

## 8. 입력/출력 규칙

- **입력 표준**: `chembl_id<TAB>smiles` (탭 구분). BACE는 `row_id,smiles`(쉼표).
- **출력 폴더**: 항상 새 폴더(원본 불변). 이름에 `_parallel`, `_run2` 등 표시.
- **체크포인트**: 완료 청크는 재실행 시 `SKIP verified`.
- **인코딩**: UTF-8. 콘솔 깨짐 방지를 위해 `PYTHONUTF8=1` / stdout UTF-8 재설정.

---

## 9. 자주 겪는 함정 (Troubleshooting)

| 증상 | 원인 / 해결 |
|------|-------------|
| `data.dgl.ai`에서 SSL EOF 오류 | 서버 장애 → `DGL_REPO=https://dgl-data.s3-us-west-2.amazonaws.com/` 사용 |
| `UnicodeEncodeError: cp949 ... \u2022` | 콘솔 인코딩 → `PYTHONUTF8=1`, `sys.stdout.reconfigure(encoding="utf-8")` |
| PowerShell에서 `python -c "..."` 안 됨 | 인라인 대신 **`.py` 파일 작성 후 실행** |
| `Logger.info() missing ... msg` | `logger.info("")` 처럼 빈 문자열 인자 사용 |
| `partially initialized module ... inspect` | 스크립트 이름을 `inspect.py`로 짓지 말 것(표준 라이브러리 충돌) |
| `PerformanceWarning: DataFrame is highly fragmented` | 성능 경고일 뿐, 결과에는 영향 없음 |
| `docker ... cannot find the file` | Docker Desktop이 꺼져 있음 → 실행 후 데몬 대기 |
| 컨테이너에서 `WARNING: NVIDIA Driver was not detected` | `--gpus all` 빠짐 |
| `rdkit.Chem.__version__` 없음 | `rdkit.__version__` 사용 |

---

## 10. 해석 규칙 (정확성)

- **BACE**: raw logit과 sigmoid를 구분. 모델마다 calibration이 달라 값 크기 직접 비교 금지.
- **ADMET**: endpoint마다 의미·단위 다름. 독성 확률은 낮을수록 유리할 수 있으나 단정 금지.
- **GNINA**: docking score는 모델 기반 후보 선별 근거. 실제 결합 증거 아님.
- **합산 금지**: BACE·ADMET·docking raw 값을 임의로 더하지 않는다. 각각 별도 열로 보존.
- **표현**: "모델 기준 우선 검토 후보"로만.

---

## 11. 빠른 참조 (자주 쓰는 명령 모음)

```powershell
# BACE (배치)
C:\Users\DS\miniforge3\envs\dgl-bace\python.exe C:\Users\DS\NY\deep-learning\bace_batched_inference.py

# ADMET 병렬
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\W10_GNN_ADMET\run_admet_parallel.py `
  --input "입력.tsv" --output-dir "새결과폴더" --chunk-size 5000 --workers 6 --threads-per-worker 4

# GNINA GPU
Set-Location -LiteralPath 'D:\GNINA실습'
docker run --pull=never --rm --gpus all -v "${PWD}:/data" gnina/gnina:v1.3.3 `
  gnina -r /data/protein.pdb -l /data/ligand.sdf --score_only

# 결과 검증 (ADMET)
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\verify_outputs.py admet --input "입력.tsv" --output-dir "새결과폴더"

# 결과 검증 (BACE)
C:\Users\DS\miniforge3\envs\admet-ai\python.exe C:\Users\DS\NY\deep-learning\verify_outputs.py bace --results "bace_results.csv" --input "bace_input.csv"
```

---

## 12. 준비된 도우미 도구 (2026-11-23 추가)

| 파일 | 용도 | 권장 env | 예시 |
|------|------|----------|------|
| `prep_input.py` | 계산 전 입력 정리·검증(무효/빈값/중복 분류) | `admet-ai`(rdkit) | `python prep_input.py --input in.txt --out-clean clean.tsv --out-report report.csv` |
| `preflight_check.py` | 실행 전 GPU/Docker/디스크/입력/출력 점검 | 아무거나 | `python preflight_check.py --input in.txt --output-dir out --docker` |
| `merge_chunks.py` | 병렬 청크 CSV를 하나로 합침(+메타) | `admet-ai`(pandas) | `python merge_chunks.py --output-dir out --out merged.csv --sort` |
| `snapshot_env.py` | 실행 환경·버전·파일해시 JSON 기록 | 아무거나 | `python snapshot_env.py --out env.json --hash weights.pth` |
| `backup_manifest.py` | 가중치·스크립트 SHA256 목록(+복사) | 아무거나 | `python backup_manifest.py --path "*.pth" --out manifest.json` |
| `gnina_gpu_run.ps1` | GNINA를 GPU로 실행, 새 파일 저장 | PowerShell | `.\gnina_gpu_run.ps1 -Protein p.pdb -Ligand l.sdf` |
| `W09_ChemBERTa\chemberta_featurize_batch.py` | ChemBERTa 대량 featurization(청크·재개) | `reinvent4` | `python chemberta_featurize_batch.py --input in.tsv --output feat.csv --id-col chembl_id` |

### 권장 순서 (대량 작업)
```powershell
# 1) 입력 정리
python prep_input.py --input "입력.txt" --out-clean "clean.tsv" --out-report "report.csv"
# 2) 사전 점검
python preflight_check.py --input "clean.tsv" --output-dir "새결과폴더" --docker
# 3) 환경 기록
python snapshot_env.py --out "새결과폴더\env_snapshot.json"
# 4) 본 계산 (ADMET 병렬 등)
# 5) 결과 합치기
python merge_chunks.py --output-dir "새결과폴더" --out "merged.csv" --sort
# 6) 결과 검증
python verify_outputs.py admet --input "clean.tsv" --output-dir "새결과폴더"
```

### 참고
- **PowerShell 스크립트는 UTF-8 BOM으로 저장**해야 한글이 깨지지 않습니다.
- **후보 필터 규칙 파일**은 기준이 아직 정해지지 않아 **보류** (정해지면 설정 파일로 추가).
- 기본 설정은 `torch`가 CPU 전용이므로, GPU가 필요한 단계는 새 CUDA env에서만 사용.

---

*작성: 2026-11-23 · 기록용 문서 (자동 실행 없음)*
