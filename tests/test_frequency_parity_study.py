"""Synthetic checks for frequent-number and parity combination counts."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.frequency_parity_study import (
    THREE_THREE_COMBINATIONS,
    multinomial_goodness_of_fit,
    read_train_and_validation,
    three_three_combination_counts,
)


class FrequencyParityStudyTests(unittest.TestCase):
    def test_every_three_three_combination_is_counted_once(self):
        higher_frequency = tuple(range(1, 22))
        counts = three_three_combination_counts(higher_frequency)
        self.assertEqual(sum(counts), THREE_THREE_COMBINATIONS)
        self.assertEqual(counts, tuple(reversed(counts)))

    def test_known_eight_odd_twelve_even_higher_group_counts(self):
        higher_frequency = (1, 3, 5, 7, 9, 11, 13, 15, *range(2, 26, 2))
        counts = three_three_combination_counts(higher_frequency)
        self.assertEqual(len(higher_frequency), 20)
        self.assertEqual(sum(number % 2 for number in higher_frequency), 8)
        self.assertEqual(counts, (24024, 175968, 470028, 595528, 377688, 113344, 12320))

    def test_small_group_simulation_is_reproducible_and_bounded(self):
        observed = (2, 7, 18, 25, 18, 7, 2)
        probabilities = (0.01, 0.08, 0.24, 0.34, 0.24, 0.08, 0.01)
        first = multinomial_goodness_of_fit(observed, probabilities, replicates=20_000, seed=162)
        second = multinomial_goodness_of_fit(observed, probabilities, replicates=20_000, seed=162)
        self.assertEqual(first, second)
        self.assertTrue(0 < first[1] <= 1)
        self.assertGreater(first[2], 0)

    def test_loader_stops_before_locked_suffix(self):
        header = "draw_date,record_status," + ",".join(f"number_{i}" for i in range(1, 7))
        rows = [
            "2016-08-01,valid,1,2,3,4,5,6",
            "2016-08-02,valid,7,8,9,10,11,12",
            "2016-08-30,valid,1,2,3,4,5,6",
            "2016-09-01,valid,7,8,9,10,11,12",
            "2016-09-03,valid,1,2,3,4,5,6",
            "2016-09-06,valid,7,8,9,10,11,12",
            "2024-10-24,valid,43,43,43,43,43,43",
        ]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data_path = root / "draws.csv"
            split_path = root / "splits.json"
            data_path.write_text("\n".join([header, *rows]) + "\n", encoding="utf-8")
            split_path.write_text(json.dumps({
                "games": {"lotto_6_42": {
                    "excluded_insufficient_history": 2,
                    "partitions": {
                        "train": {"row_count": 2, "start_date": "2016-08-30", "end_date": "2016-09-01"},
                        "validation": {"row_count": 2, "start_date": "2016-09-03", "end_date": "2016-09-06"},
                    },
                }},
            }), encoding="utf-8")
            training, validation = read_train_and_validation(data_path, split_path)
        self.assertEqual(len(training), 2)
        self.assertEqual(len(validation), 2)
        self.assertEqual(validation["draw_date"].max().date().isoformat(), "2016-09-06")


if __name__ == "__main__":
    unittest.main()
