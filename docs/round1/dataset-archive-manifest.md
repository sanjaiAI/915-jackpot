# Development dataset archive — manifest (aggregates only)

- **Date:** 2026-12-12 (IST). **Owner:** Muse (infra/execution role).
- **Purpose:** freeze the S1-CB2 development dataset from Dhan before the rolling
  5-year history floor (≈2021-12-13 at audit time) advances into it.
  See `dhan-data-audit.md` §7.
- **Archive location (not in Git):** fewg VM `/opt/fewg/recorded-data/915-dev/`
  (root-owned, mode 750). Raw data never enters this public repo.
- **Status at this commit: spot archive COMPLETE; rolling-option archive
  IN PROGRESS** (see "Fetch status" below). This document will be updated with
  final coverage when the fetch completes.

## Format

Per-file gzipped raw bridge JSON, exactly as returned by the fewg Dhan bridge
socket commands (`nifty-candles`, `nifty-rolling-option`); no transformation.

| Path | Content |
|---|---|
| `spot/<date>.json.gz` | NIFTY spot 1-min, cols `timestamp,open,high,low,close,volume`; 374 candles/full session, first stamp 09:16 IST (open = 09:15 session open), last 15:29 |
| `rolling/<date>/off{±NN}_{CE\|PE}_c{1\|2}.json.gz` | Rolling ATM-relative option 1-min, cols `timestamp,open,high,low,close,volume,oi,iv,spot,strike`; 375 candles, first stamp 09:15; offsets −10..+10, expiry codes 1–2, CE+PE = 84 files/session |
| `manifest.json` | Per-file sha256, session list, coverage tables, error-ledger summary |
| `error-ledger.jsonl` | Every failed call: context, attempt, bridge reason, timestamp |
| `progress.json` | Live fetch progress (phase, counts) |
| `reference/expiry-calendar.json` | Frozen NSE weekly expiry calendar (rule + empirical sessions) |
| `reference/lot-tick.json` | Frozen lot-size history + tick (NSE circulars cited) |
| `reference/expiry-validation.json` | Code-1 expiry-day behaviour check per expiry |

Timestamps are epoch-seconds UTC candle-start; sessions Asia/Kolkata.
Labels: 2022-08..2022-12 = warm-up; **2023–2025 = development window**;
2026 = excluded from confirmation (calibration context only).

## Spot coverage — complete

Weekdays 2022-08-01..2026-12-11 probed; bridge-confirmed sessions archived.
Non-sessions (holidays) return `candles_unavailable` and are in the ledger.

| Year | Sessions | Full 374-candle | Anomalies |
|---|---|---|---|
| 2022 (Aug–Dec) | 103 | 99 | 4 sessions × 373 candles |
| 2023 | 245 | 240 | 5 sessions × 373 candles |
| 2024 | 245 | 245 | — |
| 2025 | 248 | 247 | 2025-10-21 Muhurat session, 60 candles |
| 2026 (to 11 Dec) | 232 | 232 | — |
| **Total** | **1,073** | **1,063** | 10 (all itemised in `manifest.json`) |

373-candle sessions have zero internal gaps (one endpoint minute absent at
source). No partial/gapped full sessions. 67 holiday errors, all
`candles_unavailable`.

## Rolling-option coverage — in progress

Scope: every spot-confirmed session 2023-01-01..2026-12-11 (970 sessions),
offsets −10..+10, codes 1–2, CE+PE (84 files/session, 81,480 files total).
Full ±10 band retained (no narrowing): the bridge serialises requests at
≈50 calls/min, so the fetch is a ~26 h resumable background job on the VM
(dev window 2023–2025 first, chronological order). At this commit:
36 sessions touched, 2,711 files archived, 2,656 at full 375 minutes;
short files (374 minutes) itemised per session in `manifest.json`.
`invalid_candles` errors concentrate at far code-2 offsets, as the audit
found; every failure is in `error-ledger.jsonl` with retries for transient
reasons. No rate-limit or DH-906 responses encountered; the fetcher stops
itself if they appear.

Fetch/finalise procedure (fewg VM):

```sh
cat /opt/fewg/recorded-data/915-dev/progress.json   # phase: fetch_complete when done
python3 /root/fetch915.py        # resumable; skips archived files
python3 /root/build_manifest.py  # rebuilds manifest.json + reference tables
```

## Reference tables (frozen in archive)

- **Expiry calendar:** Thursday weekly through 2025-08-28; Tuesday from
  2025-09-02 (SEBI circular SEBI/HO/MRD/MRD-TPD-1/P/CIR/2025/76, 26 May 2025;
  NSE FAOP/68685, FAOP/68747); holiday expiry → previous trading session
  (empirical session list from this archive). Validated against rolling
  code-1 behaviour on fetched expiry days: 6/6 consistent (code-1 ATM close
  ≈ intrinsic and ≪ code-2 close); validation extends as the fetch proceeds.
- **Lot size (by expiry):** 50 before 2024-05-02; 25 from 2024-05-02
  (NSE/FAOP/61372, 2 Apr 2024); 75 from 2025-01-02 (NSE/FAOP/64625,
  18 Oct 2024; new contracts from 2024-11-20); 65 from 2026-01-06
  (NSE/FAOP/70616, 3 Oct 2025). Transition caveat recorded in
  `reference/lot-tick.json`.
- **Tick:** ₹0.05 throughout; strike step 50 points.

## Checksums

`manifest.json` sha256 at this commit (partial rolling coverage — will change
on final rebuild): `844dd36cf3ddec497633c131a015b8ab19ce72484c8a370d87fbdc6d536fc744`.
Archive size at this commit: 38 MB (spot complete + rolling partial; final
rolling archive expected ≈1 GB). Per-file sha256 for every archived file is
inside `manifest.json` (`files_sha256`).
