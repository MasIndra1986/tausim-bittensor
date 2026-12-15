"""TauSim core: simplified Yuma Consensus stress-test model.

Model notes (honest scope): implements stake-weighted kappa-median consensus,
clipping, rank/incentive and trust from the public Yuma description, plus a
simplified validator-dividend proxy. It is a local design/stress-test tool,
not a bit-for-bit Subtensor replica and never touches a chain or wallet.
"""
from __future__ import annotations
import math, random, statistics
from dataclasses import dataclass, field, asdict

SCENARIOS = ("honest", "weight_copy", "collusion", "sybil", "lazy", "mixed")

@dataclass
class Config:
    miners: int = 32
    validators: int = 16
    epochs: int = 24
    kappa: float = 0.5
    beta: float = 0.1          # bond penalty factor proxy
    attacker_stake: float = 0.2
    noise: float = 0.08
    seed: int = 42
    scenario: str = "collusion"

@dataclass
class Miner:
    uid: int; quality: float; cost: float; attacker: bool = False; sybil_of: int | None = None

@dataclass
class Validator:
    uid: int; stake: float; attacker: bool = False; lazy: bool = False; copier: bool = False

def _norm(v):
    s = sum(v)
    return [x / s for x in v] if s > 0 else [1.0 / len(v)] * len(v)

def consensus_column(weights, stakes, kappa):
    """Highest weight level supported by at least kappa of total stake."""
    pairs = sorted(zip(weights, stakes), reverse=True)
    total = sum(stakes) or 1.0
    cum = 0.0
    for w, s in pairs:
        cum += s / total
        if cum >= kappa:
            return w
    return pairs[-1][0] if pairs else 0.0

def yuma(W, stakes, kappa=0.5, beta=0.1):
    """W: validators x miners (rows normalized). Returns dict of vectors."""
    stakes = _norm(list(stakes))
    nv, nm = len(W), len(W[0]) if W else 0
    cons = [consensus_column([W[i][j] for i in range(nv)], stakes, kappa) for j in range(nm)]
    clipped = [[min(W[i][j], cons[j]) for j in range(nm)] for i in range(nv)]
    prerank = [sum(stakes[i] * W[i][j] for i in range(nv)) for j in range(nm)]
    rank = [sum(stakes[i] * clipped[i][j] for i in range(nv)) for j in range(nm)]
    incentive = _norm(rank)
    trust = [rank[j] / prerank[j] if prerank[j] > 0 else 0.0 for j in range(nm)]
    # Validator dividend proxy: stake * agreement with consensus (bond-weighted),
    # penalized by beta for out-of-consensus excess weight.
    dividends_raw = []
    for i in range(nv):
        agree = sum(min(W[i][j], cons[j]) for j in range(nm))
        excess = sum(max(0.0, W[i][j] - cons[j]) for j in range(nm))
        dividends_raw.append(stakes[i] * max(0.0, agree - beta * excess))
    return {"consensus": cons, "clipped": clipped, "prerank": prerank, "rank": rank,
            "incentive": incentive, "trust": trust, "dividends": _norm(dividends_raw)}

def gini(values):
    v = sorted(values); n = len(v); s = sum(v)
    if n == 0 or s == 0: return 0.0
    return (2 * sum((i + 1) * x for i, x in enumerate(v))) / (n * s) - (n + 1) / n

def pearson(a, b):
    if len(a) < 2: return 0.0
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0

def build_population(cfg: Config, rng: random.Random):
    miners = [Miner(i, round(rng.betavariate(2.2, 2.2), 4), round(rng.uniform(0.2, 1.0), 3))
              for i in range(cfg.miners)]
    # Attacker miner: low quality, tries to extract emissions.
    miners[0].quality = 0.08; miners[0].attacker = True
    if cfg.scenario in ("sybil", "mixed"):
        for k in range(1, 6):
            miners[k].quality = miners[0].quality; miners[k].attacker = True; miners[k].sybil_of = 0
    stakes = _norm([rng.lognormvariate(0, 0.7) for _ in range(cfg.validators)])
    validators = [Validator(i, stakes[i]) for i in range(cfg.validators)]
    # Assign attacker validators until attacker_stake share reached.
    acc = 0.0
    for v in sorted(validators, key=lambda x: -x.stake):
        if acc >= cfg.attacker_stake: break
        v.attacker = True; acc += v.stake
    if cfg.scenario in ("weight_copy", "mixed"):
        for v in validators:
            if v.attacker: v.copier = True
    if cfg.scenario in ("lazy", "mixed"):
        for v in validators[::4]:
            if not v.attacker: v.lazy = True
    return miners, validators

def weight_matrix(cfg, miners, validators, rng, prev_consensus=None):
    W = []
    honest_row = None
    for v in validators:
        if v.copier and prev_consensus is not None:
            row = list(prev_consensus)  # copy last epoch consensus, zero evaluation cost
        elif v.lazy:
            row = [1.0 / len(miners)] * len(miners)
        elif v.attacker and cfg.scenario in ("collusion", "sybil", "mixed"):
            row = [0.02 * m.quality for m in miners]
            for m in miners:
                if m.attacker: row[m.uid] = 1.0
        else:
            row = [max(0.0, m.quality + rng.gauss(0, cfg.noise)) for m in miners]
            if honest_row is None: honest_row = row
        W.append(_norm(row))
    return W

def detect(miners, validators, W, result):
    """Heuristic flags a subnet owner can act on. Thresholds documented in README."""
    flags = []
    cons = result["consensus"]
    for v, row in zip(validators, W):
        excess = sum(max(0.0, row[j] - cons[j]) for j in range(len(miners)))
        if excess > 0.35:
            flags.append({"type": "out_of_consensus_excess", "validator": v.uid,
                          "excess": round(excess, 4), "severity": "high" if excess > 0.6 else "medium"})
        # Near-identical rows between distinct validators => possible copying/cartel.
    for i in range(len(W)):
        for k in range(i + 1, len(W)):
            sim = pearson(W[i], W[k])
            if sim > 0.995:
                flags.append({"type": "near_identical_weight_vectors", "validators": [i, k],
                              "similarity": round(sim, 4), "severity": "medium"})
    # Low-quality miner earning far above quality share.
    qshare = _norm([m.quality for m in miners])
    for m in miners:
        ratio = result["incentive"][m.uid] / qshare[m.uid] if qshare[m.uid] > 0 else 0
        if m.quality < 0.15 and ratio > 3:
            flags.append({"type": "low_quality_overrewarded", "miner": m.uid,
                          "quality": m.quality, "reward_ratio_vs_quality": round(ratio, 2),
                          "severity": "high"})
    return flags

def simulate(cfg: Config) -> dict:
    if cfg.scenario not in SCENARIOS:
        raise ValueError(f"scenario must be one of {SCENARIOS}")
    if not (0 < cfg.kappa <= 1): raise ValueError("kappa must be in (0,1]")
    rng = random.Random(cfg.seed)
    miners, validators = build_population(cfg, rng)
    stakes = [v.stake for v in validators]
    prev_cons = None; history = []
    attacker_ids = [m.uid for m in miners if m.attacker]
    for epoch in range(cfg.epochs):
        W = weight_matrix(cfg, miners, validators, rng, prev_cons)
        res = yuma(W, stakes, cfg.kappa, cfg.beta)
        prev_cons = res["consensus"]
        history.append({
            "epoch": epoch,
            "attacker_miner_share": round(sum(res["incentive"][i] for i in attacker_ids), 6),
            "attacker_validator_dividend": round(sum(res["dividends"][v.uid] for v in validators if v.attacker), 6),
            "fairness_corr_quality_reward": round(pearson([m.quality for m in miners], res["incentive"]), 4),
            "reward_gini": round(gini(res["incentive"]), 4),
            "mean_trust": round(statistics.mean(res["trust"]), 4),
        })
    flags = detect(miners, validators, W, res)
    # Honest baseline with same seed/population for attacker uplift.
    base_cfg = Config(**{**asdict(cfg), "scenario": "honest", "attacker_stake": 0.0})
    base_rng = random.Random(cfg.seed)
    bminers, bvalidators = build_population(base_cfg, base_rng)
    # keep identical qualities
    for bm, m in zip(bminers, miners): bm.quality = m.quality; bm.attacker = m.attacker
    bW = weight_matrix(base_cfg, bminers, bvalidators, base_rng)
    bres = yuma(bW, [v.stake for v in bvalidators], cfg.kappa, cfg.beta)
    base_share = sum(bres["incentive"][i] for i in attacker_ids)
    final_share = history[-1]["attacker_miner_share"]
    return {
        "tool": "TauSim", "version": "0.1.0", "config": asdict(cfg),
        "model_scope": "Simplified local Yuma model (kappa-median, clipping, rank/incentive, trust, dividend proxy). Not a Subtensor replica; no chain/wallet access.",
        "population": {"miners": [asdict(m) for m in miners], "validators": [asdict(v) for v in validators]},
        "history": history,
        "final": {"incentive": [round(x, 6) for x in res["incentive"]],
                  "consensus": [round(x, 6) for x in res["consensus"]],
                  "trust": [round(x, 4) for x in res["trust"]],
                  "dividends": [round(x, 6) for x in res["dividends"]]},
        "attacker_uplift": {"baseline_share": round(base_share, 6), "scenario_share": final_share,
                            "uplift_x": round(final_share / base_share, 3) if base_share > 0 else None},
        "flags": flags,
        "verdict": ("ATTACK CONTAINED" if final_share <= max(0.05, 2 * base_share)
                    else "ATTACK PROFITABLE - review kappa/stake distribution/incentive design"),
    }

def sweep(base: Config, kappas=(0.3, 0.4, 0.5, 0.6, 0.7), attacker_stakes=(0.1, 0.2, 0.3, 0.4, 0.49)):
    rows = []
    for k in kappas:
        for a in attacker_stakes:
            cfg = Config(**{**asdict(base), "kappa": k, "attacker_stake": a, "epochs": 8})
            r = simulate(cfg)
            rows.append({"kappa": k, "attacker_stake": a,
                         "attacker_share": r["history"][-1]["attacker_miner_share"],
                         "uplift_x": r["attacker_uplift"]["uplift_x"],
                         "fairness": r["history"][-1]["fairness_corr_quality_reward"],
                         "verdict": r["verdict"]})
    return rows
