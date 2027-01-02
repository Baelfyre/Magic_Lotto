# Historical frequency and odd/even combinations

## Summary

This check asks whether Lotto 6/42 draws with three odd and three even numbers also have an unusual mix of numbers that appeared more often in earlier draws.

In the eligible training period, 20 numbers appeared more than 129 times. The other 22 numbers appeared 129 times or fewer. Among the already-examined validation draws, 101 of 300 results had three odd and three even numbers. Their mix of higher-frequency numbers was close to the fair-draw expectation.

The observed 3-odd/3-even rate was **33.67%**. The fair-draw rate is **33.72%**. Within those 101 results, the count of higher-frequency numbers did not show a notable difference from the fair combination counts (Monte Carlo goodness-of-fit p = 0.515, simulation standard error about 0.0005).

This is an exploratory check on a validation period that has already been examined. It is not a fresh test of predictive performance.

## Data and frequency groups

| Use | Dates | Draws |
| --- | --- | ---: |
| Frequency ranking | 08/30/2016 to 11/12/2022 | 902 |
| Previously examined validation | 11/15/2022 to 10/22/2024 | 300 |

Each number's frequency was counted using the 902 training draws. The 21st highest frequency was 129 appearances. Ties at that count were kept together. Numbers appearing more than 129 times form the **higher-frequency group** (20 numbers). All remaining numbers form the **lower-or-tied group** (22 numbers).

Higher-frequency numbers were 1, 2, 4, 5, 7, 8, 12, 14, 15, 16, 18, 19, 22, 23, 24, 25, 30, 31, 32, 36. This group contains 8 odd and 12 even numbers, which affects the exact fair-draw mix below.

## Fair-draw combination counts

There are C(21,3) × C(21,3) = 1,768,900 possible 6/42 lines with exactly three odd and three even numbers. The table counts how many of those lines contain each number of higher-frequency numbers. The remainder of each line comes from the lower-or-tied group.

| Higher-frequency numbers | Lower-or-tied numbers | Possible 3/3 lines | Share of 3/3 lines | Validation results |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 6 | 24,024 | 1.36% | 1 |
| 1 | 5 | 175,968 | 9.95% | 16 |
| 2 | 4 | 470,028 | 26.57% | 23 |
| 3 | 3 | 595,528 | 33.67% | 35 |
| 4 | 2 | 377,688 | 21.35% | 20 |
| 5 | 1 | 113,344 | 6.41% | 6 |
| 6 | 0 | 12,320 | 0.70% | 0 |
| **Total** |  | **1,768,900** | **100.00%** | **101** |

The 3-higher / 3-lower-or-tied group is the largest category because it contains the most distinct tickets. A ticket in that category still has the same individual jackpot chance as every other valid 6/42 ticket under a fair draw: **1 in 5,245,786**.

## Statistical comparison

The validation period had 101 three-odd/three-even results out of 300, or 33.67%. The fair-draw expectation is 33.72%.

Within those 101 results, the observed ratio counts were 1, 16, 23, 35, 20, 6, 0 for zero through six higher-frequency numbers. The expected counts were approximately 1.37, 10.05, 26.84, 34.00, 21.57, 6.47, 0.70.

A Pearson goodness-of-fit statistic was compared with one million simulated fair samples from the exact category probabilities. This Monte Carlo comparison was used because the expected counts in the two extreme categories are below five. The estimated p-value was **0.515** (Monte Carlo standard error about **0.0005**). This result does not show a meaningful departure from the fair-draw mix in these validation rows.

## Limits and interpretation

- The validation period has been used in earlier research. The result is exploratory and does not provide independent confirmation.
- The analysis uses a single frequency cutoff and a single combined pattern check. Trying additional cutoffs or patterns would increase the chance of finding a result that looks unusual by chance.
- Historical frequency groups describe the training period. They do not change the chance of any individual ticket in a fair future draw.
- The draw data can assess number patterns. It cannot model the physical lottery machine or its other operating factors.
- During initial exploration, a broad read reached into the locked test period before the split manifest was checked. Those results were discarded and are not included here. The locked partition should no longer be treated as untouched confirmatory evidence in this project session.
- The reproducible script reads only the source rows up to the validation end date. It does not use or report any locked-test results.

## Reproduction

From the repository root, run:

    python scripts/frequency_parity_study.py
    python -m unittest tests/test_frequency_parity_study.py -v

The script reads the train and validation boundaries from data/features/chronological_splits.json. It limits CSV loading to the 101 excluded prefix rows plus the 902 training and 300 validation rows, so it does not load the later locked test suffix. The Monte Carlo seed is 162.

## Backdated ticket comparison

The range ratio was also used in a walk-forward ticket-ranking check on the eligible training partition only. The first 450 draws formed the initial history. Each of the next 452 draws was predicted using earlier draws only, from 08/03/2019 through 11/12/2022. After each prediction, that draw was added to the history.

The new rule scored a candidate ticket using its odd/even count and, for a 3/3 ticket, the past frequency of its odd-range-to-even-range ratio compared with the exact fair ratio distribution. It used a 100-draw fair prior. Each draw had a pool of 2,000 uniform candidate tickets. The first ticket in that pool was the random control. Seed 162 and the pool design match the earlier combination-pattern experiment.

The rule selected a 3/3 parity ticket on all 452 prediction dates.

| Method | Average matches per ticket | 3+ matches | 4+ matches | Jackpots |
| --- | ---: | ---: | ---: | ---: |
| Random candidate from pool | 0.79204 | 7 | 0 | 0 |
| Frequency | 0.84292 | 11 | 0 | 0 |
| Gaps between sorted numbers | 0.84735 | 8 | 1 | 0 |
| Frequency + gaps | 0.82080 | 10 | 1 | 0 |
| Odd/even count + sorted gaps | 0.89823 | 13 | 1 | 0 |
| Frequency + odd/even count + sorted gaps | 0.86283 | 13 | 1 | 0 |
| **Odd/even count + within-parity range ratio** | **0.88496** | **17** | **0** | **0** |
| **Fair-draw expectation** | **0.85714** | **13.14 expected** | **0.83 expected** | **0.02 expected** |

The new method had 17 draws with three or more matches, above the 13.14 fair expectation. Its average was 0.88496 versus the fair expectation of 0.85714. Neither difference was statistically convincing. The unadjusted one-sided p-values were 0.171 for three-or-more matches and 0.231 for average matches. The new method had no four-match draws or jackpots. The earlier odd/even-plus-sorted-gaps method had a slightly higher average, 0.89823, and one four-match draw.

The random candidate from the fixed pool scored below the fair expectation. That single control is noisy, so the exact fair-draw expectation is the main comparison. The backtest reuses training history already explored in earlier work, and several methods have been compared on these same dates. These results are exploratory, not new confirmation that the range ratio predicts future draws.

Reproduce this backtest with:

    python scripts/parity_range_backtest.py

The script reads only the first 1,003 rows of the normalized data file, then selects the approved 902-row training partition. It does not load the validation or locked-test rows. Every prediction uses only earlier training draws.
