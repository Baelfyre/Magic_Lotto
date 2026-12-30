# G0 integration harness

The harness shows how to call the existing Lotto 6/42 uniform generator and read its output. It generates random valid lines. It does not train a model, read historical draws, or predict winning numbers.

## Run the example

From the repository root, using Python 3.10 or later:

```bash
python -m pip install -e .
python -m examples.g0_harness --count 3
python -m examples.g0_harness --count 3 --mode distinct_sets
```

The command prints JSON to the terminal. The numbers change on each run. No files are saved by the harness.

| Option | Behavior |
| --- | --- |
| `--count` | Number of lines, from 1 to 100. Defaults to 3. |
| `independent_with_replacement` | Default mode. A complete line can appear more than once. |
| `distinct_sets` | No repeated complete lines in the batch. Lines are no longer independent. |

Numbers within each line are always unique and sorted. The JSON includes `schema_version`, `game_id`, `algorithm_id`, `sampler_contract_version`, `sampling_mode`, `line_count`, and `ticket_lines`.

## Use it in Python

```python
from magic_lotto.application.use_cases.generate_g0 import generate_g0_lines
from magic_lotto.research.fair_probability import fair_exact_match_probability

result = generate_g0_lines(batch_size=3)
payload = result.to_dict()
lines = payload["ticket_lines"]
print(fair_exact_match_probability())  # 1/5245786
```

Use the existing entry point directly in an application. The example command is a local adapter, and it does not provide a web API. Keep the default random source for normal generation. The optional injected random source is intended for testing.

## Check the harness

```bash
python -m unittest discover -s tests -p "test_g0_harness.py"
python -m unittest discover -s tests -p "test_phase8a_g0.py"
```

## Limits

Every valid individual ticket has the same jackpot chance under a fair, independent draw. Generating more distinct lines covers more combinations and also costs more if purchased. The harness does not model the physical lottery machine or establish any predictive advantage.

Historical research methods and reports are documented in the [research guide](../research/README.md). They are not connected to G0. Do not treat their results as validated winning-number predictions. This example does not implement persistence, a hosted service, or production security controls.
