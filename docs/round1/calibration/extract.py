#!/usr/bin/env python3
"""Extraction + freeze logic for 915 calibration raw archive (S1-CB2 section 3).

Reads raw/<date>/<HHMM>.jsonl records written by collect.py, applies the
frozen validity rules, dedupes to one observation per contract per scheduled
minute (earliest valid), buckets into the 90 direction x DTE x time x offset
cells, computes h = pooled nearest-rank 95th percentile of
(ask-bid)/(ask+bid), and checks the coverage floors.

Valid quote (frozen): positive bid, ask > bid, identified contract
(security_id present), valid underlying observation (data.last_price > 0),
no vendor stale/error flag (Dhan chain carries no per-quote stale flag;
non-success status or missing fields are rejections). Wide spreads are kept.
Universe: expiries with calendar DTE 5-21, ATM+-2 listed strikes (ATM from
the response's underlying last_price, lower strike on ties).
"""

import hashlib
import json
import math
import os
from datetime import date

DTE_BUCKETS = [(5, 9), (10, 14), (15, 21)]
TIME_BUCKETS = [("09:20", "10:59"), ("11:00", "12:59"), ("13:00", "15:20")]
OFFSETS = [-2, -1, 0, 1, 2]
DIRECTIONS = ["CE", "PE"]


def dte_bucket(dte):
    for i, (lo, hi) in enumerate(DTE_BUCKETS):
        if lo <= dte <= hi:
            return i
    return None


def time_bucket(hhmm):
    for i, (lo, hi) in enumerate(TIME_BUCKETS):
        if lo <= hhmm <= hi:
            return i
    return None


def cell_key(direction, dte, hhmm, offset):
    return (direction, dte_bucket(dte), time_bucket(hhmm), offset)


def all_cells():
    return [(d, db, tb, o) for d in DIRECTIONS for db in range(3)
            for tb in range(3) for o in OFFSETS]


def atm_index(strikes, underlying):
    """Index of ATM strike: nearest to underlying, lower strike on ties."""
    best_i, best_gap = None, None
    for i, k in enumerate(strikes):
        gap = abs(k - underlying)
        if best_gap is None or gap < best_gap:  # strict <: first (lower) wins ties
            best_i, best_gap = i, gap
    return best_i


def extract_record(rec, day):
    """Returns (observations, rejections) for one raw expiry record."""
    obs, rej = [], []
    sched = rec["scheduled_ts"]
    hhmm = sched[11:16]
    expiry = rec["expiry"]
    dte = rec["dte"]

    def reject(reason, strike=None, direction=None):
        rej.append({"date": day, "minute": hhmm, "expiry": expiry,
                    "strike": strike, "direction": direction, "reason": reason})

    if not rec.get("accepted"):
        reject(f"not_accepted_http_{rec.get('http_status')}")
        return obs, rej
    try:
        body = json.loads(rec["raw"])
    except Exception:
        reject("raw_not_json")
        return obs, rej
    if body.get("status") != "success":
        reject("vendor_status_not_success")
        return obs, rej
    data = body.get("data") or {}
    underlying = data.get("last_price")
    if not isinstance(underlying, (int, float)) or underlying <= 0:
        reject("invalid_underlying")
        return obs, rej
    oc = data.get("oc") or {}
    if not oc:
        reject("empty_chain")
        return obs, rej
    try:
        strikes = sorted(float(k) for k in oc.keys())
    except Exception:
        reject("unparseable_strikes")
        return obs, rej
    ai = atm_index(strikes, float(underlying))
    for offset in OFFSETS:
        idx = ai + offset
        if idx < 0 or idx >= len(strikes):
            reject("offset_strike_not_listed", direction=None)
            continue
        strike = strikes[idx]
        row = oc.get(f"{strike:.6f}") or oc.get(str(strike)) or {}
        for direction in DIRECTIONS:
            leg = row.get(direction.lower())
            if not isinstance(leg, dict):
                reject("missing_leg", strike, direction)
                continue
            sid = leg.get("security_id")
            bid = leg.get("top_bid_price")
            ask = leg.get("top_ask_price")
            if sid is None:
                reject("unidentified_contract", strike, direction)
                continue
            if not isinstance(bid, (int, float)) or bid <= 0:
                reject("nonpositive_bid", strike, direction)
                continue
            if not isinstance(ask, (int, float)) or ask <= bid:
                reject("ask_not_above_bid", strike, direction)
                continue
            obs.append({
                "date": day, "minute": hhmm, "scheduled_ts": sched,
                "receipt_ts": rec["receipt_ts"], "expiry": expiry, "dte": dte,
                "direction": direction, "strike": strike, "offset": offset,
                "security_id": str(sid), "underlying": float(underlying),
                "bid": float(bid), "ask": float(ask),
                "rel_half_spread": (ask - bid) / (ask + bid),
                "cell": cell_key(direction, dte, hhmm, offset),
            })
    return obs, rej


def load_archive(raw_root):
    """Returns (observations deduped, rejections, per-session stats)."""
    best = {}  # (date, minute, security_id) -> obs with earliest receipt
    rejections = []
    sessions = {}
    if not os.path.isdir(raw_root):
        return [], [], {}
    for day in sorted(os.listdir(raw_root)):
        dpath = os.path.join(raw_root, day)
        if not os.path.isdir(dpath):
            continue
        try:
            date.fromisoformat(day)
        except ValueError:
            continue
        sessions[day] = {"minutes": 0, "records": 0}
        for fn in sorted(os.listdir(dpath)):
            if not fn.endswith(".jsonl"):
                continue
            sessions[day]["minutes"] += 1
            with open(os.path.join(dpath, fn)) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    sessions[day]["records"] += 1
                    obs, rej = extract_record(rec, day)
                    rejections.extend(rej)
                    for o in obs:
                        key = (o["date"], o["minute"], o["security_id"])
                        if key not in best or o["receipt_ts"] < best[key]["receipt_ts"]:
                            best[key] = o
    return list(best.values()), rejections, sessions


def compute_h(observations):
    vals = sorted(o["rel_half_spread"] for o in observations)
    m = len(vals)
    if m == 0:
        return None, 0
    rank = math.ceil(0.95 * m)
    return vals[rank - 1], m


def bucket_counts(observations):
    counts = {c: {"n": 0, "sessions": set()} for c in all_cells()}
    for o in observations:
        c = counts[o["cell"]]
        c["n"] += 1
        c["sessions"].add(o["date"])
    return counts


def coverage_report(observations, counts):
    per_session = {}
    for o in observations:
        per_session[o["date"]] = per_session.get(o["date"], 0) + 1
    qualifying = [d for d, n in per_session.items() if n >= 1000]
    cell_fail = [c for c, v in counts.items() if v["n"] < 100 or len(v["sessions"]) < 5]
    return {
        "total_valid": len(observations),
        "per_session": dict(sorted(per_session.items())),
        "qualifying_sessions_ge1000": len(qualifying),
        "floor_10_sessions": len(qualifying) >= 10,
        "floor_18000_total": len(observations) >= 18000,
        "floor_90_cells": len(cell_fail) == 0,
        "failing_cells": [list(c) for c in cell_fail],
    }


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
