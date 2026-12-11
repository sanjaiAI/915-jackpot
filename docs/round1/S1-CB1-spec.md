<!-- Provenance: Round 1 Builder spec, produced verbatim by the 915-builder agent (openai/gpt-6-astra, FEWG Production OpenClaw, session agent:915-builder:round1-20261212, 2026-12-12 04:14 IST) in response to the Round 1 brief + EXP-001 evidence. Committed verbatim by Muse (relay). Challenger verdict binds to this file's commit SHA. -->

# Round 1 — S1-CB1: Compression-breakout continuation

**Scope:** Research/paper only. One hypothesis; NIFTY only. No validated edge.

## 1. Evidence and thesis

EXP-001 does not justify advancing any existing strategy as profitable:

- **S2:** Retire the tested formulation. It lost in both splits at both targets. This does not disprove every possible trend-pullback strategy.
- **S1:** The +50% variant’s five-trade development gain reversed in six holdout trades. The +100% variant provided effectively no evidence. Reject any profitability claim from those results.
- **S3:** Zero trades provides neither validation nor a useful performance estimate.
- Discovery reachable-high counts describe excursions, **not executable fills**.

**New hypothesis:** A daily close outside a preceding 20-session range, following unusually low realized range, predicts enough three-session directional continuation for a long ATM option to overcome spread, costs, theta and IV changes.

This is a **new, unvalidated S1 specification**, not a claim that EXP-001 supports it. The supplied evidence motivates execution safeguards and independent testing—not the numerical thresholds below. Those are explicit design commitments.

## 2. Frozen rule table

All times are **Asia/Kolkata**. Sessions use the official NSE trading calendar. Indicators use only completed regular-session NIFTY spot-index daily bars.

| Component | Frozen rule |
|---|---|
| Universe | NIFTY listed European index calls and puts; no SENSEX in this test. |
| True range | `TR[t] = max(H[t]−L[t], abs(H[t]−C[t−1]), abs(L[t]−C[t−1]))`. |
| Compression | `ATR10[t−1] / ATR60[t−1] ≤ 0.70`, where ATR is the arithmetic mean of the preceding 10 or 60 true ranges, respectively. |
| Upward signal | `C[t] > max(H[t−20], …, H[t−1])`; buy call. |
| Downward signal | `C[t] < min(L[t−20], …, L[t−1])`; buy put. |
| Signal availability | Generate at 18:00 on session `t`, using the daily-bar version available then. No later corrections enter historical decisions. |
| Entry session | Next regular trading session `e`. Cancel after that session’s entry window; never carry an unfilled signal forward. |
| Selection snapshot | First valid index observation at or after 09:20:00 and no later than 09:20:05 on `e`. |
| Entry DTE | `(expiry local date − e local date).days`, inclusive **5–21 calendar days**. Signal-date DTE is not used. |
| Expiry selection | Earliest listed expiry satisfying DTE and expiring **strictly after** the scheduled third-session exit date. No eligible expiry means no trade. |
| Strike selection | Listed strike minimizing absolute distance from the selection-time index value; ties select the lower strike. Freeze this contract; no subsequent substitution. |
| Entry trigger | First valid selected-contract quote after selection, no later than 09:21:00. Require positive bid, ask greater than bid, relative spread `(ask−bid)/mid ≤ 5%`, quote age ≤1 second, and displayed ask size sufficient for one historical exchange lot. |
| Entry fill model | Simulated order arrives one second after trigger. Use the latest quote at arrival, age ≤1 second; recheck the same conditions. Fill one lot at **ask plus one historical tick**. Otherwise cancel, without retry. |
| Holding minimum | No same-session exit, including stop or target. The position must cross one overnight boundary. |
| Target | Starting at 09:20 on the session after entry, exit when executable modeled sale price is at least **1.50 × entry fill price**. |
| Stop | From that same time, exit when executable modeled sale price is at most **0.65 × entry fill price**. This is a trigger, not a guaranteed loss cap. |
| Time exit | At 15:20 on the **third session counting entry as session 1**. Thus the normal holding period crosses two overnight boundaries. |
| Exit execution | Trigger on valid bid with sufficient displayed size. Simulate one-second arrival latency; execute at arrival bid minus one tick, floored at zero. If the arrival quote is unavailable, continue seeking the first valid executable quote; do not assume the trigger price filled. |
| Exit priority | Process quotes chronologically. The first trigger irrevocably initiates exit; cancel other triggers. Time exit overrides any still-open position at its scheduled time. |
| Position size | Exactly one historical exchange lot; at most one open position. No leverage, averaging, pyramiding or compounding. Signals while a position remains open at 18:00 are ignored. |
| Expiry safety | Scheduled exit must precede expiry. A halt or execution failure preventing this is a recorded protocol failure, never silently replaced by an assumed pre-expiry fill. |

For eligibility decisions, use only the calendar and contract master available at entry. Unexpected calendar changes are retained as exceptions, not retrospectively filtered out.

## 3. Declared search space

**No parameter search has been conducted for this specification.** EXP-001 is prior exploratory evidence, not an independent test.

The planned search space consists entirely of singleton values:

- Universe `{NIFTY}`; signal family `{S1}`.
- ATR windows `{10,60}`; compression ratio `{0.70}`.
- Breakout lookback `{20}`; breakout buffer `{0}`.
- Signal time `{18:00}`; selection window `{09:20:00–09:20:05}`; entry deadline `{09:21:00}`.
- DTE interval `{[5,21]}`; expiry `{earliest eligible}`; strike `{nearest ATM, lower tie}`.
- Horizon `{3 sessions}` from the permitted 1/2/3/5 family.
- Target `{+50%}`; stop `{−35%}`; overnight minimum `{one boundary}`.
- Maximum spread `{5%}`; quote age `{1 second}`; latency `{1 second}`.
- Slippage `{one tick per side}`; size `{one lot}`; concurrency `{one}`.
- No volume, weekday, event, volatility-regime or directional filters.

The +100% target and other horizons are **not tested variants**. The cost stresses below are robustness checks, not a menu for selecting a winning configuration. Any rule change creates a new specification and requires a new untouched holdout.

## 4. Data and measurement requirements

Muse must supply and audit:

- Point-in-time NIFTY daily bars and timestamped intraday index observations.
- Timestamped option bid/ask prices and displayed quantities, with sequence ordering sufficient for one-second latency modeling.
- Historical contract listings, expiry calendars, lot sizes and tick sizes.
- Date-effective brokerage, exchange charges, taxes, GST, stamp duty and other applicable transaction charges, with explicit charging and rounding rules.

**Execution gate:** Freeze the chosen broker fee schedule and complete cost implementation before running the test. Without them, the experiment is blocked—not completed with another placeholder.

EOD OHLC may support signal diagnostics only. It cannot produce the primary execution or profitability result. Midpoints, option highs and reachable-high statistics cannot substitute for fills.

**Costs:** Deduct all applicable charges from each simulated trade. Additionally report:

1. Two ticks per side instead of one.
2. Twice the base total implementation shortfall relative to contemporaneous midquotes, with statutory charges unchanged.

These stresses cannot rescue a failed primary result. Quote-based fills remain simulations; displayed liquidity does not establish queue priority or actual execution.

### Censoring and missingness

Maintain a complete session-to-outcome funnel: indicator eligibility, signals, contract eligibility, quote coverage, liquidity rejections, entries, exits and exceptions.

- Missing historical quotes are **data uncertainty**, not evidence that a live order would have been rejected.
- Report every exclusion and unresolved position by date and reason, with counts and rates.
- For entered positions lacking a reconstructible exit, retain the trade and assign zero recovery plus applicable known charges in the conservative result; also report the unresolved outcome separately.
- Do not omit trades near the sample boundary: collect sufficient follow-up for their scheduled exit.
- **More than 1% of signal opportunities with indeterminate eligibility or execution, or any unresolved entered trade, blocks validation**, regardless of favorable complete-case results.

## 5. Failure modes

Predeclared risks include false breakouts, overnight gaps, IV contraction, theta decay, spread widening, non-executable displayed liquidity, expensive ATM exposure, clustered losses, sparse signals, calendar errors and regime dependence.

The same-day exit prohibition can cause losses far exceeding the nominal stop before it becomes active. Maximum economic exposure is the premium paid plus charges; a stop does not protect that premium overnight.

## 6. Test design and falsification

### Development and holdout

- **Engineering/development:** January 2023–December 2025, subject to data availability. Use only to verify implementation, coverage and execution rules—not optimize parameters.
- **Previously exposed evidence:** All 2026 data are excluded from independent confirmation.
- **Locked holdout:** Signals dated January 2027–December 2031, with exit follow-up afterward.
- Freeze specification, implementation hash, fee model and data manifest before inspecting holdout outcomes. No early stopping for performance or extension because results disappoint.

If development causes a rule change, this registration is withdrawn and replaced **before** holdout inspection.

### Primary endpoint and sample sufficiency

Primary endpoint: mean net trade return,

`R = net realized P&L / (entry premium paid + entry charges)`.

Report actual INR P&L separately without projecting account returns.

Minimum requirements:

- **400 completed holdout trades**, and
- dependence-adjusted effective sample size of **at least 350**.

Use a chronological trading-session return series, including zero-return no-exit sessions, and a moving-block bootstrap with **20-session blocks and 10,000 resamples** to estimate the confidence interval for mean trade return. Include trade counts in each resample. Estimate effective sample size from the ratio of IID to block-bootstrap variance, capped at the actual trade count.

The effective-sample threshold approximately targets 80% power for a one-sided 5% test of a standardized mean of 0.15 under simplifying assumptions. It is **not** a guarantee against nonstationarity or heavy tails. Missing either threshold means **inconclusive**, not successful; no optional sample extension.

### Decision rules

- **Kill this formulation:** mean holdout net return ≤0 under base execution and full costs, once sample requirements are met.
- **Not validated:** positive mean but one-sided 95% lower confidence bound ≤0.
- **Reject as execution-fragile:** mean becomes nonpositive under either declared cost stress.
- **Block validation:** censoring threshold breached, unresolved trades, look-ahead, incorrect entry-date DTE, or insufficient sample size.
- Even if all gates pass, require Challenger review and owner finalization before advancing beyond research.

## 7. Non-claims

This specification claims no edge, executable historical target-hit rate, guaranteed stop, deployability or expected INR profit. It does not validate SENSEX, other horizons, +100% targets, or S1 generally. EXP-001’s tiny cells and placeholder costs remain insufficient evidence.

STATUS: READY FOR CHALLENGE
