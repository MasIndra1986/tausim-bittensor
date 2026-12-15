# TauSim — Yuma Consensus Stress-Test Framework for Bittensor

**Break your subnet's incentive design locally, before mainnet breaks it for you.**

TauSim is a deterministic, zero-dependency Python tool for Bittensor subnet
builders (2026 Bittensor Global Hackathon, Track 2: Tools & Infrastructure).
It simulates miners and validators under a simplified Yuma Consensus model —
stake-weighted kappa-median consensus, clipping, rank/incentive, trust — and
stress-tests the design against the attacks subnet owners actually fear:

- **Collusion cartel** — attacker validators pump a low-quality miner
- **Weight copying** — validators copy last epoch's consensus, zero evaluation cost
- **Sybil splitting** — one operator splits into many low-quality miner UIDs
- **Lazy validators** — uniform weights, no real evaluation
- **Mixed** — all of the above at once

Every run reports attacker emission share vs an honest same-seed baseline
(uplift ×), fairness (quality↔reward correlation), reward Gini, mean trust,
and heuristic detection flags (out-of-consensus excess, near-identical weight
vectors, low-quality over-rewarded miners) with a plain verdict:
`ATTACK CONTAINED` or `ATTACK PROFITABLE`.

## Quick start (Python 3.10+, no dependencies)

```bash
git clone https://github.com/MasIndra1986/tausim-bittensor.git
cd tausim-bittensor
python3 -m tausim run --scenario collusion
python3 -m tausim run --scenario sybil --attacker-stake 0.3 --out report.json
python3 -m tausim sweep --csv sweep.csv     # kappa x attacker-stake robustness grid
python3 -m tausim serve                     # local dashboard at http://127.0.0.1:8765
python3 -m unittest discover -s tests -v    # 8 tests
```

## Example output (seed 42, kappa 0.5, attacker stake 20%)

```
TauSim scenario=collusion kappa=0.5 attacker_stake=0.2 seed=42
  attacker miner share : 0.5576% (baseline 0.3615%, uplift x1.543)
  fairness corr        : 0.9955
  reward Gini          : 0.3439
  mean trust           : 0.8371
  detection flags      : 3
  verdict              : ATTACK CONTAINED
```

## Key finding from the sweep

Robustness is a **cliff, not a slope**. At kappa 0.5 the cartel stays contained
up to ~40% attacker stake, then captures the median and the attacker share
jumps to 64% at 49% stake. Lower kappa (0.3) breaks far earlier (~30% stake).
Subnet owners can find their own cliff — for their stake distribution — with
one `sweep` command before launch. (Attacker stake is assigned to whole
validators, so effective shares are discrete; see `examples/sweep.csv`.)

## Model scope — honest limits

TauSim implements the public Yuma description (kappa-median consensus,
clipping `min(W_ij, consensus_j)`, stake-weighted rank, incentive share,
trust = rank/prerank) plus a simplified validator-dividend proxy with a beta
out-of-consensus penalty. It is a **design and stress-test tool, not a
bit-for-bit Subtensor replica**: no bonds EMA, no permits/activity cutoff, no
alpha/TAO economics, no chain or wallet access ever. Miner quality is ground
truth in-simulation so fairness can be measured; on a real subnet quality is
exactly what validators disagree about.

## Why it matters

Incentive design is 30% of the hackathon judging and the #1 reason subnets
get gamed after launch. Today builders discover weight-copying and cartel
profitability on mainnet, with real emissions. TauSim moves that discovery
to a laptop, deterministically, in seconds.

## Roadmap

- Import a real subnet's weight matrix / stake distribution (read-only)
- Bonds EMA + validator permit/activity modelling
- Scoring-function templates (latency/accuracy/cost) for miner benchmarks
- CI gate: fail a subnet config PR if attacker uplift exceeds a threshold

## License

MIT. Built during the 2026 Bittensor Global Hackathon (new code, no
pre-existing project). Author: Indra Setiawan (Setia Digital).
