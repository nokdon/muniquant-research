"""Cross-check raw and compact scoring, including the archived eight finalists."""
from copy import deepcopy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

import numpy as np

from experiments.reproduce_selection import (
    DATA, ROOT, REFERENCE, check_reference, read_blocks, reproduce, standings,
)
from experiments.shortlist_figure import render
from mfs.selection import freeze
from mfs.selection.bootstrap import choose
from mfs.selection.blocks import Block, choose_from_blocks
from mfs.validation.walk_forward import protocol


def entry(uid, author="a-astra-free1", **changes):
    row = dict(id=uid, fingerprint=uid, digest=uid, author=author,
               eligible=True, ready=True, score=56.0)
    return {**row, **changes}


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.frozen, cls.choice = reproduce()

    def test_archive_reference(self):
        check_reference(self.frozen, self.choice)
        self.assertEqual(len(self.frozen["archive"]), 130)
        self.assertEqual(len(self.frozen["local"]), 18)
        self.assertEqual(len(self.plan["windows"]), 9)
        self.assertEqual(self.plan["dev_stop"], 19884)
        self.assertEqual(self.plan["blocks"], 34)
        self.assertEqual(self.plan["block_hours"], 60)
        self.assertEqual(self.choice["winner"], "V066")
        ref = json.loads(REFERENCE.read_text(encoding="utf-8"))
        self.assertLess(max(abs(v - ref["scores"][k]) for k, v in self.choice["scores"].items()), 1e-10)

    def test_all_eight_endpoints(self):
        rows = standings(self.frozen, self.choice)
        self.assertEqual([(r["rank"], r["team"], r["holdout"]) for r in rows], [
            (1, "B", 7), (2, "A", 4), (3, "A", 2), (4, "A", 6),
            (5, "B", 5), (7, "B", 3), (40, "A", 1), (122, "A", 8),
        ])
        self.assertEqual([r["rank"] for r in rows if r["tied"]], [40, 122])
        self.assertEqual([r["holdout"] for r in rows if r["nominated"]], [1, 8])

    def test_published_graph_is_generated_from_results(self):
        rows = standings(self.frozen, self.choice)
        svg = render(rows, len(self.frozen["archive"]))
        self.assertEqual((ROOT / "figures/shortlist.svg").read_text(encoding="utf-8"), svg)
        groups = ElementTree.fromstring(svg).findall("{*}g")
        self.assertEqual({g.get("id") for g in groups}, set(self.frozen["finalists"]))
        for group in groups:
            path = group.findall("{*}path")
            endpoint = float(path[0].get("d").split()[-1])
            row = next(r for r in rows if r["uid"] == group.get("id"))
            self.assertEqual(endpoint, 110 + (row["holdout"] - 1) * 46.5)

    def test_development_is_independent_of_holdout(self):
        alternate = freeze(self.frozen["archive"])
        self.assertEqual(alternate["finalists"], self.frozen["automatic"])
        self.assertNotIn(self.choice["winner"], alternate["finalists"])
        # There are no holdout observations for either replacement.
        with self.assertRaises(ValueError):
            read_blocks(DATA / "holdout_blocks.csv", self.plan, alternate["finalists"])

    def test_duplicate_missing_or_unexpected_blocks(self):
        raw = (DATA / "holdout_blocks.csv").read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "panel.csv"
            for rows in (raw[:-1], raw + raw[1:2], raw + ["unknown,1,1,1,1"]):
                path.write_text("\n".join(rows), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_blocks(path, self.plan, self.frozen["finalists"])

    def test_counts_are_recoverable_from_anonymised_reads(self):
        for name, count, authors in [("two_rooms", 70, 14), ("three_rooms", 125, 24)]:
            with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8") as file:
                cross = [row for row in csv.DictReader(file) if row["reader"][0] != row["author"][0]]
            self.assertTrue(all(int(r["minute"]) > 20 for r in cross))
            self.assertEqual(len(cross), count)
            self.assertEqual(len({r["reader"] for r in cross}), authors)

    def test_explorer_uses_the_published_events(self):
        html = (ROOT / "explorer.html").read_text(encoding="utf-8")
        events, _ = json.JSONDecoder().raw_decode(html.split("const events=", 1)[1])
        for name in ("two", "three"):
            with (ROOT / "data" / f"{name}_rooms.csv").open(encoding="utf-8") as file:
                rows = [[int(r["minute"]), r["author"], r["reader"]] for r in csv.DictReader(file)]
            self.assertEqual(events[name], rows)

    def test_blind_and_visible_counts(self):
        with (ROOT / "data/opening_choices.csv").open(encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 40)
        self.assertEqual(sum(r["visible_first_row"] == r["leader_row"] for r in rows), 39)
        self.assertEqual(sum(r["hidden_first_row"] == r["leader_row"] for r in rows), 4)


class Scores(unittest.TestCase):
    def test_hourly_and_aggregate_paths_agree(self):
        for n in (72, 6120):
            plan = protocol(n, 41)
            block = plan["block_hours"]
            frozen = freeze([entry("x"), entry("y", "b-astra-free1")])
            raw, panel = {}, {}
            for offset, uid in enumerate(frozen["finalists"]):
                i = np.arange(plan["holdout_hours"])
                x = np.cos(i + offset) * 0.002 + 0.00007
                t = (i % (block * 7) == offset).astype(int)
                raw[uid] = dict(returns=x, completed=t)
                panel[uid] = [Block(float(r.sum()), float((r*r).sum()), int(c.sum()))
                              for r, c in zip(x.reshape(-1, block), t.reshape(-1, block))]
            a = choose(plan, frozen, raw)
            b = choose_from_blocks(plan, frozen, panel)
            self.assertEqual(a["index_digest"], b["index_digest"])
            self.assertEqual(a["winner"], b["winner"])
            for uid in raw:
                self.assertAlmostEqual(a["scores"][uid], b["scores"][uid], places=10)

    def test_flat_paths_and_invalid_moments(self):
        plan = protocol(72, 41)
        frozen = freeze([entry("v")])

        def score(block):
            return choose_from_blocks(plan, frozen, {"v": [block] * plan["blocks"]})

        self.assertEqual(score(Block(0, 0, 0))["scores"]["v"], 0)
        for block in (Block(0, 0, 1), Block(10, 0.001, 1), Block(0, float("nan"), 1),
                      Block(1, 2, -1), Block(0, 1, 0.5)):
            with self.assertRaises(ValueError):
                score(block)

    def test_mutated_shortlist_or_plan(self):
        frozen = freeze([entry("x"), entry("y")])
        tampered = deepcopy(frozen)
        tampered["finalists"].pop()
        plan = protocol(72, 1)
        with self.assertRaisesRegex(ValueError, "inconsistent frozen shortlist"):
            choose(plan, tampered, {})
        with self.assertRaisesRegex(ValueError, "inconsistent protocol"):
            choose_from_blocks(dict(plan, draws=1), frozen, {})
        with self.assertRaisesRegex(ValueError, "partial"):
            choose_from_blocks(protocol(245, 1), frozen, {})

    def test_duplicate_conflict_and_final_tie(self):
        self.assertEqual(freeze([entry("a"), entry("a")]), freeze([entry("a")]))
        with self.assertRaisesRegex(ValueError, "conflicting"):
            freeze([entry("a"), entry("a", score=3)])
        slate = freeze([entry("b"), entry("a")])
        plan = protocol(72, 1)
        panel = {k: [Block(0, 1, 8)] * plan["blocks"] for k in ("b", "a")}
        self.assertEqual(choose_from_blocks(plan, slate, panel)["winner"], "a")
