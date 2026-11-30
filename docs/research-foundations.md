# Research foundations and explicit adaptations

Reviewed 2026-11-30. These are inspirations, not dependencies, affiliations or
claims that this project reproduces their published benchmark results. No upstream
implementation code was copied for the research gate.

| Primary source | Useful mechanism | Our adaptation | Deliberate boundary |
|---|---|---|---|
| [Karpathy autoresearch](https://github.com/karpathy/autoresearch), [program.md](https://github.com/karpathy/autoresearch/blob/master/program.md) | Baseline, narrow editable surface, fixed experiment budget, keep/discard records | Explicit editable/protected inventories, comparable budgets, hashed decision history | General task adapters; no assumption that five-minute language-model training suits every task |
| [Google Research RRSI](https://github.com/google-research/rrsi), [paper v3](https://arxiv.org/html/2609.24972v3) | Regularize harness evolution via edit budgets, history, critic and pruning | Annealed edit count, repeated-hypothesis check, externally supplied critic, gain/noise/group/cost checks | Heuristic gate, not an RRSI benchmark reproduction; no automatic LLM critic or pruner |
| [Sakana AI Scientist](https://github.com/SakanaAI/AI-Scientist) | Task templates, baseline experiments and reproducible outputs/plots | Existing task adapters plus explicit artifacts and evidence-backed reports | No automatic scientific-paper generation or claim of independent discovery |

“Google RSI” is interpreted here as **Regularized Recursive Self-Improvement of
Agent Harnesses (RRSI)**, Peng Xia et al., arXiv:2609.24972. The paper concerns
improvement of a harness around a frozen model, not a guarantee that recursively
training any detector improves real-world accuracy.

The source mechanisms are translated into a conservative engineering workflow.
The project-specific additions remain essential: full real-pool denominators,
doubling unique development coverage, real/synthetic split rules, frozen test
discipline, and multi-objective deployment acceptance.

Read [workflow](../workflows/research.md), [executable evidence contract](../contracts/research.md),
and run `python -m unittest discover -s tests -v`. Synthetic fixtures demonstrate
failure detection; they cannot establish better accuracy, reduced cost or stronger
generalization on a real application. Those claims require a real paired case study.
