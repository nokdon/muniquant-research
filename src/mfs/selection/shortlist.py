"""Freeze eligible versions, team seats, nominations and the fallback."""
from __future__ import annotations

from copy import deepcopy
import math

from ..collaboration import access as c


def _top(ranked, limit=3) -> list[str]:
    distinct = {}
    for entry in ranked:
        distinct.setdefault(entry["fingerprint"], entry["id"])
        if len(distinct) == limit:
            break
    return list(distinct.values())


S12_POLICY = "score-two-per-team-v1"
S13_POLICY = "score-three-per-team-v1"


def team_primary(ranked, policy=S13_POLICY):
    """Allocate distinct fingerprints by descending score and original ID tie break."""
    profile = {S12_POLICY: c.S12_PROFILE, S13_POLICY: c.S13_PROFILE}[policy]
    seats = c.team_seats(profile)
    counts = dict.fromkeys(c.teams(profile), 0)
    authors = c.researchers(profile)
    seen = set()
    primary = []
    for entry in ranked:
        if entry["author"] not in authors:
            raise ValueError(f"unknown {profile} team author")
        team = c.team_for(entry["author"])
        if counts[team] == seats or entry["fingerprint"] in seen:
            continue
        counts[team] += 1
        seen.add(entry["fingerprint"])
        primary.append(entry["id"])
    return primary


def freeze(entries, nomination=None, *, excluded=(), policy=S13_POLICY) -> dict:
    """Freeze a copy before opening any holdout results.

    A fingerprint identifies code, configuration and seed across authors.
    A veto excludes all copies. Only the fallback requires readiness.
    """
    if policy not in (S12_POLICY, S13_POLICY):
        raise ValueError("unknown team policy")
    if isinstance(excluded, (str, bytes)):
        raise ValueError("expected a collection of excluded fingerprints")
    blocked = frozenset(excluded)
    if any(type(key) is not str or not key for key in blocked):
        raise ValueError("invalid excluded fingerprint")
    seen = {}
    for entry in entries:
        uid = entry["id"]
        if not isinstance(uid, str) or not uid or type(entry["eligible"]) is not bool:
            raise ValueError("invalid version or eligibility")
        if uid in seen and entry != seen[uid]:
            raise ValueError("conflicting versions for one ID")
        seen[uid] = entry
        if not entry["eligible"]:
            continue
        if any(not isinstance(entry[k], str) or not entry[k]
               for k in ("author", "fingerprint", "digest")):
            raise ValueError("missing version identity")
        if type(entry["ready"]) is not bool or type(entry["score"]) not in (int, float) \
                or not math.isfinite(entry["score"]):
            raise ValueError("invalid readiness or development score")

    eligible = {uid: e for uid, e in seen.items()
                if e["eligible"] and e["fingerprint"] not in blocked}
    ranked = sorted((deepcopy(e) for e in eligible.values()),
                    key=lambda e: (-e["score"], e["id"]))
    by_author = {}
    for e in ranked:
        by_author.setdefault(e["author"], []).append(e)
    local = {author: _top(group) for author, group in by_author.items()}
    requested = [nomination] if isinstance(nomination, str) else nomination or []
    if not isinstance(requested, (list, tuple)) or len(requested) > 2:
        raise ValueError("at most two coordinator nominations")
    preferred = _top((eligible[i] for i in requested if i in eligible), 2)
    reserve = next((e["id"] for e in ranked if e["ready"]), None)
    primary = team_primary(ranked, policy)
    remainder = [entry["id"] for entry in ranked]
    return dict(archive=ranked, local=local, nomination=preferred, reserve=reserve,
                automatic_policy=policy, primary=primary,
                automatic=_top((eligible[i] for i in primary + remainder), 8),
                finalists=_top((eligible[i] for i in primary + preferred + remainder), 8))
