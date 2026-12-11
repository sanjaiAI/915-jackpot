# Dhan data-availability audit — 915-jackpot execution gate 3

- **Date:** 2026-12-12 (IST). **Auditor:** Muse (infra/execution role).
- **Scope:** S1-CB2 spec §3 gate 3 — "Audit development spot/option coverage, historical contract masters, lot sizes and ticks." Development window: Jan 2023–Dec 2025, warm-up from Aug 2022.
- **Method:** empirical probes through the fewg Dhan bridge socket only (`nifty-candles`, `nifty-option-candles`, `nifty-rolling-option`). No account/order endpoints, no credential files read. ~620 probe calls, 0.3–1 s spacing; **no rate-limit or DH-906 errors encountered**. Raw probe aggregates retained on the fewg VM at `/root/915-audit/` (not in Git; this document carries aggregates only).
- **Spec bound:** S1-CB2 at `5824740d79ed1dbf8dc9e61beb7dbd9e95da28c6`; verdict 2 READY at `8a61dce`.

## 1. Bridge command inventory

| Command | Route | Returns | Notes |
|---|---|---|---|
| `nifty-candles DATE` | spot 1-min | `timestamp, open, high, low, close, volume` | 374 candles/full session, first stamp 09:16 IST (its open = 09:15 session open), last 15:29. Completed days only. |
| `nifty-option-candles EXPIRY STRIKE CE\|PE DATE` | fixed contract 1-min | same OHLCV columns | 374 candles. Registry seeded for expiries ≥ 2026-12-08 only. |
| `nifty-rolling-option OFFSET CE\|PE CODE DATE` | Dhan expired-options rolling 1-min | `timestamp, open, high, low, close, volume, oi, iv, spot, strike` | 375 candles (first stamp 09:15). OFFSET −10..+10 (strike = ATM + offset×50, same convention both sides). CODE 1 = nearest weekly expiry, 2 = next. Response carries `distinct_strikes`, `constant_strike`, a SHA digest — but **no expiry date field**. |

Timestamps are epoch-seconds UTC candle-start; timezone Asia/Kolkata declared in every response.

### Error strings observed (all `blocked: <reason>`, exit 3)

| Reason | Meaning | Seen on |
|---|---|---|
| `candles_unavailable` | No data for that date — in every observed case an NSE holiday (see §2) | spot, rolling |
| `non_trading_day` | Weekend | spot |
| `candles_date_not_completed` | Today (incomplete) or future date | spot |
| `candles_date_out_of_range` | Before the 5-year history floor | spot, rolling |
| `contract_not_found` | Fixed-contract registry has no such contract | fixed |
| `dhan_master_warming` | Scrip-master cache cold after bridge restart; retry after ~10 s | fixed |
| `invalid_candles` | Bridge rejected the Dhan payload as invalid | rolling, far offsets only (§5) |

## 2. (a) NIFTY spot 1-min, 2022–2025 — **complete**

Sample: 3 sessions per quarter, 2022-08 → 2025-12 (42 probes).

| Result | Count | Detail |
|---|---|---|
| Full session, 374 candles, 0 intra-session gaps | 35 | Every trading day probed |
| `candles_unavailable` | 7 | 2022-08-15, 2023-08-15, 2024-08-15, 2025-08-15 (Independence Day); 2023-11-27, 2024-11-15, 2025-11-05 (Guru Nanak Jayanti) — all verified NSE holidays |
| Partial/gapped sessions | 0 | — |

Spot history floor: 2021-12-15 served (374); 2021-06-15, 2020-06-15, 2019-06-17 → `candles_date_out_of_range`. The floor sits at ≈2021-12-13, i.e. a **5-year window anchored to the current date** (see §7 — archive promptly).

Daily OHLC derivation (for signal computation): open = first candle's open (09:15 session open), high/low = extremes, close = last candle's close. Historical daily bars are **final-bar reconstruction** — Dhan supplies no point-in-time/revision history (spec C3 labelling applies).

## 3. (b) Fixed-contract option 1-min, expiries 2023–2025 — **not available**

| Expiry probed | Strike/side | Date | Result |
|---|---|---|---|
| 2023-06-15 | 18700 CE/PE | 2023-06-13 | `contract_not_found` (after `dhan_master_warming` cleared; retry confirmed) |
| 2023-12-28 | 21700 CE/PE | 2023-12-26 | `contract_not_found` |
| 2024-06-27 | 24000 CE/PE | 2024-06-25 | `contract_not_found` |
| 2024-12-26 | 23800 CE/PE | 2024-12-24 | `contract_not_found` |
| 2025-06-26 | 25500 CE/PE | 2025-06-24 | `contract_not_found` |
| 2025-12-30 | 26000 CE/PE | 2025-12-29 | `contract_not_found` |
| 2026-12-15 (control) | 25600 CE/PE | 2026-12-11 | **374 candles, 0 gaps** |

The fixed route's registry starts at expiry 2026-12-08 and the route stops serving a contract roughly a week after expiry (jega-monitor finding). **There is no fixed-contract route to 2023–2025 option data.** Development option data must come from rolling reconstruction (§4) or not at all.

## 4. (c) Rolling-option data — **deep, with a ±500-point reconstruction band**

### Depth and completeness

| Date | Offset 0 CE code 1 | Minutes | Gaps |
|---|---|---|---|
| 2026-12-11 | OK | 375 | 0 |
| 2026-06-15 | OK | 375 | 0 |
| 2025-12-15 | OK | 375 | 0 |
| 2025-06-16 | OK | 375 | 0 |
| 2024-12-16 | OK | 375 | 0 |
| 2024-06-17 | `candles_unavailable` | — | NSE holiday (Bakri Id); 2024-06-18 OK on spot + rolling |
| 2023-12-18 | OK | 375 | 0 |
| 2023-06-15 | OK | 375 | 0 |
| 2022-12-15 | OK | 375 | 0 |
| 2022-06-15, 2022-01-17, 2021-12-15, 2021-12-13 | OK | 375 | 0 |
| 2021-12-10, 2021-11-15, 2021-06-15 | `candles_date_out_of_range` | — | 5-year floor ≈ 2021-12-13 |

Offsets −10, −5, +5, +10 (PE) at 2022-12-15: all 375 minutes. Expiry code 2 at 2026-12-11: 375 minutes. Code semantics verified: on 2023-06-12 (expiry Thu 2023-06-15), code 1 ATM close 104.50 vs code 2 163.45 at the same strike — code 2 is the later expiry, as documented. On expiry day 2023-06-15, code 1 ATM CE 11:30 close 20.35 (expiring contract; intrinsic 0) vs 105.25 next day (next expiry) — **code 1 on expiry day is the expiring contract**.

### Fixed-contract reconstruction from rolling offsets

Method (jega-proven): fetch offsets −10..+10 for the chosen expiry code and side, keep rows whose `strike` equals the held strike, stitch by minute, require full coverage and zero conflicting duplicates.

| Test | Result |
|---|---|
| Calm hold: strike 18550 CE code 2, 2023-06-12/13/14 | **375/375 minutes all 3 days, 0 conflicts** (offsets used −1..0, then −4..−2, −4..−3 as spot rose) |
| Stress hold: strike 23150 (ATM 09:20 on 2024-06-03), code 2, 2024-06-03/04/05 (election crash −5.9% on 06-04) | CE: 374/375, then **69/375**, then **19/375**. PE: 373/375, **69/375**, **19/375**. 0 conflicts throughout |
| Reconstruction fidelity vs fixed route (2026-12-11, 25600 CE, expiry 2026-12-15, same-timestamp alignment) | Exact OHLC match 4/374; median \|close diff\| ₹0.35, p95 ₹1.40, max ₹4.15 — the two Dhan endpoints aggregate slightly differently; rolling is **not** tick-identical to fixed |

Interpretation:

- Reconstruction is exact and conflict-free **while the held strike stays within ATM±500 points** (±10 strikes × 50). The 2024-06-04 crash moved spot ~1,400 points; the strike exited the band mid-session and coverage collapsed to the minutes where it was still inside.
- Even in-band, calm reconstructions showed 373–374/375 minutes on two of six stress-test days (1–2 missing minutes; the 2023-06 test was 375/375 throughout). Implementations must prove per-minute coverage and treat missing bars exactly as the spec directs — no interpolation.
- Band exit is **adversely selected**: it happens on large-move days, which are precisely the days stops and targets resolve. Under S1-CB2, a trade whose exit cannot be resolved from available bars is unresolved (zero recovery in the conservative result, blocks subsequent entries), and the funnel's indeterminate rules apply. This must be handled by the frozen rules, never by dropping the trade.

### How often does a 3-session hold exit the band? (2024 excursion census)

Full-year 2024 spot fetch: 245/245 trading sessions complete (17 holiday errors, all `candles_unavailable`). For each session as a hypothetical entry (reference = 09:20 spot), adverse excursion over the 3-session hold (entry session low/high extremes):

| 2024 census (243 windows) | Count | Share |
|---|---|---|
| CE adverse excursion > 475 pts | 31 | 12.8% |
| PE adverse excursion > 475 pts | 25 | 10.3% |
| Either direction > 475 pts | 55 | 22.6% |
| Max CE adverse / max PE adverse | 1,859 / 1,415 pts | worst windows cluster on 2024-06-03..05, 2024-08-01/02, 2024-10-01..03, 2024-11-21/22 |

475 pts is the conservative band edge (entry strike within 25 pts of spot, band = ±500). **This is an exposure upper bound, not an unresolved rate:** the 0.65× stop (adverse) and 1.50× target (favorable) normally resolve while the strike is still inside the band, because a 475-point move (≈2% at 24,000) moves ATM premium far past either threshold. The genuine unresolved risk concentrates in **gap-through-band** cases — an overnight gap that opens with the strike already outside ±500 (2024-06-04 opened ~800 points below the prior close), leaving no in-band bar on which the stop can be observed. The backtest implementation must prove per-trade coverage and report the realized unresolved rate; if it breaches the spec's indeterminate tolerance, that is a design question for the Builder/Challenger loop, surfaced with evidence — not a reason to drop trades.

## 5. `invalid_candles` at far offsets

On 2023-06-12 CE: code 1 served all 21 offsets; code 2 returned `invalid_candles` at offsets −10..−7 (deep-ITM CE series of the later expiry). PE code 2 on 2024-06-03 errored at +9/+10. Pattern: the far-from-ATM tail of the **code-2** series on some dates. The held strike starts at ATM (offset 0) and reconstruction needs only offsets the strike actually visits; in both reconstruction tests the needed offsets were served. But a hold drifting toward the invalid tail could lose minutes before reaching the ±10 band edge — the implementation must log per-offset errors in the data manifest and count affected trades as indeterminate where coverage fails.

## 6. (d) Historical bid/ask and quantities — **none**

No route returns historical bid, ask, or displayed quantities. Spot/fixed columns are OHLCV; rolling adds OI, IV, spot, strike. This confirms verdict-1 blocker B1's premise and S1-CB2's design: execution is modeled from candles with the prospectively calibrated allowance `h` (spec §3), never reconstructed from historical quotes. Live bid/ask exists only via the prospective option-chain snapshot collection registered for 2026-12-14 → 2026-12-30.

## 7. Contract masters, lot sizes, ticks (gate 3 remainder)

- **Expiry calendar:** the rolling response does not name its expiry date. Contract selection (earliest expiry strictly after the 3rd-session exit, entry DTE 5–21) must derive expiry dates from the NSE weekly calendar (Thursdays, holiday-shifted to the prior trading day; Tuesdays from Sep 2025) and map to code 1/2 relative to the entry date. Code semantics (§4) make this mapping well-defined, but the calendar must be frozen in the data manifest and spot-validated against code-1/code-2 premium ordering.
- **Strike grid:** 50-point steps throughout the probed range; ATM = nearest strike to spot (lower on tie per spec) is directly observable from the rolling `strike` column.
- **Lot sizes / ticks:** not carried by any candle route. NIFTY lot size changed over 2023–2025 (50 → 25 in 2024 → 75 in 2025 era revisions); the date-effective lot table and the ₹0.05 tick must be frozen from NSE circulars in the data manifest before P&L. This audit does not supply them.
- **5-year window risk:** both spot and rolling floors sit at ≈2021-12-13 as of 2026-12-12, consistent with a rolling 5-year Dhan history limit. The 2023–2025 development window is fully inside today, but the floor advances daily; **the development dataset should be fetched and archived (with digests) promptly** rather than re-fetched later. By Dec 2028 the floor would reach Dec 2023.

## 8. Conclusion — can the 2023–2025 development backtest run on Dhan data?

**Yes, partially — via rolling reconstruction, with one material limitation that the frozen rules already govern.**

| Requirement | Verdict |
|---|---|
| Spot signals 2023–2025 (+2022 warm-up) | **Yes** — complete 374-candle sessions throughout the sampled range; holidays cleanly signalled |
| Option candles for held contracts | **Yes, reconstructed** — 375-minute days back to Dec 2021; conflict-free stitching proven; fixed route unavailable pre-2026-12-08 |
| Reconstruction band | **±500 points around ATM.** Holds exiting the band (large 3-session moves) lose minutes and become unresolved/indeterminate under the spec's conservative rules — adversely selected, must not be dropped |
| Historical bid/ask | **No** — none exists; modeled execution + calibrated `h` is the only route (as spec'd) |
| Expiry identity | Derivable (NSE calendar + verified code semantics); must be frozen in the manifest |
| Lot sizes/ticks | Not from Dhan candles; freeze from NSE circulars (open item) |
| Rate limits | None hit in ~620 spaced probes; bulk fetch should keep ≤1 call/s and resumable checkpoints |

Usable window on Dhan alone: **2021-12-13 → present** for both spot and rolling options; the full 2023–2025 development window plus 2022 warm-up is covered. No paid vendor is required for the development kill-check, provided (i) band-exit trades flow through the spec's unresolved/indeterminate handling, (ii) the dataset is archived before the 5-year floor advances into it, and (iii) lot/tick tables are frozen from NSE sources. If band-exit frequency (see excursion census) pushes indeterminate trades past the spec's validation tolerance, that is a Builder/Challenger design question — not a data-vendor question, since no vendor can widen Dhan's offset band either; a vendor would only help if it sells true fixed-contract history.
