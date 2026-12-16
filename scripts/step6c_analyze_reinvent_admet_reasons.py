import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

EXP_DIR = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project\experiment"
IN_CSV = os.path.join(EXP_DIR, "step6_reinvent_validated_top10.csv")
OUT_EVAL = os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv")
OUT_SUM = os.path.join(EXP_DIR, "step6_reinvent_failure_summary.csv")

RULES = [
    ("HIA_Hou", ">=", 0.9),
    ("Bioavailability_Ma", ">=", 0.7),
    ("Solubility_AqSolDB", ">=", -4.0),
    ("DILI", "<=", 0.2),
    ("hERG", "<=", 0.2),
    ("AMES", "<=", 0.2),
    ("ClinTox", "<=", 0.2),
]

def main():
    df = pd.read_csv(IN_CSV)
    fail_counts = {col: 0 for col, _, _ in RULES}
    reasons_list = []

    for _, r in df.iterrows():
        reasons = []
        for col, op, thr in RULES:
            val = float(r[col])
            ok = (val >= thr) if op == ">=" else (val <= thr)
            if not ok:
                fail_counts[col] += 1
                reasons.append(f"{col}({val:.3f} fails {op}{thr})")
        reasons_list.append("; ".join(reasons) if reasons else "PASS_ALL_7")

    df["admet_fail_count"] = [0 if x == "PASS_ALL_7" else len(x.split("; ")) for x in reasons_list]
    df["admet_fail_reasons"] = reasons_list
    df.to_csv(OUT_EVAL, index=False, encoding="utf-8-sig")

    sum_df = pd.DataFrame([
        {"endpoint": col, "rule": f"{op} {thr}", "failed_count_out_of_10": fail_counts[col]}
        for col, op, thr in RULES
    ]).sort_values("failed_count_out_of_10", ascending=False)
    sum_df.to_csv(OUT_SUM, index=False, encoding="utf-8-sig")

    print("=== REINVENT4 Top 10 ADMET Failure Summary ===")
    print(sum_df.to_string(index=False))
    print("\n=== Per-Molecule Failure Reasons ===")
    print(df[["gen_id", "gnina_affinity_kcal", "gnina_cnn_pose_score", "admet_fail_count", "admet_fail_reasons"]].to_string(index=False))

if __name__ == "__main__":
    main()
