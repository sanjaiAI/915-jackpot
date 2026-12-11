# 915 Jackpot — Overnight Directional Alpha

Research project for long NIFTY 50 and SENSEX index options (CE/PE), held for at least one overnight session and exited before expiry. The name and 50–100% premium-return targets are aspirations, not performance claims.

## Scope
- Buy-only index options; futures are analytical inputs, not traded in the initial scope.
- Study 1, 2, 3 and 5 trading-day horizons; 5–21 calendar days to expiry at entry.
- Compare ATM, slightly ITM and OTM strikes; absolute delta 0.30–0.60 as an experimental range.
- Test +50% and +100% targets separately, and stops of 20%, 25%, 30%, 40%; actual overnight losses can exceed stops and reach the full premium plus costs.
- Research and paper trading only; no live order execution or credentials in Git.

## Research tracks
1. Historical opportunity discovery and matched unsuccessful examples.
2. Volatility compression breakout (S1), trend pullback continuation (S2), confirmed reversal (S3), pre-close global gap prediction (S4), macro event surprise (S5).
3. Option fair-value and liquidity assessment, including IV surface, Greeks, estimated target movement and scenario pricing.
4. Point-in-time global market and news intelligence.
5. Walk-forward backtesting, stress testing, and paper trading.

## Repository layout
```
docs/          research, hypotheses and architecture
jackpot/       implemented data, features, strategies and backtest code
tests/         deterministic unit and integration tests
experiments/   experiment manifests and reproducible summaries
AGENTS.md      agent operating instructions
```

GitHub Issues track work; link each experiment to its issue, configuration, data version and commit. Store licensed/raw market data and credentials outside Git. Never commit API keys, access tokens, personal data or restricted vendor data.

## Research guardrails
Track exact exchange, underlying, expiry, strike and option type across sessions. Use only data available at decision time; account for publication delays. Simulate executable bid/ask, gap fills, taxes, fees, slippage and ambiguous intrabar order. Use chronological splits with purging/embargo for overlapping positions, matched controls, and a locked holdout. Evaluate realized return, target hit rate, expectancy, drawdown and tail losses, not just win rate.

## Handover to Dot
Start with [AGENTS.md](AGENTS.md), [handover notes](docs/handover.md), and [EXP-001 experiment ledger](experiments/EXP-001.md). These contain the current evidence, limitations, priorities, and continuation instructions.

## Status
V0.1 research code is implemented. Eight deterministic unit tests passed and the first real NSE archive audit validated 1,478 NIFTY option contract-session records on 2026-11-27. The initial 65-session NIFTY experiment (July–September 2026, EXP-001) completed successfully on GitHub Actions: 65 validated sessions, 58,230 contract/session bars, with negative strategy results overall (S2 negative in both splits; the one positive development cell, S1-50, reversed in holdout; S3 zero trades). See [EXP-001](experiments/EXP-001.md) for the full recorded outcome. No validated edge, live orders or deployment.

- [Implementation and commands](docs/implementation-v0.1.md)
- [NSE sample audit](https://github.com/sanjaiAI/915-jackpot/actions/runs/48801360352)
- [Unit tests](https://github.com/sanjaiAI/915-jackpot/actions/runs/48801360108)
- [Initial multi-session experiment](https://github.com/sanjaiAI/915-jackpot/actions/runs/48801530548)
- [Manual historical workflow](https://github.com/sanjaiAI/915-jackpot/actions/workflows/historical-research.yml)

The EOD baseline does not implement intraday entries, fair-value/IV filters, or point-in-time global/news features. Raw data is not published. Use official exchange session calendars and authorized data sources.

## Data/reference starting points
- [DhanHQ API](https://developer.dhanhq.co/)
- [Dhan Python SDK](https://github.com/dhan-oss/DhanHQ-py)
- [NSE](https://www.nseindia.com/)
- [BSE](https://www.bseindia.com/)
- [Fed calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
- [US CPI calendar](https://www.bls.gov/schedule/news_release/cpi.htm)

See the issue backlog for implementation and validation tasks.
