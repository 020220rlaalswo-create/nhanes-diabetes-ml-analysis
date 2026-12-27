# NHANES Diabetes Analysis: Logistic Regression & Gradient Boosting

A data mining course project using NHANES 2021–2023 data to explore diabetes-related outcomes.

> **Project context:** This work originated from a team course project. This repository focuses on my own contributions: logistic regression analysis for self-reported diabetes diagnosis history and gradient boosting regression for HbA1c.

## Objectives

1. Explore and preprocess NHANES survey and examination data.
2. Build a logistic regression classifier for diabetes diagnosis history.
3. Build a gradient boosting regressor for HbA1c.
4. Evaluate model performance, interpret results, and discuss limitations.

## Reported results

The following metrics are taken from the original project report and have **not yet been independently reproduced** in this repository.

| Task | Model | Reported metric |
| --- | --- | --- |
| Classification | Logistic Regression | Test ROC-AUC: 0.8034 |
| Classification | Logistic Regression | Test F1-score: 0.4178 |
| Regression | Gradient Boosting Regressor | Validation RMSE: 1.0559 |
| Regression | Gradient Boosting Regressor | Validation R²: 0.0834 |

## Repository status

This repository is being prepared for portfolio presentation. The analysis notebook, reproducible scripts, dependency list, and report will be added after checking their contents and data requirements.

## Data and reproducibility

- **Source:** National Health and Nutrition Examination Survey (NHANES), 2021–2023.
- The original Colab-based code expects a local file named `nhanes_merged.csv`.
- Raw or merged data are **not** included here until their provenance, redistribution terms, and any sensitive fields are reviewed.
- The project reports observational/predictive analyses, not causal or clinical conclusions.

## Scope and attribution

This was a **team course project**. The analyses presented here are the repository owner's own work; other team members' contributions are not represented as the owner's work.

## Next steps

- [ ] Review and clean the Python script and notebook
- [ ] Document data preparation and input schema
- [ ] Pin dependencies and test a fresh run
- [ ] Add figures and an approved report extract
- [ ] Verify that published metrics match generated outputs
