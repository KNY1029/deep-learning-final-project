import os
import sys
import subprocess
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
IN_CSV = os.path.join(EXP_DIR, "step6_reinvent_admet_passed_docked.csv")
OUT_CSV = os.path.join(EXP_DIR, "step6_reinvent_full_pipeline_top10.csv")

GNN_CODE = r"""
import os, torch, dgl, pandas as pd
from dgllife.model import load_pretrained
from dgllife.utils import smiles_to_bigraph, CanonicalAtomFeaturizer, CanonicalBondFeaturizer
os.environ["DGL_REPO"] = "https://dgl-data.s3-us-west-2.amazonaws.com/"
df = pd.read_csv(r"__IN__")
af, bf = CanonicalAtomFeaturizer(), CanonicalBondFeaturizer(self_loop=True)
for mname in ["GCN_canonical_Tox21", "GAT_canonical_Tox21", "AttentiveFP_canonical_Tox21"]:
    short = mname.split("_")[0]
    m = load_pretrained(mname); m.eval()
    is_afp = "AttentiveFP" in mname
    gs = [smiles_to_bigraph(s, add_self_loop=True, node_featurizer=af, edge_featurizer=(bf if is_afp else None)) for s in df["SMILES"]]
    bg = dgl.batch(gs)
    with torch.inference_mode():
        logits = m(bg, bg.ndata["h"], bg.edata["e"]) if is_afp else m(bg, bg.ndata["h"])
        probs = torch.sigmoid(logits[:, 6]).cpu().numpy()
    df[f"{short}_pparg_prob"] = [round(float(x), 5) for x in probs]
df.to_csv(r"__OUT__", index=False, encoding="utf-8-sig")
"""

MF_CODE = r"""
import torch, pandas as pd, numpy as np
from transformers import AutoModel, AutoTokenizer
df = pd.read_csv(r"__OUT__")
MODEL_ID = "ibm-research/MoLFormer-XL-both-10pct"
tok = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
mod = AutoModel.from_pretrained(MODEL_ID, deterministic_eval=True, trust_remote_code=True)
mod.eval()
ctrls = ["CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1", "CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1"]
smis = ctrls + df["SMILES"].tolist()
inp = tok(smis, padding=True, truncation=True, max_length=202, return_tensors="pt")
with torch.inference_mode():
    emb = mod(**inp).pooler_output.cpu().numpy()
emb = emb / np.clip(np.linalg.norm(emb, axis=1, keepdims=True), 1e-12, None)
sim_max = np.maximum(emb[2:] @ emb[0], emb[2:] @ emb[1])
df["molformer_cos_max_ctrl"] = [round(float(x), 4) for x in sim_max]
df.to_csv(r"__OUT__", index=False, encoding="utf-8-sig")
"""

def main():
    tmp_gnn = os.path.join(EXP_DIR, "_tmp_reinv_gnn.py")
    tmp_mf = os.path.join(EXP_DIR, "_tmp_reinv_mf.py")
    with open(tmp_gnn, "w", encoding="utf-8") as f:
        f.write(GNN_CODE.replace("__IN__", IN_CSV).replace("__OUT__", OUT_CSV))
    with open(tmp_mf, "w", encoding="utf-8") as f:
        f.write(MF_CODE.replace("__OUT__", OUT_CSV))

    subprocess.run([r"C:\Users\DS\miniforge3\envs\dgl-bace\python.exe", tmp_gnn], check=True)
    subprocess.run([r"C:\Users\DS\miniforge3\envs\reinvent4\python.exe", tmp_mf], check=True)
    os.remove(tmp_gnn)
    os.remove(tmp_mf)

    df = pd.read_csv(OUT_CSV).sort_values("gnina_affinity_kcal", ascending=True)
    cols = ["gen_id", "parent_chembl_id", "GCN_pparg_prob", "GAT_pparg_prob", "AttentiveFP_pparg_prob", "molformer_cos_max_ctrl", "gnina_affinity_kcal", "gnina_cnn_pose_score"]
    print("=== REINVENT4 FULL PIPELINE CIRCULAR VALIDATION (TOP 10) ===")
    print(df[cols].to_string(index=False))

if __name__ == "__main__":
    main()
