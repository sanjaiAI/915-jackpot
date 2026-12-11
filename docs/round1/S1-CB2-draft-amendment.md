<!-- Provenance: Builder revision draft (915-builder, openai/gpt-6-astra, session round1-revision-20261212, 2026-12-12 04:52 IST). The Builder explicitly did NOT produce a complete S1-CB2: it lacked the S1-CB1 text in-session and returned this amendment proposal, listing evidence it needs relayed. Committed verbatim for the record; no verdict issued on a draft. Muse relays S1-CB1 + attestation + counts next. -->

# S1-CB2 — revision draft; not locked

**No edge claimed.** I can specify the required amendments, but cannot honestly reproduce a complete frozen rule table or clear B2 from the verdict alone: the text of S1-CB1 at `901a7fd8d9b9a2b80b915cc294031bf9867934b7` and the development signal-count ledger were not supplied. No repository resources are available in this session.

The following is an exact amendment proposal, **not a substitute for the missing baseline or evidence**. Challenger READY and owner finalization remain required.

## Changes vs S1-CB1

| Item | Revision |
|---|---|
| B1 | Replace historical quote/sub-second execution requirements with next-minute modeled fills, frozen live-snapshot spread calibration, and stop-first ambiguity handling. |
| B2 | Require a counts-only feasibility gate before development P&L or final lock. No invented annual counts or lowered sample thresholds. |
| B3 | Add a kill-only development test, frozen before P&L access. |
| B4 | Specify session-level estimator, dependence-aware bootstrap, operational ESS, and mandatory 10/20/40-session sensitivity. |
| C1 | Define implementation shortfall relative to specified reference prices; preserve baseline stress asymmetry. Exact multipliers require the baseline. |
| C2 | Separate rule-ignored signals from indeterminate observations. |
| C3 | Treat Dhan historical daily bars as final-bar data unless point-in-time provenance is demonstrated. |
| C4 | Disclose post-EXP-001 family selection; development offers no validation credit. Untouched holdout inference is conditional on documented access controls. |

## 1. Thesis and preserved rules

Test whether the **original S1 compression-plus-20-session-breakout formulation** produces positive mean net option returns under conservative modeled execution.

These provisions remain unchanged:

- S2 retirement.
- DTE computed on the entry date.
- Conservative unresolved-outcome handling.
- Cost-stress asymmetry.
- No extension of the holdout window.

The original compression definition, directional mapping, entry timing, contract selection, strike rule, DTE bounds, targets, stop, sizing, overlapping-position policy and maximum-hold mechanics must be copied verbatim from the baseline, except where explicitly amended below. Their numerical values cannot be reconstructed from this verdict.

## 2. Execution and measurement amendments — B1/C1/C3

### Candle execution

- Use Dhan one-minute option OHLC bars, with documented timezone, bar labeling, session calendar, contract identity and missing-bar flags.
- A decision may use only information available through a completed bar. Its earliest modeled entry is the following minute’s open.
- For a long option, modeled purchase price is next-bar open plus frozen one-way execution allowance.
- A time-based exit uses the next eligible bar’s open minus that allowance.
- A resting target can trigger only in a bar after entry. Require its high to reach the target reference price; assign no favorable gap improvement.
- A stop triggers when the low reaches the stop reference price. Its reference exit is the lower of that bar’s open and the stop level.
- If target and stop are both touched in an eligible bar, assign the stop outcome.
- Overnight gaps receive no fill at the previous close. Missing execution bars are never filled by interpolation or a later favorable quote.
- Preserve the baseline’s minimum overnight holding restriction and conservative unresolved treatment. Bars before an exit becomes eligible cannot trigger that exit.

These are **modeled candle outcomes**, not verified executable fills, quoted-spread observations or sub-minute first-passage measurements.

### Spread calibration gate

Before any development or holdout P&L is computed, Muse must freeze:

1. The live-snapshot collection period and eligible contract/time-of-day universe.
2. Timestamped valid two-sided quotes, recording provenance and rejection rules.
3. The calibration sample, immutable checksum and coverage report.
4. The resulting execution allowance.

**Proposed calibration algorithm:** use the pooled 95th percentile of relative half-spread, \((ask-bid)/(ask+bid)\), across eligible snapshots; multiply it by each candle reference price to obtain the one-way allowance. Do not fit it against strategy P&L.

Collection dates and minimum coverage requirements must be populated and challenged before collection. Insufficient coverage blocks calibration; it does not authorize an assumed spread. Applying contemporary spreads to 2023–2025 is a declared transportability assumption, not historical reconstruction.

### Implementation shortfall

For quantity \(q\), entry reference \(p_e\), exit reference \(p_x\), modeled purchase \(f_e\), and modeled sale \(f_x\):

\[
IS=q[(f_e-p_e)+(p_x-f_x)].
\]

IS excludes separately itemized brokerage, taxes and exchange charges; it includes the modeled execution allowances. Cost stress 2 applies the **unchanged baseline asymmetric transformation** to these adverse execution components. Do not double-count the same allowance as both spread and slippage.

The missing baseline is required to state that transformation numerically.

### Daily inputs

Dhan is the proposed daily-bar source, but historical final bars are not evidence of point-in-time availability. Historical signals may use only completed prior-session daily bars. If revision histories are unavailable, label development results **final-bar reconstruction**. Prospectively archive the exact input available at each decision time; never backfill revised values into holdout decisions.

## 3. Feasibility gate — B2/C2

Before development P&L, produce separate 2023, 2024 and 2025 counts for:

- Sessions with complete signal inputs.
- Raw signals.
- Determinate filter rejections, by reason.
- Rule-ignored signals, including position/overlap restrictions.
- Indeterminate cases caused by unavailable inputs.
- Executable eligible entries.
- Completed and unresolved trades.

A missing input is not a rule rejection. Use a frozen ordered exclusion hierarchy for mutually exclusive funnel totals, while retaining all applicable reason flags.

**Proposed reconciliation rule:** retain 2027–2031, 400 completed trades and ESS ≥350. Advance only if each development year produces at least 80 eligible entries after all strategy filters and position restrictions. Otherwise retire this formulation for this validation design; do not loosen filters, lower thresholds or extend the window.

This count gate establishes only crude opportunity feasibility—not expected completion counts, ESS or statistical power. Actual holdout thresholds remain mandatory.

**Outstanding evidence:** the annual counts have not been provided. B2 remains open.

## 4. Development kill rule — B3

Freeze before viewing development P&L:

- If fewer than 100 completed development trades are available, the formulation does not advance.
- With at least 100 completed trades, base-model mean net \(R\le0\) kills the formulation.
- Positive development mean provides **zero validation credit**.
- No parameter rescue based on development returns.

The definition of each trade’s \(R\), including its denominator and unresolved treatment, must be inherited verbatim from S1-CB1.

## 5. Estimation and inference — B4

Assign each trade’s complete net \(R\) to its entry session. Include all eligible exchange sessions, including zero-trade sessions.

For session \(t\), let \(S_t\) be its summed trade \(R\) and \(n_t\) its trade count:

\[
\hat\mu=\frac{\sum_t S_t}{\sum_t n_t}.
\]

Use a **circular moving-block bootstrap of sessions**, preserving \((S_t,n_t)\) pairs:

- Primary block length: 20 sessions.
- Mandatory sensitivity lengths: 10 and 40 sessions.
- 20,000 replicates per length; fixed seed 91502.
- Recompute the ratio in every replicate.
- Use a two-sided 95% **BCa interval**, with acceleration estimated by deleting contiguous, nonoverlapping blocks of the corresponding length.
- Undefined acceleration or degenerate resampling makes inference unavailable, not favorable.

Operationally define:

\[
ESS_L=\min\!\left(N,\frac{s_R^2}{\widehat{\mathrm{Var}}_L(\hat\mu)}\right),
\]

where \(s_R^2\) is the sample trade-return variance and the denominator is the session-block bootstrap variance. Zero or undefined variance does not satisfy the ESS gate.

Require ESS ≥350 and a positive lower confidence bound at **all three** block lengths, alongside the unchanged baseline acceptance and cost-stress requirements. Never select the most favorable length.

Session blocks preserve local entry clustering and dependence associated with three-session holds better than independent-trade resampling. They do not guarantee protection against longer-lived dependence or regime changes.

## 6. Search space, failure modes and non-claims

**Search space:** one inherited signal formulation, one proposed calibration algorithm and the three mandatory—not selectable—block lengths. Any further economic-rule change requires a new specification before accessing relevant outcomes.

**Declared failure modes:** insufficient signal rate; sparse calibration coverage; nontransportable spreads; OHLC sequencing ambiguity; non-executable candle extremes; missing contracts; revised daily inputs; clustered exposures; long-memory dependence; unresolved exits; and sensitivity to costs.

**Selection disclosure:** S1 was selected after EXP-001. This is not an independently preselected family. Inference can remain prospective only if 2023–2025 development and 2027 onward holdout were genuinely untouched at selection, development receives no validation credit, and the final specification is frozen before holdout access. Muse must attest to that history; it is not verified here.

No claim is made of edge, actual fillability, capacity, precise intrabar target probabilities, sufficient future sample size or validated profitability.

## Required evidence to complete the specification

Muse must relay:

1. Full S1-CB1 at the named commit, including cost stresses and \(R\) definition.
2. The frozen-rule, counts-only 2023–2025 funnel.
3. A pre-P&L calibration collection manifest and coverage requirements.
4. EXP-001 selection chronology and development/holdout access attestation.

Until these arrive, the complete rule table and B2 clearance remain blocked; this draft is submitted for challenge, not declared validated or executable.

STATUS: READY FOR CHALLENGE
