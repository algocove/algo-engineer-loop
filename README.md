<div align="center">

<img src="assets/hero.svg" alt="Algorithm Engineer Loop — Your general-purpose algorithm engineering assistant" width="100%" />

# Algorithm Engineer Loop

**Your general-purpose algorithm engineering assistant.**

Turn a real-world requirement into a defined problem, a controlled experiment, and a verifiable result.

[![Core tests](https://github.com/algocove/algo-engineer-loop/actions/workflows/tests.yml/badge.svg)](https://github.com/algocove/algo-engineer-loop/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Core](https://img.shields.io/badge/Core-standard_library-16877A)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [Français](README.fr.md)

[Quick start](#quick-start) · [Capabilities](#capabilities) · [Research loop](#controlled-research-not-unbounded-self-modification) · [Agent entry](SKILL.md)

</div>

## Start with the problem

“It misreads in the dark.” “The output jumps.” “Inference is too slow.”
“We have thousands of recordings, but only a few hundred reviewed frames.”

Describe the requirement. The host AI Agent inspects your existing system, defines
inputs, outputs and constraints, selects an engineering route, and uses the tools
here to test hypotheses and record what remains unresolved.

**This is an Agent skill and engineering toolkit, not a standalone chatbot or a
bundled training platform.** It provides 21 task definitions, deterministic
analysis tools and evidence gates. Domain trainers, synthesis engines and deployment
adapters come from your project. A task definition is not a working trainer.

```mermaid
flowchart LR
    A[Your requirement] --> B[Task and data contract]
    B --> C[Baseline and error diagnosis]
    C --> D[Bounded candidate experiment]
    D --> E{Evidence supports keeping it?}
    E -- No --> F[Record failure and restore incumbent]
    F --> C
    E -- Yes --> G[Expand real-data coverage]
    G --> C
    G --> H[Full-pool review and frozen test]
    H --> I[Quality, speed and deployment gates]
```

## See the tools work

![Actual CLI results replayed as an illustrated demo; English captions](assets/assistant-demo.gif)

The animation replays actual CLI outputs on **constructed fixtures**, with English
captions. It is not a live application recording or a real-model benchmark.
[Raw requests and results](assets/showcase-evidence.json) · [Static preview](assets/demo-poster.png).

![Domain gap, risk versus coverage, and multi-objective acceptance](assets/optimization-reports.png)

These reproducible example charts show **what to measure**, not claimed performance:
missing scenario coverage, rejection trade-offs, and a candidate that fails latency
despite meeting quality. No paper's benchmark gains are attributed to this project.

## Quick start

Python **3.12+**. Core commands require no GPU, API key or ML framework.

```bash
git clone https://github.com/algocove/algo-engineer-loop.git
cd algo-engineer-loop
python -m unittest discover -s tests -v
python scripts/demo_optimization.py --output-dir work/optimization-demo
python scripts/demo_research.py --output-dir work/research-demo
# Run the research-gate command printed by the last command.
```

Demos refuse to overwrite their output directories. Use a fresh directory for a
second run.

If you try the project, [share what worked or where you got stuck](https://github.com/algocove/algo-engineer-loop/issues/1).

Give a host Agent this prompt:

> Use algo-engineer-loop. My problem is **[requirement]**. Data: **[path]**.
> Existing implementation: **[path]**. Constraints: **[quality, latency, device,
> budget]**. Read SKILL.md, inspect the current system, establish a reproducible
> baseline and iterate with evidence. Do not present subset success as full-pool
> completion. Report unresolved issues.

```bash
python scripts/task_catalog.py --type forecasting
python scripts/harness_state.py init --task-dir work/example --task-id example --task-type forecasting --requirement "Forecast a signal under a latency budget"
```

Install the **whole repository**, not only SKILL.md, into a skill directory supported
by your Agent, or ask it to read the repository directly. Devcontainer and CI
configuration are included; they do not provision a GPU. Core documentation is
English/Chinese; README navigation is available in five languages.

## Capabilities

| Working tool | Engineering question | Boundary |
|---|---|---|
| `coverage_gate.py`, `sample_gate.py` | Have we really covered the declared pool? | Checks manifests and evidence, not truth authenticity |
| `optimization.py select` | What should we review next? | Group-balanced uncertainty selection, not a substitute for full coverage |
| `optimization.py ablate` | Which isolated change helped? | Same-context single-factor comparison |
| `optimization.py domain-gap` | What is missing from synthetic data? | Slice counts/error rates, not an image generator |
| `optimization.py calibrate` | How much rejection risk can we accept? | ECE/Brier and threshold selection, not learned recalibration |
| `optimization.py gate` | Are all quality/resource constraints met? | Missing metrics fail |
| `optimization.py regression` | Did known groups regress? | Paired IDs and labels, not unlabeled drift detection |
| `research_gate.py` | Should we retain this experimental candidate? | Bounded, hashed evidence review; no automatic training or LLM critic |
| `harness_state.py` | Where do we resume? | Phase records and evidence gates, not a process supervisor |

### 21 task routes

| Domain | Tasks |
|---|---|
| Vision | Detection, classification/multilabel, segmentation, tracking, pose, OCR |
| Numbers and signals | Health-bar regression, regression, forecasting, temporal events |
| Retrieval and decisions | Retrieval, anomaly detection, recommendation/ranking |
| Language and audio | NLP, RAG, audio events, speech transcription |
| Cross-modal and engineering | Multimodal fusion, compression, synthesis, deployment |

[Task catalog](workflows/task-catalog.md) · [Adapter contract](contracts/task-adapter.md).
New training routes require actual runner/evaluator adapters before proceeding.

## Controlled research, not unbounded self-modification

Inspired by [autoresearch](https://github.com/karpathy/autoresearch),
[Google Research RRSI](https://github.com/google-research/rrsi) and
[AI Scientist](https://github.com/SakanaAI/AI-Scientist):

1. Freeze evaluator, data split, metric definitions and a comparable resource budget.
2. Propose a falsifiable change, check history, and declare independent edits.
3. Gradually reduce the permitted edit count; obtain a candidate-specific critic review.
4. Compare paired repeat seeds and all predeclared validation groups.
5. Keep only gains beyond practical/noise floors without excessive cost or group loss.
6. Record kept/discarded trials and continue from the accepted incumbent.

The gate checks SHA-256 artifacts and declared file changes, contract identity,
complete decision history, edit budgets, paired seeds, validation-only selection,
gain floors, group regressions and cost limits. **The caller** still executes
training, enforces process timeouts, reviews semantic leakage and restores rejected
code. Statistical noise checks are heuristics, not significance guarantees.

[Research foundations and differences](docs/research-foundations.md) ·
[Workflow](workflows/research.md) · [JSON contracts and trust boundaries](contracts/research.md).

## Full coverage is a contract

![Illustrative cumulative unique-sample doubling schedule](assets/coverage-schedule.png)

*A planned coverage schedule, not a completed experiment.*

Raw pool ≠ selected subset ≠ training set ≠ frozen test.
Unique real development samples double per expansion round until the entire
declared pool is covered. Augmentations and synthetic copies do not inflate that
count. Unknown, uncropped and unresolved quarantined samples remain outstanding.

Within a controlled experiment the dataset stays fixed. When expanding it,
create a new research contract and re-evaluate the incumbent. Final full-pool
review and independent frozen-test evaluation are separate obligations; test
errors must never become tuning input under the same test designation.

```bash
python scripts/coverage_gate.py --task-dir work/my-task --partial
python scripts/coverage_gate.py --task-dir work/my-task --final
```

These commands require real contracts and evidence; failing on absent evidence is
intentional. [Full-pool protocol](workflows/full-pool.md).

## Repository map

```text
SKILL.md       Agent entry and routing
contracts/     Task, adapter, optimization and research inputs
workflows/     P0–P9, full-pool processing and controlled research
adapters/      External tool and compute interfaces
evidence/      Acceptance and provenance rules
scripts/       Runnable standard-library tools
tests/         Isolated regression tests
assets/        Reproducible illustrative diagrams and demo
docs/          Research attribution and launch materials
```

## Contribute and reproduce

Useful contributions include a real task adapter, a redacted failure case, a gate
regression test or a translation correction. Include exact commands and evidence;
avoid unverifiable accuracy claims. Keep recordings, labels, credentials, host
configuration and checkpoints out of Git.

Optional chart regeneration: install `Pillow` and `matplotlib`, then run
`python scripts/render_showcase.py --font /path/to/latin-font.ttf`. These are not
core dependencies. README translations describe the same capabilities and limits;
the English README is the reference overview, not a claim that all manuals are translated.

[Agent entry](SKILL.md) · [Engineering contracts](contracts/optimization.md) ·
[Launch drafts](docs/launch-kit.md) · [Public launch plan](docs/public-launch-plan.md).

**License:** no open-source license has been selected yet. Public repository
visibility alone does not grant an open-source license; choose one before
promoting the project as open source.
