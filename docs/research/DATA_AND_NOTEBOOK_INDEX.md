# Datasets, notebooks and evidence index

[← Main README](../../README.md) | [Research overview](README.md)

This index links to **files that exist in this repository**. Some newer research conducted in the accompanying conversation was shared as separate downloadable files, not committed here; see the [supplemental inventory and limitations](README.md#supplemental-exploration-outside-the-checked-in-repository).

## Datasets

| Dataset or supporting file | Why it is used |
| --- | --- |
| [Lotto 6/42 raw results](../../data/raw/6-42.csv) | Original source table preserved for provenance and cleaning checks |
| [3D Lotto 9PM original source](../../data/raw/swertres9pm.md) | Original 9PM source data in the repository |
| [Lotto 6/42 cleaned results](../../data/processed/lotto_6_42_cleaned_normalized.csv) | Structured 6/42 historical observations, including future partitions that **must not be opened for training** |
| [3D Lotto 9PM cleaned results](../../data/processed/swertres_9pm_cleaned_normalized.csv) | Structured 9PM historical observations, including protected partitions |
| [3D Lotto 9PM analysis-ready file](../../data/processed/swertres_9pm_analysis_ready.csv) | Existing prepared 3D data, with its own historical provenance |
| [Chronological split manifest](../../data/features/chronological_splits.json) | Official train/development/locked-test boundaries and row-count definitions |
| [6/42 engineered features](../../data/features/642_features.csv) / [targets](../../data/features/642_targets.csv) | Historical feature/target artifacts subject to the split manifest |
| [3D engineered features](../../data/features/3d_features.csv) / [targets](../../data/features/3d_targets.csv) | Historical feature/target artifacts subject to the split manifest |
| [Phase 2 tables](../../data/analysis/phase2/) | Descriptive statistics and frequency outputs |

**Source caution:** These links provide access to entire files; being able to open a dataset does **not** mean every row is permitted for model development. Read the split manifest first. The 6/42 Phase 7 training reader guards against reading its future targets.

## Checked-in Jupyter notebooks

| Notebook | What it covers |
| --- | --- |
| [General lottery statistical analysis](../../notebooks/lotto_statistical_analysis.ipynb) | Earlier exploratory analysis |
| [Phase 4: feature engineering](../../notebooks/lotto_phase4_feature_engineering.ipynb) | Preparing variables from historical observations |
| [Phase 5A: supervised model validation](../../notebooks/lotto_phase5a_ml_validation.ipynb) | Prediction-model comparison and evidence |
| [Phase 5R: predictive information](../../notebooks/lotto_phase5r_predictive_information.ipynb) | Temporal information and probability estimates |
| [Phase 6B: model interpretation and review](../../notebooks/lotto_phase6b_model_semantic_review.ipynb) | Model claim and evidence assessment |
| [Phase 7: K-means clustering](../../notebooks/lotto_phase7_kmeans_descriptive.ipynb) | Descriptive clusters compared with simulated fair draws |

See the [notebook execution guide](../architecture/NOTEBOOK_EXECUTION_GUIDE.md) for bootstrap, source paths and version requirements. Some notebooks describe previously examined development validation data and do not constitute a new untouched test.

## Reports and implementation

| Resource | Purpose |
| --- | --- |
| [Data cleaning report](lotto_data_cleaning_report.md) | Data-quality decisions |
| [Phase 2 diagnostics](phase2_randomness_diagnostics.md) | Baseline historical observations |
| [Phase 3 fair Monte Carlo study](phase3_monte_carlo_random_baseline.md) | Random reference design and evidence |
| [Phase 5A model report](../../reports/phase5a_ml_validation.md) | Supervised results |
| [Phase 5R evidence](../../reports/phase5r_predictive_information.md) | Conditional information, shrinkage, and temporal analysis |
| [Phase 6B model-readiness review](../../reports/phase6b_model_semantic_review.md) | Limits on model claims |
| [Phase 7 K-means study](../PHASE7_KMEANS_DESCRIPTIVE.md) | Null-clustering comparison |
| [Phase 8A mathematical core](../phase8/implementation/8A_MATHEMATICAL_CORE.md) | Fair generator contract (G0) |
| [Repository structure](../REPOSITORY_STRUCTURE.md) | File layout and historical preservation |

## Supplemental, not yet checked in

The additional comparison, robustness, cross-game, SVM/DBSCAN, ANOVA/PCA and static-vs-random notebooks discussed in the research conversation are **not** present in this GitHub repository at this revision. Their results are provisional documentation context until the exact code and inputs are committed and independently reproduced.

The third-party [PCSO results data archive](https://github.com/kimken147/pcso-results-data) was used for exploratory 3D 2PM/5PM, 4D and other 6/N games. Its full records are not included or officially validated here.

**No missing GitHub notebook link has been fabricated.** A future release of the supplemental studies should add actual versioned notebooks and a manifest of dataset versions and source hashes before their results are described as independently reproducible.
