# NHANES 데이터 기반 당뇨병 관련 예측 분석

> **데이터마이닝 팀 프로젝트 | 개인 기여 부분 정리**

미국 국민건강영양조사(NHANES) 2021–2023 데이터를 활용하여 **당뇨병 진단 경험 분류**와 **당화혈색소(HbA1c) 수치 예측**을 수행한 프로젝트입니다. 본 저장소는 팀 프로젝트의 전체 연구 배경을 간략히 소개하되, **제가 담당한 로지스틱 회귀와 Gradient Boosting 분석**을 중심으로 정리했습니다.

## 1. 프로젝트 개요

- **데이터:** NHANES 2021–2023 공개 조사 데이터
- **분석 목적:** 건강검진·설문 변수로 당뇨병 진단 경험을 분류하고 HbA1c를 예측
- **분석 도구:** Python, pandas, NumPy, scikit-learn, Matplotlib, seaborn
- **프로젝트 형태:** 대학 데이터마이닝 수업 팀 프로젝트

이 프로젝트의 예측 결과는 의학적 진단이나 인과관계 입증을 의미하지 않습니다.

## 2. 본인 담당 분석

| 분석 과제 | 사용 모델 | 주요 작업 |
| --- | --- | --- |
| 당뇨병 진단 경험 분류 | 로지스틱 회귀 | 결측치 처리, 클래스 가중치 비교, 분류 임계값 조정, 성능 평가 |
| HbA1c 수치 예측 | Gradient Boosting 회귀 | 기초 모델 비교, 하이퍼파라미터 탐색, 성능 평가 및 변수 중요도 분석 |

팀의 다른 분석 결과를 본인의 단독 작업으로 표시하지 않습니다. 전체 팀 보고서는 공동 작성물로서 공개 동의 확인 후 별도로 판단할 예정입니다.

## 3. 데이터 준비 및 전처리

원본 XPT 파일 12개를 참여자 식별 변수 `SEQN`을 기준으로 병합했습니다. `DEMO_L`을 기준으로 나머지 자료를 왼쪽 결합하며, 중복 식별자와 변수명 충돌을 점검합니다.

- **병합 데이터:** 11,933행, 109개 변수(제공된 병합 파일 기준)
- **분류 분석 대상:** 5,843명
- **회귀 분석 대상:** 5,767명
- **대상 선정:** 만 20세 이상, 건강검진 참여 여부 등 분석 조건 적용
- **결측치 처리:** 수치형 변수 중앙값, 범주형 변수 최빈값 대체
- **평가 방식:** 학습·검증·테스트 데이터를 구분하여 모델 비교 및 평가

원본 XPT와 병합 CSV는 저장소에 포함하지 않습니다. 데이터 출처와 공개 범위를 점검하고, 재현에 필요한 코드를 우선 제공합니다.

## 4. 재실행 검증 결과

원본 병합 CSV를 이용해 로컬 환경에서 `src/diabetes_analysis.py`를 실행하고, 다음 결과를 확인했습니다. 테스트 집합은 모델 및 임계값 선택에 사용하지 않습니다.

| 분석 | 테스트 지표 | 재실행 결과 |
| --- | --- | ---: |
| 로지스틱 회귀 분류 | Accuracy | 0.7879 |
| 로지스틱 회귀 분류 | Precision | 0.3532 |
| 로지스틱 회귀 분류 | Recall | 0.5115 |
| 로지스틱 회귀 분류 | F1-score | 0.4178 |
| 로지스틱 회귀 분류 | ROC-AUC | 0.8034 |
| Gradient Boosting 회귀 | MAE (HbA1c %p) | 0.5440 |
| Gradient Boosting 회귀 | RMSE (HbA1c %p) | 0.9923 |
| Gradient Boosting 회귀 | R² | 0.1501 |
| 평균 예측 기준선 | 테스트 RMSE (HbA1c %p) | 1.0764 |

- **분류:** 검증 집합에서 클래스 가중치를 비교하고 F1-score가 가장 높은 임계값 **0.65**를 선택했습니다. 해당 검증 F1은 **0.4629**이며, 테스트 F1은 **0.4178**입니다.
- **회귀:** 하이퍼파라미터 탐색 후 검증 RMSE는 **1.0396**이었으며, 최종 모델의 테스트 RMSE는 **0.9923**입니다.
- **해석:** 회귀 모델은 평균 예측 기준선보다 RMSE가 낮지만, 테스트 R²가 **0.1501**로 설명력에 한계가 있습니다.

위 수치는 로컬 실행 결과이며, 저장소의 [`results/metrics.json`](results/metrics.json)에서도 확인할 수 있습니다.

## 5. 저장소 구성

```text
nhanes-diabetes-ml-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── NHANES_Diabetes_Portfolio.ipynb  # 분석 흐름 설명 Notebook (재실행 미검증)
├── figures/               # 기존 프로젝트 시각화 PNG 7개
├── results/               # 재실행 지표·진단 CSV/JSON 및 추가 그래프 2개
└── src/
    ├── merge_nhanes.py       # 원본 XPT 자료 병합
    ├── diabetes_analysis.py  # 분류·회귀 분석
    └── model_diagnostics.py  # 혼동행렬·구간별 예측 오차 진단
```

기존 보고서에서 작성한 시각화 7개는 `figures/` 폴더에 업로드했습니다. 이 이미지는 **기존 프로젝트의 시각화**이며, 아래 로컬 재실행 지표와 동일한 실행에서 생성된 그래프라고 단정하지 않습니다. 추가 진단 그래프는 `src/model_diagnostics.py`로 생성할 수 있습니다.

Notebook: [`NHANES_Diabetes_Portfolio.ipynb`](NHANES_Diabetes_Portfolio.ipynb)는 기존 조별과제 코드를 바탕으로 분석 목적·단계별 설명·결과 요약을 보강한 포트폴리오용 문서입니다. **Notebook 전체를 새 환경에서 순차 실행하여 검증한 상태는 아닙니다.** 검증된 최신 지표는 `src/diabetes_analysis.py` 및 `results/metrics.json`을 기준으로 확인하세요.

## 6. 실행 방법

Python 환경에서 아래 명령어를 실행합니다.

**① 라이브러리 설치**

```bash
python -m pip install -r requirements.txt
```

**② 원본 데이터 병합**

12개 XPT 파일을 저장소의 `raw/` 폴더에 넣은 후 실행합니다.

```bash
python src/merge_nhanes.py
```

`nhanes_merged.csv`와 `merge_summary.csv`가 생성됩니다.

**③ 모델 분석**

```bash
python src/diabetes_analysis.py --input nhanes_merged.csv --output results/metrics.json
```

실행 결과는 `results/metrics.json`에 저장됩니다. 로컬 환경에서 병합 CSV를 사용한 실행 및 지표 확인을 완료했습니다. 단, 원본 XPT 파일 12개에서 병합을 처음부터 다시 수행하는 전 과정의 재현성은 별도 확인이 필요합니다.

## 7. 시각화와 진단 해석

기존 프로젝트에서 작성한 시각화 7종:

| 그래프 | 확인할 내용 |
| --- | --- |
| Diabetes Diagnosis Distribution | 진단 경험 여부의 클래스 불균형 |
| Distribution of HbA1c | 오른쪽으로 긴 꼬리와 고HbA1c 관측치 |
| Precision, Recall and F1 by Threshold | 임계값에 따른 정밀도·재현율 상충 관계 |
| Logistic Regression Odds Ratios | 전처리·척도에 의존하는 오즈비 (인과 효과 아님) |
| Gradient Boosting Feature Importance | 모델 내 상대적 변수 중요도 (인과 효과 아님) |
| Gradient Boosting: Actual vs Predicted | 높은 HbA1c에서 예측값이 낮은 구간에 집중 |
| Gradient Boosting Residual Plot | 실제값 − 예측값이 큰 양수가 되는 고HbA1c 사례 |


### 기존 프로젝트 시각화 (7종)

**Figure 1. Diabetes Diagnosis Distribution**

![Diabetes Diagnosis Distribution](figures/Figure_1_diabetes_class_distribution.png)

**Figure 2. Distribution of HbA1c**

![Distribution of HbA1c](figures/Figure_2_hba1c_distribution.png)

**Figure 3. Precision, Recall and F1 by Threshold**

![Precision, Recall and F1 by Threshold](figures/Figure_3_threshold_precision_recall_f1.png)

**Figure 4. Logistic Regression Odds Ratios**

![Logistic Regression Odds Ratios](figures/Figure_4_logistic_odds_ratio.png)

**Figure 5. Gradient Boosting Feature Importance**

![Gradient Boosting Feature Importance](figures/Figure_5_gradient_boosting_feature_importance.png)

**Figure 6. Gradient Boosting: Actual vs Predicted**

![Gradient Boosting: Actual vs Predicted](figures/Figure_6_gradient_boosting_actual_vs_predicted.png)

**Figure 7. Gradient Boosting Residual Plot**

![Gradient Boosting Residual Plot](figures/Figure_7_gradient_boosting_residuals.png)

**주요 관찰:** 실제 HbA1c가 높은 관측치에서 Gradient Boosting의 예측값이 상대적으로 낮게 나타납니다. 별도 로컬 추가 진단에서 **실제 HbA1c ≥ 8.0%인 테스트 표본 50명 모두 과소예측**되었습니다.

| 고HbA1c 테스트 표본 진단 | 결과 |
| --- | ---: |
| 표본 수 | 50명 |
| 실제 HbA1c 평균 | 9.814% |
| 예측 HbA1c 평균 | 6.170% |
| 평균 과소예측 크기 | 3.644%p |
| 과소예측 건수 | 50 / 50 |
| 실제 HbA1c 최댓값 (전체 테스트) | 14.100% |
| 예측 HbA1c 최댓값 (전체 테스트) | 7.061% |

학습 데이터에서 HbA1c ≥ 8.0%인 관측치는 **209 / 4,613명(4.53%)**이었습니다. 이러한 희소성이 과소예측에 기여했을 가능성이 있으나, 단일 원인으로 확정할 수는 없습니다. 높은 HbA1c 구간의 성능은 전체 평균 오차보다 현저히 나쁘므로, 이 모델을 임상적 판단에 활용해서는 안 됩니다.

이 수치는 추가 진단 실행 결과이며, [`results/diagnostics.json`](results/diagnostics.json)과 [`results/hba1c_test_error_by_actual_range.csv`](results/hba1c_test_error_by_actual_range.csv)에서 확인할 수 있습니다. 추가 진단 스크립트 `src/model_diagnostics.py`와 산출물도 저장소에 업로드했습니다.

**추가 진단 실행:**

```bash
python src/model_diagnostics.py --input nhanes_merged.csv --output-dir results
```

실행 시 `results/diagnostics.json`, `results/classification_validation_thresholds.csv`, `results/hba1c_test_error_by_actual_range.csv`, `results/fig8_confusion_matrix.png`, `results/fig9_hba1c_error_by_range.png`가 생성됩니다. 이 파일들은 저장소에도 등록되어 있습니다.

**Figure 8. Logistic Regression Test Confusion Matrix**

![Logistic Regression Test Confusion Matrix](results/fig8_confusion_matrix.png)

**Figure 9. Gradient Boosting Test MAE by Actual HbA1c Range**

![Gradient Boosting Test MAE by Actual HbA1c Range](results/fig9_hba1c_error_by_range.png)

- 분류 임계값은 **검증 데이터의 F1-score**를 기준으로 선택하고, 테스트 데이터에는 최종 선택값만 적용합니다.
- 혼동행렬은 테스트 데이터에서 계산합니다.
- 회귀 모델의 구간별 오차는 **실제 HbA1c 값**을 기준으로 나눈 테스트 집합의 기술적 진단이며, 별도의 임상적 유효성 검증은 아닙니다.
- 로지스틱 회귀의 오즈비는 표준화 여부·변수 인코딩에 따라 해석해야 합니다.

## 8. 분석의 한계 및 개선 계획

- 당뇨병 진단 경험은 설문 응답을 이용하므로 실제 임상 진단과 차이가 있을 수 있습니다.
- HbA1c 회귀 모델의 설명력이 제한적입니다.
- 표본 설계 및 조사 가중치 반영 여부를 추가 검토할 필요가 있습니다.
- 기존 Notebook의 7개 그래프는 업로드했으나, 로컬 재실행 결과와 이미지 생성 환경·데이터 분할의 일치 여부는 별도 검증이 필요합니다.
- 분류·회귀 모델의 로컬 재실행 결과와 산출물 JSON/CSV 및 추가 진단 이미지는 저장소에 게시했습니다. 다만 원본 XPT부터의 전 과정 재현성은 별도 확인이 필요합니다.
- HbA1c ≥ 8.0% 표본은 학습 데이터에서 드물며, 고혈당 구간의 심한 과소예측이 확인되었습니다. 표본 희소성 외에 입력 변수의 예측력 및 모델 구조의 영향도 검토할 필요가 있습니다.
- 조사 설계, 외부 데이터 검증, 시기별 일반화 성능, 전 과정 실행 환경 고정은 추가 과제입니다.

## 9. 진행 현황

- [x] 저장소 생성 및 프로젝트 개요 정리
- [x] 데이터 병합 코드 정리
- [x] 분류·회귀 분석 코드 정리
- [x] 라이브러리 목록 작성
- [x] 병합 CSV 기반 로컬 모델 재실행 및 지표 확인
- [x] 기존 시각화 7종 검토 및 해석 정리
- [x] 혼동행렬·구간별 오차 진단 코드 추가
- [x] 고HbA1c 과소예측 추가 로컬 진단 및 결과 확인
- [x] 로컬 분석 산출물 및 추가 진단 이미지 업로드
- [ ] 원본 XPT부터의 전체 재현성 확인
- [x] 기존 시각화 이미지 7종 업로드 및 README 삽입
- [x] 포트폴리오용 Notebook 정리 및 업로드 (전체 재실행 검증은 별도 과제)
- [ ] 팀 보고서 공개 가능 범위 확인

---

**데이터 출처:** 미국 질병통제예방센터(CDC), National Health and Nutrition Examination Survey (NHANES), 2021–2023.
