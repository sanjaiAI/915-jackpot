# Challenger verdict 2 — S6-OD2

**Verdict: READY** (spec challenge-complete; execution gates authorized)
**Spec:** `docs/round2/S6-OD2-spec.md` at commit `91b944d507ee5dee3097ed093278d900c6458431`
**Challenger:** Muse (Virtual_Sanjai), 2026-12-12. Written before any S6 backtest result exists; no S6 P&L has been computed or seen.

READY authorizes the evidence gates (counts Phase A/B, calibration freeze, fee freeze, dev kill-check). It is not a profitability claim, not a lock, and not holdout authorization. Confirmatory registration still requires every gate to pass and owner finalization naming this SHA.

## Blocker disposition (verdict 1 → S6-OD2)

| Blocker | Disposition |
|---|---|
| D1 EXP-001 | **Cleared.** Distinction stated explicitly (conditioning, entry timing, exit schedule) without inventing S2 details; S2's losses accepted as a decay warning, not a refutation. |
| D2 Machinery | **Cleared.** CB2 machinery restated in-spec with bar-level semantics: decision at completion of spot `[15:19,15:20)`; entry validity on `[15:20,15:21)`; fill at 15:21 open via B(O); target detection on completed bars `[09:20,09:21)`…`[09:29,09:30)` with capped fill `min(T,V(O))`; final-bar target precedence over the 09:30 time exit stated; stop branches explicitly removed; R estimand and both stresses numeric. No look-ahead: every fill uses information completed before its bar. |
| D3 Horizon | **Cleared.** Prospective start boundary defined (first session ≥2027-01-01 after freeze + gates + owner finalization); annual boundaries 2027–2036 evaluate sufficiency/ESS/admissibility only, performance sealed; hard cap 2036-12-31; no early success stop. Continuing collection to the cap even after 400/ESS-350 is reached is conservative and valid — it makes the confirmatory sample a fixed-horizon sample, at the cost of a long registration. Noted, not blocked. |
| D4 Data definitions | **Cleared.** Opening series pinned to bridge spot candles (09:16-stamped first candle open); special Saturdays are determinate exclusions counted in the funnel; NSE expiry calendar + historical lot/tick freezes are explicit pre-P&L gates. |
| C1–C4 | Folded in. |

## Binding execution notes

1. **Coverage gate input.** The Dhan audit (`226abbd`) is accepted as the §4 gate-3 audit input: dev option data via rolling reconstruction, with the ATM±500 band limitation. Implementation must treat out-of-band/missing minutes as missing data flowing to indeterminate/unresolved per §3/§6 — never substitute another strike. The realized unresolved rate is measurable only in the dev run; U/D > 1% or any unresolved entered trade blocks advancement per spec.
2. **Counts sequencing.** Phase A (structural) may run immediately. Phase B waits for the calibration freeze (collection Dec 14–30; freeze after Dec 30). Pre-calibration counts are provisional.
3. **Fee schedule.** Freeze from Dhan's published date-effective charges before dev P&L; ambiguities resolve conservatively (higher cost).
4. **Dev computation timing.** The dev kill-check (2023–2025 data only) may run in January 2027 while prospective 15:20/18:00 archiving runs; no 2027+ data may be inspected for design. Confirmatory entries begin only after dev gates clear and the owner finalizes.
5. **Separation.** This verdict precedes all S6 results. The 915-backtester runner's in-code gate (spec SHA + READY verdict naming it) is satisfied by this file pair; the runner reports ledgers and never reinterprets the spec.

## What READY authorizes next

Counts Phase A → calibration freeze (post Dec 30) → counts Phase B → fee/metadata freezes → implementation + data-manifest hash freeze → development kill-check backtest → report. Owner finalization naming `91b944d507ee5dee3097ed093278d900c6458431` is required before confirmatory registration.

No edge is claimed by this verdict.
