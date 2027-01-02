"""Validate consistency of published aggregate results without participant data."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def check(actual, expected, label):
    if not math.isclose(float(actual), float(expected), rel_tol=1e-9, abs_tol=1e-10):
        raise ValueError(f"{label}: {actual} != {expected}")


def main():
    metrics = json.loads((RES / "metrics.json").read_text(encoding="utf-8"))
    diagnostics = json.loads((RES / "diagnostics.json").read_text(encoding="utf-8"))
    mc, dc = metrics["classification"], diagnostics["classification"]
    (tn, fp), (fn, tp) = dc["test_confusion_matrix"]
    n = tn + fp + fn + tp
    check(n, dc["test_sample_size"], "classification n")
    if dc["test_confusion_matrix_labels"] != [0, 1]:
        raise ValueError("Unexpected confusion-matrix label order")
    for key, value in {"accuracy": (tn + tp) / n, "precision": tp / (tp + fp),
                       "recall": tp / (tp + fn), "f1": 2 * tp / (2 * tp + fp + fn)}.items():
        check(value, mc["test"][key], key)
    with (RES / "classification_validation_thresholds.csv").open(encoding="utf-8", newline="") as f:
        thresholds = list(csv.DictReader(f))
    best = max(thresholds, key=lambda row: float(row["f1"]))
    check(best["threshold"], mc["selected_threshold"], "validation threshold")
    check(best["threshold"], dc["validation_selected_threshold"], "diagnostic threshold")
    check(best["f1"], mc["validation_f1_at_threshold"], "validation F1")
    mr, dr = metrics["regression"], diagnostics["regression"]
    with (RES / "hba1c_test_error_by_actual_range.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    diag_rows = dr["test_error_by_actual_hba1c_range"]
    if len(rows) != len(diag_rows):
        raise ValueError("Unexpected regression group count")
    for row, diag in zip(rows, diag_rows):
        if row["actual_hba1c_group"] != diag["actual_hba1c_group"]:
            raise ValueError("Group labels differ")
        for key in ("n", "mae", "rmse", "mean_residual_actual_minus_predicted"):
            check(row[key], diag[key], f"{row['actual_hba1c_group']} {key}")
    n_reg = sum(int(row["n"]) for row in rows)
    check(n_reg, dr["test_sample_size"], "regression n")
    mae = sum(int(row["n"]) * float(row["mae"]) for row in rows) / n_reg
    rmse = math.sqrt(sum(int(row["n"]) * float(row["rmse"])**2 for row in rows) / n_reg)
    for key, value in (("mae", mae), ("rmse", rmse)):
        check(value, dr[f"test_overall_{key}"], f"diagnostic {key}")
        check(value, mr["test"][key], f"metrics {key}")
    print("PASS: confusion matrix, validation threshold, subgroup counts and weighted errors agree.")


if __name__ == "__main__":
    main()
