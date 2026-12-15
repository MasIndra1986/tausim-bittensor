import argparse, csv, json, sys
from .core import Config, simulate, sweep, SCENARIOS

def main(argv=None):
    p = argparse.ArgumentParser(prog="tausim", description="TauSim — local Yuma Consensus stress-test framework for Bittensor subnet builders")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run one scenario")
    r.add_argument("--scenario", choices=SCENARIOS, default="collusion")
    r.add_argument("--miners", type=int, default=32); r.add_argument("--validators", type=int, default=16)
    r.add_argument("--epochs", type=int, default=24); r.add_argument("--kappa", type=float, default=0.5)
    r.add_argument("--attacker-stake", type=float, default=0.2); r.add_argument("--seed", type=int, default=42)
    r.add_argument("--out", help="write full JSON report to this path")
    s = sub.add_parser("sweep", help="kappa x attacker-stake robustness sweep")
    s.add_argument("--scenario", choices=SCENARIOS, default="collusion"); s.add_argument("--seed", type=int, default=42)
    s.add_argument("--csv", help="write sweep CSV to this path")
    d = sub.add_parser("serve", help="serve local dashboard"); d.add_argument("--port", type=int, default=8765)
    a = p.parse_args(argv)
    if a.cmd == "serve":
        from .dashboard import serve; serve(a.port); return 0
    if a.cmd == "sweep":
        rows = sweep(Config(scenario=a.scenario, seed=a.seed))
        print(f"{'kappa':>6} {'atk_stake':>9} {'atk_share':>10} {'uplift_x':>9} {'fairness':>9}  verdict")
        for row in rows:
            print(f"{row['kappa']:>6} {row['attacker_stake']:>9} {row['attacker_share']:>10} {str(row['uplift_x']):>9} {row['fairness']:>9}  {row['verdict']}")
        if a.csv:
            with open(a.csv, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
            print(f"CSV written: {a.csv}")
        return 0
    cfg = Config(miners=a.miners, validators=a.validators, epochs=a.epochs, kappa=a.kappa,
                 attacker_stake=a.attacker_stake, seed=a.seed, scenario=a.scenario)
    rep = simulate(cfg); last = rep["history"][-1]
    print(f"TauSim scenario={a.scenario} kappa={a.kappa} attacker_stake={a.attacker_stake} seed={a.seed}")
    print(f"  attacker miner share : {last['attacker_miner_share']:.4%} (baseline {rep['attacker_uplift']['baseline_share']:.4%}, uplift x{rep['attacker_uplift']['uplift_x']})")
    print(f"  fairness corr        : {last['fairness_corr_quality_reward']}")
    print(f"  reward Gini          : {last['reward_gini']}")
    print(f"  mean trust           : {last['mean_trust']}")
    print(f"  detection flags      : {len(rep['flags'])}")
    for f in rep["flags"][:8]: print(f"    - {f}")
    print(f"  verdict              : {rep['verdict']}")
    if a.out:
        with open(a.out, "w") as fh: json.dump(rep, fh, indent=2)
        print(f"  JSON report          : {a.out}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
