#!/usr/bin/env python3
"""Synthetic fixture test for extract/freeze. SYNTHETIC data only, clearly
labeled; verifies bucket counting, dedupe, rejections, and h computation."""
import json, os, random, subprocess, sys

ROOT = "/tmp/915cal/synthetic-data"
RAW = os.path.join(ROOT, "raw")
random.seed(91502)

# 6 synthetic sessions, 3 expiries each (DTE 7/12/18), minutes across all
# time buckets. Chain: underlying 26000, strikes 25500..26500 step 50.
def chain_body(underlying, spread_rel, exp_tag):
    oc = {}
    for k in range(25500, 26501, 50):
        mid = max(5.0, 400 - abs(k - underlying) * 0.8)
        half = mid * spread_rel
        oc[f"{k:.6f}"] = {
            "ce": {"security_id": exp_tag * 1000000 + 100000 + k, "top_bid_price": round(mid - half, 2),
                   "top_ask_price": round(mid + half, 2), "oi": 1000},
            "pe": {"security_id": exp_tag * 1000000 + 200000 + k, "top_bid_price": round(mid - half, 2),
                   "top_ask_price": round(mid + half, 2), "oi": 1000},
        }
    return {"status": "success", "data": {"last_price": underlying, "oc": oc}}

sessions = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21"]
minutes = ["09:25", "10:30", "11:15", "12:45", "13:30", "15:10"]
for day in sessions:
    d = os.path.join(RAW, day); os.makedirs(d, exist_ok=True)
    for hhmm in minutes:
        recs = []
        for tag, (exp, dte) in enumerate([("2026-12-22", 7), ("2026-12-29", 12), ("2027-01-05", 18)], start=1):
            body = chain_body(26010.0, random.uniform(0.002, 0.03), tag)
            recs.append({"scheduled_ts": f"{day}T{hhmm}:00+05:30",
                         "request_ts": f"{day}T{hhmm}:00.100000+05:30",
                         "receipt_ts": f"{day}T{hhmm}:01.000000+05:30",
                         "expiry": exp, "dte": dte, "http_status": 200,
                         "accepted": True, "raw": json.dumps(body)})
        # duplicate record for same expiry/minute (later receipt) -> dedupe keeps earliest
        recs.append(dict(recs[0], receipt_ts=f"{day}T{hhmm}:02.000000+05:30"))
        # one late/unaccepted record -> rejection
        recs.append({"scheduled_ts": f"{day}T{hhmm}:00+05:30",
                     "request_ts": f"{day}T{hhmm}:00.100000+05:30",
                     "receipt_ts": f"{day}T{hhmm}:09.000000+05:30",
                     "expiry": "2026-12-22", "dte": 7, "http_status": 200,
                     "accepted": False, "raw": "{}"})
        with open(os.path.join(d, hhmm.replace(":", "") + ".jsonl"), "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")

out = subprocess.run([sys.executable, "/tmp/915cal/freeze.py", "--data-root", ROOT],
                     capture_output=True, text=True)
print(out.stdout, out.stderr)
h = json.load(open(os.path.join(ROOT, "freeze/h.json")))
# expected obs: 6 sessions * 6 minutes * 3 expiries * 5 offsets * 2 directions = 1080
assert h["m_observations"] == 1080, h["m_observations"]
assert h["h"] is not None and 0 < h["h"] < 0.05, h["h"]
# ATM: underlying 26010 -> ATM 26000 (gap10 vs 26050 gap40); offsets -2..2 = 25900..26100
import csv
rows = list(csv.reader(open(os.path.join(ROOT, "freeze/bucket_counts.csv"))))
assert len(rows) == 91, len(rows)  # header + 90 cells
cells = {tuple(r[:4]): int(r[4]) for r in rows[1:]}
# each cell: 6 sessions * 2 minutes in its time bucket = 12
assert all(v == 12 for v in cells.values()), [v for v in cells.values() if v != 12]
rej = list(csv.reader(open(os.path.join(ROOT, "freeze/rejection_ledger.csv"))))
assert len(rej) == 1 + 36, len(rej)  # 36 unaccepted records
print("SYNTHETIC TEST PASSED: m=1080, h=", round(h["h"], 6), "all 90 cells=12, rejections=36")
print("coverage floors (expected fail on synthetic size):", h["coverage"]["floor_10_sessions"], h["coverage"]["floor_18000_total"], h["coverage"]["floor_90_cells"])
