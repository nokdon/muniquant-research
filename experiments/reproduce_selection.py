"""Replay the 29 December 2026 selection with no market data or model calls."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))

from mfs.collaboration.access import team_for
from mfs.selection.blocks import Block, choose_from_blocks
from mfs.selection.shortlist import freeze
from mfs.validation.walk_forward import protocol

DATA = ROOT / "data" / "selection"
REFERENCE = ROOT / "tests" / "fixtures" / "dec29.json"


def read_entries(path, plan):
    """Reconstruct development scores from the nine archived window utilities."""
    fields = [f"fold_{i+1}" for i in range(len(plan["windows"]))]
    entries = []
    seen = set()
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["version", "researcher", *fields]:
            raise ValueError("columns do not match the validation plan")
        for row in reader:
            uid = row["version"]
            if uid in seen or None in row:
                raise ValueError("duplicate or malformed candidate")
            seen.add(uid)
            scores = [float(row[k]) for k in fields]
            if not all(0 <= x <= 100 for x in scores):
                raise ValueError(f"{uid} has an invalid window utility")
            # All 130 eligible submissions in this round were ready and had
            # distinct fingerprints. Aliases preserve the original ID tie break.
            entries.append(dict(id=uid, author=row["researcher"], fingerprint=uid,
                                digest=uid, eligible=True, ready=True,
                                score=statistics.mean(scores)))
    return entries


def read_blocks(path, plan, finalists):
    """Read each finalist's blocks once and restore their temporal order."""
    panel = {uid: {} for uid in finalists}
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            uid, i = row["version"], int(row["block"])
            if uid not in panel or i in panel[uid] or not 1 <= i <= plan["blocks"]:
                raise ValueError(f"unrecognised or repeated block {uid}/{i}")
            panel[uid][i] = Block(float(row["sum_return"]), float(row["sum_squared_return"]),
                                  int(row["completed"]))
    if any(len(part) != plan["blocks"] for part in panel.values()):
        raise ValueError("incomplete holdout panel")
    return {uid: [part[i] for i in sorted(part)] for uid, part in panel.items()}


def reproduce(folder=DATA):
    config = json.loads((folder / "round.json").read_text(encoding="utf-8"))
    plan = protocol(config["n_rows"], config["seed"])
    entries = read_entries(folder / "development.csv", plan)
    frozen = freeze(entries, config["nominations"])
    # The holdout file cannot influence the nominations or the six team seats.
    blocks = read_blocks(folder / "holdout_blocks.csv", plan, frozen["finalists"])
    choice = choose_from_blocks(plan, frozen, blocks)
    return plan, frozen, choice


def check_reference(frozen, choice, path=REFERENCE):
    """The controller's archived full-path result is only read after selection."""
    ref = json.loads(path.read_text(encoding="utf-8"))
    for name in ("primary", "finalists", "automatic"):
        if frozen[name] != ref[name]:
            raise ValueError(f"unexpected {name} list")
    for name in ("winner", "index_digest"):
        if choice[name] != ref[name]:
            raise ValueError(f"unexpected {name}")
    scores = choice["scores"]
    if set(scores) != set(ref["scores"]) or any(
        not math.isclose(scores[k], v, rel_tol=0, abs_tol=1e-10)
        for k, v in ref["scores"].items()
    ):
        raise ValueError("scores differ from the full-path run")


def standings(frozen, choice):
    """One row per finalist, in development order. Ties share a rank."""
    scores = choice["scores"]
    order = sorted(scores, key=lambda key: (-scores[key], key))
    dev = [v["score"] for v in frozen["archive"]]
    result = []
    for version in frozen["archive"]:
        uid, score = version["id"], version["score"]
        if uid in scores:
            result.append(dict(
                uid=uid, team=team_for(version["author"]), nominated=uid not in frozen["primary"],
                rank=1 + dev.index(score), tied=dev.count(score) > 1,
                holdout=1 + order.index(uid), utility=scores[uid],
            ))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path, help="write the development-to-holdout figure")
    args = parser.parse_args()
    plan, frozen, choice = reproduce()
    check_reference(frozen, choice)
    rows = standings(frozen, choice)
    print(f"29 Dec 2026 | {len(frozen['archive'])} candidates | {len(plan['windows'])} windows"
          f" | {plan['draws']:,} paired draws")
    print("Bot    Team  Seat         Dev  Holdout  Utility")
    for r in sorted(rows, key=lambda row: row["holdout"]):
        seat = "Nomination" if r["nominated"] else "Team"
        rank = str(r["rank"]) + ("=" if r["tied"] else "")
        print(f"{r['uid']}   {r['team']}     {seat:<10}  {rank:>4}  {r['holdout']:>7}  {r['utility']:>7.3f}")
    print(f"Selected {choice['winner']}. The shortlist, draws and scores match the archived run.")
    if args.svg:
        if __package__:
            from .shortlist_figure import render
        else:
            from shortlist_figure import render
        args.svg.write_text(render(rows, len(frozen["archive"])), encoding="utf-8")


if __name__ == "__main__":
    main()
