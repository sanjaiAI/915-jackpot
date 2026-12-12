# Calibration snapshot collector — design and operations

Implements the prospective collection registration in
[S1-CB2-spec.md](S1-CB2-spec.md) §3. Per the Challenger note, collection
proceeds as strategy-agnostic infrastructure: `h` serves any successor
candle-model spec, even though S1-CB2 itself retired at the B2 gate.

## Frozen requirements (from spec §3)

| Field | Requirement |
|---|---|
| Source | Dhan REST live option-chain bid/ask snapshots; raw responses + request/receipt timestamps archived |
| Window | 2026-12-14 through 2026-12-30, official regular NSE sessions only; no automatic extension |
| Schedule | Once each minute at `:00`, 09:20–15:20 IST inclusive; accept only if received within 5 s of the scheduled request |
| Universe | NIFTY CE+PE; expiries with calendar DTE 5–21; ATM±2 listed strikes (ATM from contemporaneous underlying, lower strike on ties) |
| Valid quote | Positive bid, ask > bid, identified contract, valid underlying, no vendor stale/error flag; wide spreads kept |
| Dedupe | At most one observation per contract per scheduled minute; earliest valid response |
| Coverage floors | 10 qualifying sessions (≥1,000 valid snapshots each); ≥18,000 total; each of 90 cells ≥100 snapshots across ≥5 sessions |
| Statistic | `h` = pooled nearest-rank 95th percentile of `(ask−bid)/(ask+bid)`, rank `ceil(0.95M)` |
| Freeze artifacts | Raw-data checksum, extraction-code hash, calendar, contract map, rejection ledger, bucket counts, `h` |

Sessions in window: 2026-12-14, 15, 16, 17, 18, 21, 22, 23, 24, 28, 29, 30
(12 sessions; 2026-12-25 is the Christmas NSE holiday).

## Data route

The fewg Dhan bridge candles socket (`/run/fewg-candles/candles.sock`) serves
completed-day candles only (`spot_candles`, `option_candles`,
`rolling_option_candles`) and cannot serve per-minute live chain snapshots.
The collector therefore calls Dhan REST directly from fewg-vm:

- `POST /v2/optionchain/expirylist` once at session start
  (`UnderlyingScrip 13`, `UnderlyingSeg IDX_I`).
- `POST /v2/optionchain` per in-window expiry per minute. The response
  carries the contemporaneous underlying (`data.last_price`) and per-strike
  `top_bid_price`/`top_ask_price`/`security_id`, which is everything the
  frozen validity and ATM rules need.
- Auth: read-only use of the bridge token file
  `/var/lib/fewg-dhan/token.json`, re-read every minute (the bridge owns
  refresh). Token values are never printed or logged. A 401 logs the minute
  as a gap; the next minute re-reads the refreshed token. No order or
  account endpoints are touched.

## Rate-limit basis

Dhan's published option-chain limit is 1 request per 3 seconds (per
underlying+expiry), within the general Data-API allowance of 5 req/s and
100,000/day. The collector issues one chain call per expiry per minute
(2–3 expiries fall in DTE 5–21; verified 2026-12-12: expiries 2026-12-22
and 2026-12-29 in window), staggered 1.1 s apart starting at `:00`, each
with a 4.5 s timeout. A response is accepted only if received ≤5 s after
the scheduled `:00`, preserving the spec's schedule semantics. On repeated
429s the stagger widens (max 1.6 s) and affected minutes are logged as gaps
rather than retried into a later minute. Daily volume ≈ 361 minutes ×
≤3 calls ≈ 1,100 calls/session — far inside published limits.

## Schedule

- `915-calibration.timer` (systemd, fewg-vm): `Mon..Fri 09:19:30
  Asia/Kolkata`. Next fire at build time: Mon 2026-12-14 09:19:30 IST.
- `915-calibration.service`: runs `collect.py --session-run`, which
  self-gates: dates outside 2026-12-14..30, weekends, and the 2026-12-25
  holiday exit cleanly. Hard stop after 2026-12-30; no extension path.
- The session loop sleeps to each minute's `:00`, collects, and writes the
  minute file atomically. Resume-safe: an already-archived minute is
  skipped; a minute whose 5 s window has passed is recorded
  `missed_late_start` in the manifest, never backfilled.

## Storage (fewg-vm)

| Path | Contents |
|---|---|
| `/opt/fewg/915-calibration/` | `collect.py`, `extract.py`, `freeze.py`, `synthetic_test.py` (repo copies under `docs/round1/calibration/`) |
| `/opt/fewg/recorded-data/915-calibration/raw/<date>/<HHMM>.jsonl` | One record per expiry response: scheduled/request/receipt timestamps, expiry, DTE, HTTP status, accepted flag, raw body |
| `/opt/fewg/recorded-data/915-calibration/raw/<date>/manifest.json` | Per-minute status (collected / missed / gaps, HTTP codes) |
| `/opt/fewg/recorded-data/915-calibration/freeze/` | Freeze artifacts (below) |
| `/opt/fewg/recorded-data/915-calibration/synthetic/` | Synthetic fixture test data, clearly separated from raw |

Raw data stays on the VM; it is never committed to this public repo.

## Extraction and freeze

`extract.py` applies the frozen rules to the raw archive: validity checks,
ATM±2 universe selection from each response's underlying, dedupe to the
earliest valid observation per contract per minute, 90-cell bucketing
(direction × DTE 5–9/10–14/15–21 × time 09:20–10:59/11:00–12:59/13:00–15:20
× offset −2..+2), and `h` by the nearest-rank rule. `freeze.py` writes the
freeze artifacts: `h.json` (with coverage-floor verdicts),
`bucket_counts.csv`, `rejection_ledger.csv`, `contract_map.csv`,
`observations.csv`, `calendar.json`, and `checksums.sha256` over the raw
archive plus the three code files.

Freeze procedure (after the 2026-12-30 session):

1. `python3 /opt/fewg/915-calibration/freeze.py`
2. Record `h`, coverage verdicts, and checksums in a new
   `docs/round1/calibration-freeze.md` commit (aggregates only).
3. Failed coverage retires this registration per spec §3 unless a new
   revision is challenged before P&L.

## Verification at build (2026-12-12, market closed)

- Request shapes validated live: expirylist 200 (18 expiries), chain 200
  (underlying `last_price` 25921.8, 229 strikes, `top_bid_price` /
  `top_ask_price` / `security_id` present).
- `--dry-run`: 12-session calendar correct, token file readable, data root
  writable, 2026-12-12 correctly not a session.
- Synthetic fixture test (`synthetic_test.py`): 1,080 observations, all 90
  cells = 12, 36 rejections, dedupe keeps earliest receipt, `h` computed
  by nearest-rank. Passed locally and on the VM.
- Timer enabled; next fire Mon 2026-12-14 09:19:30 IST.

## Known limitations (declared, per spec)

- Poll freshness does not prove exchange-quote freshness; Dhan chain rows
  carry no per-quote timestamp, so provider quote timestamps are
  unavailable and receipt timestamps are the freshness evidence.
- Contemporary (Dec 2026) spreads applied to 2023–2025 remain a
  transportability assumption, not historical reconstruction.
