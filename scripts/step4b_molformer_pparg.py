import os
import sys
import time
import torch
import pandas as pd
import numpy as np
from transformers import AutoModel, AutoTokenizer

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
IN_CSV = os.path.join(EXP_DIR, "step3_scaffold_representatives.csv")
OUT_CSV = os.path.join(EXP_DIR, "step4_molformer_scores.csv")

MODEL_ID = "ibm-research/MoLFormer-XL-both-10pct"
CONTROLS = [
    ("PIOGLITAZONE_CTRL", "CCc1ccc(CCOc2ccc(CC3SC(=O)NC3=O)cc2)nc1", True),
    ("ROSIGLITAZONE_CTRL", "CN(CCOc1ccc(CC2SC(=O)NC2=O)cc1)c1ccccn1", True),
]
BATCH_SIZE = 64

def main():
    t0 = time.time()
    df_in = pd.read_csv(IN_CSV)
    rows = list(CONTROLS) + [(r.chembl_id, r.SMILES, False) for r in df_in.itertuples(index=False)]
    smiles_list = [str(s) for _, s, _ in rows]
    print(f"Loading {MODEL_ID} for {len(rows)} molecules...")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    model = AutoModel.from_pretrained(MODEL_ID, deterministic_eval=True, trust_remote_code=True)
    model.eval()

    all_embs = []
    with torch.inference_mode():
        for start in range(0, len(smiles_list), BATCH_SIZE):
            end = min(start + BATCH_SIZE, len(smiles_list))
            batch_smi = smiles_list[start:end]
            inputs = tokenizer(batch_smi, padding=True, truncation=True, max_length=202, return_tensors="pt")
            outputs = model(**inputs)
            all_embs.append(outputs.pooler_output.cpu().numpy())
            if (end % 256 == 0) or (end == len(smiles_list)):
                print(f"  Embedded {end}/{len(smiles_list)} ({time.time() - t0:.1f}s)")

    embs = np.vstack(all_embs)
    norms = np.linalg.norm(embs, axis=1, keepdims=True)
    embs_norm = embs / np.clip(norms, 1e-12, None)

    sim_pio = embs_norm @ embs_norm[0]
    sim_rosi = embs_norm @ embs_norm[1]
    sim_max = np.maximum(sim_pio, sim_rosi)

    out_df = pd.DataFrame({
        "chembl_id": [r[0] for r in rows],
        "SMILES": smiles_list,
        "is_control": [r[2] for r in rows],
        "molformer_status": "ok",
        "molformer_cos_pioglitazone": np.round(sim_pio, 6),
        "molformer_cos_rosiglitazone": np.round(sim_rosi, 6),
        "molformer_cos_max_ctrl": np.round(sim_max, 6),
    })

    cand_mask = ~out_df["is_control"]
    out_df["molformer_pct_rank"] = np.nan
    out_df.loc[cand_mask, "molformer_pct_rank"] = out_df.loc[cand_mask, "molformer_cos_max_ctrl"].rank(pct=True)

    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"Saved {OUT_CSV} ({len(out_df)} rows) in {time.time() - t0:.1f}s")
    print("\nTop 5 candidates by MoLFormer-XL similarity:")
    print(out_df.loc[cand_mask].sort_values("molformer_cos_max_ctrl", ascending=False).head(5)[
        ["chembl_id", "molformer_cos_pioglitazone", "molformer_cos_rosiglitazone", "molformer_cos_max_ctrl"]
    ].to_string(index=False))

if __name__ == "__main__":
    main()
