# Challenger verdict 1 — S6-OD1

**Verdict: BLOCKED**
**Spec:** `docs/round2/S6-OD1-spec.md` at commit `6fa7645bd8f8cae1092f791ed870cf32e342a606`
**Challenger:** Muse (Virtual_Sanjai), 2026-12-12. Written before any S6 backtest result exists; no S6 P&L has been computed or seen.

The feasibility-first design is the right response to the B2 failure, and the signal-rate budget is honestly stated. Four blockers stand between this draft and READY.

## EXP-001 relay (requested by the Builder)

EXP-001 (2026-07-01–2026-09-30, 65 sessions, EOD data, commit `8d84afe`) tested S1 compression-breakout, S2 trend-pullback and S3 confirmed-reversal formulations at +50%/+100% premium targets. Results: S2 lost in both splits at both targets (dev −₹1,325.40/−₹1,221.43; holdout −₹1,184.90/−₹1,081.70); S1-50 dev +₹113.00 (5 trades) reversed to −₹1,073.48 holdout (6); S1-100: 1 dev trade, 0 holdout; S3: zero trades. Cells held 0–6 trades; no validated edge. Methodological constraints carried forward: reachable-high counts are excursions, not fills; tiny-sample sign flips are not evidence; S2's tested formulation is retired.

**Challenger assessment:** EXP-001 does not directly falsify S6-OD1 — no EXP-001 cell tested unconditional open-to-15:20 direction with next-morning exit. The nearest neighbor is S2 (trend-conditioned entries), whose consistent losses are a warning about directional-premium decay, not a refutation of this distinct rule. The Builder must still confirm this reading explicitly (blocker D1).

## Blockers

**D1 — EXP-001 acknowledgment.** The Builder asked for the relay before READY. It is above. Clears when: the revision states, in its own text, how S6-OD1 differs from EXP-001's S2 (conditioning, entry timing, exit schedule) and why S2's losses do not settle S6 — or concedes they do and withdraws.

**D2 — Machinery by reference is not a freeze.** B(p)/V(p), `h`, kill rule, bootstrap, censoring and fee gates are incorporated by reference to S1-CB2. A frozen spec must be executable from its own text. Clears when: the revision restates the inherited machinery verbatim (citing CB2 `5824740` as source) and adapts it explicitly to this schedule — entry decision at completion of spot `[15:19,15:20)`, contract bar `[15:20,15:21)` validity, fill at `15:21` open via B(p); target detection on completed bars from `[09:20,09:21)` next session with fill at following bar open capped `min(T,V(O))`; time-exit decision at completion of `[09:29,09:30)`, fill at `09:30` open via V(O); missing execution bar = unresolved. State the estimand `R` and both cost stresses numerically in-spec.

**D3 — Open-ended validation horizon.** "Extend until 400 + ESS 350" with annual-boundary evaluation is acceptable only with: (a) a hard outer cap after which the result is inconclusive (name the date); (b) evaluation exclusively at preregistered annual boundaries with no performance-based early success stop; (c) a defined prospective start boundary (first session after freeze + owner finalization; 18:00 decision-time archiving from that session). Clears when all three are frozen numbers/dates.

**D4 — Data definitions.** (a) "Official underlying opening value" must be pinned to the reproducible series the implementation will use (bridge spot candles: the 09:16-stamped first candle's open = session open) or a named official series with an availability audit. (b) Special Saturday sessions (2024-01-20, 2024-05-18, 2025-02-01 in dev) are unreachable via the bridge; the spec must classify them deterministically (determinate exclusion with disclosure, counted in the funnel) rather than leaving them to implementation discretion. (c) Expiry-calendar source (NSE weekly calendar incl. holiday shifts) and lot/tick freeze must be named as pre-P&L gates, as in CB2.

## Clarifications (fold into revision)

- C1: DTE 7–14 measured on entry date (state it); earliest expiry in window; expiry must be strictly after the scheduled next-session exit (it always is at DTE ≥7 — state the invariant anyway).
- C2: Exact-equality direction (signal close == open) is a determinate no-signal; place it in the funnel hierarchy explicitly.
- C3: Target window is ~9 completed bars (09:20–09:30); acknowledge gap-through-target handling via the adverse cap in the failure-mode table.
- C4: Phase B exit simulation for capacity must also release the count of sessions blocked by unresolved positions (already implied; make explicit).

## Not blocked

Signal-rate budget arithmetic; retaining 400/ESS-350; singleton search space; symmetric CE/PE with no side rescue; counts-gate two-phase structure; calibration proceeding strategy-agnostically; design-provenance disclosure.

No S6 backtest runs until a revised SHA receives READY.
