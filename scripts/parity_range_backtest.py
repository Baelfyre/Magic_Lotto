"""Training-only walk-forward backtest for 3/3 parity and range-ratio scoring."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, erfc, log, sqrt
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data/processed/lotto_6_42_cleaned_normalized.csv"
NUMBER_COLUMNS = tuple(f"number_{index}" for index in range(1, 7))
TOTAL_COMBINATIONS = comb(42, 6)
FAIR_PARITY = tuple(
    comb(21, odd_count) * comb(21, 6 - odd_count) / TOTAL_COMBINATIONS
    for odd_count in range(7)
)
FAIR_THREE_PLUS = sum(
    comb(6, matches) * comb(36, 6 - matches) / TOTAL_COMBINATIONS
    for matches in range(3, 7)
)
FAIR_MEAN_MATCHES = 6 / 7
FAIR_MATCH_VARIANCE = 6 * (6 / 42) * (36 / 42) * (36 / 41)
TRAIN_PREFIX_ROWS = 1003
TRAIN_FIRST_SOURCE_ROW = 103
TRAIN_LAST_SOURCE_ROW = 1008
TRAIN_ROWS = 902
TRAIN_START = "2016-08-30"
TRAIN_END = "2022-11-12"
WARMUP = 450
POOL_SIZE = 2000
SEED = 162
PRIOR_DRAWS = 100


def fair_range_ratio_probabilities() -> dict[Fraction, float]:
    """Exact fair ratio probabilities for odd-triplet span / even-triplet span."""
    odd_spans = Counter(
        max(triplet) - min(triplet)
        for triplet in combinations(range(1, 42, 2), 3)
    )
    even_spans = Counter(
        max(triplet) - min(triplet)
        for triplet in combinations(range(2, 43, 2), 3)
    )
    triplet_pairs = comb(21, 3) ** 2
    ratio_counts: Counter[Fraction] = Counter()
    for odd_span, odd_count in odd_spans.items():
        for even_span, even_count in even_spans.items():
            ratio_counts[Fraction(odd_span, even_span)] += odd_count * even_count
    if sum(ratio_counts.values()) != triplet_pairs:
        raise AssertionError("Fair range ratios do not cover all 3/3 tickets")
    return {ratio: count / triplet_pairs for ratio, count in ratio_counts.items()}


FAIR_RANGE_RATIO = fair_range_ratio_probabilities()


class XorShift32:
    """Small reproducible generator used for the existing candidate-pool study."""

    def __init__(self, seed: int):
        self.state = seed & 0xFFFFFFFF

    def rand(self) -> float:
        self.state ^= (self.state << 13) & 0xFFFFFFFF
        self.state &= 0xFFFFFFFF
        self.state ^= self.state >> 17
        self.state ^= (self.state << 5) & 0xFFFFFFFF
        self.state &= 0xFFFFFFFF
        return self.state / 4294967296.0

    def ticket(self) -> tuple[int, ...]:
        numbers: set[int] = set()
        while len(numbers) < 6:
            numbers.add(1 + int(self.rand() * 42))
        return tuple(sorted(numbers))


def load_training_partition(data_path: Path = DEFAULT_DATA) -> pd.DataFrame:
    """Read only the first 1,003 rows and return the approved 902-row train set."""
    frame = pd.read_csv(data_path, nrows=TRAIN_PREFIX_ROWS)
    required = {"source_row", "draw_date", "record_status", *NUMBER_COLUMNS}
    if not required.issubset(frame.columns):
        raise ValueError(f"Dataset is missing columns: {sorted(required - set(frame.columns))}")
    train = frame[frame["source_row"].between(TRAIN_FIRST_SOURCE_ROW, TRAIN_LAST_SOURCE_ROW)].copy()
    if len(train) != TRAIN_ROWS:
        raise ValueError(f"Expected {TRAIN_ROWS} training records, found {len(train)}")
    train["draw_date"] = pd.to_datetime(train["draw_date"], errors="raise")
    train.sort_values(["draw_date", "source_row"], inplace=True)
    dates = train["draw_date"].dt.strftime("%Y-%m-%d")
    if [dates.iloc[0], dates.iloc[-1]] != [TRAIN_START, TRAIN_END]:
        raise ValueError("Training dates do not match the approved split")
    if train["draw_date"].duplicated().any() or train["source_row"].duplicated().any():
        raise ValueError("Training data contains duplicate draw dates or source rows")
    if not train["record_status"].eq("valid").all():
        raise ValueError("Training data contains a non-valid draw")
    if train.loc[:, NUMBER_COLUMNS].isna().any().any():
        raise ValueError("Training data contains a missing ball")
    numbers = [tuple(sorted(map(int, row))) for row in train.loc[:, NUMBER_COLUMNS].to_numpy()]
    for ticket in numbers:
        if len(set(ticket)) != 6 or any(not 1 <= value <= 42 for value in ticket):
            raise ValueError("Training data contains an invalid 6/42 line")
    train["numbers"] = numbers
    return train.reset_index(drop=True)


def range_ratio(ticket: tuple[int, ...]) -> Fraction:
    """Return the span of the odd triplet divided by the even triplet span."""
    odds = [number for number in ticket if number % 2]
    evens = [number for number in ticket if number % 2 == 0]
    if len(ticket) != 6 or len(odds) != 3 or len(evens) != 3:
        raise ValueError("Range ratio requires exactly three odd and three even numbers")
    return Fraction(max(odds) - min(odds), max(evens) - min(evens))


def binomial_upper_tail(trials: int, observed: int, probability: float) -> float:
    """Exact upper-tail probability using a stable binomial recurrence."""
    if trials < 0 or not 0 <= observed <= trials or not 0 <= probability <= 1:
        raise ValueError("Invalid binomial inputs")
    if probability == 0:
        return float(observed == 0)
    if probability == 1:
        return 1.0
    term = (1 - probability) ** trials
    tail = 0.0
    for successes in range(trials + 1):
        if successes >= observed:
            tail += term
        if successes < trials:
            term *= (trials - successes) / (successes + 1) * probability / (1 - probability)
    return tail


class PatternHistory:
    def __init__(self) -> None:
        self.parity_counts = [0] * 7
        self.range_ratios: Counter[Fraction] = Counter()
        self.draw_count = 0

    def add(self, ticket: tuple[int, ...]) -> None:
        odd_count = sum(number % 2 for number in ticket)
        self.parity_counts[odd_count] += 1
        if odd_count == 3:
            self.range_ratios[range_ratio(ticket)] += 1
        self.draw_count += 1

    def score(self, ticket: tuple[int, ...]) -> float:
        """Smoothed parity likelihood plus conditional 3/3 range-ratio likelihood."""
        odd_count = sum(number % 2 for number in ticket)
        fair_parity_probability = FAIR_PARITY[odd_count]
        estimated_parity_probability = (
            self.parity_counts[odd_count] + PRIOR_DRAWS * fair_parity_probability
        ) / (self.draw_count + PRIOR_DRAWS)
        score = log(estimated_parity_probability / fair_parity_probability)
        if odd_count == 3:
            ratio = range_ratio(ticket)
            fair_ratio_probability = FAIR_RANGE_RATIO[ratio]
            prior_three_three_count = PRIOR_DRAWS * FAIR_PARITY[3]
            observed_three_three_count = self.parity_counts[3]
            estimated_ratio_probability = (
                self.range_ratios[ratio] + prior_three_three_count * fair_ratio_probability
            ) / (observed_three_three_count + prior_three_three_count)
            score += log(estimated_ratio_probability / fair_ratio_probability)
        return score


def backtest(
    training: pd.DataFrame,
    *,
    warmup: int = WARMUP,
    pool_size: int = POOL_SIZE,
    seed: int = SEED,
) -> tuple[list[dict], dict]:
    """Walk forward. Score each ticket from earlier draws, then reveal its result."""
    if not 100 <= warmup < len(training):
        raise ValueError("Warmup must be at least 100 and leave draws to evaluate")
    if pool_size < 100:
        raise ValueError("Candidate pool must have at least 100 tickets")
    history = PatternHistory()
    for ticket in training["numbers"].iloc[:warmup]:
        history.add(ticket)

    random_source = XorShift32(seed)
    predictions: list[dict] = []
    for index in range(warmup, len(training)):
        candidate_pool = [random_source.ticket() for _ in range(pool_size)]
        scores = [history.score(ticket) for ticket in candidate_pool]
        selected = candidate_pool[int(np.argmax(scores))]
        actual = training.iloc[index]["numbers"]
        actual_set = set(actual)
        for method, ticket in (
            ("Random candidate", candidate_pool[0]),
            ("Parity + odd/even range ratio", selected),
        ):
            hits = len(actual_set.intersection(ticket))
            predictions.append({
                "draw_date": training.iloc[index]["draw_date"].strftime("%Y-%m-%d"),
                "method": method,
                "ticket": "-".join(f"{number:02d}" for number in ticket),
                "matches": hits,
                "three_or_more": int(hits >= 3),
            })
        history.add(actual)

    summary = {}
    evaluation_draws = len(training) - warmup
    for method in ("Random candidate", "Parity + odd/even range ratio"):
        rows = [row for row in predictions if row["method"] == method]
        total_matches = sum(row["matches"] for row in rows)
        three_plus = sum(row["three_or_more"] for row in rows)
        z_score = (total_matches - evaluation_draws * FAIR_MEAN_MATCHES) / sqrt(
            evaluation_draws * FAIR_MATCH_VARIANCE
        )
        summary[method] = {
            "draws": evaluation_draws,
            "average_matches": total_matches / evaluation_draws,
            "three_plus_count": three_plus,
            "three_plus_rate": three_plus / evaluation_draws,
            "four_plus_count": sum(row["matches"] >= 4 for row in rows),
            "five_plus_count": sum(row["matches"] >= 5 for row in rows),
            "jackpot_count": sum(row["matches"] == 6 for row in rows),
            "fair_average_matches": FAIR_MEAN_MATCHES,
            "fair_three_plus_rate": FAIR_THREE_PLUS,
            "upper_tail_binomial_p_for_three_plus": binomial_upper_tail(
                evaluation_draws, three_plus, FAIR_THREE_PLUS
            ),
            "upper_tail_normal_p_for_average_matches": 0.5 * erfc(z_score / sqrt(2)),
        }
    return predictions, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-csv", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--warmup", type=int, default=WARMUP)
    parser.add_argument("--pool-size", type=int, default=POOL_SIZE)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    training = load_training_partition(args.input_csv)
    predictions, summary = backtest(
        training, warmup=args.warmup, pool_size=args.pool_size, seed=args.seed
    )
    print(json.dumps({"summary": summary, "predictions": predictions}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
