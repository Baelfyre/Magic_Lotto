"""Check the example adapter and its command line contract."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from examples.g0_harness import build_payload
from magic_lotto.domain.combination_642 import validate_combination
from magic_lotto.research.g0_uniform import DISTINCT_SETS, INDEPENDENT_WITH_REPLACEMENT


ROOT = Path(__file__).resolve().parents[1]


class G0HarnessTests(unittest.TestCase):
    def test_payload_matches_generator_contract(self):
        for mode in (INDEPENDENT_WITH_REPLACEMENT, DISTINCT_SETS):
            with self.subTest(mode=mode):
                payload = build_payload(5, mode)
                self.assertEqual(payload["algorithm_id"], "G0")
                self.assertEqual(payload["game_id"], "lotto-6-42")
                self.assertEqual(payload["schema_version"], "1.0")
                self.assertEqual(payload["sampling_mode"], mode)
                self.assertEqual(payload["line_count"], 5)
                self.assertEqual(len(payload["ticket_lines"]), 5)
                for line in payload["ticket_lines"]:
                    self.assertEqual(tuple(line), validate_combination(line))
                if mode == DISTINCT_SETS:
                    self.assertEqual(len({tuple(line) for line in payload["ticket_lines"]}), 5)

    def test_cli_outputs_json(self):
        result = subprocess.run(
            [sys.executable, "-m", "examples.g0_harness", "--count", "4", "--mode", DISTINCT_SETS],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["line_count"], 4)
        self.assertEqual(payload["sampling_mode"], DISTINCT_SETS)
        self.assertEqual(result.stderr, "")

    def test_cli_rejects_invalid_input(self):
        for args in (["--count", "0"], ["--count", "101"], ["--count", "abc"], ["--mode", "G1"]):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, "-m", "examples.g0_harness", *args],
                    cwd=ROOT, capture_output=True, text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
