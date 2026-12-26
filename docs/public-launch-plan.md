# Public launch plan / 公开后的宣传方案

Positioning: **Your general-purpose algorithm engineering assistant — from a
real requirement to a controlled experiment and a verifiable result.**

This document contains preparation and draft ideas. No posts have been published,
no invitations sent, and no repository visibility changed by writing it.

## Before calling it open source

- The owner selected [Apache License 2.0](../LICENSE). Confirm the license is
  on the default branch before describing it as open source. Separately check
  third-party assets and demo-data rights.
- Run the documented setup on a clean environment and verify CI. Keep the one-command
  fixture demo free of API keys, GPU requirements and private company resources.
- Separate shipped tools, task definitions and future adapters in the release note.
- Publish one authorized real case with the same frozen data, actual baseline and
  candidate commands, seeds, quality, p95 latency, cost, failures and limitations.
  Existing charts are fixtures and must stay labelled as such.
- Check repository history for credentials and private material before visibility
  changes. Do not upload company videos, labels, weights or server addresses.

## Distribution by audience

| Channel | What to publish | How I can help | Boundary |
|---|---|---|---|
| GitHub release and Discussions | Runnable version, changelog, known limitations, feedback template | Prepare release text, examples and issue templates | Publish only after authorization |
| Hacker News / Show HN | A runnable engineering tool plus an honest technical account | Draft title, demo instructions and answers to technical questions | Follow [Show HN rules](https://news.ycombinator.com/showhn.html); no vote requests or landing-page-only submission |
| Technical articles | How subset-only evaluation fails; how contracts expose it | Write English/Chinese tutorial with reproducible commands and diagrams | Show observed evidence; no invented benchmarks |
| X, LinkedIn, relevant developer communities | Short problem-first demo and one result | Adapt drafts to audience and community rules | No unsolicited mass posts or fabricated testimonials |
| Bilibili / video tutorial | 60–90 second demo and a longer implementation walkthrough | Script, storyboard, captions and editable visuals | Distinguish actual recording from illustrated replay |
| Relevant ecosystem repositories | A genuinely compatible adapter or documentation contribution | Prepare a focused PR and reproduction evidence | No promotional issue spam; follow contribution guidelines |
| Small pilot group | 3–5 consenting engineers, each with a real failure case | Draft onboarding, collect structured feedback and improve setup | Invitations and messages require explicit authorization |

The Show HN guidelines prioritize something readers can actually try without
unnecessary sign-up friction; they discourage asking friends for votes. A release
or social post does not guarantee reach, adoption or stars.

## A practical first month

| Period | Deliverable | Useful measurement |
|---|---|---|
| Before launch | License decision, clean setup, working demo, one real case | Fresh-install pass/fail; time to first report |
| Week 1 | Public release, technical introduction, demo video | Unique trial feedback and reproducibility failures |
| Week 2 | Pilot fixes and first external adapter example | Number of users who finish a useful workflow |
| Week 3 | Failure-analysis article and transparent comparison | Reproduced results, meaningful issues and contributions |
| Week 4 | Consolidated release and documented lessons | Repeat usage, resolved issues, adapter contributions |

Use aggregate platform analytics where available; do not add tracking to users'
datasets or scripts without their consent. Stars are secondary to successful use.

## Ready-to-adapt copy

**Show HN title draft:**

> Show HN: Algo Engineer Loop — evidence gates for AI-assisted algorithm engineering

**English short introduction:**

> I built Algo Engineer Loop because an experiment looking good on a small subset
> does not mean the real task is finished. It helps a coding agent turn a requirement
> into a task contract, compare controlled experiments and account for the declared
> data pool. The core tools run with Python's standard library. There are 21 task
> definitions, not 21 bundled trainers; adapters connect your existing code. The
> README includes runnable fixture demos and explicit limitations. I'd especially
> value feedback on the contract and adapter design.

**中文介绍草稿：**

> 你的通用算法工程师助手：把“这个场景总识别错”“模型太慢”等实际需求，转成可执行、可验收的算法任务。它让AI Agent复用现有训练代码，以固定实验条件比较改动，记录失败，并检查数据是否真的全量覆盖。项目提供21种任务定义和可运行的分析工具，训练器通过适配器接入；不把几百张样本的成功宣传成全量问题已解决。

**60-second demonstration:**

1. 0–10s: Show a concrete requirement and the frozen acceptance contract.
2. 10–25s: Run a candidate that improves mean quality but regresses a group.
3. 25–40s: Show its rejection reason, then inspect a valid candidate's evidence.
4. 40–50s: Show why a successful candidate still needs complete coverage and final test.
5. 50–60s: Give the runnable command and invite adapter feedback.

Until a real paired case is published, label every number in this sequence as a
constructed demonstration. Do not claim Google/Sakana endorsement, affiliation,
paper reproduction or better performance than their systems.
