# 공개 원본 독립 재실행 기록 (2026-12-28)

기존 팀 병합 CSV 대신 [CDC 원본 XPT 12개](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/)를 내려받아 독립적으로 병합·실행한 기록입니다. 당시 실행 코드는 [b0d167e 커밋](https://github.com/020220rlaalswo-create/nhanes-diabetes-ml-analysis/tree/b0d167eaba85d60fdd42acfc2eb84a09543a24c9)이며, 2027-01-02 점검에서 현재 모델·병합·진단 코드와 비교해 실행 로직이 동일함을 확인했습니다.

- 원본 목록과 SHA-256: [cdc_source_sha256.txt](cdc_source_sha256.txt)
- 집계 원본: [metrics](independent_cdc_metrics.json), [diagnostics](independent_cdc_diagnostics.json)
- 병합 11,933명(중복 없음), 검진 참여 및 20세 이상 6,064명, 최종 분류 5,843명 및 회귀 5,767명
- 최종 분류 AUC 0.8034, F1 0.4178, 임계값 0.65; 테스트 혼동행렬 [[832, 163], [85, 89]]
- 최종 회귀 MAE 0.5440, RMSE 0.9923, R² 0.1501. 평균 예측 기준선 RMSE 1.0764.
- 초기 회귀 검증 RMSE는 독립 실행 1.0559와 기존 기록 1.0560으로 근소하게 다릅니다. 최종 테스트 지표는 소수점 네 자리에서 일치합니다. 차이의 원인은 확인하지 않았습니다.

## 실행 환경 (당시 Linux)

Python 3.12.16, pandas 2.2.3, NumPy 2.3.5, scikit-learn 1.8.0, Matplotlib 3.10.8, seaborn 0.13.2, SciPy 1.17.0.

12개 파일을 `raw/`에 배치하고 저장소 루트에서 실행합니다.

```bash
python -m pip install -r requirements-repro.txt
python src/merge_nhanes.py
python src/diabetes_analysis.py --input nhanes_merged.csv --output results/metrics.json
python src/model_diagnostics.py --input nhanes_merged.csv --output-dir results
python src/validate_results.py
```

이번 점검에서는 과거 독립 재실행 산출물을 대조했으며 원본 XPT를 새로 내려받아 재실행하지는 않았습니다. 기존 팀 데이터와 완전히 일치한다는 인증이 아니며 조사 가중치를 적용하지 않은 교육용 표본 분석입니다.
