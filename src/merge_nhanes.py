"""Merge NHANES 2021–2023 XPT modules on SEQN.

Place the 12 original XPT files in the project's raw/ directory.
Outputs: nhanes_merged.csv and merge_summary.csv.
Adapted from the author's original merge_nhanes.py.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "raw"
FILES = [
    "DEMO_L", "BMX_L", "BPXO_L", "GHB_L", "HDL_L", "TCHOL_L",
    "DIQ_L", "BPQ_L", "SMQ_L", "ALQ_L", "PAQ_L", "SLQ_L",
]


def read_xpt(name):
    df = pd.read_sas(RAW / f"{name}.xpt", format="xport", encoding="utf-8")
    df["SEQN"] = df["SEQN"].astype("int64")
    if df["SEQN"].duplicated().any():
        raise ValueError(f"{name}: duplicate SEQN")
    return df


def main():
    merged = read_xpt("DEMO_L")
    summary = [{
        "file": "DEMO_L", "rows": len(merged),
        "columns": merged.shape[1] - 1, "matched_in_DEMO": len(merged),
    }]
    for name in FILES[1:]:
        df = read_xpt(name)
        overlap = [c for c in df.columns if c != "SEQN" and c in merged.columns]
        if overlap:
            df = df.rename(columns={c: f"{c}_{name}" for c in overlap})
        matched = df["SEQN"].isin(merged["SEQN"]).sum()
        merged = merged.merge(df, on="SEQN", how="left", validate="one_to_one")
        summary.append({
            "file": name, "rows": len(df),
            "columns": df.shape[1] - 1,
            "matched_in_DEMO": int(matched),
            "renamed_overlap": ", ".join(overlap),
        })
    merged.to_csv(BASE / "nhanes_merged.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(summary).to_csv(
        BASE / "merge_summary.csv", index=False, encoding="utf-8-sig"
    )
    print(pd.DataFrame(summary).to_string(index=False))
    print(f"\nMerged: {merged.shape[0]} rows x {merged.shape[1]} columns")


if __name__ == "__main__":
    main()
