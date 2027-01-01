"""Pair authenticated sign-offs in one private round before selection."""
import math
import re


def excluded(receipts):
    """Accepted immutable fingerprints in the controller's round-local audit."""
    return sorted({r["fingerprint"] for r in receipts.values() if r["status"] == "accepted"})


def _valid_payload(payload):
    if type(payload) is not dict or set(payload) != {
            "id", "fingerprint", "rationale", "evidence", "nonce"}:
        return False
    if any(type(s) is not str or not s.strip() or len(s) > 1024 for s in payload.values()):
        return False
    try:
        for value in payload.values():
            value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return re.fullmatch("[0-9a-f]{32}", payload["nonce"]) is not None


def _decision(receipts, vote, entries, deadline, reds, exact_version):
    if any(r.get("nonce") == vote["nonce"] for r in receipts.values()):
        return dict(status="duplicate")
    if vote["role"] not in (*reds, "coordinator"):
        return dict(status="rejected", reason="wrong role")
    if not 0 <= vote["received"] < deadline:
        return dict(status="rejected", reason="outside research window")
    if not any(e["id"] == vote["id"] and e["eligible"] is True
               and e["fingerprint"] == vote["fingerprint"] for e in entries):
        return dict(status="rejected", reason="unknown or ineligible version")
    if vote["fingerprint"] in excluded(receipts):
        return dict(status="duplicate")
    match = ("id", "fingerprint", "rationale", "evidence") if exact_version else (
        "fingerprint", "rationale", "evidence")
    for uid, other in receipts.items():
        if other["status"] != "pending" or not all(vote[k] == other[k] for k in match):
            continue
        if vote["role"] == other["role"]:
            return dict(status="duplicate")
        if ((vote["role"] == "coordinator" and other["role"] in reds) or
                (other["role"] == "coordinator" and vote["role"] in reds)):
            return dict(status="accepted", counterpart=uid)
    return dict(status="pending")


def veto(receipts, *, uid, role, received, deadline, payload, entries,
         reds=("red",), exact_version=False):
    """Append one receipt, returning a copy of the decision on that message.

    The controller authenticates role, round and payload, stamps elapsed
    seconds, and durably saves this private dict before announcing acceptance.
    Never pass self-declared role or sender times, or reuse another round's dict.
    """
    if type(uid) is not str or not uid:
        raise ValueError("missing command receipt")
    if uid in receipts:
        return dict(receipts[uid], status="duplicate")
    if (type(role) is not str or not _valid_payload(payload)
            or any(type(t) not in (int, float) or not math.isfinite(t)
                   for t in (received, deadline))):
        record = dict(status="rejected", reason="invalid sign-off")
    else:
        record = dict(payload, role=role, received=received)
        record.update(_decision(receipts, record, entries, deadline, reds, exact_version))
    receipts[uid] = record
    return record.copy()
