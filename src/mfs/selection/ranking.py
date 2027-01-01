"""Development utility from S014. Inputs are hourly returns net of costs."""
from __future__ import annotations

import math
import statistics

import numpy as np


DAY = 12
FULL = 170 * DAY


def _returns(values) -> np.ndarray:
    x = np.asarray(values)
    if x.ndim != 1 or x.size < 2 or x.dtype.kind not in "iuf":
        raise ValueError("expected at least two hourly returns")
    x = x.astype(float, copy=False)
    if not np.isfinite(x).all():
        raise ValueError("nonfinite hourly return")
    return x


def _counts(completed, n: int) -> np.ndarray:
    counts = np.asarray(completed)
    if counts.shape != (n,) or counts.dtype.kind not in "biu" or np.any(counts < 0):
        raise ValueError("expected aligned hourly completed trade counts")
    # Counts above eight have identical activity even for a single hour.
    # Bound them before summation so extreme integer inputs cannot overflow.
    return counts.clip(max=8).astype(np.int64, copy=False)


def _score(x: np.ndarray, trades: int) -> float:
    if trades == 0:
        return 0.0
    if np.all(x == x[0]):
        raise ValueError("undefined Sharpe on an active constant path or draw")
    # Scale both numerator and denominator to avoid overflow in the variance.
    y = x / np.abs(x).max()
    sr = float(y.mean() * math.sqrt(252 * DAY) / y.std(ddof=1))
    activity = min(1.0, min(trades, 8) * (FULL / min(len(x), FULL)) / 8)
    return (50.5 + 4.95 * max(-10, min(10, sr))) * activity


def utility(returns, completed) -> float:
    """Unrounded fixed-benchmark utility for one full net hourly path.

    A total trade count is also accepted here. Bootstrap selection requires
    actual hourly counts so an omitted block contributes no completions.
    """
    x = _returns(returns)
    if isinstance(completed, (int, np.integer)) and not isinstance(completed, bool):
        if completed < 0:
            raise ValueError("negative completed trades")
        trades = int(completed)
    else:
        trades = int(_counts(completed, len(x)).sum())
    return _score(x, trades)


def mean_utility(replays) -> float:
    """Apply activity within each development window before averaging."""
    return statistics.fmean(utility(r["returns"], r["completed"]) for r in replays)
