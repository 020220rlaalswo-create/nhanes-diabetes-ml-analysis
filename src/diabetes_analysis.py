"""NHANES diabetes classification and HbA1c regression.

Portfolio adaptation of the author's own analysis from a team course project.
Input: locally prepared nhanes_merged.csv (not distributed in this repository).
This script has not yet been executed against the original dataset.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, f1_score, mean_absolute_error, mean_squared_error,
    precision_score, r2_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

NUMERIC = [
    "RIDAGEYR", "BMXBMI", "BMXWAIST", "BPXOSY1", "BPXODI1",
    "LBXTC", "LBDHDD", "INDFMPIR", "SLD012",
]
CATEGORICAL = ["RIAGENDR", "SMQ020"]
REQUIRED = ["SEQN", "RIDSTATR", "DIQ010", "LBXGH", *NUMERIC, *CATEGORICAL]
SEED = 42


def load_data(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(path)
    missing = sorted(set(REQUIRED) - set(df.columns))
    if missing:
        raise ValueError(f"Missing required NHANES columns: {missing}")
    if df["SEQN"].duplicated().any():
        raise ValueError("Duplicate SEQN participant identifiers found.")

    selected = df.loc[
        (df["RIDAGEYR"] >= 20) & (df["RIDSTATR"] == 2),
        REQUIRED,
    ].copy()
    selected["RIAGENDR"] = selected["RIAGENDR"].map({1: 0, 2: 1})
    selected["SMQ020"] = selected["SMQ020"].map({1: 1, 2: 0})

    classification = selected.loc[selected["DIQ010"].isin([1, 2])].copy()
    classification["DIQ010"] = classification["DIQ010"].map({1: 1, 2: 0})
    regression = selected.dropna(subset=["LBXGH"]).copy()
    return classification, regression


def preprocessing(scale_numeric: bool) -> ColumnTransformer:
    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(numeric_steps), NUMERIC),
        ("cat", SimpleImputer(strategy="most_frequent"), CATEGORICAL),
    ])


def classification_analysis(df: pd.DataFrame) -> dict:
    X = df[NUMERIC + CATEGORICAL]
    y = df["DIQ010"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED
    )
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.25, stratify=y_train, random_state=SEED
    )

    comparison = {}
    for label, class_weight in [("default", None), ("balanced", "balanced")]:
        model = Pipeline([
            ("preprocessor", preprocessing(scale_numeric=True)),
            ("model", LogisticRegression(
                class_weight=class_weight, max_iter=2000, random_state=SEED
            )),
        ])
        model.fit(X_fit, y_fit)
        pred = model.predict(X_val)
        comparison[label] = {
            "accuracy": accuracy_score(y_val, pred),
            "precision": precision_score(y_val, pred, zero_division=0),
            "recall": recall_score(y_val, pred, zero_division=0),
            "f1": f1_score(y_val, pred, zero_division=0),
            "roc_auc": roc_auc_score(y_val, model.predict_proba(X_val)[:, 1]),
        }
        if label == "balanced":
            balanced_model = model

    val_prob = balanced_model.predict_proba(X_val)[:, 1]
    thresholds = np.round(np.arange(0.1, 0.91, 0.05), 2)
    threshold_scores = [
        f1_score(y_val, (val_prob >= t).astype(int), zero_division=0)
        for t in thresholds
    ]
    best_threshold = float(thresholds[int(np.argmax(threshold_scores))])

    final = clone(balanced_model)
    final.fit(X_train, y_train)
    test_prob = final.predict_proba(X_test)[:, 1]
    test_pred = (test_prob >= best_threshold).astype(int)
    return {
        "sample_size": len(df),
        "validation_comparison": comparison,
        "selected_threshold": best_threshold,
        "validation_f1_at_threshold": float(max(threshold_scores)),
        "test": {
            "accuracy": accuracy_score(y_test, test_pred),
            "precision": precision_score(y_test, test_pred, zero_division=0),
            "recall": recall_score(y_test, test_pred, zero_division=0),
            "f1": f1_score(y_test, test_pred, zero_division=0),
            "roc_auc": roc_auc_score(y_test, test_prob),
        },
    }


def regression_analysis(df: pd.DataFrame) -> dict:
    X = df[NUMERIC + CATEGORICAL]
    y = df["LBXGH"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED
    )
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.25, random_state=SEED
    )
    baseline = DummyRegressor(strategy="mean")
    baseline.fit(X_fit, y_fit)
    baseline_rmse = float(np.sqrt(mean_squared_error(
        y_val, baseline.predict(X_val)
    )))

    pipeline = Pipeline([
        ("preprocessor", preprocessing(scale_numeric=False)),
        ("model", GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=SEED
        )),
    ])
    pipeline.fit(X_fit, y_fit)
    initial_pred = pipeline.predict(X_val)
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
    tuned_pred = grid.best_estimator_.predict(X_val)

    final = clone(grid.best_estimator_)
    final.fit(X_train, y_train)
    test_pred = final.predict(X_test)
    test_baseline = DummyRegressor(strategy="mean")
    test_baseline.fit(X_train, y_train)
    return {
        "sample_size": len(df),
        "validation_baseline_rmse": baseline_rmse,
        "validation_initial_rmse": float(np.sqrt(mean_squared_error(
            y_val, initial_pred
        ))),
        "validation_tuned_rmse": float(np.sqrt(mean_squared_error(
            y_val, tuned_pred
        ))),
        "best_params": grid.best_params_,
        "cv_rmse": float(-grid.best_score_),
        "test": {
            "mae": mean_absolute_error(y_test, test_pred),
            "rmse": float(np.sqrt(mean_squared_error(y_test, test_pred))),
            "r2": r2_score(y_test, test_pred),
            "baseline_rmse": float(np.sqrt(mean_squared_error(
                y_test, test_baseline.predict(X_test)
            ))),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("nhanes_merged.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/metrics.json"))
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"Input CSV not found: {args.input}")
    class_df, reg_df = load_data(args.input)
    results = {
        "classification": classification_analysis(class_df),
        "regression": regression_analysis(reg_df),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(results, ensure_ascii=False, indent=2, default=float),
        encoding="utf-8",
    )
    print(json.dumps(results, ensure_ascii=False, indent=2, default=float))


if __name__ == "__main__":
    main()
