"""Contract examples and an independent scalar reference on synthetic paths."""
import hashlib
import json
import math
import statistics
import unittest

import numpy as np

from mfs import selection as s
from mfs.selection.bootstrap import choose
from mfs.validation.walk_forward import protocol


def entry(uid, score=50, author="a-astra-free1", **kwargs):
    return dict(dict(id=uid, author=author, fingerprint=f"model-{uid}",
                     score=score, digest=f"bundle-{uid}", eligible=True, ready=True),
                **kwargs)


def path(n, sign=1):
    return dict(returns=([0.01 * sign, 0.0] * n)[:n], completed=([0, 1] * n)[:n])


class Protocol(unittest.TestCase):
    def test_splits(self):
        full = protocol(10200, 7)
        self.assertEqual(full["windows"], [[2040, 4080], [4080, 6120], [6120, 8160]])
        self.assertEqual(full["dev_stop"], 8160)
        self.assertEqual(full["blocks"], 34)
        self.assertEqual(full["draws"], 1000)
        self.assertEqual(full["residual"], 0)
        self.assertFalse(full["short"])
        self.assertEqual(protocol(4092, 0)["windows"], [[12, 2052]])
        self.assertEqual(protocol(36, 0)["windows"], [[12, 24]])
        short = protocol(245, 0)
        self.assertEqual(short["windows"], [[72, 120], [120, 168]])
        self.assertEqual(short["dev_stop"], 168)
        self.assertTrue(short["short"])
        self.assertEqual(short["residual"], 5)
        for n in (36, 37, 47, 48, 49, 239, 240, 241, 4000, 4091, 4092, 4093, 6132):
            plan = protocol(n, 12)
            self.assertEqual(json.loads(json.dumps(plan, allow_nan=False)), plan)
            cursor = plan["windows"][0][0]
            self.assertGreaterEqual(cursor, 12)
            for stop, end in plan["windows"]:
                self.assertEqual(stop, cursor)
                self.assertGreaterEqual(end - stop, 12)
                cursor = end
            self.assertEqual(cursor, plan["dev_stop"])
            self.assertEqual(cursor + plan["block_hours"] * plan["blocks"]
                             + plan["residual"], n)
        for args in ((34, 1), (35, 1), (36.0, 1), (120, -1), (240, True)):
            with self.assertRaises(ValueError):
                protocol(*args)

    def test_full_windows(self):
        n = 2040
        # Construct unit sample variance and the requested sample Sharpe.
        scale = math.sqrt((n - 1) / n)
        for sr, trades, expected in ((0, 4, 25.25), (-10, 4, .5), (12, 8, 100),
                                     (-19, 20, 1), (8, 0, 0)):
            values = [(sr / math.sqrt(3024) + x * scale) / 100
                      for x in (-1, 1)] * (n // 2)
            self.assertAlmostEqual(s.utility(values, trades), expected)
        self.assertEqual(s.utility([0.0] * n, [0] * n), 0)
        self.assertEqual(s.utility([-.01, .01] * 255, 1), 25.25)
        self.assertEqual(s.utility([0, .01] * 6, 1), 100)

    def test_average_after_activity(self):
        paths = [path(2040), dict(returns=[0] * 2040, completed=[0] * 2040)]
        self.assertEqual(s.mean_utility(paths), 50)
        self.assertEqual(s.utility(paths[0]["returns"] + paths[1]["returns"],
                                   paths[0]["completed"] + paths[1]["completed"]), 100)
        with self.assertRaises(ValueError):
            s.mean_utility([])

    def test_invalid_inputs(self):
        for x, trades in (([0.01] * 12, 1), ([0, 0], 1), ([0], 0),
                          ([0, math.nan], 0), ([0, 1], [1]),
                          ([0, 1], [0, -1]), ([1, 0], 1.5), ([0, 1], [0.2, 1])):
            with self.assertRaises(ValueError):
                s.utility(x, trades)


class Sampling(unittest.TestCase):
    def test_reference_full_indices_and_trade_multiplicity(self):
        plan = protocol(6120, 712)
        frozen = s.freeze([entry("a"), entry("b")], None)
        indices = np.random.default_rng(712).integers(34, size=(1000, 34)).tolist()
        encoded = json.dumps(indices, separators=(",", ":")).encode()
        # Each copy of block zero contributes one trade. All blocks have S=0.
        trades = [1] + [0] * 2039
        replay = dict(returns=[-.01, .01] * 1020, completed=trades)
        b = dict(replay, completed=trades[60:] + trades[:60])
        result = choose(plan, frozen, {"a": replay, "b": b})
        self.assertEqual(result["index_digest"], hashlib.sha256(encoded).hexdigest())
        self.assertTrue({0, 1, 2}.issubset({row.count(0) for row in indices}))
        expected = {key: statistics.mean(50.5 * min(1, row.count(i) / 8)
                                         for row in indices)
                    for key, i in [("a", 0), ("b", 33)]}
        self.assertEqual(result["scores"], expected)
        self.assertEqual(result["winner"], max(expected, key=expected.get))

    def test_reference_short_residual_retained(self):
        plan = protocol(245, 0)
        frozen = s.freeze([entry("a")], None)
        values = [0.0002 * (i % 7 - 3) for i in range(77)]
        result = choose(plan, frozen, {"a": dict(returns=values, completed=[0]*76 + [1])})
        scores = []
        for draw in np.random.default_rng(0).integers(6, size=(1000, 6)).tolist():
            sample = [x for i in draw for x in values[12*i:12*i+12]] + values[72:]
            sr = statistics.mean(sample) * math.sqrt(3024) / statistics.stdev(sample)
            scores.append(50.5 + 4.95 * min(10, max(-10, sr)))
        self.assertAlmostEqual(result["scores"]["a"], statistics.mean(scores))

    def test_invalid_draw_or_protocol_rejected(self):
        plan = protocol(72, 1)
        frozen = s.freeze([entry("a")], None)
        valid = path(24)
        bad = dict(valid, returns=[0.01] * 12 + [0.02] * 12)
        for p, r in ((plan, bad), (dict(plan, draws=1), valid), (plan, path(25)),
                     (plan, dict(valid, completed=12))):
            with self.assertRaises(ValueError):
                choose(p, frozen, {"a": r})


if __name__ == "__main__":
    unittest.main()
