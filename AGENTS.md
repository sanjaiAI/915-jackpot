# 915 Jackpot — agent operating instructions

Read [handover](docs/handover.md), [research plan](docs/research-plan.md), [implementation](docs/implementation-v0.1.md) and [experiment ledger](experiments/EXP-001.md) before changing code. The user wants research into long NIFTY/SENSEX CE/PE held at least overnight, with 50–100% premium targets before expiry. These are hypotheses, not expected or guaranteed returns.

- Use GitHub Issues #1–#8 as the backlog. Work on P0 first; record every experiment, commit, assumptions, data coverage, results and failures. Do not close an issue until its acceptance criteria are actually met.
- Check actual Actions status and logs. Do not equate successful code tests with profitable backtests. Do not fabricate market data, news, performance, or credentials. Label synthetic and real datasets separately.
- Research/paper only. No live orders, brokerage changes, spending, or publication of raw licensed data. Repo is public. Do not request tokens in issues or commit secrets; approved local environment/secret storage only. Use authorized feeds and respect data terms.
- Prefer reproducible Python scripts, versioned configs, deterministic indicators and tests; use LLMs for bounded news interpretation and research only. Preserve unsuccessful results as well as successful ones.
- Validate exact contract identity and timestamp availability. No look-ahead, post-entry news as entry inputs, rolling ATM contract switching, survivorship bias, or optimistic fills. Model expiry, lot changes, gap losses, costs and liquidity. Use locked chronological holdout and purged validation.
- Before reporting status, verify the current commit, issue state, CI and historical results. Report blockers, assumptions and unverified claims. Do not silently relax risk or success gates.

Immediate task: inspect EXP-001, record actual results/failure and investigate data coverage. Continue the sequence in docs/handover.md. Do not claim autonomous monitoring or live trading is active.
