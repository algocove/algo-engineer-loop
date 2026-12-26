# Contributing to Algo Engineer Loop

Thanks for considering a contribution. The project prioritizes reproducible engineering evidence over unverified performance claims.

## Before opening an issue

- Search existing issues and discussions.
- Describe the real engineering problem and the task domain.
- Include the exact command, expected result, actual result, and relevant environment details.
- Share only data, logs, screenshots, and code that you are authorized to publish.
- Remove credentials, private datasets, customer information, internal hostnames, and proprietary model artifacts.

## Good first contributions

- Add or improve a task definition with explicit inputs, outputs, metrics, and limitations.
- Add a deterministic regression test for a gate or CLI behavior.
- Add a real adapter for an existing trainer or evaluator, including a runnable example.
- Improve a workflow document with exact reproduction commands.
- Fix a translation while preserving the English reference semantics.

## Evidence required for algorithm or evaluation changes

For changes that affect task routing, metrics, optimization, coverage, or research gates, include:

1. A concise problem statement and intended behavior.
2. A minimal reproducible fixture or a redacted real case.
3. Tests covering the expected behavior and at least one failure case.
4. The exact command used to run the tests.
5. Any change to metric definitions, thresholds, data contracts, or trust boundaries.
6. Known limitations and compatibility impact.

Do not claim a model accuracy improvement unless it is measured on an authorized, documented dataset with a comparable baseline, fixed evaluation protocol, and disclosed compute budget.

## Pull request checklist

- [ ] The change is scoped and documented.
- [ ] Tests pass: `python -m unittest discover -s tests -v`.
- [ ] New behavior has regression tests.
- [ ] No credentials, private data, checkpoints, or generated task outputs are committed.
- [ ] Public claims match the implemented behavior.
- [ ] Any third-party code, data, or assets have compatible licenses and attribution.

## Development

The core toolkit targets Python 3.12+ and uses the standard library for core commands. Optional integrations and task-specific trainers may require additional dependencies; document them separately. Run the full test suite before submitting a pull request.

By submitting a contribution, you agree that your contribution is offered under the repository's Apache License 2.0, subject to any separate written agreement with the project owner.
