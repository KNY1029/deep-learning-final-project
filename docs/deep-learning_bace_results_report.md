# BACE GNN 모델 추론 결과 보고서

**실행 일시**: 2026-11-18 17:48:21  
**환경**: Python 3.11.18, PyTorch 2.0.0+cpu, DGL 1.1.2, DGL-LifeSci 0.3.1, RDKit 2026.09.2, Windows, CPU  
**가중치 출처**: DGL-LifeSci 공식 pretrained (awslabs/dgl-lifesci) → S3 us-west-2 엔드포인트  

---

## 1. 입력 데이터

**파일**: `bace_input.csv`

| row_id | smiles |
|--------|--------|
| 1 | CCO |
| 2 | CC(=O)O |
| 3 | c1ccccc1 |

---

## 2. 모델별 가중치 정보

| 모델 | 파일 | 크기 | SHA256 | SHA1 |
|------|------|------|--------|------|
| GCN_canonical_BACE | GCN_canonical_BACE_pre_trained.pth | 100,022 bytes (0.10 MB) | `9ff55bae...` | `5a452002...` |
| GAT_canonical_BACE | GAT_canonical_BACE_pre_trained.pth | 230,253 bytes (0.22 MB) | `2cc13afc...` | `7900c02a...` |
| AttentiveFP_canonical_BACE | AttentiveFP_canonical_BACE_pre_trained.pth | 79,061 bytes (0.08 MB) | `5c052f98...` | `5aff4eec...` |

**공식 URL**: `https://data.dgl.ai/dgllife/pre_trained/`  
**실제 사용 URL**: `https://dgl-data.s3-us-west-2.amazonaws.com/dgllife/pre_trained/` (data.dgl.ai SSL 오류로 대체)

---

## 3. 전처리 설정 (공식 canonical 방식)

- **CanonicalAtomFeaturizer**: 74차원 노드 특성 (모든 모델 공통)
- **CanonicalBondFeaturizer**: 
  - GCN/GAT: 엣지 특성 불필요 (노드 특성만 사용)
  - AttentiveFP: self_loop=True인 CanonicalBondFeaturizer, 13차원 엣지 특성
- **canonical_atom_order**: True (RDKit CanonicalRankAtoms로 원자 순서 표준화)
- **explicit_hydrogens**: False (기본값)
- **add_self_loop**: False (기본값, AttentiveFP만 True)

---

## 4. 추론 결과 (CSV)

**파일**: `bace_results.csv`

| row_id | smiles | GCN_status | GCN_logits | GCN_sigmoid | GAT_status | GAT_logits | GAT_sigmoid | AttentiveFP_status | AttentiveFP_logits | AttentiveFP_sigmoid |
|--------|--------|------------|------------|-------------|------------|------------|-------------|--------------------|--------------------|---------------------|
| 1 | CCO | SUCCESS | -10.590801 | 2.5e-05 | SUCCESS | -10.86378 | 1.9e-05 | SUCCESS | -0.988665 | 0.271176 |
| 2 | CC(=O)O | SUCCESS | -9.029382 | 0.00012 | SUCCESS | -10.63797 | 2.4e-05 | SUCCESS | -1.163685 | 0.237998 |
| 3 | c1ccccc1 | SUCCESS | -11.906044 | 7e-06 | SUCCESS | -9.652696 | 6.4e-05 | SUCCESS | -0.975929 | 0.2737 |

※ 모든 행 SUCCESS, 실패 기록 없음. 결측값 없음.

---

## 5. 모델별 score 비교 (같은 행)

### 5.1 raw logit 비교

| row_id | smiles | GCN logit | GAT logit | AttentiveFP logit |
|--------|--------|-----------|-----------|-------------------|
| 1 | CCO | -10.59 | -10.86 | -0.99 |
| 2 | CC(=O)O | -9.03 | -10.64 | -1.16 |
| 3 | c1ccccc1 | -11.91 | -9.65 | -0.98 |

- **GCN과 GAT**: logit 범위가 -9 ~ -12로 매우 낮음 (BACE 비활성에 가까움)
- **AttentiveFP**: logit 범위가 -1 ~ -1.2로 상대적으로 높음 (BACE 활성 가능성이 더 높게 예측됨)
- **尺度 차이**: GCN/GAT는 MLP 기반 classifier, AttentiveFP는 attention-based GNN + GRU readout → 아키텍처 차이로 logit 규모 자체가 다름. 단순 숫자 비교 불가.

### 5.2 sigmoid score 비교 (이진 분류 확률)

| row_id | smiles | GCN sigmoid | GAT sigmoid | AttentiveFP sigmoid |
|--------|--------|-------------|-------------|---------------------|
| 1 | CCO | 0.0025% | 0.0019% | 27.12% |
| 2 | CC(=O)O | 0.0120% | 0.0024% | 23.80% |
| 3 | c1ccccc1 | 0.0007% | 0.0064% | 27.37% |

- **GCN/GAT**: 모든 분자에서 sigmoid < 0.01% → BACE 비활성으로 예측
- **AttentiveFP**: 모든 분자에서 sigmoid 23~27% → BACE 활성 가능성이 중간 수준으로 예측
- **척도 해석**: sigmoid는 0~1 사이 확률값. 그러나 모델마다 학습 데이터·아키텍처·calibration이 다르므로 동일 threshold로 판단하면 안 됨.

---

## 6. 분자 순위의 동의·불일치

### 6.1 모델별 sigmoid 기준 순위 (높을수록 BACE 활성 가능성 높음)

| 순위 | GCN | GAT | AttentiveFP |
|------|-----|-----|-------------|
| 1위 | CC(=O)O (0.0120%) | c1ccccc1 (0.0064%) | c1ccccc1 (27.37%) |
| 2위 | CCO (0.0025%) | CC(=O)O (0.0024%) | CCO (27.12%) |
| 3위 | c1ccccc1 (0.0007%) | CCO (0.0019%) | CC(=O)O (23.80%) |

### 6.2 모델 간 순위 일치/불일치

| 비교 쌍 | row_id=1 (CCO) | row_id=2 (CC(=O)O) | row_id=3 (c1ccccc1) | 일치 수 |
|---------|----------------|--------------------|---------------------|---------|
| GCN vs GAT | 2위 vs 3위 (불일치) | 1위 vs 2위 (불일치) | 3위 vs 1위 (불일치) | 0/3 |
| GCN vs AttentiveFP | 2위 vs 2위 (일치) | 1위 vs 3위 (불일치) | 3위 vs 1위 (불일치) | 1/3 |
| GAT vs AttentiveFP | 3위 vs 2위 (불일치) | 2위 vs 3위 (불일치) | 1위 vs 1위 (일치) | 1/3 |

### 6.3 해석

1. **GCN과 GAT는 완전히 불일치 (0/3)**: 두 모델 모두 logit이 매우 낮아 sigmoid 차이가 미미함. 미세한 logit 차이로 순위가 결정되어 실질적 의미에서 순위 비교의 신뢰도는 낮음.

2. **AttentiveFP는 GCN/GAT와 대체로 불일치**: AttentiveFP는 모든 분자에 대해 상대적으로 높은 sigmoid(23~27%)를 부여한 반면, GCN/GAT는 거의 0%에 가까운 sigmoid를 부여함. 이는 모델 아키텍처 차이(GNN+attention+GRU vs 단순 GCN/GAT)와 학습 calibration 차이로 보임.

3. **AttentiveFP 내에서 순위**: c1ccccc1 > CCO > CC(=O)O 순으로, aromatic ring을 가진 benzene이 가장 높은 BACE 활성 가능성을 보임.

4. **결론**: 세 모델 간 예측 방향 자체가 다름. 하나의 모델 결과만으로 분자를 선별하면 안 되며, 프로젝트 가이드 원칙에 따라 "모델 기준 우선 검토 후보"로 표현하고 실제 BACE-1 결합 활성으로 확대 해석하면 안 됨.

---

## 7. ADMET 결과와의 비교 (척도·예측 대상만)

| 항목 | BACE GNN | ADMET-AI |
|------|----------|----------|
| **예측 대상** | BACE-1 결합 활성 (이진 분류: 활성/비활성) | ADMET 특성 (흡수·분포·대사·배설·독성 등 다중 endpoint) |
| **출력 형태** | raw logit → sigmoid 확률 (0~1) | endpoint별 확률, 회귀값, 분류점수 등 다양 |
| **단위/척도** | sigmoid: 0~1 확률 (모델마다 calibration 다름) | endpoint마다 다름 (예: 확률, pIC50, logS 등) |
| **학습 데이터** | BACE benchmark (갑자기 공개된 분류 데이터셋) | 다양한 공개 ADMET 데이터셋 |
| **해석 주의** | sigmoid값만으로 BACE 활성 확정 불가. 모델 간 불일치 큼. | ADMET 확률은 높다고 항상 좋은 것 아님 (독성 endpoint는 낮은 값이 유리할 수 있음) |

**비교 시 주의**:
- BACE score와 ADMET score는 **의미·단위·척도가 다름**. raw 값을 임의로 합산하지 않음.
- BACE는 특정 타겟(BACE-1)에 대한 결합 활성 예측, ADMET은 전신 약동학·독성 예측 → 서로 다른 질문.
- BACE GNN이 "높은 확률"을 줬다고 ADMET 특성이 좋다는 의미가 아님.
- ADMET 결과와 BACE 결과를 함께 참고할 수는 있으나, 가중치 부여·합산·순위 통합은 사전 정의된 기준 없이는 하지 않음.

---

## 8. 생성된 파일

| 파일 | 설명 |
|------|------|
| `bace_input.csv` | 입력 데이터 (row_id 1~3, SMILES 3종) |
| `bace_results.csv` | 추론 결과 (모델별 status·logits·sigmoid·error) |
| `bace_run.log` | 전체 실행 로그 (모델 로드, 가중치 정보, 추론 세부, 비교 분석) |
| `bace_batch_inference.py` | 추론 스크립트 |

**가중치 파일** (현재 디렉토리):
- `GCN_canonical_BACE_pre_trained.pth`
- `GAT_canonical_BACE_pre_trained.pth`
- `AttentiveFP_canonical_BACE_pre_trained.pth`

---

## 9. 한계 및 주의사항

1. **모델 간 불일치**: 세 모델이 동일한 분자에 대해 전혀 다른 예측을 함. 단일 모델 결과만으로 판단 금지.
2. **BACE 예측 ≠ 실제 결합 활성**: sigmoid 확률은 모델 예측값일 뿐, 실험적 BACE-1 억제 활성(IC50 등)과 다름.
3. **Calibration未知**: 각 모델의 sigmoid값이 실제 확률로 calibration되었는지 확인되지 않음. 특히 GCN/GAT의 0.00x% vs AttentiveFP의 20%대 차이는 calibration 차이일 수 있음.
4. **데이터셋 제한**: 예제 분자 3종만으로 모델 간 비교의 일반화는 어려움.
5. **ADMET 연계**: BACE score와 ADMET score는 별도 기준으로 기록하고, 임의 합산·통합 순위화는 하지 않음.
6. **본 결과는 "모델 기준 우선 검토 후보" 선별용**: 실제 생물학적 효능·임상 안전성으로 확대 해석하지 않음.

---

*보고서 작성: 2026-11-18*
