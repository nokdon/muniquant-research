"""Expanding windows and prefix-only fits from S014."""
from __future__ import annotations

import hashlib
import json
import statistics

from ..selection.ranking import DAY, FULL, utility


def protocol(n_rows: int, seed: int) -> dict:
    """Precommit the split and inference rules using only length and seed.

    Require a day each for training, validation and holdout. Prefer full
    periods measured from the end of the series. In shorter histories take
    the final third of complete days and any remaining hours as holdout.
    Never pad a period to complete a calendar day or a bootstrap block.
    """
    if type(n_rows) is not int or n_rows < 3 * DAY:
        raise ValueError("need at least 36 consecutive hourly observations")
    if type(seed) is not int or seed < 0:
        raise ValueError("need a nonnegative integer seed")
    if n_rows >= 2 * FULL + DAY:
        holdout = FULL
    else:
        holdout = (n_rows // (3 * DAY)) * DAY + n_rows % DAY
    stop = n_rows - holdout
    if stop >= FULL + DAY:
        length = FULL
        folds = (stop - DAY) // length
    else:
        length = max(DAY, (stop // (3 * DAY)) * DAY)
        folds = min(2, (stop - DAY) // length)
    windows = [[end - length, end] for end in range(stop - (folds - 1) * length,
                                                    stop + 1, length)]
    block = 5 * DAY if holdout >= 10 * DAY else DAY
    blocks, residual = divmod(holdout, block)
    short = min(length, holdout) < FULL
    return dict(
        version=1, n_rows=n_rows, seed=seed, dev_stop=stop, windows=windows,
        holdout_hours=holdout, block_hours=block, blocks=blocks, residual=residual,
        draws=1000, rng="NumPy PCG64 integers int64", short=short,
        split="Expanding history, contiguous hours, no padding, minimum 12 training hours",
        bootstrap="Paired full blocks with replacement, residual tail retained once",
        activity="Scale completed trades by 2040/T only when T < 2040",
        uncertainty="Rare trade frequency extrapolated in short windows" if short else None,
        tie="Descending unrounded utility then ascending case-sensitive ID",
        undefined="Zero trades score zero. Any active constant path or draw is invalid.",
    )


def digest(record):
    """Fingerprint a JSON-compatible callback result without persisting it."""
    data = json.dumps(record, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def validate(snapshot, history, identity, plan, *, fit, replay, min_trades=8):
    """Run the original fold loop on development data with local callbacks.

    fit(snapshot, prefix, identity) returns a JSON-compatible bundle.
    replay(bundle, digest, rows, delay=0) provides returns, completed and
    targets as lists. Callbacks own the fill model and cost assumptions.
    Pass only history[:plan["dev_stop"]]. The private worker and its reload
    timing probes are outside this module.
    """
    if plan != protocol(plan["n_rows"], plan["seed"]):
        raise ValueError("inconsistent validation plan")
    if len(history) != plan["dev_stop"]:
        raise ValueError("pass exactly the development prefix")
    folds = []
    for train, end in plan["windows"]:
        bundle = fit(snapshot, history[:train], dict(identity, training_stop=train))
        pin = digest(bundle)
        rows = history[train:end]
        primary = replay(bundle, pin, rows)
        if replay(bundle, pin, rows) != primary:
            raise ValueError("unstable replay")
        stress = replay(bundle, pin, rows, 1)
        for trial in (primary, stress):
            if any(len(trial[k]) != end - train for k in ("returns", "completed", "targets")):
                raise ValueError("incomplete replay window")
        folds.append(dict(training_stop=train, end=end, digest=pin,
                          score=utility(primary["returns"], primary["completed"]),
                          delayed=utility(stress["returns"], stress["completed"]),
                          trades=sum(primary["completed"]), delayed_trades=sum(stress["completed"]),
                          shortfall=max(0, min_trades - sum(primary["completed"])),
                          delayed_shortfall=max(0, min_trades - sum(stress["completed"])),
                          targets=primary["targets"], evidence=digest(primary)))
    cutoff = len(history)
    bundle = fit(snapshot, history, dict(identity, training_stop=cutoff))
    pin = digest(bundle)
    return dict(bundle=bundle, digest=pin, folds=folds,
                score=statistics.mean(f["score"] for f in folds))
