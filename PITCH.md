# TauSim — Pitch, Demo Script & Submission Text

**Bittensor Global Hackathon — Track 2: Tools & Infrastructure**
**Builder:** Indra Setiawan (solo, team of 1)
**Deadline:** 12 January 2027, 23:59 (UTC+8)

> Honesty note for internal use: TauSim is a working prototype built for this
> hackathon. It has no users, no revenue, and no external adoption yet, and
> nothing in the pitch, script, or submission text below claims otherwise.
> All numbers shown in the demo must come from an actual local run.

---

## 1. Pitch Deck Outline (8 slides)

### Slide 1 — Title
- **TauSim**
- Tagline: *Stress-test Yuma Consensus before mainnet stress-tests you.*
- Track 2: Tools & Infrastructure
- Indra Setiawan — Bittensor Global Hackathon
- Visual: dashboard screenshot from a real local run (no mock numbers).

### Slide 2 — The Problem
- Subnet incentive design is usually tested live, with real emissions and
  real attackers.
- Weight-copying, collusion cartels, sybil splitting, and lazy miners are
  hard to observe in production and expensive to discover late.
- A subnet owner who changes kappa or validator/miner parameters today has
  no fast, local, repeatable way to ask: *"What breaks, and who profits?"*

### Slide 3 — The Solution
- TauSim is a local, deterministic simulation framework for Yuma Consensus.
- It models miners and validators, kappa clipping, and emission-relevant
  weight aggregation in pure Python (standard library only).
- Runs offline on a laptop: CLI for scripted experiments, dashboard for
  visual inspection. Same seed → same result, every time.

### Slide 4 — Attack Scenarios Built In
- **Weight-copying** — a validator mirrors another validator's weights
  instead of evaluating miners.
- **Collusion cartel** — a coordinated group boosts its own miners.
- **Sybil splitting** — one operator splits stake/identity across many
  miner UIDs to harvest emissions.
- **Lazy miners** — low-effort miners that free-ride on the scoring scheme.
- Each scenario is a switchable configuration, so honest and adversarial
  runs are directly comparable.

### Slide 5 — Metrics That Answer the Question
- **Fairness correlation** — how closely emissions track true miner quality.
- **Gini coefficient** — how concentrated emissions become.
- **Attacker uplift** — how much extra emission an attack strategy earns
  versus the honest baseline.
- **Detection flags** — signals that surface suspicious weight patterns
  (e.g. near-identical weight vectors) for further review.
- Point of the slide: TauSim does not just simulate — it *scores* the damage.

### Slide 6 — Live Demo (the proof slide)
- One command runs an honest baseline; one flag turns on an attack.
- Show fairness correlation dropping and attacker uplift rising between
  the two runs, then the detection flag firing.
- Deterministic seeds make the comparison fair and reproducible by judges.

### Slide 7 — Who It Is For / Go-To-Market
- Primary users: subnet owners tuning incentive parameters, validators
  sanity-checking weight-setting behaviour, and researchers studying
  consensus robustness.
- Distribution: open-source GitHub release, examples and scenario presets,
  community feedback from subnet teams; no paid launch is claimed.
- Possible future paths (not current revenue): hosted scenario library,
  CI integration for subnet repos, consulting on incentive audits.

### Slide 8 — Status, Roadmap & Ask
- **Now:** working prototype — CLI + dashboard, four attack scenarios,
  four metric families, deterministic runs, Python stdlib only.
- **Next:** more scenarios (e.g. stake-weighted validator strategies),
  parameter sweeps, exportable reports, tests against additional
  consensus parameter ranges.
- **Ask:** feedback from subnet owners and validators on which scenarios
  would be most useful to add next.
- Closing line: *TauSim lets you break your subnet locally, so attackers
  don't get to break it live.*

---

## 2. Demo Video Script (2–3 minutes)

Target length: ~2:30. Spoken text is ~330 words (≈130 wpm). Record the
terminal and dashboard; use the real commands from the repo README and real
output from a seeded run. Do not read numbers that are not on screen.

| Time | On screen | Narration (read verbatim or close to it) |
|---|---|---|
| 0:00–0:20 | Title card: TauSim + Track 2 | "Hi, I'm Indra Setiawan, and this is TauSim, my submission for Track 2, Tools and Infrastructure. TauSim is a local stress-test framework for Yuma Consensus." |
| 0:20–0:45 | README / repo structure | "Subnet owners usually discover incentive problems live, with real emissions. TauSim lets you break your subnet locally first. It simulates miners and validators, including kappa clipping, in pure Python — standard library only, no installation friction, and every run is deterministic." |
| 0:45–1:10 | Terminal: honest baseline run | "First, an honest baseline. Validators evaluate miners, weights go through consensus, and TauSim reports fairness correlation — how closely emissions track true miner quality — plus the Gini coefficient for emission concentration." |
| 1:10–1:40 | Terminal: enable an attack scenario (e.g. weight-copying or collusion cartel) | "Now I switch on an attack — a collusion cartel boosting its own miners. Same seed, same setup, one change. Watch fairness correlation fall and attacker uplift appear: that is the extra emission the attack earns over the honest baseline." |
| 1:40–2:05 | Dashboard view + detection flags | "The dashboard makes the shift visible, and TauSim raises detection flags on suspicious weight patterns, so a subnet owner knows where to look. The same approach covers weight-copying, sybil splitting, and lazy miners." |
| 2:05–2:30 | Metrics summary / closing card with repo link | "TauSim is a working prototype with no users yet — built so subnet owners, validators, and researchers can test incentive parameters before mainnet does. Break it locally, fix it early. Thanks for watching." |

### Recording checklist
- [ ] Use the exact CLI commands from the final README (update the script
      if flags change — never demo a command that does not exist).
- [ ] Fix one seed for baseline and attack runs so the comparison is fair.
- [ ] Show real output only; zoom terminal font so metrics are readable.
- [ ] Keep total runtime under 3:00; trim pauses rather than speeding voice.
- [ ] End card: project name, track, GitHub repo URL.

---

## 3. Submission Form Text (ready to paste)

### Project name
```
TauSim
```

### Tagline / one-liner
```
A local, deterministic stress-test framework for Yuma Consensus — simulate weight-copying, collusion, sybil, and lazy-miner attacks before they cost real emissions.
```

### Track
```
Track 2: Tools & Infrastructure
```

### Team
```
Indra Setiawan (solo builder)
```

### Project overview / description
```
TauSim is a local simulation and stress-testing framework for Bittensor's
Yuma Consensus, built for subnet owners, validators, and researchers who
want to test incentive parameters before deploying them live.

It models miners and validators, including kappa clipping in weight
aggregation, and ships with switchable adversarial scenarios: weight-copying
validators, collusion cartels that boost their own miners, sybil splitting
across miner UIDs, and lazy miners free-riding on the scoring scheme.

Every run is scored with metrics designed to answer "what breaks, and who
profits?": fairness correlation between emissions and true miner quality,
the Gini coefficient of emission concentration, attacker uplift versus an
honest baseline, and detection flags that surface suspicious weight
patterns for review.

TauSim is written in pure Python using only the standard library, runs
offline via a CLI for scripted experiments and a dashboard for visual
inspection, and is fully deterministic — the same seed always produces the
same result, so honest and adversarial runs are directly comparable and
reproducible by anyone.
```

### Problem it solves
```
Incentive flaws in a subnet are usually discovered in production, where
attackers profit from real emissions and fixes are slow and public. TauSim
gives subnet teams a fast, local, repeatable way to test how consensus
parameters behave under attack before mainnet does the testing for them.
```

### How it works / tech stack
```
Python 3, standard library only. A deterministic simulation core models
miners, validators, kappa clipping, and weight aggregation; scenario modules
inject adversarial strategies (weight-copying, collusion cartel, sybil
splitting, lazy miners); a metrics module computes fairness correlation,
Gini coefficient, attacker uplift, and detection flags. Interfaces: CLI for
scripted/seeded experiments and a local dashboard for visual comparison of
runs.
```

### Go-to-market
```
TauSim is a hackathon prototype with no users and no revenue yet, and this
submission does not claim otherwise. The go-to-market path is open-source
first: publish the framework and scenario presets on GitHub, gather feedback
from subnet owners and validators on which attack scenarios and parameter
sweeps matter most, and iterate in public. If adoption follows, possible
future sustainability paths include a hosted scenario library, CI
integration for subnet repositories, and incentive-audit consulting — all
future options, not current income.
```

### Current status
```
Working prototype: CLI and dashboard, four adversarial scenarios
(weight-copying, collusion cartel, sybil splitting, lazy miners), four
metric families (fairness correlation, Gini, attacker uplift, detection
flags), deterministic seeded runs, Python standard library only.
```

### Links (fill in before submitting)
```
GitHub repo: https://github.com/MasIndra1986/tausim-bittensor
Demo video: <paste video URL>
```

---

## 4. Submission Checklist (HackQuest requirements)

- [ ] Project overview + track selected (Track 2: Tools & Infrastructure)
- [ ] GitHub repo public, with README matching the demoed commands
- [ ] Working prototype runnable from the repo (stdlib only)
- [ ] Demo video / walkthrough uploaded (script in §2, 2–3 minutes)
- [ ] Short pitch / go-to-market pasted from §3
- [ ] Team size 1–5 (solo: Indra Setiawan)
- [ ] Submitted before 12 January 2027, 23:59 (UTC+8)
- [ ] Note: payout is USDC on-chain within 30 days of winner announcement,
      subject to KYC — keep ID documents ready; no action needed now.
