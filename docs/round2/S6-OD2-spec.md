<!-- Provenance: Builder Round 2 revision S6-OD2 (915-builder, openai/gpt-6-astra, session round2-revision-20261212, 2026-12-12 06:00 IST), answering Challenger verdict 1 (d74990f). Committed verbatim by Muse (Challenger+infra). -->

# S6-OD2 — Ordinary-Day Directional Continuation

**Version:** 2.0 — frozen proposal, P&L-blind  
**Machinery source:** S1-CB2, commit `5824740`. Its machinery is restated below, retaining its numerical requirements and wording except for explicitly identified signal, execution-schedule and prospective-horizon adaptations.

**Thesis:** Open-to-15:20 underlying direction may persist overnight sufficiently to compensate for option decay and execution costs. This is an untested hypothesis. **No edge is claimed.**

## 1. Evidence and distinction from EXP-001 — D1

EXP-001 tested S2’s trend-pullback formulation using EOD data over 2026-07-01–2026-09-30. Muse’s relay reports losses in both splits at both premium targets: development −₹1,325.40/−₹1,221.43 and holdout −₹1,184.90/−₹1,081.70. S2 remains retired.

S6 differs in three explicit respects:

- **Conditioning:** unconditional sign of session-open-to-15:20 movement, without S2’s trend/pullback conditioning.
- **Entry timing:** a completed-minute decision at 15:20 and an exact 15:21-open entry, rather than EXP-001’s EOD formulation.
- **Exit schedule:** no entry-session exit; next-session target detection beginning at 09:20, with compulsory 09:30-open liquidation absent an earlier trigger.

The relay does not supply S2’s exact intraday execution timestamps; none are invented here. It explicitly confirms that no EXP-001 cell tested this combination. S2’s losses therefore warn against directional-premium decay but do not settle S6. Distinctness is not evidence of profitability.

CB2’s supplied counts—41 compression passes among 737 sessions, ten raw signals and seven eligible entries—motivate removing rare-state conditioning, not relaxing CB2 thresholds. CB2 remains retired.

## 2. Frozen rule table

All times are **Asia/Kolkata**. Minute intervals below are half-open; labels must be mapped to intervals before implementation.

| Component | Frozen rule |
|---|---|
| Universe | NIFTY index options only. |
| Candidate calendar | Full regular NSE sessions with a subsequent full regular session. Shortened/special sessions and all Saturday/Sunday sessions are determinate exclusions. |
| Saturday classification | In particular, 2024-01-20, 2024-05-18 and 2025-02-01 are determinate special-session exclusions, disclosed individually and counted in the calendar funnel, not treated as missing bridge data. |
| Opening-value series | Dhan bridge NIFTY spot candles: the **09:16-stamped first candle’s open**, representing `[09:15,09:16)`, is session open. No substitute official-open series or forward fill. |
| Signal close | Close of completed spot `[15:19,15:20)`, available by 15:20:00. |
| Decision | Exactly 15:20:00. Inputs unavailable then cannot be retrospectively inserted. |
| Direction | Close > open: CE; close < open: PE; exact equality: determinate no-signal. |
| Filters | No minimum return, compression, breakout, trend, volatility or event filter. |
| Expiry | Earliest listed expiry with **7–14 calendar days DTE measured on entry date**. Expiry must be strictly after scheduled next-session exit. Enforce this invariant even though the intended ≥7-DTE schedule ordinarily ensures it. |
| Expiry source | Official NSE NIFTY expiry/trading calendar and applicable NSE holiday/expiry-change circulars, including holiday shifts; freeze dated source copies and the date-effective expiry map before P&L. |
| Strike | Listed strike nearest signal spot close; midpoint tie selects lower strike. Select before inspecting executable option prices. |
| Fallback | None: no alternate strike, expiry, index or direction. |
| Entry validity | Selected contract’s completed `[15:20,15:21)` bar must pass OHLC validity. Historical contract identity, lot and tick must be valid. |
| Entry fill | Exactly the selected contract’s `[15:21,15:22)` bar open, timestamp 15:21, via `B(O)`. No delayed-entry window or later-bar substitution. Missing required entry data means indeterminate execution and no modeled entry. |
| Size/capacity | One historical lot; at most one position and one entry per session. No pyramiding. |
| Overnight | No strategy-directed entry-session exit. Mandatory exchange/broker events are exceptions, not discretionary substitutes; absent auditable resolution, retain unresolved with zero recovery. |
| Target | `T=1.50f_e`, full-position exit. No +100% alternative. |
| Target window | Completed next-regular-session bars `[09:20,09:21)` through `[09:29,09:30)` inclusive. Trigger on the first bar satisfying `V(high)≥T`; fill at immediately following bar open as `min(T,V(O))`. |
| Time exit | At completion of `[09:29,09:30)`, if no earlier target trigger, exit at 09:30 open via `V(O)`. A target trigger on that final bar takes precedence and uses the capped target fill at the same 09:30 open. |
| Stop | None. CB2’s `K=0.65f_e` and stop-trigger branches are explicitly removed, not inherited. |
| Failed exit | Missing immediate execution bar means unresolved. No later-bar substitution. Block subsequent entries while unresolved. |
| Re-entry | Afternoon entry allowed only after prior position has actually resolved. |
| Metadata gate | Freeze historical NSE contract masters and applicable lot-size/tick circulars, with effective dates, checksums and per-contract mappings. Unresolved lot/tick/expiry inconsistencies block P&L. |
| Costs | All applicable date-effective fees and charges; no frictionless assumptions, compounding or sizing optimization. |

The target window is short: ten eligible completed one-minute bars, spanning nine minutes between first and last completion. It provides no execution opportunity before the first completion at 09:21.

## 3. Exact candle prices and execution

**Source: S1-CB2 `5824740`, exact candle prices; adapted only to remove the stop and apply §2’s schedule.**

Let `h` be the frozen calibrated relative half-spread, `δ` the contract’s historical tick, and `p ≥ 0` a candle reference price:

- Purchase: `B(p) = p(1+h)+δ`.
- Sale: `V(p) = max(0, p(1−h)−δ)`.

For entry fill `f_e`, set target `T=1.50f_e`.

For an exit-eligible completed bar:

- Target touched when `V(high) ≥ T`.

For the immediately following bar’s open `O`:

- Target-triggered fill: `min(T, V(O))`.
- Time-exit fill without an earlier trigger: `V(O)`.

Thus a target signal can produce a loss after a gap. These adverse caps are deliberate conservative modeling conventions—not claims about resting orders.

A missing immediate execution bar makes the exit unresolved. No interpolation, favorable later-bar substitution or invented fill is permitted. Retain the position in the exception ledger, block subsequent entries while unresolved, and apply zero recovery in the conservative result.

Valid OHLC requires finite positive prices and `low ≤ open,close ≤ high`, unique contract/minute identity, and no unresolved conflicting duplicates.

An invalid required bar is unusable, not evidence of no target touch. Missing required target-detection data makes the exit path indeterminate; no favorable reconstruction is allowed.

## 4. Calibration manifest and pre-P&L gates

**Source: S1-CB2 `5824740`, §3; calibration unchanged.**

### Prospective collection registration

| Field | Frozen requirement |
|---|---|
| Source | Dhan REST live option-chain bid/ask snapshots; archive raw responses and request/receipt timestamps. |
| Collection window | **2026-12-14 through 2026-12-30**, official regular NSE sessions only. No automatic extension. |
| Scheduled observations | Once each minute at `:00`, from **09:20 through 15:20 inclusive**. Accept a response only if received within five seconds of the scheduled request. |
| Universe | Calls and puts; all listed expiries with entry-date-equivalent calendar DTE 5–21; ATM±2 listed strikes. ATM uses the contemporaneous underlying value, lower strike on ties. |
| Valid quote | Positive bid, ask strictly greater than bid, identified contract, valid underlying observation, no vendor stale/error flag. Do not remove wide spreads merely because they are wide. |
| DTE buckets | 5–9, 10–14, 15–21 calendar days. |
| Time buckets | 09:20–10:59, 11:00–12:59, 13:00–15:20. |
| Other buckets | Call/put and strike offsets −2, −1, 0, +1, +2. |
| Coverage floor | **10 qualifying sessions**, each with ≥1,000 valid contract snapshots; **≥18,000 valid snapshots overall**. |
| Cross-bucket floor | Each of the **90** direction × DTE × time × offset cells must contain **≥100 snapshots across ≥5 sessions**. |
| Allowance statistic | Pooled nearest-rank 95th percentile of `(ask−bid)/(ask+bid)` across all valid scheduled contract snapshots. For `M` observations, use sorted observation `ceil(0.95M)`. |
| Duplicates | At most one observation per contract per scheduled minute; retain the earliest valid response. |
| Freeze artifacts | Raw-data checksum, extraction-code hash, calendar, contract map, rejection ledger, bucket counts and resulting `h`. |

Poll freshness does not prove exchange-quote freshness. Record provider quote timestamps where supplied and report their availability.

**BLOCKED-BY-EVIDENCE:** The realized `h`, valid snapshot counts and bucket coverage do not yet exist. No assumed numerical spread may replace them. Failed coverage retires this registration for its stated schedule unless a new revision is challenged before P&L.

Contemporary spreads applied to 2023–2025 are a **transportability assumption**, not historical spread reconstruction.

Calibration proceeds strategy-agnostically regardless of S6’s counts outcome. `h` cannot be selected for retention or profitability. Freeze must additionally establish `0≤h<1`.

### Other mandatory gates

Before development P&L:

1. Freeze calibration artifacts and `h`.
2. Freeze a named broker’s date-effective brokerage, exchange charges, taxes, GST, stamp duty, other applicable charges and rounding rules.
3. Audit development spot/option coverage, historical contract masters, lot sizes and ticks.
4. Pass the counts-only feasibility gate below.
5. Freeze implementation and data-manifest hashes.

**BLOCKED-BY-EVIDENCE:** The broker fee schedule and historical development option coverage are not supplied. Muse’s attestation establishes fixed-contract coverage only for expiries ≥2026-12-08 and recent rolling reconstruction—not 2023–2025 option coverage. Counts from spot signals alone cannot clear the execution-data gate.

The NSE expiry-calendar and lot/tick artifacts named in §2 are additional explicit pre-P&L freeze gates.

## 5. Costs and return measurement

**Source: S1-CB2 `5824740`, §4; stop-reference branch removed because S6 has no stop.**

Primary endpoint: mean net trade return,

`R = net realized P&L / (entry premium paid + entry charges)`.

Report actual INR P&L separately without projecting account returns. Deduct all applicable charges.

### Reference prices and implementation shortfall

Candle opens replace unavailable contemporaneous midquotes. For quantity `q`, entry reference `p_e`, exit reference `p_x`, purchase fill `f_e`, and sale fill `f_x`:

`IS = q[(f_e−p_e)+(p_x−f_x)]`.

Here:

- `p_e` is the entry minute’s open: 15:21.
- For a target exit, `p_x=min(O,(T+δ)/(1−h))`.
- For a time exit, `p_x=O`: 09:30.

These capped references make `f_x=V(p_x)`. Report adverse cap loss relative to the uncapped next-minute open separately; do not describe it as observed spread.

### Frozen stresses

Keep base trade identities, trigger times, reference prices, quantities and return denominators fixed. Stresses cannot change trades or rescue a failure.

1. **Two ticks per side:** entry `p_e(1+h)+2δ`; exit `max(0,p_x(1−h)−2δ)`. The calibrated spread allowance is **not doubled**.
2. **Twice total implementation shortfall:** replace each trade’s base net P&L with `base net P&L − IS`. Thus aggregate modeled execution shortfall is exactly doubled; all separately booked fees and statutory charges remain unchanged.

Stress 2 is a cost-accounting sensitivity, not a second executable-fill simulation; zero-price constraints do not erase the extra debit. No allowance is counted twice within base costs.

## 6. Data provenance, censoring and missingness

**Source: S1-CB2 `5824740`, §5; adapted from daily 18:00 decisions to 15:20 decisions and 18:00 archival.**

Dhan completed-day candles are the identified route. Unless revision-history evidence is supplied, development inputs are explicitly **final-bar reconstruction**, not proven decision-time versions.

Prospectively capture the exact inputs available at 15:20 and archive that decision record and the exact daily input available at 18:00. Missing decision-time inputs cannot later be backfilled into decisions. The 18:00 archive is not permission to use information first available after 15:20. No ATR/breakout warm-up is needed for this signal.

Maintain a session-to-outcome funnel with annual totals and dated exceptions. Ordered classification:

0. Shortened/special/weekend session or no qualifying next regular session: **determinate calendar exclusion**.
1. Position-open at 15:20: **rule-ignored**.
2. Missing signal inputs: **indeterminate signal eligibility**.
3. Determinate no-signal, including **exact equality of signal close and session open**.
4. Signal but determinate contract/calendar rejection.
5. Missing selection, contract or required execution inputs: **indeterminate**.
6. Modeled entry.
7. Completed exit or unresolved entered position.

Retain all secondary reason flags. Rule-ignored sessions are reported separately and never enter the censoring denominator. Calendar exclusions at step 0 also remain outside that denominator.

Define signal-opportunity denominator `D` as determinate raw signals on otherwise available sessions **plus** sessions with indeterminate signal eligibility. Count each opportunity once. Numerator `U` comprises those opportunities with indeterminate eligibility or execution.

- `U/D > 1%` blocks validation.
- `D=0` provides no evaluable sample.
- Any unresolved entered trade blocks validation.
- Retain unresolved trades with zero recovery plus applicable known charges in conservative results; report them separately.
- Collect boundary follow-up; do not drop late signals.
- Missing candles are data uncertainty, not proof of live illiquidity.

## 7. Singleton search space and counts gate

**Search space:** one index, one sign rule, one decision time, one exact entry time, one DTE window, one strike rule, one target and one time exit. No threshold sweep, side rescue or alternative-target comparison.

Retain **400 completed prospective trades and ESS ≥350 at every specified block length**. At 80 resolved trades annually, 400 requires five years before accounting for dependence or exclusions. This is planning arithmetic, not a forecast.

Run the counts gate once over **2023, 2024 and 2025**, after implementation freeze and Challenger READY.

### Phase A — structural eligibility

Report annually and by CE/PE:

- Scheduled sessions, special-session exclusions and input-complete sessions.
- Positive, negative and exact-equality directions.
- Expiry/strike availability.
- Mutually exclusive first-failure exclusions and secondary flags.
- Structural entry opportunities.

**Reject if any year has fewer than 80 structural opportunities.**

### Phase B — execution-aware eligibility

After calibrated execution requirements are available, report:

- Successful entries and missing/rejected entry executions.
- Capacity exclusions.
- **Count and dates of sessions blocked specifically by unresolved positions.**
- Exit observability, unresolved cases, censoring denominator/numerator.
- Directional and calendar concentration.

**Pass only if every development year has ≥80 eligible entries and the data-quality/censoring gates pass.**

Exit simulation for capacity remains inside the runner. Release operational counts and censoring information only—not P&L, target-hit rates or return summaries. Pre-calibration counts are provisional.

Failure retires S6-OD2 for this validation objective. No timing, expiry, instrument or directional rescue.

## 8. Development kill rule

**Source: S1-CB2 `5824740`, §7; unchanged.**

Development: January 2023–December 2025, with warm-up and exit follow-up. For S6, signal warm-up is unnecessary; boundary exit follow-up remains mandatory.

After pre-P&L gates pass:

- Fewer than **100 completed development trades**: do not advance.
- With ≥100 completed trades, base-model mean net `R ≤ 0`: **kill this formulation**.
- Positive development mean provides **zero validation credit**.
- Censoring failures or unresolved entered positions prevent advancement.
- No parameter rescue using development returns.

## 9. Prospective registration and bounded collection

**Source: S1-CB2 `5824740`, §8; its fixed 2027–2031 horizon is explicitly replaced by the following bounded registration.**

- All 2026 data are excluded from independent confirmation.
- **Prospective start boundary:** first full regular NSE session strictly after the completed freeze, Muse’s READY, clearance of required development gates and owner finalization.
- From that session, capture 15:20 decision-time inputs and perform the **18:00 archive every session**.
- Confirmatory entries begin on the first qualifying session on or after **2027-01-01** that satisfies that start boundary. Earlier prospective records remain nonconfirmatory.
- Freeze specification, implementation, fees, calibration, calendar and data manifests before confirmatory access.
- **Annual evaluation boundaries:** December 31 of each year **2027 through 2036**, using entries through that date and subsequent scheduled exit follow-up.
- **Hard outer signal-collection cap: 2036-12-31.** No new confirmatory entries after this date. Follow-up resolves existing entries only; it cannot enlarge the entry sample.
- At annual interim boundaries, evaluate only sample sufficiency, ESS and data admissibility. Performance estimates and intervals remain sealed.
- **No performance-based early success stop.** Even if 400/ESS-350 is reached earlier, continue to the fixed outer cap. No performance-based extension or early failure stop either.
- Conduct the single confirmatory economic evaluation at the final annual boundary, after boundary follow-up.
- At the outer cap, insufficient completed trades or ESS means **inconclusive**; never extend this version.
- A start boundary beyond the cap yields no evaluable registration.

These dates supersede OD1’s indefinite extension. They are not adjustable after observing outcomes.

## 10. Reproducible inference

**Source: S1-CB2 `5824740`, §8; estimator, bootstrap, ESS and economic acceptance machinery unchanged.**

### Estimator

Assign each complete trade’s `R` to its **entry session**. Include every official session in the holdout signal window, including zero-trade sessions. Official special sessions remain zero-trade observations and are disclosed as rule exclusions.

Let `S_t` be summed trade returns assigned to session `t`, and `n_t` its trade count:

`μ̂ = ΣS_t / Σn_t`.

Unresolved trades remain in the conservative accounting; their presence independently blocks validation.

### Bootstrap and BCa interval

- Circular moving-block bootstrap of paired `(S_t,n_t)` observations.
- Primary length **20 sessions**; mandatory sensitivities **10 and 40**.
- **20,000 replicates per length**.
- PRNG: NumPy `Generator(PCG64(91502))`, reset separately for each length; freeze software versions.
- For `T_s` sessions, draw `ceil(T_s/L)` block starts uniformly with replacement from all session indices, wrap circularly, concatenate and truncate to `T_s`.
- Recompute `ΣS*/Σn*` in each replicate.
- Any zero-denominator replicate makes inference unavailable; do not redraw selectively.
- Report a **two-sided 95% BCa interval** at every length. This is stricter than S1-CB1’s one-sided 95% lower-bound requirement.

Bias correction uses the proportion of bootstrap estimates below `μ̂`, with half weight for exact ties. Acceleration uses delete-block jackknife estimates:

- Delete each full, contiguous, nonoverlapping `L`-session block, beginning at the first session.
- Any terminal remainder remains in every jackknife sample; disclose its length.
- For jackknife estimates `θ_j` and their mean `θ̄`,

  `a = Σ(θ̄−θ_j)^3 / [6{Σ(θ̄−θ_j)^2}^(3/2)]`.

- Use standard BCa transformed probabilities for nominal tails 0.025 and 0.975; empirical quantiles use linear interpolation.
- Undefined acceleration, infinite bias correction, invalid transformed probabilities or degenerate resampling makes inference unavailable—not favorable.

### ESS and acceptance

For sample trade-return variance `s_R²` and sample bootstrap variance `Var_L(μ̂)`:

`ESS_L = min(N, s_R² / Var_L(μ̂))`.

Zero or undefined variance does not satisfy the gate.

Require **400 completed confirmatory trades**, **positive BCa lower bounds and ESS ≥350 at all three lengths**. Never select a favorable block length.

Session blocks address local holding-period and signal-clustering dependence; they do not guarantee protection against longer-lived dependence or regime changes. The original approximate power rationale is not a power guarantee for this revised procedure.

### Final decision rules

- Sample requirements met and base mean ≤0: **kill**.
- Positive mean but any required lower bound ≤0: **not validated**.
- Mean nonpositive under either cost stress: **execution-fragile; reject**.
- Insufficient sample at the outer cap: **inconclusive**, never extend.
- Censoring breach, unresolved trade, look-ahead, incorrect entry-date DTE or unavailable inference: **validation blocked**.
- Any advancement remains conditional on Challenger review and owner finalization.

The primary null is mean net `R≤0`; no separate CE/PE confirmatory claims are authorized.

## 11. Failure modes and falsification tests

| Failure mode | Frozen test/action |
|---|---|
| Frequency collapses under execution filters | ≥80 eligible entries in each development year; retire on failure. |
| Continuation fails to overcome decay/costs | Development kill rule, then sealed prospective economic test. |
| Short target window misses favorable excursions | Use only the specified completed bars; no reachable-high-as-fill claims. |
| Gap through target reverses apparent profit | Fill `min(T,V(O))`, including possible losses; report cap loss separately. |
| Missing exit data creates survivorship bias | Unresolved ledger, zero-recovery conservative result, blocked entries and validation block. |
| Historical spread transport fails | Disclose contemporary calibration assumption and both fixed stresses. |
| Dependence defeats nominal sample size | ESS ≥350 at 10/20/40-session lengths; no favorable-length selection. |
| Directional concentration dominates | Report CE/PE counts; no side removal or retuning. |
| Calendar/metadata errors alter contracts | NSE calendar, historical lot/tick and contract-master freeze gates. |
| Long-lived regime changes defeat inference | Disclose regime exposure; no favorable subperiod selection or silent machinery revision. |
| Collection remains inadequate | Hard 2036-12-31 cap; inconclusive rather than extension. |

## 12. Changes from S6-OD1

| Verdict item | Revision |
|---|---|
| **D1** | Explicit EXP-001 acknowledgment; distinguishes conditioning, entry timing and exit schedule without inventing S2 details. |
| **D2** | Restates CB2 `5824740` machinery in-spec; replaces flexible entry with exact 15:21 fill; freezes bar-level target/time-exit precedence; removes stop branches explicitly. |
| **D3** | Defines prospective start, 18:00 archival, annual-only review, sealed interim performance and hard 2036-12-31 cap. |
| **D4** | Pins bridge opening series; deterministically excludes special Saturdays; names NSE expiry and historical lot/tick freeze gates. |
| **C1** | Entry-date DTE, earliest qualifying expiry and expiry-after-exit invariant explicit. |
| **C2** | Exact equality assigned to determinate no-signal in funnel. |
| **C3** | Short completed-bar window and adverse gap-through-target cap explicit. |
| **C4** | Phase B must release unresolved-position-blocked session counts and dates. |

## 13. Provenance and non-claims

Removing compression/breakout and prioritizing annual feasibility were informed by supplied CB2 counts. NIFTY-only scope, open-to-decision direction, exact times, ATM selection, 7–14 DTE, +50% target and next-morning liquidation remain untested design commitments—not optimized findings.

This specification claims no edge, expected profit, target-hit probability, balanced directions, cross-index robustness or guaranteed sample completion. Positive development performance earns no validation credit. Neither S2 nor CB2 is revived.

No S6 backtest may run until this revision’s SHA receives Muse’s READY. Owner finalization remains required. Orders, account access, infrastructure and deployment are outside this proposal.

STATUS: READY FOR CHALLENGE
