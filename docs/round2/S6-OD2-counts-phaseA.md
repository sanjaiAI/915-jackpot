<!-- Provenance: S6-OD2 Phase A structural counts, computed by Muse (Challenger+infra) 2026-12-12 under verdict 2 READY. Spec: docs/round2/S6-OD2-spec.md @91b944d §2/§6/§7. Counts only — no P&L, no target-hit rates, no return summaries. Script: /root/915-counts-s6/phaseA.py on fewg-vm; data: /opt/fewg/recorded-data/915-dev/spot (raw Dhan bridge spot candles). -->

# S6-OD2 counts — Phase A (structural eligibility), 2023–2025

## Gate outcome

**Phase A PASSES**: structural entry opportunities are 245 (2023), 245 (2024) and 247 (2025) — every year far above the 80/year rejection floor. No year is rejected. Phase B (execution-aware eligibility) remains gated on calibration and the option-coverage audit; nothing here clears execution.

## Headline table

| Year | Weekdays | Weekday holidays | Special Saturdays | Special sessions | Scheduled regular sessions | Input-complete | Exact-equality no-signals | Expiry-window failures | Structural opportunities | CE | PE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | 260 | 15 | 0 | 0 | 245 | 245 | 0 | 0 | **245** | 129 | 116 |
| 2024 | 262 | 17 | 2 | 0 | 245 | 245 | 0 | 0 | **245** | 121 | 124 |
| 2025 | 261 | 13 | 1 | 1 | 247 | 247 | 0 | 0 | **247** | 123 | 124 |

Every scheduled regular session in 2023–2025 is input-complete, produces a strict direction, and has a qualifying expiry. The funnel therefore has no losses below step 0 in Phase A.

## Funnel (spec §6 order, mutually exclusive first-failure)

| Step | Class | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| 0 | Determinate calendar exclusion — special Saturday | 0 | 2 (2024-01-20, 2024-05-18) | 1 (2025-02-01) |
| 0 | Determinate calendar exclusion — special session (Muhurat) | 0 | 0 | 1 (2025-10-21) |
| 0 | Determinate calendar exclusion — no qualifying next regular session | 0 | 0 | 0 |
| 1 | Rule-ignored (position open) | Phase B — not evaluated in Phase A | | |
| 2 | Indeterminate signal eligibility (missing 09:16 open or [15:19,15:20) close) | 0 | 0 | 0 |
| 3 | Determinate no-signal (exact equality) | 0 | 0 | 0 |
| 4 | Determinate rejection — no expiry in 7–14 DTE window strictly after exit | 0 | 0 | 0 |
| — | **Structural entry opportunities** | **245** | **245** | **247** |

Secondary flags: none raised on any session (no conflicting duplicate stamps, no invalid OHLC on required bars).

## Direction balance and monthly distribution

Direction is near-balanced in every year (CE share: 52.7% in 2023, 49.4% in 2024, 49.8% in 2025). Monthly opportunities track the trading calendar (17–23 per month; full monthly table in the computation record):

| Month | 2023 | 2024 | 2025 |
|---|---|---|---|
| Jan | 21 | 21 | 23 |
| Feb | 20 | 21 | 19 |
| Mar | 21 | 18 | 19 |
| Apr | 17 | 20 | 19 |
| May | 22 | 21 | 21 |
| Jun | 21 | 19 | 21 |
| Jul | 21 | 22 | 23 |
| Aug | 22 | 21 | 19 |
| Sep | 20 | 21 | 22 |
| Oct | 20 | 22 | 20 |
| Nov | 20 | 18 | 19 |
| Dec | 20 | 21 | 22 |

## Methodology

**Data.** Dhan bridge NIFTY spot 1-minute candles from the recorded archive `/opt/fewg/recorded-data/915-dev/spot/` (raw bridge JSON, fetched 2026-12-11; 1,073 session files, 2022-08-01→2026-12-11). No additional fetching was needed: coverage of 2023–2025 plus January 2026 (for next-session and expiry lookups) is complete.

**Open/close derivation.** Archive candles are stamped 09:16–15:29 (374 per full session) with interval-end stamps: the 09:16-stamped candle covers [09:15,09:16). Session open = that candle's open (spec §2). Signal close = close of the 15:20-stamped candle, i.e. [15:19,15:20). Input-complete requires both bars present with valid OHLC (`low ≤ open,close ≤ high`, positive finite). Five 2023 sessions (2023-01-06, 02-02, 04-11, 04-25, 04-26) carry 373 candles, missing only the 15:29 stamp; both required inputs are present, so they are input-complete. Direction: signal close > open → CE, < → PE, exact equality → determinate no-signal (none occurred).

**Calendar.** Scheduled regular sessions are weekdays with a full 374/373-candle archive file. Weekday holidays are weekdays with no archive file, cross-validated against the CB2 fetch ledger (`candles_unavailable`/`non_trading_day` statuses) and the known NSE holiday list; the derived lists match NSE's published holidays, including the one-off closures 2024-01-22 (Ram Mandir inauguration), 2024-05-20 and 2024-11-20 (Maharashtra election days). Holiday counts: 15 (2023), 17 (2024), 13 (2025). The three spec-named special Saturdays (2024-01-20, 2024-05-18, 2025-02-01) are determinate calendar exclusions counted at step 0; the bridge returns no candles for them, which is recorded as a bridge-calendar limitation, not missing data. 2025-10-21 (Diwali) carries only a 60-candle afternoon Muhurat session (13:45–14:44 stamps) and is a step-0 special-session exclusion; 2024-11-01 (Diwali/Muhurat) has no archive file and is a weekday holiday for regular sessions. Every 2023–2025 regular session has a subsequent full regular session (next-session lookup extends into January 2026), so the no-next-session exclusion never fires; note 2024-01-19's next regular session is 2024-01-23 (special Saturday and the 2024-01-22 holiday intervene).

**Expiry map.** Date-effective NIFTY weekly expiries built from the NSE calendar rule: Thursdays through 2025-08-28; Tuesdays from 2025-09-02 (NSE expiry-day change effective September 2025). When the nominal expiry day is an NSE holiday, expiry shifts to the previous trading day. Shifted expiries in-window: 2023-01-25, 2023-03-29, **2023-06-28** (Bakri Id Thursday 2023-06-29 — the spec's validation case, confirmed), 2024-04-10, 2024-08-14, 2025-04-09, 2025-04-30, 2025-10-20 (Diwali Tuesday). Selection: earliest listed expiry with 7–14 calendar DTE on the entry date and strictly after the next-regular-session exit date. Because weekly spacing is 7 days (6–8 around shifts, 5 across the Aug/Sep 2025 transition), the [7,14] window always contains a qualifying expiry; the computation confirms zero expiry-window failures, including at the transition (entry 2025-08-29 → expiry 2025-09-09; entry 2025-09-01 → 2025-09-09).

**Strike.** Nearest listed strike to signal close on the 50-point grid, midpoint tie to the lower strike. Structurally always available on the grid; per-session strikes are in the CSV.

**Phase A scope.** Position capacity (step 1 rule-ignored), entry-bar validity, exit observability and censoring are Phase B and are not evaluated here. Phase A opportunities are therefore an upper bound on Phase B eligible entries; the Phase B pass still requires ≥80 eligible entries per year after execution filters plus the censoring gates.

## Files

- `S6-OD2-counts-phaseA.csv` — one row per 2023–2025 scheduled session plus the four step-0 special sessions (741 rows): `date,direction,expiry,strike,structural_status,flags`. No prices beyond what direction/strike selection required internally; open and signal-close values are not exported.
- Computation record (script, aggregates, derived holiday list and expiry map): fewg-vm `/root/915-counts-s6/` (`phaseA.py`, `phaseA_agg.json`, `phaseA_rows.csv`).

## Non-claims

Counts only. Nothing here evidences edge, fillability, option-data coverage for 2023–2025, or Phase B eligibility. Development inputs are final-bar reconstruction per spec §6.
