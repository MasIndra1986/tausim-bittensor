import sys, unittest
sys.path.insert(0, ".")
from tausim.core import Config, simulate, sweep, yuma, consensus_column, gini, pearson

class TestYuma(unittest.TestCase):
    def test_consensus_kappa_median(self):
        # weights 1.0 (20% stake), 0.2 (80%): kappa=0.5 consensus is 0.2
        self.assertEqual(consensus_column([1.0, 0.2], [0.2, 0.8], 0.5), 0.2)
    def test_clipping_blocks_minority_cartel(self):
        W = [[1.0, 0.0], [0.1, 0.9], [0.1, 0.9]]
        r = yuma(W, [0.2, 0.4, 0.4], kappa=0.5)
        self.assertLess(r["incentive"][0], 0.15)
        self.assertAlmostEqual(sum(r["incentive"]), 1.0, places=9)
    def test_gini_bounds(self):
        self.assertAlmostEqual(gini([1, 1, 1]), 0.0)
        self.assertGreater(gini([0, 0, 10]), 0.5)
    def test_pearson(self):
        self.assertAlmostEqual(pearson([1, 2, 3], [2, 4, 6]), 1.0)

class TestSimulate(unittest.TestCase):
    def test_deterministic(self):
        a = simulate(Config(scenario="collusion", seed=7))
        b = simulate(Config(scenario="collusion", seed=7))
        self.assertEqual(a["history"], b["history"])
    def test_all_scenarios_run(self):
        for s in ("honest", "weight_copy", "collusion", "sybil", "lazy", "mixed"):
            r = simulate(Config(scenario=s, epochs=6))
            self.assertEqual(len(r["history"]), 6)
            self.assertIn("verdict", r)
    def test_collusion_contained_at_20pct_stake(self):
        r = simulate(Config(scenario="collusion", attacker_stake=0.2, seed=42))
        self.assertLess(r["history"][-1]["attacker_miner_share"], 0.10)
    def test_sweep_shape(self):
        rows = sweep(Config(scenario="collusion"), kappas=(0.5,), attacker_stakes=(0.1, 0.4))
        self.assertEqual(len(rows), 2)

if __name__ == "__main__":
    unittest.main()
