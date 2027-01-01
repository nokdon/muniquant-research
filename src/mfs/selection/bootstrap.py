"""Paired block bootstrap on complete return and trade-count paths."""
import hashlib
import json
import statistics

import numpy as np

from ..validation.walk_forward import protocol
from .ranking import _counts, _returns, _score
from .shortlist import freeze


def _bytes(value) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def _digest(value) -> str:
    return hashlib.sha256(_bytes(value)).hexdigest()


def _validate(plan, frozen):
    if _bytes(plan) != _bytes(protocol(plan["n_rows"], plan["seed"])):
        raise ValueError("inconsistent protocol")
    replayed = freeze(frozen["archive"], frozen["nomination"], policy=frozen["automatic_policy"])
    if _bytes(frozen) != _bytes(replayed):
        raise ValueError("inconsistent frozen shortlist")


def draw_indices(plan):
    """Generate one shared set of block draws for the entire shortlist."""
    rng = np.random.Generator(np.random.PCG64(plan["seed"]))
    blocks = plan["blocks"]
    return rng.integers(blocks, size=(plan["draws"], blocks), dtype=np.int64)


def choose(protocol, frozen, results, *, failures=None) -> dict:
    """One draw matrix for the sealed slate. Account for every failed ID explicitly."""
    _validate(protocol, frozen)
    finalists = frozen["finalists"]
    failed = {} if failures is None else failures
    if set(results) & failed.keys() or set(results) | failed.keys() != set(finalists):
        raise ValueError("expected exactly the frozen finalists")
    if not finalists:
        return dict(winner=None, digest=None, index_digest=None, scores={})

    n, size = protocol["holdout_hours"], protocol["block_hours"]
    blocks = protocol["blocks"]
    indices = draw_indices(protocol)
    tail = np.arange(blocks * size, n)
    block_rows = np.arange(blocks * size).reshape(blocks, size)
    samples = [np.concatenate((block_rows[draw].ravel(), tail)) for draw in indices]
    scores = {}
    for uid in finalists:
        if uid in failed:
            continue
        try:
            replay = results[uid]
            x = _returns(replay["returns"])
            if len(x) != n:
                raise ValueError("unexpected holdout length")
            counts = _counts(replay["completed"], n)
            scores[uid] = statistics.fmean(_score(x[rows], int(counts[rows].sum())) for rows in samples)
        except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
            failed[uid] = type(exc).__name__
    if not scores:
        raise ValueError("no valid finalist")
    winner = min(scores, key=lambda uid: (-scores[uid], uid))
    digest = next(e["digest"] for e in frozen["archive"] if e["id"] == winner)
    return dict(winner=winner, digest=digest, index_digest=_digest(indices.tolist()),
                scores=scores)
