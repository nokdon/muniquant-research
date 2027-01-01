"""The callback sees only the prefix. A changed replay must fail before scoring."""
import unittest

from mfs.validation.walk_forward import digest, protocol, validate


class WalkForward(unittest.TestCase):
    def setUp(self):
        self.plan = protocol(245, 1)
        self.dev = list(range(self.plan["dev_stop"]))
        self.fits = []
        self.calls = []

    def fit(self, snapshot, prefix, identity):
        self.assertEqual(prefix, list(range(identity["training_stop"])))
        self.fits.append(len(prefix))
        return {"stop": len(prefix)}

    def replay(self, bundle, pin, rows, delay=0):
        self.assertEqual(pin, digest(bundle))
        self.assertEqual(bundle["stop"], rows[0])
        self.assertLess(rows[-1], self.plan["dev_stop"])
        self.calls.append((rows[0], rows[-1], delay))
        return dict(returns=[-0.01, 0.02] * (len(rows)//2),
                    completed=[int(not delay)] * len(rows), targets=[1] * len(rows))

    def test_growing_prefix_delay_and_final_refit(self):
        result = validate({}, self.dev, {}, self.plan, fit=self.fit, replay=self.replay)
        self.assertEqual(self.fits, [72, 120, 168])
        self.assertEqual(self.calls, [(start, stop - 1, delay)
                                     for start, stop in self.plan["windows"] for delay in (0, 0, 1)])
        self.assertEqual(result["bundle"]["stop"], 168)
        self.assertEqual(result["score"], 100)
        self.assertEqual([f["delayed"] for f in result["folds"]], [0, 0])

    def test_refuse_holdout_in_training_or_modified_plan(self):
        with self.assertRaises(ValueError):
            validate({}, self.dev + [168], {}, self.plan, fit=self.fit, replay=self.replay)
        plan = dict(self.plan, windows=[[72, 169]])
        with self.assertRaises(ValueError):
            validate({}, self.dev, {}, plan, fit=self.fit, replay=self.replay)
        self.assertEqual(self.fits, [])

    def test_nondeterministic_replay(self):
        def unstable(*args):
            result = self.replay(*args)
            result["targets"][0] = len(self.calls)
            return result
        with self.assertRaisesRegex(ValueError, "unstable replay"):
            validate({}, self.dev, {}, self.plan, fit=self.fit, replay=unstable)

    def test_truncated_window(self):
        def truncated(*args):
            result = self.replay(*args)
            result["returns"].pop()
            return result
        with self.assertRaisesRegex(ValueError, "incomplete replay window"):
            validate({}, self.dev, {}, self.plan, fit=self.fit, replay=truncated)
