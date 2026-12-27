"""Additional NHANES model diagnostics.

Uses the same splits and preprocessing as src/diabetes_analysis.py.
Run: python src/model_diagnostics.py --input nhanes_merged.csv
Outputs are generated locally; they are not clinical validation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay, confusion_matrix, f1_score,
    mean_absolute_error, mean_squared_error,
    precision_score, recall_score,
)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline

from diabetes_analysis import (
    CATEGORICAL, NUMERIC, SEED, load_data, preprocessing,
)


def classification_diagnostics(df: pd.DataFrame, output: Path) -> dict:
    X, y = df[NUMERIC + CATEGORICAL], df["DIQ010"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED
    )
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.25, stratify=y_train, random_state=SEED
    )
    model = Pipeline([
        ("preprocessor", preprocessing(scale_numeric=True)),
        ("model", LogisticRegression(
            class_weight="balanced", max_iter=2000, random_state=SEED
        )),
    ])
    model.fit(X_fit, y_fit)
    val_prob = model.predict_proba(X_val)[:, 1]
    thresholds = np.round(np.arange(0.1, 0.91, 0.05), 2)
    threshold_rows = []
    for threshold in thresholds:
        predicted = (val_prob >= threshold).astype(int)
        threshold_rows.append({
            "threshold": float(threshold),
            "precision": float(precision_score(y_val, predicted, zero_division=0)),
            "recall": float(recall_score(y_val, predicted, zero_division=0)),
            "f1": float(f1_score(y_val, predicted, zero_division=0)),
        })
    pd.DataFrame(threshold_rows).to_csv(
        output / "classification_validation_thresholds.csv", index=False
    )
    selected = max(threshold_rows, key=lambda row: row["f1"])["threshold"]
    final = clone(model).fit(X_train, y_train)
    predicted = (final.predict_proba(X_test)[:, 1] >= selected).astype(int)
    cm = confusion_matrix(y_test, predicted, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay(
        confusion_matrix=cm, display_labels=["No diagnosis", "Diagnosis"]
    ).plot(ax=ax, cmap="Blues", values_format="d", colorbar=False)
    ax.set_title(f"Logistic Regression Test Confusion Matrix (t={selected:.2f})")
    fig.tight_layout()
    fig.savefig(output / "fig8_confusion_matrix.png", dpi=160)
    plt.close(fig)
    return {
        "validation_selected_threshold": selected,
        "test_confusion_matrix_labels": [0, 1],
        "test_confusion_matrix": cm.tolist(),
        "test_sample_size": int(len(y_test)),
    }


def regression_diagnostics(df: pd.DataFrame, output: Path) -> dict:
    X, y = df[NUMERIC + CATEGORICAL], df["LBXGH"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED
    )
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.25, random_state=SEED
    )
    pipeline = Pipeline([
        ("preprocessor", preprocessing(scale_numeric=False)),
        ("model", GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.1, max_depth=3,
            random_state=SEED
        )),
    ])
    grid = GridSearchCV(
        pipeline,
        {
            "model__n_estimators": [100, 200],
            "model__learning_rate": [0.03, 0.1],
            "model__max_depth": [2, 3],
            "model__min_samples_leaf": [5, 10],
        },
        cv=3, scoring="neg_root_mean_squared_error", n_jobs=-1,
    )
    grid.fit(X_fit, y_fit)
    final = clone(grid.best_estimator_).fit(X_train, y_train)
    predicted = final.predict(X_test)
    actual = y_test.to_numpy()
    error = actual - predicted  # Positive residual = underprediction
    bins = [float("-inf"), 5.7, 6.5, 8.0, float("inf")]
    labels = ["<5.7", "5.7–<6.5", "6.5–<8.0", ">=8.0"]
    groups = pd.cut(actual, bins=bins, labels=labels, right=False)
    rows = []
    for label in labels:
        mask = np.asarray(groups == label)
        if not mask.any():
            continue
        rows.append({
            "actual_hba1c_group": label,
            "n": int(mask.sum()),
            "mae": float(mean_absolute_error(actual[mask], predicted[mask])),
            "rmse": float(np.sqrt(mean_squared_error(actual[mask], predicted[mask]))),
            "mean_residual_actual_minus_predicted": float(error[mask].mean()),
        })
    pd.DataFrame(rows).to_csv(
        output / "hba1c_test_error_by_actual_range.csv", index=False
    )
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar([r["actual_hba1c_group"] for r in rows], [r["mae"] for r in rows])
    ax.set(xlabel="Actual HbA1c (%) range", ylabel="Test MAE (HbA1c points)",
           title="Gradient Boosting: Test MAE by Actual HbA1c Range")
    fig.tight_layout()
    fig.savefig(output / "fig9_hba1c_error_by_range.png", dpi=160)
    plt.close(fig)
    return {
        "test_sample_size": int(len(y_test)),
        "test_overall_mae": float(mean_absolute_error(actual, predicted)),
        "test_overall_rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "best_params_selected_on_training_subset": grid.best_params_,
        "test_error_by_actual_hba1c_range": rows,
        "note": "These are descriptive test-set subgroup errors; bins use actual outcomes.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("nhanes_merged.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"Input CSV not found: {args.input}")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    class_df, reg_df = load_data(args.input)
    summary = {
        "classification": classification_diagnostics(class_df, args.output_dir),
        "regression": regression_diagnostics(reg_df, args.output_dir),
    }
    (args.output_dir / "diagnostics.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
