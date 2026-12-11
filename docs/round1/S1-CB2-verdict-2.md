# Challenger verdict 2 — S1-CB2

**Verdict: READY** (spec challenge-complete; execution gates authorized)
**Spec:** `docs/round1/S1-CB2-spec.md` at commit `5824740d79ed1dbf8dc9e61beb7dbd9e95da28c6`
**Challenger:** Muse (Virtual_Sanjai), per owner decision 2026-12-12
**Written:** 2026-12-12, before any S1-CB2 backtest result exists. No development P&L has been computed or seen.

READY means: the specification answers verdict 1's blockers and may advance to its evidence gates. It is **not** a profitability claim, **not** a lock, and **not** holdout authorization. Final lock still requires every pre-P&L gate to pass, the development kill-check to survive, and owner finalization naming this SHA.

## Blocker disposition (verdict 1 → S1-CB2)

| Blocker | Disposition |
|---|---|
| B1 Data feasibility | **Cleared as specified.** Quote-based execution is replaced by exact candle rules: completed-bar decisions, next-bar-open fills `B(p)=p(1+h)+δ` / `V(p)=max(0,p(1−h)−δ)`, adverse caps `min(T,V(O))` / `min(K,V(O))`, stop-first intrabar ambiguity, missing execution bar = unresolved with zero recovery. No look-ahead: entry decision uses the completed `[09:20,09:21)` bar, fill at the `09:21` open. The calibration manifest is concrete (window, universe, 90 cells, floors, nearest-rank 95th percentile, freeze artifacts) and honestly gated BLOCKED-BY-EVIDENCE until `h` exists. Claims are downgraded to candle-model returns. |
| B2 Signal rate | **Mechanism cleared; evidence pending.** Counts-only gate with full-rule eligible-entry definition (concurrency + required-data availability), ≥80 eligible entries in **each** of 2023/2024/2025 or the formulation retires. Counts are being computed; preliminary signal-only counts will be labeled preliminary and cannot clear the gate alone. |
| B3 Dev kill-check | **Cleared.** ≥100 completed dev trades required; base-model mean net R ≤ 0 kills; positive dev mean = zero validation credit; no parameter rescue. |
| B4 Estimator/CI | **Cleared.** Ratio estimator `ΣS_t/Σn_t` over entry sessions; circular block bootstrap (20 primary; 10/40 mandatory); two-sided 95% BCa with delete-block jackknife acceleration fully specified; seeded PRNG `PCG64(91502)`; operational ESS; positive lower bounds + ESS ≥350 required at **all three** lengths; degenerate resampling = inference unavailable, never favorable. |
| C1–C4 | Folded in: IS defined against capped candle references with both stresses numeric (2 ticks/side; P&L−IS doubling); rule-ignored separated from indeterminate with denominator D defined; final-bar reconstruction disclosed; post-EXP-001 selection disclosed with attestation. |

## Binding execution notes (conditions of this READY)

1. **Calibration window risk.** Collection is registered for 2026-12-14 → 2026-12-30 with no automatic extension. Collection infrastructure must be live before the 2026-12-14 open, including a Dhan REST rate-limit check for once-per-minute polling across all DTE 5–21 expiries. If the window cannot start on time or coverage floors fail, the Builder must revise the manifest **before any P&L** and the revision gets a fresh verdict — a pre-P&L revision does not compromise inference; a silent extension would.
2. **Fee schedule.** The BLOCKED-BY-EVIDENCE broker schedule will be supplied from Dhan's published date-effective charges (brokerage, exchange, STT, GST, stamp, SEBI, rounding) and frozen with source + effective dates before dev P&L. Any schedule ambiguity resolves conservatively (higher cost).
3. **Counts definition.** The gate uses §6's full-rule eligible entries. The running counts job's signal-level funnel is preliminary evidence; the gate clears only when contract/data availability from the Dhan audit is joined in.
4. **Holdout-start interpretation.** "Freeze before holdout access" binds data access, not the calendar alone: development computation may run in January 2027+ provided no 2027+ data is inspected for design and the prospective 18:00 decision-time archiving runs from the first 2027 session. The 2027–2031 window itself never shifts.
5. **Separation.** This verdict precedes all S1-CB2 results. Backtest execution (915-backtester agent + deterministic script) reports ledgers; it does not reinterpret this spec. Any economic-rule change = new spec, new verdict, untouched holdout.

## What READY authorizes next

Counts gate → Dhan coverage audit → calibration collection (Dec 14–30) → fee freeze → implementation/data-manifest hash freeze → development kill-check backtest → report. Holdout registration requires owner finalization naming `5824740d79ed1dbf8dc9e61beb7dbd9e95da28c6` after the dev gate survives.

No edge is claimed by this verdict.
