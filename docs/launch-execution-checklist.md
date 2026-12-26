# Launch execution checklist

This checklist turns the public launch plan into a verifiable sequence. It is a planning document, not evidence that a channel has been published or that users have adopted the project.

## Release readiness

- [ ] Confirm the Apache-2.0 license and ownership of all bundled assets and demo fixtures.
- [ ] Run the complete test suite on a clean Python 3.12 environment.
- [ ] Run both demos into fresh output directories and retain their outputs.
- [ ] Check every README link and translated README against the English reference.
- [ ] Review the Git history for secrets, private data, and incompatible third-party assets.
- [ ] Confirm the project description, topics, and release notes.
- [ ] Record a real, authorized case study with baseline, candidate, fixed data split, seeds, quality, latency, cost, failure cases, and limitations. Until then, keep all fixture demonstrations labelled as constructed examples.

## Channel sequence

### 1. GitHub
- Add an Apache-2.0 license and contribution guide.
- Publish a versioned release only after clean-environment verification.
- Use GitHub Releases and Discussions for changelog, questions, and feedback.
- Track successful local reproductions, meaningful issues, adapter contributions, and repeat usage; stars are secondary.

### 2. Hacker News
- Submit a Show HN post only when a reader can clone and run the project without unnecessary sign-up or private infrastructure.
- Explain that the 21 entries are task definitions, not 21 bundled trainers.
- Label fixture demonstrations accurately.
- Do not ask for votes or coordinate artificial engagement.

### 3. Reddit and technical communities
- Participate only where project/tool sharing is allowed.
- Prefer a problem-led technical explanation with a runnable reproduction.
- Disclose that you are the author.
- Do not cross-post identical promotional text or send unsolicited mass messages.

### 4. X and LinkedIn
- Publish a short problem-first thread and a demo clip.
- Link to the exact runnable commands and known limitations.
- Do not imply endorsement by projects cited as research inspiration.
- Do not claim benchmark gains without a real paired evaluation.

### 5. Bilibili and YouTube
- Record a real terminal session, not only an illustrated replay.
- Show setup, command execution, generated report, and a failure gate.
- Include captions and a repository link.
- Clearly label constructed fixtures versus real project data.

## First-month experiment

| Window | Action | Evidence to collect |
|---|---|---|
| Days 1–3 | License, clean install, links, release readiness | CI result, test log, demo outputs |
| Days 4–7 | GitHub release and first technical launch | Release URL, qualified feedback |
| Days 8–14 | One problem-led article and demo video | Reproduction reports, setup friction |
| Days 15–21 | Small pilot with consenting engineers | Completed workflows, issues, adapter gaps |
| Days 22–30 | Fix top blockers and publish a follow-up | Repeat use, merged contributions, new release |

## Reporting

Report actual published URLs, timestamps, impressions where available, successful reproductions, issues, pull requests, and known failures. Do not infer adoption from impressions or stars alone.
