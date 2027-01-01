"""Six team seats and two global preferences, with S12-compatible fallback."""
import unittest
from mfs import selection
from mfs.selection.bootstrap import choose
from mfs.collaboration.access import S13_REDS
from mfs.validation.walk_forward import protocol


def entry(uid, author, score, fp=None):
    return dict(id=uid, author=author, score=score, fingerprint=fp or uid,
                digest="digest-" + uid, eligible=True, ready=True)


class S13Selection(unittest.TestCase):
    def test_distinct_primary_nominations_and_single_slate(self):
        rows = [entry("a"+str(i), "a-astra-free1", 99-i) for i in range(1, 7)]
        rows += [entry("b"+str(i), "b-opus-free3", 80-i) for i in range(1, 6)]
        rows.append(entry("b0", "b-astra-free2", 98, "a1"))
        chosen = selection.freeze(rows, ["b5", "a6"], policy=selection.S13_POLICY)
        self.assertEqual(chosen["primary"], ["a1", "a2", "a3", "b1", "b2", "b3"])
        self.assertEqual(chosen["finalists"], chosen["primary"] + ["b5", "a6"])
        self.assertEqual(chosen["automatic"], chosen["primary"] + ["a4", "a5"])
        self.assertEqual(chosen["reserve"], "a1")
        self.assertEqual(chosen, selection.freeze(rows[::-1], ["b5", "a6"], policy=selection.S13_POLICY))
        plan = protocol(72, 1)
        results = {i: dict(returns=[-.001, .002]*(plan["holdout_hours"]//2),
                           completed=[1]*plan["holdout_hours"]) for i in chosen["finalists"]}
        self.assertEqual(choose(plan, chosen, results)["winner"], "a1")
        dup = selection.freeze(rows, ["b0", "a6"], policy=selection.S13_POLICY)
        self.assertEqual(dup["finalists"], chosen["primary"] + ["a6", "a4"])

    def test_underfilled_and_wrong_team(self):
        rows = [entry(str(i), "a-opus-free3", 90-i) for i in range(10)]
        rows[0]["ready"] = False
        frozen = selection.freeze(rows, ["9"], excluded=["1"], policy=selection.S13_POLICY)
        self.assertEqual(frozen["primary"], ["0", "2", "3"])
        self.assertEqual(frozen["finalists"], list("02394567"))
        self.assertEqual(frozen["reserve"], "2")
        for bad in ("c-astra-free1", "c-opus-free2", "red-A"):
            self.assertRaises(ValueError, selection.freeze, [entry("x", bad, 80)],
                              policy=selection.S13_POLICY)
        self.assertRaises(ValueError, selection.freeze, rows, policy=selection.S12_POLICY)

    def test_two_reds_cannot_exclude_alone(self):
        receipts = {}
        rows = [entry("x", "a-opus-free3", 90), entry("y", "b-opus-free3", 89, "x")]

        def sign(index, role, version="x"):
            return selection.veto(receipts, uid=str(index), role=role, received=2000, deadline=3120,
                                  payload=dict(id=version, fingerprint="x", rationale="r",
                                               evidence="test", nonce=f"{index:032x}"),
                                  entries=rows, reds=S13_REDS, exact_version=True)["status"]

        self.assertEqual(sign(1, "red-A"), "pending")
        self.assertEqual(sign(2, "red-B"), "pending")
        self.assertEqual(sign(3, "coordinator", "y"), "pending")
        self.assertFalse(selection.excluded(receipts))
        self.assertEqual(sign(4, "coordinator"), "accepted")
        self.assertEqual(selection.excluded(receipts), ["x"])
