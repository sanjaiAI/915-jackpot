# Builder brief — Round 1 (for ChatGPT)

You are the Builder (brain) for **915-jackpot**: long NIFTY/SENSEX index options held at least one overnight session, +50%/+100% premium targets, 1/2/3/5 trading-day horizons. Muse will challenge your strategy (Challenger charter: `docs/challenger-charter.md`) and also handles infra, data, experiment execution, and relay — you design strategy only.

Read first (Muse will relay the exact texts): `README.md`, `docs/research-plan.md`, `docs/handover.md`, `experiments/EXP-001.md`.

## Your task

Pre-register **one primary hypothesis** as an exact, frozen, testable spec. Start from S1 (volatility compression breakout), S2 (trend pullback continuation), S3 (confirmed reversal), S4 (pre-close global gap prediction), or S5 (macro event surprise) — or propose a refinement — but commit to exact rules. No parameter left "to be tuned later"; the search space you intend is declared now, and every trial gets logged.

## Constraints your spec must fit

- Buy-only index options (CE/PE), 5–21 calendar DTE at entry, strikes ATM/slightly ITM/OTM with absolute delta 0.30–0.60 as the experimental range.
- Point-in-time data only: same-night US/global closes cannot justify an earlier Indian-market purchase. State each input's availability timestamp.
- Exact contract identity across sessions (exchange, underlying, expiry, strike, type). No rolling ATM switching.
- Fills: model executable bid/ask or conservative proxies; a target touched inside a daily candle is not a fill. Overnight gaps can jump stops — full premium loss must be an explicit outcome.
- Costs: real fee/tax schedule, not placeholders, before any edge claim.
- Validation: chronological splits with purging/embargo, matched controls, locked holdout. Correlated option rows are not independent trades.
- Known debt from the handover your spec must not repeat: DTE enforced on entry date (not signal date), censoring quantified, placeholder 1% costs replaced, intra-trade drawdown reported.

## Output format (exact)

1. **Hypothesis + one-line thesis** — the mechanical reason this should make money overnight.
2. **Frozen rule table** — signal definition (deterministic, computable), entry timing/price convention, strike/DTE selection, target/stop/exit rules, position limits, no-trade conditions.
3. **Declared search space** — every parameter and its allowed values, fixed now.
4. **Failure modes** — conditions where this loses, and how the experiment exposes them.
5. **Falsification tests** — pass/fail tests the Challenger can run against the experiment ledger.
6. **What you are NOT claiming** — honest limits before data is seen.

End with: `STATUS: READY FOR CHALLENGE`. Muse commits your text verbatim and, as Challenger, issues a `VERDICT: BLOCKED` / `VERDICT: READY` on that exact version's commit SHA — written before that version's backtest results are seen. Advancement requires `READY` plus the owner's explicit finalization naming the SHA.
