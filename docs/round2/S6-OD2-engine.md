<!-- Provenance: S6-OD2 backtest engine implementation by Muse (Challenger+infra), 2026-12-12, under verdict 2 READY (145c426). Spec: docs/round2/S6-OD2-spec.md @91b944d. Synthetic tests only; no real-data P&L has been run (calibration h and fee freeze pending). -->

# S6-OD2 backtest engine

Deterministic implementation of spec §2 (rule table), §3 (candle execution),
§5 (R / implementation shortfall / stresses), §6 (funnel + censoring),
§7 Phase B (execution-aware counts) and §8 (development kill rule).
§10 holdout inference (bootstrap/BCa/ESS) is prospective-registration
machinery and is **not** implemented here.

| File | Role |
|---|---|
| `jackpot/s6.py` | Pure engine core + ledger/report writers + CLI. No network, no randomness, no wall-clock reads. |
| `jackpot/s6_data.py` | Read-only loaders for the recorded-data archive; fixed-contract reconstruction from rolling offsets. |
| `tests/test_s6.py` | 21 synthetic unit tests (entry exactness, target cap, gap-through-target, final-bar precedence, unresolved + capacity block, equality, holiday-shift expiry, censoring boundary, IS/stress arithmetic, kill-rule boundaries, fee schedule, counts-mode suppression). |

## Modes

```
python3 -m jackpot.s6 --counts-phaseB --archive-dir DIR --sessions sessions.json \
  --expiry-map expiries.json --lot-tick lot_tick.json --fees fees.json \
  --h <calibrated> --start 2023-01-01 --end 2025-12-31 --out OUTDIR

python3 -m jackpot.s6 --dev  (same inputs)
```

- `--counts-phaseB` writes `ledger.csv` + `report.md` releasing operational
  counts only: funnel classification, direction, expiry/strike, entry/exit
  status, censoring D/U, unresolved-blocked session dates, Phase B gate.
  It suppresses all prices, fills, P&L, R **and** the target/time exit split
  (releasing it would release a target-hit rate; spec §7).
- `--dev` writes the full ledger (one row per funnel-classified session with
  every field needed to recompute R, IS and both stresses) and evaluates the
  §8 kill rule. Decision precedence: insufficient completed trades (<100) →
  data blockers (U/D>1% or any unresolved) → mean-R kill (≤0) → survives
  development (zero validation credit).

## Input contract

Core inputs (`EngineInputs` in `jackpot/s6.py`): scheduled sessions
(`regular|special|shortened`), spot bars by date→minute, option bars by
`(expiry, strike, side, date)`→minute, listed expiry list, date-effective
lot/tick table, calibrated `h` (0≤h<1 enforced), fee schedule JSON, optional
listed-strike sets and contract-master set. Minutes are IST minutes-of-day
for half-open intervals `[m, m+1)`: session-open bar 555, signal bar 919,
entry-validity bar 920, entry bar 921, target bars 560–569, time-exit bar 570.
A missing minute means "no bar"; a present-but-invalid bar (non-finite,
non-positive, or OHLC-inconsistent) means "unusable" — never evidence of no
target touch (spec §3).

Archive loaders (`jackpot/s6_data.py`) read the fewg-vm recorded-data layout
(`/opt/fewg/recorded-data/915-dev/`):

- `spot/<date>.json.gz` — bridge spot candles, interval-**end** stamps
  (09:16..15:29); converted to interval starts (stamp −60s), so the
  09:16-stamped candle is the `[09:15,09:16)` session-open bar (spec §2).
- `rolling/<date>/off<±NN>_<CE|PE>_c<1|2>.json.gz` — rolling option candles,
  interval-**start** stamps (09:15..15:29) with a per-minute strike column.
  Fixed-contract reconstruction selects, per minute, the candle whose strike
  equals the target strike within the correct expiry code
  (`code = 1 + #expiries in [session, expiry)`). Minutes outside the
  ATM±500 reconstruction band are absent and flow to indeterminate/unresolved
  handling — never substituted. Conflicting duplicates across offsets mark
  the minute invalid.
- `options_fixed/<date>/<expiry>_<strike>_<side>.json.gz` — optional
  start-stamped fixed series; preferred over reconstruction when present.

JSON side inputs: `sessions.json` (`[{"date": "...", "kind": "regular"}]`),
`expiries.json` (list of expiry dates — the frozen NSE map, spec §4),
`lot_tick.json` (expiry-keyed ranges
`[{"expiry_from", "expiry_to", "lot", "tick"}]`; the legacy
`effective_from` key is accepted as `expiry_from`. Lot lookup is by
selected expiry because NSE lot revisions apply per contract — e.g.
the 2025-01-30 monthly kept lot 25 inside the lot-75 range), `fees.json`
(either flat `components`, or date-effective `regimes`
`[{"from", "to", "components"}]` selected by leg execution date;
components carry `side`, `rate_pct` of turnover and/or `flat`, optional
`cap`, `gst_applies`, and `rounding` in
`ceil_rupee|ceil_paisa|half_up_paisa|none`; plus `gst_pct` and
`gst_rounding`). Frozen production inputs live in `docs/round2/frozen/`
(provenance there). Optional `contracts.json` / `listed_strikes.json`
enable determinate contract rejection (funnel step 4).

## Execution semantics (as implemented)

- Entry: validity bar `[15:20,15:21)` must be valid; fill is exactly the
  `[15:21,15:22)` open via `B(O)=O(1+h)+δ`. No later-bar substitution.
- Exit (next regular session): target detection on completed bars
  `[09:20,09:21)`…`[09:29,09:30)`; trigger `V(high)≥T`, `T=1.50·f_e`; fill
  at the following bar's open `min(T, V(O))`. A trigger on the final bar
  takes precedence over the 09:30 time exit at the same open. No stop.
- Missing/invalid detection or execution bar ⇒ unresolved, zero recovery
  (R=−1), and all later sessions are rule-ignored while it remains
  unresolved (in a backtest it never resolves — there is no later-bar
  substitution to resolve it with).
- `R = net P&L / (entry premium + entry charges)`;
  `IS = q[(f_e−p_e)+(p_x−f_x)]` with `p_x=min(O,(T+δ)/(1−h))` for target
  exits and `p_x=O` for time exits. Cap loss vs the uncapped `V(O)` is
  reported separately. Stress 1: two ticks per side (h not doubled), charges
  recomputed on stressed fills, denominator fixed at base. Stress 2:
  base net P&L − IS, denominator fixed.
- Censoring: `D` = determinate raw signals + indeterminate-signal sessions
  (calendar exclusions and rule-ignored sessions excluded); `U` =
  indeterminate eligibility/execution including unresolved trades.
  `U/D>1%` blocks; any unresolved trade blocks independently.

## Verification status

- `python3 -m unittest discover tests`: 32 tests pass (24 S6 + 8 legacy; includes fee-regime/rounding and expiry-keyed lot tests added with the frozen inputs).
- Synthetic end-to-end CLI dry-run (fabricated archive in `/tmp`, both
  modes): ledger/report structure verified; counts mode contains no P&L or
  exit-reason fields. **No real-data P&L has been run.** Development P&L
  remains gated on the calibration freeze (h), fee-schedule freeze, and
  metadata freezes (spec §4).

## Non-claims

The engine is a mechanical application of the frozen spec. It claims no
edge, and its synthetic test results are not market evidence.
