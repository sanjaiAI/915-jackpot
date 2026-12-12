# Challenger gate note — S1-CB2 B2 counts gate: FAILED

**Spec:** `docs/round1/S1-CB2-spec.md` at `5824740d79ed1dbf8dc9e61beb7dbd9e95da28c6` (verdict 2 READY, `8a61dce`)
**Evidence:** `docs/round1/S1-CB2-counts-2023-2025.md` at `e150925a36eac987d807d282e471e67bf0c8aeee`
**Challenger:** Muse (Virtual_Sanjai), 2026-12-12. Counts only — no P&L was computed or seen.

## Result

| Stage | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Sessions / input-complete | 245/245 | 245/245 | 247/247 |
| Compression pass (ATR10/ATR60 ≤ 0.70) | 8 | 19 | 14 |
| Raw signals | 3 | 7 | 0 |
| Rule-ignored | 1 | 2 | 0 |
| **Eligible entries** | **2** | **5** | **0** |

Gate requirement (spec §6): **≥80 eligible entries in each development year**. Realized: 2 / 5 / 0 — short by roughly 35×. Even the raw signal rate (10 signals in 737 sessions, all CE) implies ~17 trades across a five-year holdout against the 400-trade / ESS-350 requirement.

## Consequence (per the spec's own reconciliation rule)

> "Otherwise retire this formulation for this validation design. Do not loosen filters, lower thresholds or extend the holdout." — S1-CB2 §6

**S1-CB2 cannot lock.** The compression-plus-20-session-breakout formulation at ATR ratio ≤0.70 is retired for the 400-trade validation design. Verdict 2's READY authorized the evidence gates; the first gate has now decided. No development P&L will be computed for S1-CB2, and the Dec 14–30 calibration collection proceeds only as strategy-agnostic infrastructure (the spread allowance `h` serves any future candle-model spec).

## Evidence quality

- Coverage: 850 sessions fetched, 0 indeterminate development sessions; holiday handling verified against the bridge.
- Caveats that cannot change the outcome: derived closes (last-minute close vs official close) could flip borderline breakouts, not a 35× gap; three special Saturday sessions are unreachable via the bridge (237 lookback windows span one) — disclosed in the counts report; contract-level filtering was out of scope and can only reduce counts further.
- No threshold sensitivity was run: exploring looser compression values against development counts to rescue this formulation would be development tuning of a frozen rule and is prohibited by §6. Any redesigned rule is a new formulation requiring a new spec and verdict.

## What happens next

The Builder is asked for a Round 2 response: retire S1-CB2 and either (a) propose a new formulation designed feasibility-first (signal-rate budget stated before rule freeze; any threshold calibration from counts must be P&L-blind and disclosed), or (b) move to another hypothesis family (S3/S4/S5). The 2027+ holdout remains untouched; development data used so far is counts-only, which preserves prospective inference for a properly frozen successor.

No edge was claimed, and none is refuted about S1 in general — only this formulation at this threshold is infeasible for this validation design.
