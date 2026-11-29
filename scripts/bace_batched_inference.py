"""
BACE GNN 배치 추론 (dgl.batch 사용)
====================================
기존 bace_batch_inference.py와 동일한 입력/전처리/출력 규칙을 유지하되,
분자를 하나씩 돌리지 않고 dgl.batch로 묶어 한 번에 추론합니다.

- CPU, eval() + inference_mode()
- 공식 canonical featurizer (74차원 노드, AttentiveFP만 self_loop 엣지 13차원)
- 원본 row_id·SMILES 보존
- 변환 실패 분자는 배치에서 제외하고 상태를 명시적으로 기록 (값을 만들어 넣지 않음)
- 모델별 raw logit / sigmoid / status 컬럼 유지
"""

from __future__ import annotations

import csv
import logging
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import dgl
import dgllife
import rdkit
import torch
from dgllife.model import load_pretrained
from dgllife.utils import (
    CanonicalAtomFeaturizer,
    CanonicalBondFeaturizer,
    smiles_to_bigraph,
)
from rdkit import Chem

INPUT_CSV = Path(r"C:\Users\DS\NY\deep-learning\bace_input.csv")
OUTPUT_CSV = Path(r"C:\Users\DS\NY\deep-learning\bace_results_batched.csv")
LOG_FILE = Path(r"C:\Users\DS\NY\deep-learning\bace_run_batched.log")

MODELS = ["GCN_canonical_BACE", "GAT_canonical_BACE", "AttentiveFP_canonical_BACE"]
os.environ["DGL_REPO"] = "https://dgl-data.s3-us-west-2.amazonaws.com/"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout),
              logging.FileHandler(LOG_FILE, encoding="utf-8")],
)
logger = logging.getLogger(__name__)


def needs_edge(model_name: str) -> bool:
    return model_name == "AttentiveFP_canonical_BACE"


def build_graph(smiles: str, use_self_loop: bool, edge_f) -> Tuple[Optional[Any], Optional[str]]:
    if Chem.MolFromSmiles(smiles) is None:
        return None, f"invalid_smiles: {smiles}"
    try:
        g = smiles_to_bigraph(
            smiles,
            add_self_loop=use_self_loop,
            node_featurizer=ATOM_F,
            edge_featurizer=edge_f,
            canonical_atom_order=True,
            explicit_hydrogens=False,
        )
        if g is None:
            return None, f"graph_conversion_failed: {smiles}"
        return g, None
    except Exception as e:
        return None, f"featurization_error: {e}"


def read_inputs() -> List[Dict[str, Any]]:
    rows = []
    with open(INPUT_CSV, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({"row_id": int(r["row_id"]), "smiles": r["smiles"]})
    return rows


ATOM_F = CanonicalAtomFeaturizer()
BOND_F_SELFLOOP = CanonicalBondFeaturizer(self_loop=True)


def main() -> int:
    logger.info("=" * 64)
    logger.info("BACE 배치 추론 시작 (dgl.batch)")
    logger.info("=" * 64)
    logger.info("Python %s | torch %s | dgl %s | dgllife %s | rdkit %s | CUDA %s",
                sys.version.split()[0], torch.__version__, dgl.__version__,
                dgllife.__version__, rdkit.__version__, torch.cuda.is_available())
    logger.info("DGL_REPO=%s", os.environ["DGL_REPO"])

    inputs = read_inputs()
    logger.info("입력 %d행: %s", len(inputs), [(r["row_id"], r["smiles"]) for r in inputs])

    # 결과 기본 뼈대: 모든 칸을 빈 값으로 시작 (값을 미리 채우지 않음)
    results: Dict[int, Dict[str, Any]] = {}
    for r in inputs:
        row = {"row_id": r["row_id"], "smiles": r["smiles"]}
        for m in MODELS:
            row[f"{m}_status"] = ""
            row[f"{m}_logits"] = ""
            row[f"{m}_sigmoid"] = ""
            row[f"{m}_error"] = ""
        results[r["row_id"]] = row

    for model_name in MODELS:
        logger.info("")
        logger.info("-" * 64)
        logger.info("모델: %s", model_name)
        logger.info("-" * 64)

        try:
            model = load_pretrained(model_name, log=False)
            model.eval()
            logger.info("가중치 로드 및 eval() 완료")
        except Exception as e:
            logger.error("모델 로드 실패: %s: %s", type(e).__name__, e)
            for r in inputs:
                results[r["row_id"]][f"{model_name}_status"] = "MODEL_NOT_READY"
                results[r["row_id"]][f"{model_name}_error"] = f"{type(e).__name__}: {e}"
            continue

        use_edge = needs_edge(model_name)
        edge_f = BOND_F_SELFLOOP if use_edge else None

        # 그래프 생성 (성공한 것만 배치에 포함)
        ready: List[Tuple[int, Any]] = []
        for r in inputs:
            rid, smi = r["row_id"], r["smiles"]
            g, err = build_graph(smi, use_edge, edge_f)
            if err:
                logger.warning("row_id=%d 변환 실패: %s", rid, err)
                results[rid][f"{model_name}_status"] = "FEATURIZE_FAIL"
                results[rid][f"{model_name}_error"] = err
                continue
            ready.append((rid, g))

        if not ready:
            logger.warning("배치 가능한 분자 없음 - 건너뜀")
            continue

        batched = dgl.batch([g for _, g in ready])
        logger.info("배치 구성: %d개 분자, 노드 %d, 엣지 %d",
                    len(ready), batched.num_nodes(), batched.num_edges())

        t0 = time.perf_counter()
        try:
            with torch.inference_mode():
                if use_edge:
                    out = model(batched, batched.ndata["h"], batched.edata["e"])
                else:
                    out = model(batched, batched.ndata["h"])
            elapsed = time.perf_counter() - t0
            logits = out.detach().view(-1)
            probs = torch.sigmoid(logits)
        except Exception as e:
            logger.error("배치 예측 실패: %s: %s", type(e).__name__, e)
            logger.error(traceback.format_exc())
            for rid, _ in ready:
                results[rid][f"{model_name}_status"] = "PREDICTION_FAIL"
                results[rid][f"{model_name}_error"] = f"{type(e).__name__}: {e}"
            continue

        for idx, (rid, _) in enumerate(ready):
            results[rid][f"{model_name}_status"] = "SUCCESS"
            results[rid][f"{model_name}_logits"] = round(float(logits[idx]), 6)
            results[rid][f"{model_name}_sigmoid"] = round(float(probs[idx]), 6)
            results[rid][f"{model_name}_error"] = ""
            logger.info("  row_id=%d  logits=%+.6f  sigmoid=%.6f",
                        rid, float(logits[idx]), float(probs[idx]))

        logger.info("배치 추론 시간: %.4f 초 (%.3f ms/mol)",
                    elapsed, elapsed * 1000 / len(ready))

    # CSV 저장
    fieldnames = ["row_id", "smiles"]
    for m in MODELS:
        fieldnames += [f"{m}_status", f"{m}_logits", f"{m}_sigmoid", f"{m}_error"]

    with open(OUTPUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in inputs:
            w.writerow(results[r["row_id"]])

    logger.info("")
    logger.info("결과 저장: %s (%d행)", OUTPUT_CSV.name, len(inputs))
    logger.info("=" * 64)
    logger.info("완료")
    logger.info("=" * 64)
    return 0


if __name__ == "__main__":
    sys.exit(main())
