# Research experiment contract

`research_gate.py` reviews **externally executed** candidates. It does not train,
launch a critic, terminate processes, edit code, or restore files. Run it before
adopting a candidate. Existing coverage and final quality gates remain required.

## Reproducible example

```bash
python scripts/demo_research.py --output-dir work/research-demo
# Execute the command printed above. Exit 0 = keep, 2 = discard, 1 = invalid evidence.
```

The example writes every input file and a complete JSON contract using constructed
numbers. It is a schema example, not a performance benchmark. Re-running refuses
to overwrite it; choose a new directory.

## Contract: freeze before search

All evidence paths are relative to the contract directory and must stay inside it.
Record its SHA-256 in the task plan and pass it as `--contract-sha256`; do not
recompute an approved hash after changing the contract to make a candidate pass.

| Field | Meaning |
|---|---|
| `baseline` | Initial report `{path, sha256}` |
| `protected` | Relative path → SHA-256 of evaluator, split manifest, labels, metric/acceptance definitions and architecture files when architecture is fixed |
| `editable` | Complete file inventory permitted to change; reports snapshot every file hash |
| `context` | Identical dataset, evaluator, environment, metric and budget-definition identifiers in both reports |
| `direction` | `max` for accuracy-like metric; `min` for error-like metric |
| `validation_groups` | At least two predeclared validation groups; do not call these a blind test |
| `min_repeats` | At least 2 independent training repeat seeds; 3 or more preferred |
| `budget_units` | Same completed training steps, examples or other explicitly defined unit for every paired run |
| `max_seconds_per_run` | Elapsed-time ceiling in seconds; document startup/validation inclusion |
| `max_trials` | Largest accepted trial index; include discarded candidates in history |
| `edit_budget_start`, `anneal_every` | Independent-edit budget is `max(1, start - floor((trial-1)/every))` |
| `min_gain`, `noise_multiplier` | Gain must exceed both minimum practical gain and multiplier × paired standard error |
| `max_group_drop` | Maximum permitted mean loss in any validation group, in metric units |
| `max_cost_ratio` | Candidate mean cost ceiling relative to incumbent; define cost unit in task plan |

This implementation uses equal-weight validation groups and one primary score.
Put other absolute constraints in the existing multi-objective quality gate. It
does not reproduce autoresearch's exact wall-clock stopping protocol: adapters
must actually enforce runtime limits and collect timings. Here, equal completed
budgets and the elapsed-time ceiling are verified from reported evidence.

## Reports, request and critic

Baseline/candidate reports contain `split: "val"`, `context`, `files` (editable
path → hash), and `runs`. Each run has unique integer `seed`, all named group
`scores`, nonnegative `cost`, `seconds`, and matching `budget_units`. Current
candidate file bytes are checked. Historical baseline files need not overwrite
the current workspace; their snapshots remain in hashed reports.

Request contains contract hash, 1-based `trial`, full ordered prior decision
references in `history`, `hypothesis`, `baseline`, `candidate`, `critic`, and
`edits: [{paths: [...], rationale: "..."}]`. Baseline must equal the most recent
kept candidate, or the initial baseline if none was kept. Reusing the exact same
hypothesis (case insensitive) is discarded. Semantic duplicates still require
Agent review. Edit units are semantic changes, not file counts; the critic must
check that multiple ideas were not disguised as one edit.

The critic is an externally written, hashed JSON artifact containing
`candidate_sha256`, `reviewer`, `rationale`, `approved` and `benchmark_specific`.
It should explain whether any code branches on validation filenames, answers,
benchmark names or known examples. Approval must be boolean true and
benchmark_specific boolean false. File existence is **not** proof that a
competent independent review occurred.

Decision output is exclusive-created (never overwritten), includes hashes of
request and gate tool, gain/noise/group/cost diagnostics and reasons. Keep the
source logs and predictions alongside it. A discarded candidate must be reverted
by the caller in an isolated checkout, preserving its evidence. Invalid or crashed
runs need an external failure log and bounded retry policy; this tool is not a
process supervisor or crash-resume engine.

## Statistical and security boundaries

The paired standard error is a **heuristic noise floor**, not a significance
test or a sequential confidence guarantee. Reusing validation data over many
trials can overfit; freeze a separate final test, never feed its errors back into
this search, and report all trials. Repeat seeds must be independent runs, not
adjacent video frames. Validation groups used in selection are not OOD evidence.

Hashes catch accidental changes relative to the declared contract. A malicious
caller could replace contract, history or reports together. There is no trusted
attestation, sandbox, automatic authenticity check, or proof of label correctness.
Only declared files are audited; use isolated worktrees and review the actual
diff for undeclared executable dependencies. Do not advertise tamper-proof RSI.
