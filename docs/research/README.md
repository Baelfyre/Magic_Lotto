# Magic Lotto: Research guide

[← Main README](../../README.md) | [Datasets and notebooks](DATA_AND_NOTEBOOK_INDEX.md)

## Purpose

Magic Lotto studies the probabilities of recurring lottery patterns rather than promising to predict an exact winning combination.

The research asks:

1. **How common should a pattern be?** Calculate its probability among all valid results under a fair draw.
2. **How common has it been historically?** Count real outcomes and compare them with properly simulated fair results.
3. **Is it useful for choosing future numbers?** Compare a model against the fair-random reference using chronological evaluation, uncertainty, and independent evidence.

A pattern may be mathematically common without making any one ticket more likely to win. A statistically notable historical difference may also have no measurable predictive value.

## Mathematical baseline and interpretation

For Lotto 6/42, each result is an **unordered set of six distinct integers from 1 through 42**.

| Quantity | Correct value | Interpretation |
| --- | --- | --- |
| Valid six-number combinations | `C(42,6) = 5,245,786` | All individual tickets are equally likely in a fair draw |
| Inclusion chance of any one number | `6/42 = 14.285714…%` | Its appearance in previous independent draws does not change this |
| Jackpot probability of one valid ticket | `1/5,245,786` | Applies to fixed, manually picked and freshly randomized tickets equally |
| Probability of three odd, three even | `C(21,3)^2 / C(42,6) = 33.720399…%` | Probability of an **entire category**, not of one ticket |

The correct complete parity-category distribution is:

| Odd numbers | Even numbers | Probability |
| ---: | ---: | ---: |
| 0 | 6 | 1.0344% |
| 1 | 5 | 8.1461% |
| 2 | 4 | 23.9592% |
| 3 | 3 | 33.7204% |
| 4 | 2 | 23.9592% |
| 5 | 1 | 8.1461% |
| 6 | 0 | 1.0344% |

![Exact 6/42 odd/even pattern probabilities](figures/642_odd_even_patterns.svg)

For `k` matching balls against a fixed 6/42 ticket, the fair-draw distribution is `P(K=k) = C(6,k) C(36,6-k) / C(42,6)`. Under the fair, independent-draw assumption, the expected waiting time to a 6/6 success for one ticket per draw is 5,245,786 draws. This is an average, **not** a promised success deadline.

**Important:** Earlier informal graphics in the extended research conversation overstated the probabilities of the 0/6 and 6/0 extreme parity groups. The exact combinatorial probabilities above supersede them.

## Version-controlled research and evidence

The following work is represented by checked-in datasets, code, notebooks or reports. The reader should follow the original report for precise experimental settings rather than interpret a later summary as an independently reproduced result.

| Stage | Main question / techniques | Evidence |
| --- | --- | --- |
| Data quality | Are historical entries complete, consistently formatted and valid? | [Cleaning report](lotto_data_cleaning_report.md); [raw and processed sources](DATA_AND_NOTEBOOK_INDEX.md#datasets) |
| Descriptive exploration | What numbers, pairs and patterns occur in observed draws? | [Phase 2 randomness diagnostics](phase2_randomness_diagnostics.md) |
| Fair-random comparisons | Are observed deviations unusual relative to simulated independent lotteries? | [Phase 3 Monte Carlo note](phase3_monte_carlo_random_baseline.md), [results](../../reports/phase3_monte_carlo_results.json) |
| Feature construction | How should earlier draws be represented without leaking future information? | [Phase 4 report](../../reports/phase4_feature_engineering.md), [notebook](../../notebooks/lotto_phase4_feature_engineering.ipynb) |
| Supervised models | Do learned predictions improve on fair baselines? | [Phase 5A report](../../reports/phase5a_ml_validation.md), [notebook](../../notebooks/lotto_phase5a_ml_validation.ipynb) |
| Predictive information | Do rolling frequency, gaps since appearance, time-dependent information or Bayesian shrinkage contribute? | [Phase 5R report](../../reports/phase5r_predictive_information.md), [notebook](../../notebooks/lotto_phase5r_predictive_information.ipynb) |
| Model-readiness review | Do statistical results justify predictive claims? | [Phase 6B semantic review](../../reports/phase6b_model_semantic_review.md), [notebook](../../notebooks/lotto_phase6b_model_semantic_review.ipynb) |
| Unsupervised clustering | Are K-means clusters more compact than clusters of fair-random tickets? | [Phase 7 note](../PHASE7_KMEANS_DESCRIPTIVE.md), [notebook](../../notebooks/lotto_phase7_kmeans_descriptive.ipynb) |
| Generator mathematics | How can an unbiased random 6/42 generator be specified exactly? | [Phase 8A G0 mathematical core](../phase8/implementation/8A_MATHEMATICAL_CORE.md), [fair probability code](../../src/magic_lotto/research/fair_probability.py) |
| Frequency and parity combinations | Do 3-odd/3-even results have an unusual mix of earlier frequent and less-frequent numbers, and does the odd/even range ratio help in a backtest? | [Exploratory study and results](../../reports/frequency_parity_combination_study.md), [frequency/parity script](../../scripts/frequency_parity_study.py), [range-ratio backtest](../../scripts/parity_range_backtest.py), with no convincing predictive signal in the explored results |

The version-controlled verdict is **`STOP_NO_REPRODUCIBLE_PREDICTIVE_SIGNAL`**. Phase 5R identified small training-period associations without established full-combination predictive gains. Phase 6B records **`NO_TESTED_MODEL_READY`**. Phase 7 explicitly treats clustering as descriptive.

## Supplemental exploration outside the checked-in repository

Additional studies were conducted in the research conversation and distributed as separate notebook/report packages. **Their code, source manifests and outputs are not presently committed to this repository.** Therefore, the table below is an inventory of exploratory findings, **not** a claim that their notebooks can be opened or reproduced from this GitHub checkout.

| Research direction | Methods / comparisons | What the exploratory findings support |
| --- | --- | --- |
| Combination structure | Number frequency, sorted gaps/ranges, odd/even groups and combinations of these features | Popular pattern classes are expected under fair combinatorics; historical ranking fluctuations did not establish stable prediction gains |
| Supervised vs unsupervised | Logistic regression, gradient boosting and K-means; chronological candidate ranking | Individual models sometimes produced more partial matches, without consistent probability-quality superiority |
| Seed robustness | Multiple candidate-selection and clustering seeds compared with fair simulations | Good-looking single-seed results can disappear or reverse on repetition |
| Cross-game examination | Separate 3D sessions, 4D and 6/45, 6/49, 6/55 and 6/58 | Game-specific nulls are required; source coverage and independently audited provenance remain limitations |
| Statistical structure | Covariance, PCA, permutation ANOVA, PERMANOVA, repeated pairs, temporal overlaps and feature ablation | No reproducibly useful multivariate or temporal feature was established |
| Alternative models | Linear SVM, approximate RBF-SVM, DBSCAN, SVM with DBSCAN features | DBSCAN did not show a consistent incremental benefit; promising SVM results remained exploratory and retrospectively selected |
| Fixed vs refreshed tickets | Exact combinatorics, independent Monte Carlo and waiting-time simulation | In a fair draw, a fixed ticket and a newly randomized ticket have the same per-draw jackpot probability |

**Data-integrity note:** An early exported feature file did not align with the repository's source draws. Later external experiments rebuilt the 6/42 training records from the repository; the discrepant early export should not be cited as verified evidence.

**Reproduction gap:** The supplementary packages remain outside GitHub. They are deliberately not linked using nonexistent repository paths. A future promotion into this repository would require source hashes, complete executable notebooks/scripts, the original model configurations, checked results and regression tests.

### Supplemental external data

Cross-game exploration referenced the publicly accessible third-party [PCSO results archive by kimken147](https://github.com/kimken147/pcso-results-data), including its 3D/Swertres, 4D and 6/45 through 6/58 JSON archives. This source is **not** part of the checked-in Magic Lotto datasets, and the complete archive has not been independently certified against official PCSO records.

The repository's own available 3D 9PM history has a separate protected timeline. Combining this timeline with newer third-party 9PM draws without respecting the train/validation/test separation would invalidate an untouched test.

## Methodological standards

- **Separate the unit of analysis.** For unordered 6/N games, evaluate set intersections; for ordered 3D/4D games, require the correct digit positions for exact-order predictions.
- **Use the right null distribution.** Fair 6/42 draws select six distinct numbers without replacement, so number-indicator covariance is expected. Fair ordered-digit games permit repeated digits.
- **Respect time.** At prediction time `t`, every input, cluster assignment, transformation and fitted parameter must come from observations available before `t`.
- **Use proper scoring.** Brier score, log loss and calibration measure probability quality; three-match counts and average partial matches are secondary descriptors. Model comparison must account for reused draws and multiple model/seed searches.
- **Do not confuse structural prevalence with improved ticket odds.** A category occupying 33.72% of draws does not make a ticket drawn from that category 33.72% likely to win.
- **Treat historical evaluation appropriately.** Previously examined data can support further exploration but is not a fresh, unbiased final test. Avoid opening the locked-test data for more tuning.
- **Keep human interpretation separate from statistical evidence.** These analyses cannot establish either manipulation or perfect fairness of the physical lottery system.

## Original train, development and locked-test boundaries

The [checked-in chronological split manifest](../../data/features/chronological_splits.json) is controlling:

| Game | Train (eligible) | Development validation (already examined) | Locked test (sealed) |
| --- | --- | --- | --- |
| Lotto 6/42 | 902 draws, 2016-08-30 to 2022-11-12 | 300 draws, 2022-11-15 to 2024-10-22 | 302 draws, 2024-10-24 to 2026-10-06 |
| 3D Lotto 9PM | 2,170 draws, 2016-04-16 to 2022-10-03 | 723 draws, 2022-10-04 to 2024-10-07 | 724 draws, 2024-10-08 to 2026-10-07 |

The datasets include earlier observations excluded from eligible feature matrices due to insufficient history. Raw row counts are not interchangeable with eligible training counts.

## Conclusion and next step

The scientifically defensible result is narrower than either “lottery numbers can be predicted” or “the real-world machinery is proven perfectly random.” **Under a fair model, every individual ticket has equal odds while combination *categories* have different exact probabilities.** The historical research documents these patterns and fluctuations but **has not established a durable predictive advantage**.

The appropriate generator baseline is a uniform G0 sampler. Any experimental pattern generator must be clearly labeled, compared against that baseline and only promoted after prospectively recorded, independent performance supports it. No new model was qualified or deployed by this documentation consolidation.

For source locations, reference notebooks and honest availability status, continue to the [dataset and notebook index](DATA_AND_NOTEBOOK_INDEX.md).
