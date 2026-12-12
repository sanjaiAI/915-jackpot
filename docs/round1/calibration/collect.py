#!/usr/bin/env python3
"""915-jackpot calibration snapshot collector (S1-CB2 spec section 3).

Strategy-agnostic spread-calibration infrastructure: archives raw Dhan REST
option-chain responses once per minute, 09:20-15:20 IST, on official NSE
sessions 2026-12-14..2026-12-30 only. No orders, no account endpoints;
market-data chain reads only.

Scheduling semantics (frozen): each minute's scheduled request time is
HH:MM:00 IST. Expiry chain calls are staggered (rate limit: Dhan option
chain 1 req/3s per underlying+expiry) starting at :00; a response counts
only if received within 5s of the scheduled time. Late/failed responses are
archived as logged gaps, never fabricated or backfilled.

Token: read per minute from the bridge token file (read-only). Token values
are never printed or logged. On 401 the minute is logged as a gap and the
next minute re-reads the (bridge-refreshed) token.
"""

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import date, datetime, time as dtime, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
WINDOW_START = date(2026, 12, 14)
WINDOW_END = date(2026, 12, 30)
NSE_HOLIDAYS = {date(2026, 12, 25)}  # Christmas; regular sessions only
FIRST_MINUTE = dtime(9, 20)
LAST_MINUTE = dtime(15, 20)
ACCEPT_SECONDS = 5.0
STAGGER_SECONDS = 1.1
TOKEN_FILE = os.environ.get("DHAN_TOKEN_FILE", "/var/lib/fewg-dhan/token.json")
DATA_ROOT = os.environ.get("CAL_DATA_ROOT", "/opt/fewg/recorded-data/915-calibration")
API_BASE = "https://api.dhan.co"
UNDERLYING_SCRIP = 13
UNDERLYING_SEG = "IDX_I"


def is_session(d):
    return WINDOW_START <= d <= WINDOW_END and d.weekday() < 5 and d not in NSE_HOLIDAYS


def session_calendar():
    out, d = [], WINDOW_START
    while d <= WINDOW_END:
        if is_session(d):
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def read_token():
    with open(TOKEN_FILE) as f:
        tok = json.load(f)
    return str(tok[0]), str(tok[1])


def post(path, payload, token, client, timeout=4.5):
    req = urllib.request.Request(
        API_BASE + path,
        data=json.dumps(payload).encode(),
        headers={"access-token": token, "client-id": client,
                 "Content-Type": "application/json"},
        method="POST",
    )
    req_ts = datetime.now(IST)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode()
            return req_ts, datetime.now(IST), r.status, raw
    except urllib.error.HTTPError as e:
        return req_ts, datetime.now(IST), e.code, e.read().decode(errors="replace")[:2000]
    except Exception as e:  # transport failure -> logged gap
        return req_ts, datetime.now(IST), 0, f"transport_error:{type(e).__name__}"


def fetch_expiries(token, client):
    _, _, status, raw = post("/v2/optionchain/expirylist",
                             {"UnderlyingScrip": UNDERLYING_SCRIP,
                              "UnderlyingSeg": UNDERLYING_SEG}, token, client, timeout=10)
    if status != 200:
        raise RuntimeError(f"expirylist_http_{status}")
    body = json.loads(raw)
    if body.get("status") != "success":
        raise RuntimeError("expirylist_not_success")
    return [date.fromisoformat(x) for x in body["data"]]


def expiries_in_window(expiries, session_day):
    return [e for e in expiries if 5 <= (e - session_day).days <= 21]


def minute_path(day, hhmm):
    return os.path.join(DATA_ROOT, "raw", day.isoformat(), f"{hhmm}.jsonl")


def collect_minute(day, scheduled, expiries, stagger):
    """One scheduled minute: staggered chain call per expiry. Returns records."""
    token, client = read_token()
    records = [None] * len(expiries)

    def worker(i, expiry):
        delay = i * stagger
        wait = (scheduled + timedelta(seconds=delay) - datetime.now(IST)).total_seconds()
        if wait > 0:
            time.sleep(wait)
        req_ts, rcv_ts, status, raw = post(
            "/v2/optionchain",
            {"UnderlyingScrip": UNDERLYING_SCRIP, "UnderlyingSeg": UNDERLYING_SEG,
             "Expiry": expiry.isoformat()}, token, client)
        records[i] = {
            "scheduled_ts": scheduled.isoformat(),
            "request_ts": req_ts.isoformat(),
            "receipt_ts": rcv_ts.isoformat(),
            "expiry": expiry.isoformat(),
            "dte": (expiry - day).days,
            "http_status": status,
            "accepted": status == 200 and (rcv_ts - scheduled).total_seconds() <= ACCEPT_SECONDS,
            "raw": raw,
        }

    threads = [threading.Thread(target=worker, args=(i, e)) for i, e in enumerate(expiries)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    return [r for r in records if r is not None]


def write_minute(day, scheduled, records):
    hhmm = scheduled.strftime("%H%M")
    path = minute_path(day, hhmm)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, path)
    return path


def update_manifest(day, entry):
    mpath = os.path.join(DATA_ROOT, "raw", day.isoformat(), "manifest.json")
    os.makedirs(os.path.dirname(mpath), exist_ok=True)
    manifest = {"date": day.isoformat(), "minutes": {}}
    if os.path.exists(mpath):
        try:
            manifest = json.load(open(mpath))
        except Exception:
            pass
    manifest["minutes"][entry["hhmm"]] = entry
    tmp = mpath + ".tmp"
    with open(tmp, "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    os.replace(tmp, mpath)


def run_session(day):
    if not is_session(day):
        print(f"{day}: not a collection session; exiting")
        return 0
    token, client = read_token()
    expiries = expiries_in_window(fetch_expiries(token, client), day)
    print(f"{day}: expiries in DTE 5-21: {[e.isoformat() for e in expiries]}")
    stagger = STAGGER_SECONDS
    consecutive_429 = 0
    t = datetime.combine(day, FIRST_MINUTE, IST)
    last = datetime.combine(day, LAST_MINUTE, IST)
    while t <= last:
        hhmm = t.strftime("%H%M")
        if os.path.exists(minute_path(day, hhmm)):
            t += timedelta(minutes=1)
            continue  # resume-safe: minute already archived
        now = datetime.now(IST)
        if now > t + timedelta(seconds=ACCEPT_SECONDS):
            update_manifest(day, {"hhmm": hhmm, "status": "missed_late_start"})
            t += timedelta(minutes=1)
            continue
        wait = (t - now).total_seconds()
        if wait > 0:
            time.sleep(wait)
        records = collect_minute(day, t, expiries, stagger)
        write_minute(day, t, records)
        ok = sum(1 for r in records if r["accepted"])
        update_manifest(day, {"hhmm": hhmm, "status": "collected",
                              "expiries": len(records), "accepted": ok,
                              "http": [r["http_status"] for r in records]})
        if any(r["http_status"] == 429 for r in records):
            consecutive_429 += 1
            if consecutive_429 >= 3:
                stagger = min(stagger * 1.5, 1.6)
                print(f"{hhmm}: repeated 429; stagger -> {stagger:.2f}s")
        else:
            consecutive_429 = 0
        t += timedelta(minutes=1)
    print(f"{day}: session collection complete")
    return 0


def dry_run():
    today = datetime.now(IST).date()
    print("calendar:", session_calendar())
    print("today:", today.isoformat(), "is_session:", is_session(today))
    try:
        token, client = read_token()
        print(f"token file readable: yes (token len {len(token)}, client len {len(client)})")
    except Exception as e:
        print(f"token file readable: NO ({type(e).__name__})")
    print("data root:", DATA_ROOT, "writable:", os.access(os.path.dirname(DATA_ROOT) or ".", os.W_OK))
    print(f"schedule: {FIRST_MINUTE}-{LAST_MINUTE} IST, accept <= {ACCEPT_SECONDS}s, stagger {STAGGER_SECONDS}s")
    return 0


def test_call():
    token, client = read_token()
    expiries = fetch_expiries(token, client)
    today = datetime.now(IST).date()
    win = expiries_in_window(expiries, today)
    print("expiries:", [e.isoformat() for e in expiries[:5]], "in-window today:", [e.isoformat() for e in win])
    target = win[0] if win else expiries[0]
    _, _, status, raw = post("/v2/optionchain",
                             {"UnderlyingScrip": UNDERLYING_SCRIP,
                              "UnderlyingSeg": UNDERLYING_SEG, "Expiry": target.isoformat()},
                             token, client, timeout=10)
    print("chain http:", status)
    if status == 200:
        d = json.loads(raw)["data"]
        print("underlying last_price:", d.get("last_price"), "strikes:", len(d.get("oc", {})))
    return 0 if status == 200 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-run", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test-call", action="store_true")
    ap.add_argument("--date", default=None)
    args = ap.parse_args()
    if args.dry_run:
        return dry_run()
    if args.test_call:
        return test_call()
    day = date.fromisoformat(args.date) if args.date else datetime.now(IST).date()
    return run_session(day)


if __name__ == "__main__":
    sys.exit(main())
