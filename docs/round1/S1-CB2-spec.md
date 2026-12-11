<!-- Provenance: Builder-authored complete spec S1-CB2 (915-builder, openai/gpt-6-astra, session round1-cb2-20261212, 2026-12-12 04:56 IST), produced after Muse relayed S1-CB1 + verdict 1 + attestation. Committed verbatim by Muse (Challenger+infra). Supersedes S1-CB1 (901a7fd) and the amendment draft (545192e). -->

# S1-CB2 — Compression-breakout continuation

**Scope:** Research/paper only; NIFTY only. **No edge claimed.** This complete revision supersedes S1-CB1 at `901a7fd8d9b9a2b80b915cc294031bf9867934b7` and the incomplete amendment draft.

Rules below are submitted for challenge. Final lock requires the evidence gates below, Challenger READY and owner finalization. No development P&L may be computed before the pre-P&L gates pass.

## 1. Evidence and thesis

EXP-001 does not justify advancing an existing strategy as profitable. Retire the tested S2 formulation; reject profitability claims from the tiny, reversed S1 results. S3’s zero trades provide no validation. Reachable-high counts are excursions, not fills.

Muse attests that EXP-001 used only 2026-07-01–2026-09-30 NIFTY EOD data, comprising 65 sessions. Development 2023–2025 and holdout 2027+ were untouched at design. S1 family selection was **post-EXP-001**; thresholds were design commitments, not fitted parameters. No parameter search was conducted.

**Hypothesis:** A close outside the preceding 20-session range after unusually low realized range predicts sufficient three-session continuation for a long ATM option to overcome modeled execution costs, theta and IV changes.

This revision tests **candle-model returns**, not historically executable quote-based returns.

### Changes versus S1-CB1

| Item | Amendment and reason |
|---|---|
| B1 | Replace unavailable historical quotes, size checks and one-second execution with completed-minute decisions, next-minute-open modeled fills, calibrated allowances and stop-first ambiguity handling. |
| B2 | Preserve the five-year holdout and sample thresholds; require ≥80 eligible entries in **each** development year before lock. |
| B3 | Add a development kill-only gate: ≥100 completed trades and positive base-model mean required to proceed. |
| B4 | Define the session-pair ratio estimator, circular block bootstrap, BCa interval, operational ESS and mandatory 10/20/40-session checks. |
| C1 | Replace unavailable contemporaneous midquotes with explicitly named candle references; define both execution stresses numerically. |
| C2 | Separate rule-ignored signals from indeterminate cases and define the censoring denominator. |
| C3 | Disclose final-bar reconstruction for development; require archived decision-time inputs prospectively. |
| C4 | Disclose post-hoc family selection and attribute untouched-data history to Muse’s attestation. |

## 2. Frozen rule table

All times are **Asia/Kolkata**. Sessions use the official NSE trading calendar. A minute bar labeled `09:20` covers `[09:20,09:21)`.

| Component | Frozen rule |
|---|---|
| Universe | NIFTY listed European index calls and puts; no SENSEX in this test. |
| True range | `TR[t] = max(H[t]−L[t], abs(H[t]−C[t−1]), abs(L[t]−C[t−1]))`. |
| Compression | `ATR10[t−1] / ATR60[t−1] ≤ 0.70`, where ATR is the arithmetic mean of the preceding 10 or 60 true ranges, respectively. |
| Upward signal | `C[t] > max(H[t−20], …, H[t−1])`; buy call. |
| Downward signal | `C[t] < min(L[t−20], …, L[t−1])`; buy put. |
| Signal availability | Generate at 18:00 on session `t`, using the daily-bar version available then. No later corrections enter prospective decisions. Historical final-bar limitation is stated below. |
| Entry session | Next regular trading session `e`. Cancel after that session’s entry window; never carry an unfilled signal forward. |
| Selection observation | At 09:20, use the close of the completed spot minute `[09:19,09:20)`. Missing observation makes selection indeterminate; no substitution. |
| Entry DTE | `(expiry local date − e local date).days`, inclusive **5–21 calendar days**. Signal-date DTE is not used. |
| Expiry selection | Earliest listed expiry satisfying DTE and expiring **strictly after** the scheduled third-session exit date. No eligible expiry means no trade. |
| Strike selection | Listed strike minimizing absolute distance from the selection-time index value; ties select the lower strike. Freeze this contract; no subsequent substitution. |
| Entry decision | Require a valid selected-contract `[09:20,09:21)` bar. Decide at its completion. Historical spread, quote-age and displayed-size filters are removed, not presumed satisfied. |
| Entry fill | Exactly the `09:21` bar open plus calibrated allowance and one historical tick, as defined below. No retry or later-bar substitute. Missing required bars produce an indeterminate opportunity, not a demonstrated live rejection. |
| Holding minimum | No same-session exit, including stop or target. The position must cross one overnight boundary. |
| Target | Beginning with the next session’s `09:20` bar, detect whether modeled sale value reaches **1.50 × entry fill price**. Detection uses the completed bar; execution is at the following minute’s open under the rules below. |
| Stop | From that same bar onward, detect whether modeled sale value falls to **0.65 × entry fill price**. A trigger is not a guaranteed loss cap. |
| Intrabar ambiguity | If both target and stop are touched in one bar, stop wins. No inference about the actual intrabar sequence. |
| Time exit | At 15:20 on the **third session counting entry as session 1**: a scheduled decision at completion of `[15:19,15:20)` executes using the `15:20` bar open. No use of that bar’s later high, low or close. |
| Exit execution | Trigger decisions use completed bars; modeled fills use the immediately following bar’s open, reduced by allowance and one tick. Target fills receive no favorable improvement beyond the target. Stop fills receive no favorable recovery above the stop. Exact formulas follow. |
| Exit priority | First completed-bar trigger irrevocably initiates exit. Stop wins same-bar ambiguity. The scheduled time exit closes any otherwise open position; an already-triggered exit retains its adverse price cap. |
| Position size | Exactly one historical exchange lot; at most one open position. No leverage, averaging, pyramiding or compounding. Signals while a position remains open at 18:00 are ignored. |
| Expiry safety | Scheduled exit must precede expiry. A halt or execution failure preventing this is a recorded protocol failure, never silently replaced by an assumed pre-expiry fill. |

Use only calendar and contract-master information available at entry. Unexpected calendar changes remain recorded exceptions.

### Exact candle prices

Let `h` be the frozen calibrated relative half-spread, `δ` the contract’s historical tick, and `p ≥ 0` a candle reference price:

- Purchase: `B(p) = p(1+h)+δ`.
- Sale: `V(p) = max(0, p(1−h)−δ)`.

For entry fill `f_e`, set target `T=1.50f_e` and stop `K=0.65f_e`.

For an exit-eligible completed bar:

- Target touched when `V(high) ≥ T`.
- Stop touched when `V(low) ≤ K`.

For the immediately following bar’s open `O`:

- Target-triggered fill: `min(T, V(O))`.
- Stop-triggered fill: `min(K, V(O))`.
- Time-exit fill without an earlier trigger: `V(O)`.

Thus a target signal can produce a loss after a gap. These adverse caps are deliberate conservative modeling conventions—not claims about resting orders.

A missing immediate execution bar makes the exit unresolved. No interpolation, favorable later-bar substitution or invented fill is permitted. Retain the position in the exception ledger, block subsequent entries while unresolved, and apply zero recovery in the conservative result.

Valid OHLC requires finite positive prices and `low ≤ open,close ≤ high`, unique contract/minute identity, and no unresolved conflicting duplicates.

## 3. Calibration manifest and pre-P&L gates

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

### Other mandatory gates

Before development P&L:

1. Freeze calibration artifacts and `h`.
2. Freeze a named broker’s date-effective brokerage, exchange charges, taxes, GST, stamp duty, other applicable charges and rounding rules.
3. Audit development spot/option coverage, historical contract masters, lot sizes and ticks.
4. Pass the counts-only feasibility gate in §6.
5. Freeze implementation and data-manifest hashes.

**BLOCKED-BY-EVIDENCE:** The broker fee schedule and historical development option coverage are not supplied. Muse’s attestation establishes fixed-contract coverage only for expiries ≥2026-12-08 and recent rolling reconstruction—not 2023–2025 option coverage. Counts from spot signals alone cannot clear the execution-data gate.

## 4. Costs and return measurement

Primary endpoint: mean net trade return,

`R = net realized P&L / (entry premium paid + entry charges)`.

Report actual INR P&L separately without projecting account returns. Deduct all applicable charges.

### Reference prices and implementation shortfall — C1

Candle opens replace unavailable contemporaneous midquotes. For quantity `q`, entry reference `p_e`, exit reference `p_x`, purchase fill `f_e`, and sale fill `f_x`:

`IS = q[(f_e−p_e)+(p_x−f_x)]`.

Here:

- `p_e` is the entry minute’s open.
- For a target exit, `p_x=min(O,(T+δ)/(1−h))`.
- For a stop exit, `p_x=min(O,(K+δ)/(1−h))`.
- For a time exit, `p_x=O`.

These capped references make `f_x=V(p_x)`. Report adverse cap loss relative to the uncapped next-minute open separately; do not describe it as observed spread.

### Frozen stresses

Keep base trade identities, trigger times, reference prices, quantities and return denominators fixed. Stresses cannot change trades or rescue a failure.

1. **Two ticks per side:** entry `p_e(1+h)+2δ`; exit `max(0,p_x(1−h)−2δ)`. The calibrated spread allowance is **not doubled**.
2. **Twice total implementation shortfall:** replace each trade’s base net P&L with `base net P&L − IS`. Thus aggregate modeled execution shortfall is exactly doubled; all separately booked fees and statutory charges remain unchanged.

Stress 2 is a cost-accounting sensitivity, not a second executable-fill simulation; zero-price constraints do not erase the extra debit. No allowance is counted twice within base costs.

## 5. Data provenance, censoring and missingness

Dhan completed-day candles are the identified route. Unless revision-history evidence is supplied, development daily inputs are explicitly **final-bar reconstruction**, not proven 18:00 point-in-time versions.

Prospectively archive the exact daily input available at 18:00. Missing decision-time inputs cannot later be backfilled into decisions. Obtain sufficient historical warm-up for ATR and breakout computation.

Maintain a session-to-outcome funnel with annual totals and dated exceptions. Ordered classification:

1. Position-open at 18:00: **rule-ignored**.
2. Missing signal inputs: **indeterminate signal eligibility**.
3. Determinate no-signal.
4. Signal but determinate contract/calendar rejection.
5. Missing selection, contract or required execution inputs: **indeterminate**.
6. Modeled entry.
7. Completed exit or unresolved entered position.

Retain all secondary reason flags. Rule-ignored sessions are reported separately and never enter the censoring denominator.

Define signal-opportunity denominator `D` as determinate raw signals on otherwise available sessions **plus** sessions with indeterminate signal eligibility. Count each opportunity once. Numerator `U` comprises those opportunities with indeterminate eligibility or execution.

- `U/D > 1%` blocks validation.
- `D=0` provides no evaluable sample.
- Any unresolved entered trade blocks validation.
- Retain unresolved trades with zero recovery plus applicable known charges in conservative results; report them separately.
- Collect boundary follow-up; do not drop late signals.
- Missing candles are data uncertainty, not proof of live illiquidity.

## 6. Counts-only feasibility gate — B2

Muse must report separate 2023, 2024 and 2025 funnels: input coverage, raw signals, determinate rejections, rule-ignored signals, indeterminate opportunities, eligible entries, completed exits and unresolved positions.

An **eligible entry** means an entry admitted by the full frozen candle rule, including concurrency and required-data availability—not merely a raw breakout.

The counts-only implementation may evaluate exit predicates to determine position occupancy, but must not compute or expose return summaries, P&L, target-hit summaries or performance rankings. Preliminary signal-only counts must be labeled preliminary.

**Reconciliation rule:** Advance only if **each development year has ≥80 eligible entries**. Otherwise retire this formulation for this validation design. Do not loosen filters, lower thresholds or extend the holdout.

**BLOCKED-BY-EVIDENCE:** Annual eligible-entry counts are pending from Muse. No counts are asserted here.

Passing establishes crude opportunity feasibility only; it does not establish future completions, ESS or power.

## 7. Development kill rule — B3

Development: January 2023–December 2025, with warm-up and exit follow-up.

After pre-P&L gates pass:

- Fewer than **100 completed development trades**: do not advance.
- With ≥100 completed trades, base-model mean net `R ≤ 0`: **kill this formulation**.
- Positive development mean provides **zero validation credit**.
- Censoring failures or unresolved entered positions prevent advancement.
- No parameter rescue using development returns.

## 8. Holdout and reproducible inference — B4

### Registration and sample

- All 2026 data are excluded from independent confirmation.
- Holdout signals: **January 2027–December 2031**, with subsequent exit follow-up.
- Freeze specification, implementation, fees, calibration and data manifests before holdout access.
- If gates cannot be cleared before holdout starts, this registration cannot silently shift its start.
- No performance-based early stopping or sample extension.
- Require **400 completed holdout trades** and **ESS ≥350 at every specified block length**.

### Estimator

Assign each complete trade’s `R` to its **entry session**. Include every official session in the holdout signal window, including zero-trade sessions.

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

Require **positive BCa lower bounds and ESS ≥350 at all three lengths**. Never select a favorable block length.

Session blocks address local holding-period and signal-clustering dependence; they do not guarantee protection against longer-lived dependence or regime changes. The original approximate power rationale is not a power guarantee for this revised procedure.

### Decision rules

- Sample requirements met and base mean ≤0: **kill**.
- Positive mean but any required lower bound ≤0: **not validated**.
- Mean nonpositive under either cost stress: **execution-fragile; reject**.
- Insufficient sample: **inconclusive**, never extend.
- Censoring breach, unresolved trade, look-ahead, incorrect entry-date DTE or unavailable inference: **validation blocked**.
- Any advancement remains conditional on Challenger review and owner finalization.

## 9. Declared search space and failure modes

The economic search space remains singleton:

- NIFTY; S1; ATR `{10,60}`; compression `{0.70}`.
- Breakout `{20}`; buffer `{0}`; signal time `{18:00}`.
- DTE `{[5,21]}`; earliest eligible expiry; nearest ATM, lower tie.
- Three-session horizon; target `{+50%}`; stop `{−35%}`.
- One overnight minimum; one lot; one concurrent position.
- Fixed minute-entry rules, calibration algorithm and costs defined above.
- No volume, weekday, event, regime or directional filters.

The +100% target and other horizons are not tested variants. Block-length sensitivities and cost stresses are mandatory checks, not selectable configurations. Any economic-rule change requires a new registration and untouched holdout.

Failure modes include sparse signals, false breakouts, overnight gaps, IV contraction, theta, clustered losses, inadequate historical coverage, revised daily bars, contract/calendar errors, nontransportable calibration, stale snapshots, unobserved spreads or liquidity, non-executable candle extremes, adverse sequencing assumptions and long-lived dependence.

The no-same-session-exit rule can produce losses far beyond the nominal stop. Premium plus charges is the economic exposure; the stop does not protect premium overnight.

## 10. Non-claims

No claim is made of edge, actual historical fillability, sufficient future sample size, calibrated historical spreads, deployability, capacity, guaranteed stops or expected INR profit.

A favorable result would support only this frozen **candle-model hypothesis**, subject to its gates and assumptions. It would not validate executable profitability, SENSEX, +100% targets, alternative horizons or S1 generally.

STATUS: READY FOR CHALLENGE
