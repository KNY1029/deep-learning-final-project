import os
import sys
import time
import torch
import dgl
import pandas as pd
import numpy as np
from dgllife.model import load_pretrained
from dgllife.utils import smiles_to_bigraph, CanonicalAtomFeaturizer, CanonicalBondFeaturizer

sys.stdout.reconfigure(encoding="utf-8")
os.environ["DGL_REPO"] = "https://dgl-data.s3-us-west-2.amazonaws.com/"

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
IN_CSV = os.path.join(EXP_DIR, "step3_scaffold_representatives.csv")
OUT_CSV = os.path.join(EXP_DIR, "step4_tox21_gnn_scores.csv")

CONTROLS = [
    ("PIOGLITAZONE_CTRL", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1", True),
    ("ROSIGLITAZONE_CTRL", "CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1", True),
]
PPARG_IDX = 6  # Tox21 NR-PPAR-gamma
MODELS = ["GCN_canonical_Tox21", "GAT_canonical_Tox21", "AttentiveFP_canonical_Tox21"]
BATCH_SIZE = 128

def main():
    t0 = time.time()
    df_in = pd.read_csv(IN_CSV)
    rows = list(CONTROLS) + [(r.chembl_id, r.SMILES, False) for r in df_in.itertuples(index=False)]
    print(f"Total molecules to score with Tox21 GNNs: {len(rows)} (2 controls + {len(df_in)} candidates)")

    atom_f = CanonicalAtomFeaturizer()
    bond_f = CanonicalBondFeaturizer(self_loop=True)

    out_records = [
        {"chembl_id": cid, "SMILES": smi, "is_control": is_ctrl}
        for cid, smi, is_ctrl in rows
    ]

    for mname in MODELS:
        short = mname.split("_")[0]
        print(f"Running {mname}...")
        model = load_pretrained(mname)
        model.eval()
        is_afp = "AttentiveFP" in mname

        graphs = []
        valid_indices = []
        for idx, (cid, smi, _) in enumerate(rows):
            try:
                if is_afp:
                    g = smiles_to_bigraph(str(smi), add_self_loop=True, node_featurizer=atom_f, edge_featurizer=bond_f)
                else:
                    g = smiles_to_bigraph(str(smi), add_self_loop=True, node_featurizer=atom_f)
                if g is None or g.num_nodes() == 0:
                    raise ValueError("Empty graph")
                graphs.append(g)
                valid_indices.append(idx)
                out_records[idx][f"{short}_status"] = "ok"
                out_records[idx][f"{short}_error"] = ""
            except Exception as e:
                out_records[idx][f"{short}_status"] = "failed"
                out_records[idx][f"{short}_error"] = str(e)
                out_records[idx][f"{short}_pparg_logit"] = np.nan
                out_records[idx][f"{short}_pparg_prob"] = np.nan

        with torch.inference_mode():
            for start in range(0, len(graphs), BATCH_SIZE):
                end = min(start + BATCH_SIZE, len(graphs))
                bg = dgl.batch(graphs[start:end])
                if is_afp:
                    logits = model(bg, bg.ndata["h"], bg.edata["e"])
                else:
                    logits = model(bg, bg.ndata["h"])
                pparg_logits = logits[:, PPARG_IDX].cpu().numpy()
                pparg_probs = torch.sigmoid(logits[:, PPARG_IDX]).cpu().numpy()
                for local_i, global_idx in enumerate(valid_indices[start:end]):
                    out_records[global_idx][f"{short}_pparg_logit"] = float(pparg_logits[local_i])
                    out_records[global_idx][f"{short}_pparg_prob"] = float(pparg_probs[local_i])

    out_df = pd.DataFrame(out_records)
    # Compute candidate-only percentile ranks for each model (controls excluded from rank denominator)
    cand_mask = ~out_df["is_control"]
    for short in ["GCN", "GAT", "AttentiveFP"]:
        out_df[f"{short}_pct_rank"] = np.nan
        out_df.loc[cand_mask, f"{short}_pct_rank"] = out_df.loc[cand_mask, f"{short}_pparg_prob"].rank(pct=True)

    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"Saved {OUT_CSV} ({len(out_df)} rows) in {time.time() - t0:.1f}s")
    print("\nControls preview:")
    print(out_df.loc[out_df["is_control"], ["chembl_id", "GCN_pparg_prob", "GAT_pparg_prob", "AttentiveFP_pparg_prob"]].to_string(index=False))

if __name__ == "__main__":
    main()
