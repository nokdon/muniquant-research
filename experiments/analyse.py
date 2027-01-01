"""Reproduce the counts in the MFS research notes. Requires only Python 3."""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def practice():
    events = rows("practice")
    posted = [int(e["posted_s"]) for e in events]
    received = [int(e["first_peer_delivery_s"]) for e in events]
    print(f"Practice · {len(events)} authors")
    print(f"Last post {max(posted)}s · first matching delivery {min(received)}s")
    print(f"Gap {min(received) - max(posted)}s")


def network(name):
    events = rows(name)
    people = {e[k] for e in events for k in ("author", "reader")}
    print(f"\n{name} · {len(people)} researchers")
    for start, end in [(1, 20), (21, 52)]:
        reads = [(e["reader"], e["author"]) for e in events
                 if start <= int(e["minute"]) <= end]
        pairs = {frozenset(pair) for pair in reads}
        cross = [(r, a) for r, a in reads if r[0] != a[0]]
        readers = {r for r, _ in cross}
        print(f"Minutes {start}–{end} · {len(reads)} reads · {len(pairs)} pairs"
              f" · {len(cross)} cross-team reads by {len(readers)} researchers")


def opening_choices():
    trials = rows("opening_choices")
    print(f"\nFirst peer source opened · {len(trials)} pairs"
          f" · {len({t['task'] for t in trials})} tasks")
    for name in ("visible", "hidden"):
        first = name + "_first_row"
        opened = [t for t in trials if t[first]]
        top = sum(t[first] == t["leader_row"] for t in trials)
        first_row = sum(t[first] == "1" for t in opened)
        # Keep sessions with no successful read in the leader-first denominator.
        off_top = [t for t in trials if t["leader_row"] != "1"]
        hits = sum(t[first] == t["leader_row"] for t in off_top)
        print(f"{name} · leader {top}/{len(trials)} · leader outside row one"
              f" {hits}/{len(off_top)} · row one among reads {first_row}/{len(opened)}"
              f" · no read {len(trials) - len(opened)}")


def compare_models():
    groups = rows("model_roles")
    by_role = {(x["role"], x["model"]): x for x in groups}
    roles = {x["role"] for x in groups}
    print(f"\nShared board · {len(roles)} role pairs")
    for field in ("findings_posted", "peer_findings_delivered", "peer_source_calls"):
        result = Counter()
        for role in sorted(roles):
            a, b = [int(by_role[role, m][field]) for m in ("astra", "opus")]
            result["astra" if a > b else "opus" if a < b else "tie"] += 1
        print(f"{field} · more by role {dict(result)}")
    pairs = rows("matched_sessions")
    print(f"\nModel comparison · {len(pairs)} matches on"
          f" {len({t['task'] for t in pairs})} tasks")
    for model in ("astra", "opus"):
        replay = sum(int(t[model + "_peer_replay"]) for t in pairs)
        fallback = sum(int(t[model + "_fallback"]) for t in pairs)
        dev = sum(t["higher_development_score"] == model for t in pairs)
        profit = sum(t["higher_replay_profit"] == model for t in pairs)
        print(f"{model} · peer replays in {replay} sessions · higher score {dev}"
              f" · higher replay profit {profit} · fallbacks {fallback}")


def feedback():
    snapshots = {(r["group"], r["minute"]): r for r in rows("feedback")}
    print("\nFeedback pilot · change in raw Sharpe between minutes 10 and 50")
    for group in sorted({g for g, _ in snapshots}):
        for field in ("visible_sharpe", "hidden_sharpe"):
            before, after = [float(snapshots[group, t][field]) for t in ("10", "50")]
            print(f"{group} · {field} {after - before:+.2f}")


if __name__ == "__main__":
    practice()
    network("three_rooms")
    network("two_rooms")
    opening_choices()
    compare_models()
    feedback()
    values = [float(r["sharpe"]) for r in rows("rounds")]
    print(f"\nMean per-round Sharpe · week one {sum(values[:7])/7:.2f}"
          f" · week two {sum(values[7:])/7:.2f}")
