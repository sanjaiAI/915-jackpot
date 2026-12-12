<!-- Provenance: Builder Round 2 spec S6-OD1 (915-builder, openai/gpt-6-astra, session round2-20261212, 2026-12-12 05:54 IST), produced after Muse relayed the S1-CB2 B2 gate failure. Committed verbatim by Muse (Challenger+infra). -->

# Round 2 — S6-OD1: Ordinary-Day Directional Continuation

**Version:** 1.0 — frozen proposal, P&L-blind  
**Thesis:** A session’s open-to-close direction may persist sufficiently overnight to produce occasional large option-premium advances. This is a hypothesis, not evidence of an edge.

S1-CB2 remains retired. S6-OD1 removes compression and breakout conditioning entirely; it is not a threshold relaxation of CB2.

## 1. Signal-rate budget — specified before the rule

Retain the **400 resolved-trade / ESS ≥350 validation objective**. Do not lower it to accommodate a sparse strategy.

With approximately 245 sessions annually:

| Budget item | Required/planned rate |
|---|---:|
| Raw candidates | One per session with nonzero open-to-signal return |
| Annual eligible-entry gate | ≥80 in **each** development year |
| Minimum conversion from 245 sessions | 32.7% |
| Holding-time planning assumption | Exit in the following session |
| Expected calendar requirement | At 80 resolved trades/year, 400 takes five years; ESS can require longer |

One position can exit in the morning and a subsequent position enter that afternoon. Thus overnight holding does not mechanically halve the opportunity count.

**Feasibility claim:** An ordinary-day directional rule can plausibly exceed 80 entries annually without requiring a rare market state. Actual option availability, costs, execution and inherited exclusions could still invalidate that claim. This proposal does not assume their retention rates.

**Validation change:** Extend the prospective validation horizon rather than reduce the sample target. Five years is planning arithmetic, not a guaranteed completion date. Development trades do not count toward confirmatory validation. If a shorter calendar deadline is mandatory, this design does not promise to meet it.

## 2. Choice and evidence boundary

The supplied CB2 counts show:

- Compression passed on 41 of 737 sessions: approximately 5.6%.
- Only 10 raw signals and seven eligible entries occurred.
- All raw signals were CE; there were no PE signals.

Compression alone therefore left insufficient annual opportunities for the existing ≥80-entry gate, even before breakout and execution exclusions.

I choose a **new ordinary-day hypothesis**, rather than alter CB2’s frozen compression threshold. S3 would require a reversal-event frequency assumption; S4 requires verified point-in-time global inputs; S5 has an inherently limited event calendar. None has supporting feasibility counts in the supplied evidence. S2 remains retired.

**EXP-001 limitation:** Its findings and ledger were not supplied here. I cannot honestly attribute a particular failure or result to it. Before Challenger READY, Muse must relay its hypothesis, applicable failure conclusions and non-P&L methodological constraints. No new development P&L is requested. If EXP-001 already falsifies this formulation, reject S6-OD1 rather than silently revise it.

## 3. Frozen rule table

All times are **Asia/Kolkata**. Exchange calendars and contract metadata must be point-in-time.

| Component | Frozen rule |
|---|---|
| Instrument | NIFTY index options only. No SENSEX substitution or pooled replication. |
| Candidate sessions | Every scheduled full regular NIFTY session with a subsequent scheduled regular trading session. Exclude shortened/special sessions. |
| Decision time | 15:20:00 on entry session. |
| Direction inputs | Official underlying opening value and close of the completed underlying minute candle covering `[15:19:00, 15:20:00)`. Both must be available by decision time. |
| Signal | Signal close > opening value: CE. Signal close < opening value: PE. Exact equality: no signal. |
| Thresholds | No minimum return, compression, breakout, volatility, trend or event filter. |
| Data failures | Missing, invalid or not-yet-available direction inputs: no candidate. No forward fill. |
| Expiry | Earliest listed expiry with **7–14 calendar days to expiry measured on the entry date**. No qualifying expiry: no entry. |
| Strike | Listed strike nearest the signal underlying value; exact midpoint tie selects the lower strike. Select before examining executable option prices. |
| Contract fallback | None. Missing/untradable selected contract means no entry, not a different strike or expiry. |
| Entry | One lot, long the selected option. Use the first full eligible option candle beginning at or after 15:21, under inherited CB2 execution rules. Entry opportunity ends at 15:25; no later entry. |
| Capacity | At most one open position and one entry per session. No pyramiding or overlapping lots. |
| Overnight requirement | No strategy-directed exit on the entry session. Mandatory exchange/broker events follow inherited treatment and are separately reported. |
| Target | Full exit at **+50% of executed entry premium**, subject to inherited candle execution and target-fill rules. No same-session target execution. |
| Target activation | 09:20 on the next regular trading session. |
| Time exit | If still open, submit exit at 09:30 that next session, using the inherited executable-candle procedure. |
| Stop | No discretionary premium stop. Loss can approach the entire premium plus costs. |
| Failed exit | Never assume a fill. Apply inherited unresolved-position/censoring rules; block new entries while the position remains open. |
| Re-entry | Permitted that afternoon only if the prior position has actually resolved. |
| Costs and sizing | Inherit all CB2 real-cost components and execution constraints. No hypothetical frictionless fills; no compounding or leverage-based sizing optimization. |

The +100% target is **not** an alternative or a secondary optimized exit in this version.

### Explicit machinery changes

- **Signal generation:** replaces compression-breakout with open-to-decision direction.
- **Holding schedule:** fixes next-session morning liquidation to preserve entry capacity.
- **Universe:** NIFTY only; no cross-index sample inflation.
- **Target:** one fixed +50% exit, eliminating target selection.

Everything else in the execution/inference machinery remains inherited as specified below.

## 4. Search space and freeze

**Singleton:** one index, one direction definition, one decision time, one expiry window, one strike rule, one target and one time exit.

No counts-based sweep of return thresholds, expiry windows, times or filters. No CE-only rescue if PE proves sparse or inconvenient.

The freeze package must contain:

1. This specification and executable rule implementation.
2. Exact S1-CB2 version/hash and inherited execution/inference sections.
3. Calibration-manifest identifier.
4. Counts report schema and exclusion-reason precedence.
5. Prospective validation start boundary and annual review schedule.

CB2’s detailed definitions were not included in this request. **B(p), V(p), h, the dev kill rule, bootstrap settings and censoring thresholds are incorporated by reference, not reconstructed from memory.** Muse must attach those exact definitions before executable freeze. Any contradiction must return to challenge before outcomes are inspected.

## 5. Counts-only feasibility gate

Run once on **2023, 2024 and 2025**, under the frozen implementation.

### Phase A: structural eligibility

Report annually and by CE/PE:

- Scheduled sessions and input-complete sessions.
- Positive, negative and exact-zero directional candidates.
- Expiry and selected-strike availability.
- Exclusions by a mutually exclusive first-failure reason.
- Structural entry opportunities.

Reject immediately if any year has fewer than 80 structural opportunities.

### Phase B: execution-aware eligibility

Use inherited calibration/execution requirements to count actual eligible entries and position-capacity exclusions. Report:

- Successful entries.
- Missing/rejected entry executions.
- Subsequent-position blocking.
- Exit observability and censored/unresolved cases.
- Directional concentration and calendar concentration.

**Pass only if every development year has ≥80 eligible entries**, and inherited data-quality/censoring gates pass. A pre-calibration count is provisional, not a final execution-feasibility pass.

Exit simulation may be necessary to establish capacity. If so, it stays inside the runner: release only operational counts and censoring information—**not P&L, target-hit rates or return summaries**.

No annual CE/PE quota is imposed. Direction counts are diagnostic, not a permission to remove a side.

**Failure action:** retire S6-OD1 for this validation objective. Do not widen its expiry window, adjust its timing or add instruments to rescue it.

## 6. Calibration and development kill rule

- Preserve CB2 candle execution **B(p)/V(p)** and all fill-order, ambiguous-candle and liquidity conventions.
- Preserve the registered **December 14–30 calibration collection**. It proceeds regardless of this strategy’s gate outcome.
- Treat **h as strategy-agnostic**, calibrated only by its registered procedure—not selected to improve signal retention or outcomes.
- Counts feasibility does not replace calibration approval or Challenger READY.

After counts feasibility and calibration requirements pass, apply the **unchanged, exact CB2 development kill rule**, with its original estimand, thresholds, costs and censoring treatment. No development performance inspection is authorized by this proposal itself.

A development kill retires the version; it does not initiate parameter optimization. The exact inherited kill-rule text is a required freeze attachment, not an unspecified discretionary judgment.

## 7. Inference and censoring

Retain CB2’s:

- Primary economic estimand and null.
- BCa block-bootstrap construction, block unit/length, confidence level and replicate count.
- ESS estimator.
- Real-cost treatment.
- Censoring accounting and sensitivity/worst-case treatment.
- Rules governing unresolved positions and inferential admissibility.

**Confirmatory sample rule:** Require both **400 resolved prospective trades and ESS ≥350**. Evaluate sample sufficiency only at preregistered annual boundaries; extend collection if either requirement fails. Do not stop early because a performance interval looks attractive.

The prospective start date must follow the completed freeze and required approvals. Historical development counts are not independent validation evidence.

Report total entries, resolved observations, censoring fraction, censoring reasons and elapsed collection time alongside any inference. Reaching 400 resolved trades does not excuse informative censoring or inadequate ESS.

If the inherited machinery does not define a valid ESS calculation or handle this revised holding schedule, that is a **Challenger blocker**, not permission to invent a favorable substitute.

## 8. Failure modes and falsification tests

| Failure mode | Frozen test/action |
|---|---|
| Execution/contract filters destroy frequency | Annual ≥80 gate; retire on failure. |
| Ordinary-day continuation has no economic value after option costs | Unchanged CB2 dev kill rule, then prospective primary inference. |
| Overnight gaps bypass target assumptions | Preserve inherited gap/candle execution; no fill at an unavailable target price. |
| Exit failures create capacity and survivorship bias | Count blocked sessions; preserve unresolved positions and censoring discipline. |
| Return dependence defeats nominal sample size | Require ESS ≥350 in addition to 400 resolved trades. |
| Directional asymmetry dominates | Report CE/PE diagnostics; no side-specific retuning or separate confirmatory claims. |
| Calendar or contract regime changes undermine transportability | Report regimes without selecting favorable subperiods; material execution changes require a new frozen version. |
| EXP-001 already rejects the premise | Review its applicable conclusions before READY; reject if incompatible. |

## 9. Design provenance

**Informed by supplied development counts:**

1. Removing compression/breakout conditioning: the 41 compression sessions cannot support the required annual rate.
2. Moving to an ordinary-session opportunity set: seven eligible entries across three years are far below the existing design requirement.
3. Explicit symmetric CE/PE generation and side reporting: CB2 produced ten CE signals and no PE signals.
4. Requiring each year to pass independently: zero 2025 entries must not be concealed by aggregation.
5. Separating feasibility from economic evaluation: only counts have been observed.

**Not selected from those counts:**

- NIFTY-only scope.
- Open-to-decision direction.
- 15:20 decision and entry window.
- ATM selection and 7–14 calendar-day expiry window.
- +50% target and next-session morning exit.

These are untested design commitments chosen for simplicity, overnight exposure and opportunity capacity—not optimized findings. No alternative parameter counts have been requested or compared.

## 10. Non-claims

This specification claims no edge, expected profitability, target-hit probability or superiority over CB2. High signal frequency is not economic merit. It does not promise 400 trades in five years, ESS sufficiency, balanced directions or robustness across indices. It does not reverse S2’s or S1-CB2’s retirement.

Advancement requires Muse’s Challenger READY and owner finalization; orders, infrastructure and deployment remain outside this proposal.

STATUS: READY FOR CHALLENGE