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

## 4. 기존 보고서의 주요 결과

| 분석 | 지표 | 기존 보고서 수치 |
| --- | --- | ---: |
| 로지스틱 회귀 분류 | 테스트 ROC-AUC | 0.8034 |
| 로지스틱 회귀 분류 | 테스트 F1-score | 0.4178 |
| Gradient Boosting 회귀 | 검증 RMSE | 1.0559 |
| Gradient Boosting 회귀 | 검증 R² | 0.0834 |

**주의:** 위 값은 기존 프로젝트에서 기록한 수치이며, GitHub에 정리한 코드로 동일 결과가 재현되는지는 아직 검증 중입니다. 특히 회귀 모델의 설명력(R²)이 낮아 예측 성능에 한계가 있습니다.

## 5. 저장소 구성

```text
nhanes-diabetes-ml-analysis/
├── README.md
├── requirements.txt
├── .gitignore
└── src/
    ├── merge_nhanes.py       # 원본 XPT 자료 병합
    ├── diabetes_analysis.py  # 분류·회귀 분석
    └── model_diagnostics.py  # 혼동행렬·구간별 예측 오차 진단
```

기존 보고서에서 작성한 시각화 7개는 검토를 마쳤으며, 이미지 파일은 `figures/` 폴더로 별도 업로드할 예정입니다. 추가 진단 그래프는 `src/model_diagnostics.py`로 생성할 수 있습니다.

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

실행 결과는 `results/metrics.json`에 저장됩니다. **현재 원본 데이터 기반 재실행 검증은 완료되지 않았습니다.**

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

**주요 관찰:** 실제 HbA1c가 높은 관측치에서 Gradient Boosting의 예측값이 상대적으로 낮게 나타납니다. 이 패턴을 정량화하기 위해 실제 HbA1c 구간별 테스트 MAE·RMSE 및 평균 잔차를 계산하는 추가 스크립트를 제공합니다. 단, 구간별 수치는 실행 결과 확인 전에는 기재하지 않습니다.

**추가 진단 실행:**

```bash
python src/model_diagnostics.py --input nhanes_merged.csv --output-dir results
```

실행 시 `results/diagnostics.json`, `results/classification_validation_thresholds.csv`, `results/hba1c_test_error_by_actual_range.csv`, `results/fig8_confusion_matrix.png`, `results/fig9_hba1c_error_by_range.png`가 생성됩니다.

- 분류 임계값은 **검증 데이터의 F1-score**를 기준으로 선택하고, 테스트 데이터에는 최종 선택값만 적용합니다.
- 혼동행렬은 테스트 데이터에서 계산합니다.
- 회귀 모델의 구간별 오차는 **실제 HbA1c 값**을 기준으로 나눈 테스트 집합의 기술적 진단이며, 별도의 임상적 유효성 검증은 아닙니다.
- 로지스틱 회귀의 오즈비는 표준화 여부·변수 인코딩에 따라 해석해야 합니다.

## 8. 분석의 한계 및 개선 계획

- 당뇨병 진단 경험은 설문 응답을 이용하므로 실제 임상 진단과 차이가 있을 수 있습니다.
- HbA1c 회귀 모델의 설명력이 제한적입니다.
- 표본 설계 및 조사 가중치 반영 여부를 추가 검토할 필요가 있습니다.
- 원본 Notebook의 7개 그래프는 아직 GitHub에 이미지 파일로 게시되지 않았습니다. 추가 구간별 오차·혼동행렬 분석 코드는 작성했으나 원본 데이터 기반 실행 결과 검증은 남아 있습니다.
- 실행 환경과 결과의 재현성을 확인한 뒤 결과표 및 시각화를 보강할 계획입니다.

## 9. 진행 현황

- [x] 저장소 생성 및 프로젝트 개요 정리
- [x] 데이터 병합 코드 정리
- [x] 분류·회귀 분석 코드 정리
- [x] 라이브러리 목록 작성
- [ ] 원본 데이터 기반 실행 검증 및 결과 비교
- [x] 기존 시각화 7종 검토 및 해석 정리
- [x] 혼동행렬·구간별 오차 진단 코드 추가
- [ ] 진단 코드 실행 및 결과 확인
- [ ] 기존 시각화 이미지 7종 업로드 및 README 삽입
- [ ] Notebook 정리
- [ ] 팀 보고서 공개 가능 범위 확인

---

**데이터 출처:** 미국 질병통제예방센터(CDC), National Health and Nutrition Examination Survey (NHANES), 2021–2023.
