# Magic Lotto

**Can past lottery results reveal useful number patterns?** Magic Lotto examines historical Philippine Lotto 6/42 and 3D Lotto results to explore that question.

> **Summary:** Some types of combinations appear more often than others because there are more ways to make them. However, the research has **not identified a reliable method of predicting winning tickets better than fair-random selection**.

## Findings

| Question | Finding |
| --- | --- |
| Does every 6/42 number have the same chance? | **Yes.** Each number has a 14.29% chance of appearing in any fair draw. |
| Can a number appear repeatedly? | **Yes.** A streak does not change that number's chance in the next independent draw. |
| Are some number patterns more common? | **Yes.** Three odd and three even numbers occur as a *group* more often than six odd numbers. |
| Does choosing a common pattern make a ticket more likely to win? | **No.** Every valid individual 6/42 ticket still has a **1 in 5,245,786** jackpot chance in a fair draw. |
| Did any tested method reliably beat chance? | **Not so far.** Interesting historical results have not held up as dependable predictions. |

### Odd and Even Patterns

![Chart showing the chance of each odd/even pattern in Lotto 6/42](docs/research/figures/642_odd_even_patterns.svg)

A **3-odd / 3-even pattern** accounts for about **33.72%** of possible 6/42 results. That does **not** mean a ticket with three odd and three even numbers has a 33.72% chance of winning. It is still one individual ticket among **5,245,786** possibilities.

## Research Approach

| Approach | Purpose |
| --- | --- |
| Counting winning numbers and recurring patterns | Identify which outcomes appeared in historical draws |
| Comparing historical draws with fair-random simulations | Check whether apparent patterns could arise by chance |
| Evaluating number-selection methods | Measure their performance on later historical draws |
| Comparing results across time periods | Distinguish consistent findings from occasional favorable results |

The research used number counts, probability comparisons, and machine-learning tests. The [full research guide](docs/research/README.md) explains the techniques and the limits of each experiment.

## Conclusion

**The aim is to understand the probability of different number patterns, not to claim a secret winning formula or assess any particular lottery winner.**

The patterns are worth studying. But the evidence so far does **not** show that choosing numbers from those patterns improves the chance of a jackpot.

For fair draws, **randomly generated tickets serve as the reference point**. Pattern-based number generators are research experiments, not higher-odds betting systems.

## Research Files

- **[Full research guide](docs/research/README.md):** The research question, methods, findings, and limitations.
- **[Datasets and notebooks](docs/research/DATA_AND_NOTEBOOK_INDEX.md):** Direct links to the files and notebooks in this repository.
- **[How the repository is organized](docs/REPOSITORY_STRUCTURE.md):** Where code, reports, and source data live.

## Run the Study

Python 3.10 or later is required. From the repository folder:

```bash
python -m pip install -e ".[notebook]"
magic-lotto-phase7 --null-replicates 100 --seed 162
```

This runs a **historical pattern study**, not a winning-number prediction service. For setup and notebook instructions, see the [execution guide](docs/architecture/NOTEBOOK_EXECUTION_GUIDE.md).

No tested method has demonstrated a reliable way to predict winning tickets. Later draw results remain separate from the data used to develop the methods. The [full research guide](docs/research/README.md) explains the official research status and safeguards.

## Use the Generator

For a runnable example that returns random 6/42 lines as JSON, see the [G0 integration harness](docs/architecture/G0_INTEGRATION_HARNESS.md). It uses the existing generator and does not predict winning numbers.
