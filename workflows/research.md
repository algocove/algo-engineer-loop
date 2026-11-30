# Controlled research inside the engineering loop

Use this workflow when a task needs several competing algorithm, data, synthesis,
augmentation or harness changes. For a straightforward bug fix, use the ordinary
workflow. Read the [contract](../contracts/research.md) only when running experiments.

1. **Baseline first.** Confirm the actual inference chain and failure slices.
   Lock data, evaluator, label meanings, split and resource budget. Fix architecture
   when requested. Record a reproducible baseline on multiple repeat seeds.
2. **Propose from evidence.** State one falsifiable hypothesis and expected failure
   slice. Inspect prior trials; a failed idea needs materially new evidence before
   retry. Prefer data/synthesis/preprocessing changes when that is the diagnosed
   cause; do not assume every problem needs a larger model.
3. **Constrain scope.** Use a fresh candidate worktree or copy. Early rounds may
   bundle a few declared independent edits; later rounds reduce to one. This is
   a configurable engineering adaptation of RRSI, not its reference implementation.
4. **Critic before expensive runs.** Inspect the actual diff for benchmark-specific
   rules, label leakage and hidden architecture changes. After execution bind the
   review to the exact candidate report hash. Changing the candidate invalidates
   the review. The Agent or an authorized reviewer supplies this artifact.
5. **Execute equal budgets.** The existing task runner handles training, timeouts,
   GPU allocation, checkpoints and logs. Compare identical data/evaluator/environment
   and paired seeds. Do not let candidate runs silently consume more training steps.
6. **Select with `research_gate.py`.** Keep only gains beyond practical/noise floors,
   without unacceptable group loss or cost increase. Save every decision. Continue
   from the last kept candidate; discard means restore code/model, not delete logs.
7. **Prune by experiment.** Periodically propose removal of an earlier component.
   Run the same paired evaluation and cost checks. Current automatic gate requires
   positive score gain, so score-neutral cost-saving pruning needs an explicitly
   predeclared cost-primary contract; it is not auto-approved by an LLM opinion.
8. **Broaden coverage.** Distinguish a fixed-data experiment from a data-expansion
   round. Within an experiment freeze data; when expanding the development pool,
   create a new contract and re-evaluate the incumbent on that pool. Real unique
   development samples still double per expansion round until fully covered.
9. **Stop honestly.** At trial/resource limit, save incumbent and unresolved cases.
   A kept experiment is not final acceptance. Complete full-pool review, frozen-test
   evaluation, quality/performance gates and deployment checks before completion.

For harness edits, never edit the gate/evaluator used to judge the same candidate.
Evaluate proposed gate changes separately with regression tests and an approved
contract version. Promotions, publishing and production replacement still require
their task-specific authorization.
