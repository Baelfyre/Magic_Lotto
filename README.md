# Magic Lotto

**Can patterns in lottery results tell us anything useful?** That is what this project explores using Philippine Lotto 6/42 and 3D Lotto draw histories.

> **The short answer:** Some types of combinations appear more often than others because there are more ways to make them. But we have **not found a reliable way to predict a winning ticket better than fair-random selection**.

## What we found

| Question | What the research tells us |
| --- | --- |
| Does every 6/42 number have the same chance? | **Yes.** Each number has a 14.29% chance of appearing in any fair draw. |
| Can a number appear repeatedly? | **Yes.** A streak does not change that number's chance in the next independent draw. |
| Are some number patterns more common? | **Yes.** Three odd and three even numbers occur as a *group* more often than six odd numbers. |
| Does choosing a common pattern make a ticket more likely to win? | **No.** Every valid individual 6/42 ticket still has a **1 in 5,245,786** jackpot chance in a fair draw. |
| Did any tested method reliably beat chance? | **Not so far.** Interesting historical results have not held up as dependable predictions. |

### A simple example: odd and even numbers

![Chart showing the chance of each odd/even pattern in Lotto 6/42](docs/research/figures/642_odd_even_patterns.svg)

A **3-odd / 3-even pattern** accounts for about **33.72%** of possible 6/42 results. That does **not** mean a ticket with three odd and three even numbers has a 33.72% chance of winning. It is still one individual ticket among **5,245,786** possibilities.

## How we explored the question

| What we did | Why |
| --- | --- |
| Counted winning numbers and common patterns | See what shows up in past results |
| Compared real draws with simulated fair draws | See whether an apparent pattern is more than ordinary chance |
| Tested different ways to choose numbers | See whether a method actually helps with later draws |
| Checked the results across different periods | Avoid treating one lucky result as a proven method |

We tried straightforward counting methods, probability-based methods, and machine-learning methods. The [full research guide](docs/research/README.md) explains the techniques and the limits of each experiment.

## Conclusion

**Our aim is to understand the chance of different number patterns, not to claim a secret winning formula or judge any particular lottery winner.**

The patterns are worth studying. But the evidence so far does **not** show that choosing numbers from those patterns improves the chance of a jackpot.

For a fair draw, **a randomly generated ticket remains our reference point**. Pattern-based number generators are research experiments, not higher-odds betting systems.

## Read more

- **[Full research guide](docs/research/README.md):** The research question, methods, findings, and limitations.
- **[Datasets and notebooks](docs/research/DATA_AND_NOTEBOOK_INDEX.md):** Direct links to the files and notebooks in this repository.
- **[How the repository is organized](docs/REPOSITORY_STRUCTURE.md):** Where code, reports, and source data live.

## Running the existing research

Python 3.10 or later is required. From the repository folder:

```bash
python -m pip install -e ".[notebook]"
magic-lotto-phase7 --null-replicates 100 --seed 162
```

This runs a **historical pattern study**, not a winning-number prediction service. For setup and notebook instructions, see the [execution guide](docs/architecture/NOTEBOOK_EXECUTION_GUIDE.md).

The recorded research status remains **`STOP_NO_REPRODUCIBLE_PREDICTIVE_SIGNAL`**. The protected final-test data remains off-limits for model development. No datasets or modeling code were changed in this documentation update.
