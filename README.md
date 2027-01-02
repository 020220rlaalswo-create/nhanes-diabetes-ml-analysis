# NHANES 데이터 기반 당뇨병 관련 예측 분석

> **데이터마이닝 팀 프로젝트 | 개인 기여 부분 정리**

미국 국민건강영양조사(NHANES) 2021–2023 데이터를 활용하여 **당뇨병 진단 경험 분류**와 **당화혈색소(HbA1c) 수치 예측**을 수행한 프로젝트입니다. 본 저장소는 팀 프로젝트의 전체 연구 배경을 간략히 소개하되, **제가 담당한 로지스틱 회귀와 Gradient Boosting 분석**을 중심으로 정리했습니다.

## 핵심 결과 요약

- **분류 성능과 한계:** 로지스틱 회귀의 테스트 ROC-AUC는 **0.8034**였지만, 정확도 **0.7879**는 모두 '진단 경험 없음'으로 예측하는 기준선 **0.8512**보다 낮았습니다. 대신 양성 174명 중 89명을 탐지했으며, 오탐·미탐이 모두 존재합니다.
- **주요 변수:** 진단 경험 분류에서는 **나이와 허리둘레**가 높은 오즈비를 보였고, HbA1c 회귀 모델에서는 **나이·HDL 콜레스테롤·허리둘레**의 변수 중요도가 높았습니다. 이는 예측상 연관성이지 인과관계가 아닙니다.
- **고HbA1c 구간의 한계:** 실제 HbA1c가 **8.0% 이상인 테스트 표본 50명 전원**에서 과소예측이 나타났고, 해당 구간 MAE는 **3.6437%p**였습니다.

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
- **대상 선정:** 만 20세 이상, 건강검진 참여 여부 등 분석 조건 적용. 분류 목표 `DIQ010`은 '예(1)'와 '아니요(2)'만 사용하며, 경계(borderline, 3) 응답은 제외
- **결측치 처리:** 수치형 변수 중앙값, 범주형 변수 최빈값 대체
- **평가 방식:** 학습·검증·테스트 데이터를 구분하여 모델 비교 및 평가

원본 XPT와 병합 CSV는 저장소에 포함하지 않습니다.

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

위 수치는 [`results/metrics.json`](results/metrics.json)에서도 확인할 수 있습니다. 2026-12-28에 팀 CSV를 사용하지 않고 CDC XPT 12개부터 독립 재실행했으며, 최종 테스트 지표가 소수점 네 자리에서 일치했습니다. [재현 기록 및 원본 해시](docs/reproduction.md)를 참고하세요.

## 5. 저장소 구성

```text
nhanes-diabetes-ml-analysis/
├── README.md
├── requirements.txt
├── requirements-repro.txt  # 독립 실행 당시 패키지 버전
├── docs/                 # 독립 재현 기록·원본 해시·집계 지표
├── .gitignore
├── NHANES_Diabetes_Portfolio.ipynb  # 분석 흐름 설명 Notebook (로컬 전체 실행 확인)
├── figures/               # 기존 프로젝트 시각화 PNG 7개
├── results/               # 재실행 지표·진단 CSV/JSON 및 추가 그래프 2개
└── src/
    ├── merge_nhanes.py       # 원본 XPT 자료 병합
    ├── diabetes_analysis.py  # 분류·회귀 분석
    ├── model_diagnostics.py  # 혼동행렬·구간별 예측 오차 진단
    └── validate_results.py   # 공개 집계 파일의 정합성 검증
```

기존 보고서에서 작성한 시각화 7개는 `figures/` 폴더에 업로드했습니다. 이 이미지는 **기존 프로젝트의 시각화**이며, 아래 로컬 재실행 지표와 동일한 실행에서 생성된 그래프라고 단정하지 않습니다. 추가 진단 그래프는 `src/model_diagnostics.py`로 생성할 수 있습니다.

Notebook: [`NHANES_Diabetes_Portfolio.ipynb`](NHANES_Diabetes_Portfolio.ipynb)는 기존 조별과제 코드를 바탕으로 분석 목적·단계별 설명·결과 요약을 보강한 포트폴리오용 문서입니다. 로컬 환경에서 전체 실행과 기존 지표 일치를 확인했으며, 실행 출력도 Notebook에 저장했습니다. 최신 지표는 `src/diabetes_analysis.py` 및 `results/metrics.json`에서 확인할 수 있습니다.

## 6. 실행 방법

Python 환경에서 아래 명령어를 실행합니다.

**① 라이브러리 설치**

```bash
python -m pip install -r requirements.txt
```

**② 원본 데이터 병합**

[CDC 원본 파일](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/)에서 DEMO_L, BMX_L, BPXO_L, GHB_L, HDL_L, TCHOL_L, DIQ_L, BPQ_L, SMQ_L, ALQ_L, PAQ_L, SLQ_L의 XPT 파일을 내려받아 저장소의 `raw/` 폴더에 넣은 후 실행합니다. 원본 해시 및 당시 실행 버전은 [재현 기록](docs/reproduction.md)에 있습니다.

```bash
python src/merge_nhanes.py
```

`nhanes_merged.csv`와 `merge_summary.csv`가 생성됩니다.

**③ 모델 분석**

```bash
python src/diabetes_analysis.py --input nhanes_merged.csv --output results/metrics.json
```

실행 결과는 `results/metrics.json`에 저장됩니다.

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

**Figure 6. Gradient Boosting: Actual vs Predicted (검증셋)**

![Gradient Boosting: Actual vs Predicted](figures/Figure_6_gradient_boosting_actual_vs_predicted.png)

**Figure 7. Gradient Boosting Residual Plot (검증셋)**

![Gradient Boosting Residual Plot](figures/Figure_7_gradient_boosting_residuals.png)

**그림 해석 시 주의:** Figure 6·7은 기존 Notebook에서 `y_reg_val`을 사용해 작성한 **검증셋 그래프**입니다. 따라서 그림에 표시된 HbA1c 실제값 범위와 아래의 **테스트셋** 최댓값 14.100%는 직접 비교할 수 없습니다. 두 자료는 서로 다른 데이터 분할과 실행 산출물입니다.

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

실행 시 `results/diagnostics.json`, `results/classification_validation_thresholds.csv`, `results/hba1c_test_error_by_actual_range.csv`, `results/fig8_confusion_matrix.png`, `results/fig9_hba1c_error_by_range.png`가 생성됩니다. 이 파일들은 저장소에도 등록되어 있습니다. 집계 결과 간 일관성은 원본 데이터 없이도 `python src/validate_results.py`로 검사할 수 있습니다.

**Figure 8. Logistic Regression Test Confusion Matrix**

![Logistic Regression Test Confusion Matrix](results/fig8_confusion_matrix.png)

**Figure 9. Gradient Boosting Test MAE by Actual HbA1c Range**

![Gradient Boosting Test MAE by Actual HbA1c Range](results/fig9_hba1c_error_by_range.png)

- 분류 임계값은 **검증 데이터의 F1-score**를 기준으로 선택하고, 테스트 데이터에는 최종 선택값만 적용합니다.
- 혼동행렬은 테스트 데이터에서 계산합니다.
- 회귀 모델의 구간별 오차는 **실제 HbA1c 값**을 기준으로 나눈 테스트 집합의 기술적 진단이며, 별도의 임상적 유효성 검증은 아닙니다.
- 로지스틱 회귀의 수치형 변수 오즈비는 표준화된 1 표준편차 증가 기준이며, 범주형 변수는 0에서 1로 변할 때를 기준으로 합니다.

## 8. 분석 결과 종합 및 시사점

이번 프로젝트에서는 NHANES 건강검진·설문 자료를 활용해 **당뇨병 진단 경험을 분류하는 문제**와 **당화혈색소(HbA1c)를 예측하는 문제**를 각각 살펴보았습니다. 두 모델 모두 일정 수준의 예측 가능성을 확인했지만, 전체 성능 지표만으로 모델의 활용 가능성을 판단하기는 어렵다는 점도 발견했습니다.

### 당뇨병 진단 경험 분류

로지스틱 회귀 모델은 테스트 데이터에서 **ROC-AUC 0.8034**를 기록해 진단 경험이 있는 집단과 없는 집단을 구분하는 능력을 보여주었습니다. 다만 검증 데이터에서 F1-score를 기준으로 선택한 임계값 **0.65**를 적용했을 때 테스트 **정밀도는 0.3532, 재현율은 0.5115, F1-score는 0.4178**이었습니다.

테스트 데이터에서 모두 '진단 경험 없음'으로 예측하면 정확도는 **995/1,169 = 0.8512**로, 본 모델의 **0.7879보다 높습니다**. 즉, **정확도 기준으로는 다수 클래스 기준선을 넘지 못했습니다**. 그러나 이 기준선은 진단 경험이 있는 사람을 단 한 명도 찾아내지 못해 양성 클래스 재현율과 F1-score가 0입니다. 반면 본 모델은 양성 174명 중 89명을 찾아냈고(재현율 0.5115), ROC-AUC 0.8034로 확률 점수의 구분 능력도 보였습니다. 이는 정확도가 낮아진 대가로 일부 양성 사례를 탐지한 결과로 해석할 수 있으나, **오탐과 미탐이 모두 적지 않아 실무 적용 가능성을 입증한 것은 아닙니다**.

테스트 혼동행렬을 보면 실제 진단 경험이 있는 174명 중 **89명을 올바르게 분류**했고, **85명은 놓쳤습니다**. 반면 진단 경험이 없는 995명 중 **163명을 진단 경험이 있는 것으로 잘못 분류**했습니다. 즉, ROC-AUC가 비교적 높더라도 특정 임계값에서의 실제 분류 결과에는 오분류가 적지 않았습니다.

이 결과를 통해 **임계값 선택에 따라 정밀도와 재현율이 달라지므로**, 단순 정확도보다 분석 목적에 맞는 평가 지표와 혼동행렬을 함께 살펴보는 것이 중요하다는 점을 확인했습니다. 특히 진단 경험 여부는 설문 응답을 바탕으로 한 변수이므로, 이 모델의 결과를 실제 질병 진단으로 해석해서는 안 됩니다.

### 변수 중요도와 해석 시 유의점

기존 프로젝트의 **로지스틱 회귀 오즈비 그래프(Figure 4)**에서는 나이와 허리둘레가 진단 경험 여부와 비교적 강한 양의 연관성을 보였습니다. 이는 연령과 복부 비만 관련 지표가 분류에 유용한 정보를 제공할 가능성을 시사합니다. 이 분석에서 수치형 변수는 표준화했으므로 해당 오즈비는 **다른 변수를 일정하게 두었을 때 해당 변수 1 표준편차 증가당 오즈의 배수**를 뜻합니다. 범주형 변수의 오즈비는 인코딩된 0에서 1로 바뀔 때의 값입니다. 오즈비를 인과관계로 해석할 수는 없습니다.

**총콜레스테롤의 오즈비가 1보다 낮게 나타난 점**은 추가 확인이 필요한 결과입니다. 예를 들어 이미 당뇨병을 진단받은 사람이 지질저하제 복용이나 생활습관 관리를 통해 콜레스테롤 수치를 낮췄을 가능성을 생각해 볼 수 있습니다. 하지만 현재 분석에는 **약물 복용 여부, 치료 이력, 교란변수 등을 검증한 근거가 없으므로 이는 가설**일 뿐입니다. 변수 간 상관관계와 결측치 처리, 표본 선택 및 측정 시점도 함께 점검해야 합니다.

**Gradient Boosting 변수 중요도 그래프(Figure 5)**에서는 나이, HDL 콜레스테롤, 허리둘레가 상위 변수로 나타났습니다. 이는 모델이 HbA1c 예측에 해당 변수들을 상대적으로 많이 활용했음을 의미하지만, 중요도는 모델 내부의 예측 기여도를 나타낼 뿐 변수의 인과적 효과나 의학적 중요도를 증명하지 않습니다. 후속 분석에서는 permutation importance 등으로 순위의 안정성을 확인할 수 있습니다.

### HbA1c 수치 예측

Gradient Boosting 회귀 모델은 테스트 데이터에서 **MAE 0.5440%p, RMSE 0.9923%p, R² 0.1501**을 기록했습니다. RMSE는 평균값만 예측하는 기준선의 **1.0764%p**보다 낮아 일부 예측 성능 개선을 확인했지만, **R²가 약 0.15**에 그쳐 HbA1c 변동을 충분히 설명한다고 보기는 어려웠습니다.

특히 전체 평균 오차와 구간별 오차를 비교했을 때 중요한 한계가 드러났습니다. 실제 HbA1c가 **8.0% 이상인 테스트 표본 50명 전원에서 예측값이 실제값보다 낮았고**, 이 집단의 MAE는 **3.6437%p**로 전체 테스트 MAE보다 훨씬 컸습니다. 전체 성능만 확인했다면 놓치기 쉬운 **고HbA1c 구간의 체계적인 과소예측**을 추가 진단으로 확인한 것입니다.

학습 데이터에서 HbA1c 8.0% 이상인 표본은 **209명(4.53%)**으로 상대적으로 적었습니다. 이러한 표본 분포가 고수치 구간의 예측 어려움과 관련되었을 가능성은 있지만, 입력 변수의 정보량이나 모델 특성 등 다른 원인도 있을 수 있어 단정할 수는 없습니다.

### 프로젝트를 통해 얻은 점

이번 분석에서 가장 의미 있었던 부분은 모델 성능 수치를 산출하는 데 그치지 않고, **혼동행렬과 실제값 구간별 오차를 통해 모델이 어떤 사례에서 실패하는지 확인한 과정**입니다. 분류에서는 임계값과 오분류 유형을, 회귀에서는 평균 성능과 고수치 구간의 예측 편향을 함께 살펴보면서 모델 평가에는 수치뿐 아니라 오류의 양상과 데이터의 특성을 해석하는 과정이 필요하다는 점을 배웠습니다.

## 9. 분석의 한계 및 개선 방향

- **분류 목표의 한계:** 당뇨병 진단 경험은 설문 응답 기반이므로 임상 진단과 동일하지 않습니다.
- **회귀 모델의 설명력:** 테스트 R²가 낮고, 특히 HbA1c 8.0% 이상 구간에서 과소예측이 뚜렷합니다. 해당 구간의 표본 확보, 변수 구성 및 모델 개선을 추가 검토할 필요가 있습니다.
- **조사 설계:** NHANES의 복합표본 설계와 조사 가중치가 분석 목적에 적절하게 반영되었는지 추가 검토해야 합니다.
- **일반화 가능성:** 외부 데이터 검증과 시기별 성능 검증을 수행하지 않았으므로 다른 모집단에서 같은 성능을 기대할 수 없습니다.
- **재현성 범위:** 2026-12-28 CDC 원본 XPT 12개부터의 독립 실행을 확인했습니다. 이번 점검에서는 당시 저장된 결과와 실행 로직을 비교했으며, 새로운 원본 다운로드·모델 재학습은 수행하지 않았습니다. 기존 시각화 7종 역시 최신 스크립트 실행과 동일한 환경에서 생성되었다고 단정하지 않습니다.

따라서 본 프로젝트의 결과는 **교육·탐색 목적의 예측 분석**으로 해석해야 하며, 의료적 판단이나 진단에 직접 활용하기 위한 검증을 거친 모델은 아닙니다.


---

**데이터 출처:** 미국 질병통제예방센터(CDC), National Health and Nutrition Examination Survey (NHANES), 2021–2023.
