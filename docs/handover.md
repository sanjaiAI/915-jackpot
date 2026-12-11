# Handover to Dot — 915 Jackpot

As of 2026-12-11 IST. Repository: https://github.com/sanjaiAI/915-jackpot (public). This is the source of truth for the ongoing research project; original chat context is not required.

## User goal
Find fairly priced NIFTY 50/SENSEX CE or PE long options that may gain 50–100% on premium over at least one overnight holding period, exited before expiry. Research 1/2/3/5 trading-day holds, 5–21 calendar DTE, near-ATM/ITM/OTM and 50/100% targets. Futures are inputs, not traded in v0.1. Focus on global markets and news as well as technical patterns and option valuation. No promise of returns. Full premium can be lost.

## Evidence and current implementation
| Component | Evidence | Status |
|---|---|---|
| NSE collector + normalized data | jackpot/data.py; https://github.com/sanjaiAI/915-jackpot/actions/runs/48801360352 | 2026-11-27: 1,478 real tradable NIFTY contract/session bars; one-session audit only |
| BSE/SENSEX | local UDiFF parser | Not validated on actual BSE data |
| Dhan | authenticated raw response collector | Not exercised; token/entitlement and fixed-expiry mapping required |
| Discovery | jackpot/research.py, discover() | +50/75/100/150% reachable-price labels across 1/2/3/5 sessions; no actual multi-day results verified yet |
| Strategies | S1 compression breakout, S2 trend/pullback, S3 momentum reversal | Simple EOD proxies only; S4 global gap and S5 macro event not implemented |
| Backtest | jackpot/research.py, simulate()/backtest()/metrics() | EOD close signal -> following open, later-session exit; one concurrent position, gap stop, conservative same-bar assumption, estimated fees |
| Tests | https://github.com/sanjaiAI/915-jackpot/actions/runs/48801360108 | Eight deterministic unit tests passed, synthetic fixtures |
| EXP-001 | https://github.com/sanjaiAI/915-jackpot/actions/runs/48801530548 | In progress at handover check; verify final status and logs |
| Global/news/IV | research plan; issues #4/#5 | No validated time-aligned dataset, pricing model or fair-value engine |
| Paper/live | issue #8 | Not started; live orders prohibited in research phase |

## Prioritized next steps
1. EXP-001: check workflow completion, job logs, missing sessions and split. Record actual aggregate counts, censor reasons, gross/net target distinctions and each development/holdout strategy result, or failure reason. Do not cherry-pick the holdout. If session dates fail, verify official calendars and fix collector/reporting rather than silently skipping days.
2. Data (#1): extend NIFTY to 3–5 years where lawful/available (older bhavcopy schema may require a separate adapter); validate BSE sample and SENSEX continuity; document Dhan access entitlement, rate limits, history, actual strike/expiry mapping. Record data version/hash, gaps, lot sizes, timezone, source/usage terms. Use raw data only in permitted local storage; GitHub logs/commits should contain aggregate metrics only.
3. Discovery (#2): separate target touch from executable exit and cost-adjusted profit, enumerate negative examples and compare matched date/regime/DTE/delta controls. Measure censor rates, overnight gap, MFE/MAE, 50/100% hit probability and clustered uncertainty. Avoid treating thousands of correlated option rows as independent observations.
4. Feature/valuation (#3/#5): implement deterministic indicators in the research plan, fair-price scenario model (delta/gamma/theta/vega, IV rank/skew/term structure), premium liquidity and estimated underlying move to target; validate against actual quotes. Add minute data before evaluating pre-close/9:15 entry windows.
5. Global/news (#4): build source registry and point-in-time availability schema for GIFT NIFTY, US/Asia/Europe, VIX, USD/INR, DXY, oil, yields, RBI/Fed and macro/news surprise. Store source, original publication and observed availability time, corrections, impact and confidence. Use as-of joins. Same-night US close cannot justify an earlier Indian-market purchase. No fabricated historical news.
6. Strategies (#6): pre-register S1/S2/S3 and S4/S5 after inputs are available, fixed baselines, ablation, regime and CE/PE analysis, fair-priced options and comparison with simple random or directional benchmarks. Keep development/validation separate from locked holdout; log all parameter trials.
7. Backtest (#7): improve simulator fidelity, validate the data/entry/exit logic, actual fee schedules, chronological purged/embargo splits, out-of-sample confidence intervals, risk sizing, realistic bid/ask, gap slippage, holidays and expiry exits. Stress test tail risk. Report realized and mark-to-market drawdown separately. No investment recommendation based on EOD proxy alone.
8. Paper (#8): only after robust positive net expectancy and approved acceptance criteria; suggested gates profit factor >1.5, preferably 300+ independent test trades, stable regime performance and 60 paper trading sessions. No live trading or claims of validated edge until evidence and explicit user review.

## Known technical debt / decisions to verify
- EOD simulator disallows all entry-day exits; this is an intentional strict overnight research variant, not a realistic intraday risk policy. Compare to allowing emergency same-day stops separately.
- Candidate DTE is evaluated on signal date, not entry date; enforce entry-date constraints. Missing/expiry bars are censored; quantify exposure and coverage rather than assuming zero loss. Audit all censoring branches, including capital-budget rejection order.
- Source daily open/high/low/close is not executable bid/ask. A target touched during a candle does not guarantee fill. Model assumes stop-first when both barriers crossed. 1% slippage per side and 1% fee on premium are placeholder costs, not actual tax schedule.
- Current risk simulation assumes one lot and globally one concurrent position within a run. It uses realized equity only; intra-trade drawdown is not captured.
- Research CLI requires full session coverage, one supplied calendar per run; current feature warmup is separate per split. True walk-forward, purge/embargo, benchmark and confidence intervals are pending. Need a stronger independent holdout beyond EXP-001.
- Raw source data is deliberately not retained in public Git. The NSE workflow temporarily downloads data and removes it at end. Confirm licensing and safe private persistence before scaling. Dhan raw response not normalized; BSE import adapter unverified.
- GitHub Actions historical workflow currently runs when its YAML changes and can be manually dispatched. Avoid unnecessary repeat downloads; switch to manual-only after audit if appropriate.
- User did not specify capital, fee settings, or exact thresholds; EXP-001 assumes hypothetical INR 1,000,000 capital and 1% premium budget. Do not treat these as the user's actual account size.
- All eight issues remain open; code existence does not satisfy the real-data/statistical acceptance criteria.

## Runbook
`python -m unittest discover -s tests -v`
`python -m jackpot --help`
See docs/implementation-v0.1.md for collectors and research CLI. Actions: https://github.com/sanjaiAI/915-jackpot/actions

## Reporting
Every subsequent experiment should have a committed ledger entry (data dates, source, hash/version, config, commit, run URL, metrics, limitations and conclusion). Update issue comments and README status. Provide links to verified evidence. Keep source code, research notes and reports in Git; keep licensed raw data and credentials outside it. Record negative findings rather than retrying until a positive result is found.
