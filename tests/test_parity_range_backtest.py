"""Synthetic tests for parity-specific range-ratio scoring."""

import unittest
import tempfile
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import pandas as pd

from scripts.parity_range_backtest import (
    FAIR_PARITY,
    FAIR_RANGE_RATIO,
    PatternHistory,
    XorShift32,
    backtest,
    binomial_upper_tail,
    load_training_partition,
    range_ratio,
)


class ParityRangeBacktestTests(unittest.TestCase):
    def test_fair_ratio_probabilities_cover_all_three_three_lines(self):
        self.assertAlmostEqual(sum(FAIR_RANGE_RATIO.values()), 1.0)
        self.assertAlmostEqual(
            sum(probability for ratio, probability in FAIR_RANGE_RATIO.items() if ratio > 1),
            sum(probability for ratio, probability in FAIR_RANGE_RATIO.items() if ratio < 1),
        )
        self.assertGreater(FAIR_RANGE_RATIO[Fraction(1, 1)], 0)
        self.assertAlmostEqual(sum(FAIR_PARITY), 1.0)

    def test_range_ratio_uses_each_parity_triplet_span(self):
        self.assertEqual(range_ratio((1, 2, 3, 4, 5, 6)), Fraction(1, 1))
        self.assertEqual(range_ratio((1, 2, 4, 5, 6, 9)), Fraction(2, 1))
        with self.assertRaises(ValueError):
            range_ratio((1, 2, 3, 4, 6, 8))

    def test_history_scores_a_learned_ratio_above_its_fair_prior(self):
        history = PatternHistory()
        ticket = (1, 2, 3, 4, 5, 6)
        prior_score = history.score(ticket)
        for _ in range(30):
            history.add(ticket)
        self.assertGreater(history.score(ticket), prior_score)

    def test_binomial_tail_matches_expected_three_plus_probability(self):
        self.assertAlmostEqual(
            binomial_upper_tail(452, 17, 0.02906466256915551),
            0.1713798681627132,
            places=10,
        )

    def test_xorshift_candidates_are_valid_and_repeatable(self):
        first = XorShift32(162)
        second = XorShift32(162)
        for _ in range(10):
            a = first.ticket()
            b = second.ticket()
            self.assertEqual(a, b)
            self.assertEqual(tuple(sorted(set(a))), a)
            self.assertTrue(all(1 <= number <= 42 for number in a))

    def test_loader_stops_before_validation_rows(self):
        rows = []
        start = date(2016, 8, 30)
        for source_row in range(2, 103):
            numbers = [((source_row + offset) % 42) + 1 for offset in range(6)]
            rows.append({
                "source_row": source_row,
                "draw_date": (start - timedelta(days=103 - source_row)).isoformat(),
                "record_status": "valid",
                **{f"number_{i + 1}": number for i, number in enumerate(numbers)},
            })
        training_sources = [
            source_row for source_row in range(103, 1009)
            if source_row not in {200, 300, 400, 990}
        ]
        for index, source_row in enumerate(training_sources):
            numbers = [((index + offset) % 42) + 1 for offset in range(6)]
            draw_date = start + timedelta(
                days=((date(2022, 11, 12) - start).days * index) // (len(training_sources) - 1)
            )
            rows.append({
                "source_row": source_row,
                "draw_date": draw_date.isoformat(),
                "record_status": "valid",
                **{f"number_{i + 1}": number for i, number in enumerate(numbers)},
            })
        rows.append({
            "source_row": 1009,
            "draw_date": "2022-11-15",
            "record_status": "valid",
            **{f"number_{i + 1}": 0 for i in range(6)},
        })
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "draws.csv"
            pd.DataFrame(rows).to_csv(path, index=False)
            training = load_training_partition(path)
        self.assertEqual(len(training), 902)
        self.assertEqual(training["draw_date"].max().date().isoformat(), "2022-11-12")

    def test_backtest_is_deterministic_and_scores_only_earlier_draws(self):
        ticket = (1, 2, 3, 4, 5, 6)
        training = pd.DataFrame({
            "draw_date": pd.date_range("2020-01-01", periods=110),
            "numbers": [ticket] * 110,
        })
        predictions_a, summary_a = backtest(training, warmup=100, pool_size=100, seed=162)
        predictions_b, summary_b = backtest(training, warmup=100, pool_size=100, seed=162)
        self.assertEqual(predictions_a, predictions_b)
        self.assertEqual(summary_a, summary_b)
        self.assertEqual(len(predictions_a), 20)
        self.assertTrue(all(row["method"] == "Parity + odd/even range ratio"
                            for row in predictions_a[1::2]))
        self.assertTrue(all(row["draw_date"] >= "2020-04-10" for row in predictions_a))


if __name__ == "__main__":
    unittest.main()
