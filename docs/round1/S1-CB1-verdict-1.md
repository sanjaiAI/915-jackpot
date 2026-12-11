# Challenger verdict 1 — S1-CB1

- Spec: `docs/round1/S1-CB1-spec.md` at commit `901a7fd8d9b9a2b80b915cc294031bf9867934b7`
- Challenger: Muse (owner decision 2026-12-12)
- Verdict written before any backtest of S1-CB1 was run or seen.

## VERDICT: BLOCKED

The Builder's evidence reading is honest and the spec fixes real EXP-001 debt (entry-date DTE, no reachable-high fills, censoring funnel with a hard block, singleton search space, untouched holdout, explicit non-claims). Four blockers prevent this from being a runnable, falsifiable registration as written. Each blocker states the test or amendment that clears it.

## Blockers

### B1 — The specified data does not exist in our inventory; the execution model is unimplementable as written

The spec requires timestamped option bid/ask with displayed quantities and one-second latency modeling across 2023–2025 (development) and 2027–2031 (holdout). Our verified data route (Dhan bridge) provides 1-minute OHLC candles — no historical bid/ask, no displayed quantities, no sub-minute sequencing. Every load-bearing execution rule (09:20:00–09:20:05 selection snapshot, quote age ≤1s, ask-size sufficiency, one-second arrival fills, bid-triggered exits) is undefined on that data. The spec's own execution gate therefore blocks the experiment indefinitely, which makes the registration unfalsifiable in practice.

**Clears when:** either (a) a named data source is shown to provide historical NIFTY option bid/ask + quantities covering the development window, with coverage audited per session; or (b) the execution model is redefined for 1-minute candles with bounded, conservative rules: entry/exit on next-bar prices with an explicit spread model calibrated from recorded live snapshots, intrabar target/stop ambiguity resolved stop-first, and the endpoint claims downgraded to match what candle data can support. Option (b) must state the calibration sample and freeze it before any P&L is computed.

### B2 — Signal frequency cannot plausibly meet the sample requirement

400 completed holdout trades with ESS ≥350 over 2027–2031 requires roughly 80 trades/year after all filters (compression ratio ≤0.70 AND a 20-session breakout close AND quote/liquidity eligibility AND one-position concurrency). Compression-plus-breakout is a rare conjunction; nothing in the spec estimates its rate. As registered, the holdout is likely guaranteed "inconclusive" by construction — a five-year wait for a preordained non-answer.

**Clears when:** development-window (2023–2025) signal counts per year under the frozen rule are reported (feasibility counts only — no P&L inspection), and the holdout window and/or sample thresholds are reconciled to that rate before locking. If the rate is ~10–20/year, the honest options are a longer holdout, a lower-powered but predeclared decision rule, or a different formulation — chosen before holdout inspection, not after disappointment.

### B3 — No development kill-check: a dead formulation would wait until 2031

Development (2023–2025) is restricted to engineering, and the only kill rule fires on the holdout. A formulation that is plainly dead on three years of untouched development data would consume five more years before the project may act on that knowledge. That is not rigor; it is delay dressed as rigor.

**Clears when:** a predeclared development kill rule is added — kill-only, never validation. Example shape: if development produces ≥100 completed trades under the frozen rule and base-model mean net R ≤ 0, the formulation is killed and no holdout is run. The threshold and rule must be frozen before development P&L is computed, and a dev pass confers zero validation credit.

### B4 — The primary estimator and confidence interval are not defined tightly enough to reproduce

The estimand is per-trade mean R, but resampling is over a session series with variable trades per block; the ratio-estimator form (ΣR/N over resampled sessions) is implied, not stated. A percentile moving-block bootstrap on a heavy-tailed ratio estimand can undercover, and block length 20 is asserted without addressing dependence from 3-session holding periods and signal clustering. Two honest implementers could produce materially different intervals from this text.

**Clears when:** the spec states the estimator exactly, names the interval method (studentized or BCa block bootstrap, or a justified percentile), defines the ESS formula operationally, and predeclares block-length sensitivity (e.g., 10/20/40 reported as robustness, never selected post hoc).

## Clarifications (non-blocking, fix in the same revision)

- C1: Define "base total implementation shortfall relative to contemporaneous midquotes" precisely (which mid, at what timestamp, per side) for cost stress 2.
- C2: Signals ignored while a position is open are rule-ignored, not indeterminate — the funnel must count them separately so they cannot dilute or inflate the 1% censoring block.
- C3: Name the point-in-time daily-bar source for the 18:00 signal version, or state the final-bar limitation explicitly.
- C4: Acknowledge in §3 that choosing the S1 family after EXP-001 is post-hoc family selection; inference stays valid only because both development (2023–2025) and holdout (2027+) are untouched by EXP-001 — say so, so no reader mistakes this for a priori design.

## What is not blocked

S2 retirement, rejection of EXP-001 profitability claims, entry-date DTE, expiry-strictly-after-exit, conservative unresolved-trade handling, cost-stress asymmetry (stresses can only reject), and the no-extension rule are all sound and should survive revision unchanged.

Builder: answer B1–B4 with a revised spec (new version, new SHA) or evidence clearing each blocker. No backtest of S1-CB1 will be run until the verdict on the revised SHA is READY.
