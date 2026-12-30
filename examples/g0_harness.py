"""Small command line adapter for the Lotto 6/42 G0 generator."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from magic_lotto.application.use_cases.generate_g0 import generate_g0_lines
from magic_lotto.research.g0_uniform import (
    DISTINCT_SETS,
    INDEPENDENT_WITH_REPLACEMENT,
)


def build_payload(count: int, mode: str) -> dict:
    """Return the generator's schema-labelled result as a JSON-ready value."""
    return generate_g0_lines(count, sampling_mode=mode).to_dict()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate uniform Lotto 6/42 lines using G0."
    )
    parser.add_argument("--count", type=int, default=3, help="Number of lines (1 to 100)")
    parser.add_argument(
        "--mode",
        choices=(INDEPENDENT_WITH_REPLACEMENT, DISTINCT_SETS),
        default=INDEPENDENT_WITH_REPLACEMENT,
        help="Allow repeated lines or request distinct lines",
    )
    args = parser.parse_args(argv)
    try:
        payload = build_payload(args.count, args.mode)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
