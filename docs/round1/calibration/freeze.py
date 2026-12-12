#!/usr/bin/env python3
"""Freeze the 915 calibration archive (run after 2026-12-30 session).

Writes freeze artifacts under <data_root>/freeze/:
  h.json                 resulting h + observation count + coverage floors
  bucket_counts.csv      90 cells with n and session counts
  rejection_ledger.csv   every rejected quote/record with reason
  contract_map.csv       security_id -> expiry/strike/direction seen
  calendar.json          collection session calendar + per-session stats
  checksums.sha256       raw archive files + extraction code hashes
  observations.csv       deduped valid observations (derived, not raw)
Usage: freeze.py [--data-root PATH] [--raw-subdir raw]
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract as ex

IST = ZoneInfo("Asia/Kolkata")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default=os.environ.get(
        "CAL_DATA_ROOT", "/opt/fewg/recorded-data/915-calibration"))
    ap.add_argument("--raw-subdir", default="raw")
    args = ap.parse_args()
    raw_root = os.path.join(args.data_root, args.raw_subdir)
    out = os.path.join(args.data_root, "freeze")
    os.makedirs(out, exist_ok=True)

    observations, rejections, sessions = ex.load_archive(raw_root)
    h, m = ex.compute_h(observations)
    counts = ex.bucket_counts(observations)
    cov = ex.coverage_report(observations, counts)

    with open(os.path.join(out, "h.json"), "w") as f:
        json.dump({"h": h, "m_observations": m, "statistic":
                   "pooled nearest-rank 95th percentile of (ask-bid)/(ask+bid)",
                   "frozen_at": datetime.now(IST).isoformat(),
                   "coverage": cov}, f, indent=1)

    with open(os.path.join(out, "bucket_counts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["direction", "dte_bucket", "time_bucket", "offset", "n", "sessions"])
        for c in ex.all_cells():
            v = counts[c]
            w.writerow([c[0], c[1], c[2], c[3], v["n"], len(v["sessions"])])

    with open(os.path.join(out, "rejection_ledger.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "minute", "expiry", "strike", "direction", "reason"])
        for r in rejections:
            w.writerow([r["date"], r["minute"], r["expiry"], r["strike"],
                        r["direction"], r["reason"]])

    cmap = {}
    for o in observations:
        cmap[o["security_id"]] = (o["expiry"], o["strike"], o["direction"])
    with open(os.path.join(out, "contract_map.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["security_id", "expiry", "strike", "direction"])
        for sid in sorted(cmap):
            w.writerow([sid, *cmap[sid]])

    with open(os.path.join(out, "observations.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "minute", "expiry", "dte", "direction", "strike",
                    "offset", "security_id", "underlying", "bid", "ask",
                    "rel_half_spread"])
        for o in sorted(observations, key=lambda x: (x["date"], x["minute"], x["security_id"])):
            w.writerow([o["date"], o["minute"], o["expiry"], o["dte"], o["direction"],
                        o["strike"], o["offset"], o["security_id"], o["underlying"],
                        o["bid"], o["ask"], f"{o['rel_half_spread']:.10f}"])

    with open(os.path.join(out, "calendar.json"), "w") as f:
        json.dump({"sessions": sessions, "per_session_valid": cov["per_session"]}, f, indent=1)

    lines = []
    for root, _, files in os.walk(raw_root):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            lines.append(f"{ex.sha256_file(p)}  {os.path.relpath(p, args.data_root)}")
    here = os.path.dirname(os.path.abspath(__file__))
    for fn in ("collect.py", "extract.py", "freeze.py"):
        p = os.path.join(here, fn)
        if os.path.exists(p):
            lines.append(f"{ex.sha256_file(p)}  code/{fn}")
    with open(os.path.join(out, "checksums.sha256"), "w") as f:
        f.write("\n".join(lines) + "\n")

    print(f"h={h} m={m} total_valid={cov['total_valid']} "
          f"qualifying_sessions={cov['qualifying_sessions_ge1000']} "
          f"floors: sessions={cov['floor_10_sessions']} total={cov['floor_18000_total']} "
          f"cells={cov['floor_90_cells']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
