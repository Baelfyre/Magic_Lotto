"""Explore historical-frequency counts inside 3-odd/3-even Lotto 6/42 lines.

The script reads only the eligible training rows and the already-examined
validation rows. The locked test suffix is never loaded.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import asdict, dataclass
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data/processed/lotto_6_42_cleaned_normalized.csv"
DEFAULT_SPLITS = ROOT / "data/features/chronological_splits.json"
NUMBER_COLUMNS = tuple(f"number_{index}" for index in range(1, 7))
TOTAL_COMBINATIONS = comb(42, 6)
THREE_THREE_COMBINATIONS = comb(21, 3) ** 2


@dataclass(frozen=True)
class FrequencyParityResult:
    training_start: str
    training_end: str
    training_rows: int
    validation_start: str
    validation_end: str
    validation_rows: int
    frequency_cutoff: int
    more_frequent_count: int
    lower_or_tied_count: int
    more_frequent_numbers: tuple[int, ...]
    more_frequent_odd_count: int
    more_frequent_even_count: int
    three_odd_three_even_rows: int
    three_odd_three_even_rate: float
    fair_three_odd_three_even_rate: float
    observed_by_more_frequent_count: tuple[int, ...]
    possible_three_three_combinations_by_more_frequent_count: tuple[int, ...]
    fair_probability_by_more_frequent_count: tuple[float, ...]
    expected_validation_rows_by_more_frequent_count: tuple[float, ...]
    pearson_statistic: float
    monte_carlo_p_value: float
    monte_carlo_standard_error: float
    monte_carlo_replicates: int
    monte_carlo_seed: int


def read_train_and_validation(
    data_path: Path = DEFAULT_DATA,
    split_path: Path = DEFAULT_SPLITS,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read no further than the final row in the existing validation split."""
    split = json.loads(split_path.read_text(encoding="utf-8"))
    game = split["games"]["lotto_6_42"]
    partitions = game["partitions"]
    train = partitions["train"]
    validation = partitions["validation"]
    prefix_rows = (
        game["excluded_insufficient_history"]
        + train["row_count"]
        + validation["row_count"]
    )

    # nrows prevents pandas from reading the later locked-test suffix.
    frame = pd.read_csv(data_path, nrows=prefix_rows)
    required = {"draw_date", "record_status", *NUMBER_COLUMNS}
    if not required.issubset(frame.columns):
        raise ValueError(f"Dataset is missing columns: {sorted(required - set(frame.columns))}")
    frame["draw_date"] = pd.to_datetime(frame["draw_date"], errors="raise")
    if len(frame) != prefix_rows or frame["draw_date"].max().date().isoformat() != validation["end_date"]:
        raise ValueError("Dataset prefix does not match the recorded train/validation split")
    if not frame["record_status"].eq("valid").all():
        raise ValueError("Train/validation prefix contains a non-valid draw")

    train_rows = frame[frame["draw_date"].between(train["start_date"], train["end_date"])]
    validation_rows = frame[
        frame["draw_date"].between(validation["start_date"], validation["end_date"])
    ]
    if len(train_rows) != train["row_count"] or len(validation_rows) != validation["row_count"]:
        raise ValueError("Dataset row counts do not match the split manifest")

    for row in frame.loc[:, NUMBER_COLUMNS].itertuples(index=False, name=None):
        if any(type(number) not in (int, np.int64) or not 1 <= number <= 42 for number in row):
            raise ValueError("A draw contains a non-integer or out-of-range number")
        if len(set(row)) != 6:
            raise ValueError("A draw contains a repeated number")
    return train_rows, validation_rows


def rank_frequency_groups(training_draws: pd.DataFrame) -> tuple[int, tuple[int, ...], Counter]:
    """Split above the 21st frequency value, keeping boundary ties together."""
    frequencies = Counter(
        int(number)
        for row in training_draws.loc[:, NUMBER_COLUMNS].itertuples(index=False, name=None)
        for number in row
    )
    if set(frequencies) != set(range(1, 43)):
        raise ValueError("Training data must contain every number from 1 through 42")
    cutoff = sorted(frequencies.values(), reverse=True)[20]
    more_frequent = tuple(sorted(number for number, count in frequencies.items() if count > cutoff))
    return cutoff, more_frequent, frequencies


def three_three_combination_counts(more_frequent: tuple[int, ...]) -> tuple[int, ...]:
    """Count all 3-odd/3-even lines by their number of higher-frequency balls."""
    if len(set(more_frequent)) != len(more_frequent) or any(
        type(number) is not int or not 1 <= number <= 42 for number in more_frequent
    ):
        raise ValueError("Frequency group must contain unique numbers from 1 through 42")
    high = set(more_frequent)
    high_odd = sum(number % 2 for number in high)
    high_even = len(high) - high_odd
    low_odd = 21 - high_odd
    low_even = 21 - high_even

    counts = []
    for high_count in range(7):
        total = 0
        for high_odd_count in range(4):
            high_even_count = high_count - high_odd_count
            if 0 <= high_even_count <= 3:
                total += (
                    comb(high_odd, high_odd_count)
                    * comb(low_odd, 3 - high_odd_count)
                    * comb(high_even, high_even_count)
                    * comb(low_even, 3 - high_even_count)
                )
        counts.append(total)
    if sum(counts) != THREE_THREE_COMBINATIONS:
        raise AssertionError("Combination counts do not cover the full 3/3 parity group")
    return tuple(counts)


def multinomial_goodness_of_fit(
    observed: tuple[int, ...],
    probabilities: tuple[float, ...],
    *,
    replicates: int = 1_000_000,
    seed: int = 162,
) -> tuple[float, float, float]:
    """Monte Carlo p-value for Pearson's statistic, suitable for small bins."""
    if len(observed) != 7 or len(probabilities) != 7 or sum(observed) <= 0:
        raise ValueError("Expected seven observed and probability bins with a nonzero total")
    if replicates < 1:
        raise ValueError("replicates must be positive")
    probability_array = np.asarray(probabilities, dtype=float)
    if np.any(probability_array <= 0) or not np.isclose(probability_array.sum(), 1.0):
        raise ValueError("Null probabilities must be positive and sum to one")

    observed_array = np.asarray(observed, dtype=int)
    expected = observed_array.sum() * probability_array
    statistic = float(np.sum((observed_array - expected) ** 2 / expected))
    generator = np.random.default_rng(seed)
    extreme = 0
    batch_size = min(100_000, replicates)
    remaining = replicates
    while remaining:
        size = min(batch_size, remaining)
        simulated = generator.multinomial(int(observed_array.sum()), probability_array, size=size)
        simulated_statistics = np.sum((simulated - expected) ** 2 / expected, axis=1)
        extreme += int(np.count_nonzero(simulated_statistics >= statistic - 1e-12))
        remaining -= size

    p_value = (extreme + 1) / (replicates + 1)
    standard_error = (p_value * (1 - p_value) / replicates) ** 0.5
    return statistic, p_value, standard_error


def analyze(
    training_draws: pd.DataFrame,
    validation_draws: pd.DataFrame,
    *,
    replicates: int = 1_000_000,
    seed: int = 162,
) -> FrequencyParityResult:
    cutoff, more_frequent, frequencies = rank_frequency_groups(training_draws)
    observed = Counter()
    for row in validation_draws.loc[:, NUMBER_COLUMNS].itertuples(index=False, name=None):
        numbers = tuple(int(number) for number in row)
        odd_count = sum(number % 2 for number in numbers)
        if odd_count == 3:
            observed[sum(number in more_frequent for number in numbers)] += 1

    observed_bins = tuple(observed[index] for index in range(7))
    combination_bins = three_three_combination_counts(more_frequent)
    probability_bins = tuple(count / THREE_THREE_COMBINATIONS for count in combination_bins)
    statistic, p_value, standard_error = multinomial_goodness_of_fit(
        observed_bins, probability_bins, replicates=replicates, seed=seed
    )

    more_odd = sum(number % 2 for number in more_frequent)
    parity_total = THREE_THREE_COMBINATIONS / TOTAL_COMBINATIONS
    return FrequencyParityResult(
        training_start=training_draws["draw_date"].min().date().isoformat(),
        training_end=training_draws["draw_date"].max().date().isoformat(),
        training_rows=len(training_draws),
        validation_start=validation_draws["draw_date"].min().date().isoformat(),
        validation_end=validation_draws["draw_date"].max().date().isoformat(),
        validation_rows=len(validation_draws),
        frequency_cutoff=cutoff,
        more_frequent_count=len(more_frequent),
        lower_or_tied_count=42 - len(more_frequent),
        more_frequent_numbers=more_frequent,
        more_frequent_odd_count=more_odd,
        more_frequent_even_count=len(more_frequent) - more_odd,
        three_odd_three_even_rows=sum(observed_bins),
        three_odd_three_even_rate=sum(observed_bins) / len(validation_draws),
        fair_three_odd_three_even_rate=parity_total,
        observed_by_more_frequent_count=observed_bins,
        possible_three_three_combinations_by_more_frequent_count=combination_bins,
        fair_probability_by_more_frequent_count=probability_bins,
        expected_validation_rows_by_more_frequent_count=tuple(
            sum(observed_bins) * probability for probability in probability_bins
        ),
        pearson_statistic=statistic,
        monte_carlo_p_value=p_value,
        monte_carlo_standard_error=standard_error,
        monte_carlo_replicates=replicates,
        monte_carlo_seed=seed,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replicates", type=int, default=1_000_000)
    args = parser.parse_args()
    training, validation = read_train_and_validation()
    print(json.dumps(asdict(analyze(training, validation, replicates=args.replicates)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
