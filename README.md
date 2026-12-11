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

## Proposed repository layout
```
docs/          research, hypotheses and architecture
configs/       versioned experiment settings
src/           data, features, pricing, strategies and backtest code
tests/         deterministic unit and integration tests
experiments/   experiment manifests and reproducible summaries
reports/       aggregate results and limitations
```

GitHub Issues track work; link each experiment to its issue, configuration, data version and commit. Store licensed/raw market data and credentials outside Git. Never commit API keys, access tokens, personal data or restricted vendor data.

## Research guardrails
Track exact exchange, underlying, expiry, strike and option type across sessions. Use only data available at decision time; account for publication delays. Simulate executable bid/ask, gap fills, taxes, fees, slippage and ambiguous intrabar order. Use chronological splits with purging/embargo for overlapping positions, matched controls, and a locked holdout. Evaluate realized return, target hit rate, expectancy, drawdown and tail losses, not just win rate.

## Status
Initial research hypotheses only. No historical backtest, validated edge, live orders or deployment yet.

## Data/reference starting points
- [DhanHQ API](https://developer.dhanhq.co/)
- [Dhan Python SDK](https://github.com/dhan-oss/DhanHQ-py)
- [NSE](https://www.nseindia.com/)
- [BSE](https://www.bseindia.com/)
- [Fed calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
- [US CPI calendar](https://www.bls.gov/schedule/news_release/cpi.htm)

See the issue backlog for implementation and validation tasks.
