"""Public replay of S014 from block summaries instead of hourly paths.

A block contributes its count, sum and sum of squares. A draw can repeat
a block, so the activity count has to be resampled too. The full-path
implementation in bootstrap.py remains the reference.
"""
from __future__ import annotations

from dataclasses import dataclass
import statistics

import numpy as np

from .bootstrap import _digest, _validate, draw_indices
from .ranking import DAY, FULL


@dataclass(frozen=True)
class Block:
    total: float
    squares: float
    trades: int


def _mean_score(blocks, indices, plan):
    size = plan["block_hours"]
    n = plan["holdout_hours"]
    if len(blocks) != plan["blocks"]:
        raise ValueError("incomplete block series")
    if any(type(b.trades) is not int or b.trades < 0 for b in blocks):
        raise ValueError("expected nonnegative integer trade counts")
    moments = np.array([(b.total, b.squares, min(8, b.trades)) for b in blocks], dtype=float)
    if not np.isfinite(moments).all() or np.any(moments[:, 1] < 0):
        raise ValueError("invalid block moments")
    # The second moment must dominate the squared first moment.
    if np.any(moments[:, 0] ** 2 > size * moments[:, 1] * (1 + 1e-12)):
        raise ValueError("inconsistent block moments")

    total, squares, trades = moments[indices].sum(axis=1).T
    centered = squares - total ** 2 / n
    active = trades > 0
    # Raw paths can be rescaled. Totals alone cannot resolve near-constant
    # paths once the two moments cancel to machine precision.
    if np.any(active & (centered <= 64 * np.finfo(float).eps * squares)):
        raise ValueError("active draw has undefined or unresolved variance")
    score = np.zeros(len(indices))
    sd = np.sqrt(centered[active] / (n - 1))
    sharpe = (total[active] / n) * np.sqrt(252 * DAY) / sd
    activity = np.minimum(1, trades[active] * FULL / (8 * min(n, FULL)))
    score[active] = (50.5 + 4.95 * np.clip(sharpe, -10, 10)) * activity
    if not np.isfinite(score).all():
        raise ValueError("nonfinite bootstrap score")
    return statistics.fmean(score)


def choose_from_blocks(plan, frozen, results):
    """Score a complete panel of equal-sized blocks for the frozen finalists."""
    _validate(plan, frozen)
    if plan["residual"]:
        raise ValueError("use full paths for a partial final block")
    if not frozen["finalists"] or set(results) != set(frozen["finalists"]):
        raise ValueError("expected exactly the frozen finalists")
    indices = draw_indices(plan)
    scores = {uid: _mean_score(results[uid], indices, plan) for uid in frozen["finalists"]}
    winner = min(scores, key=lambda uid: (-scores[uid], uid))
    return dict(winner=winner, index_digest=_digest(indices.tolist()), scores=scores)
