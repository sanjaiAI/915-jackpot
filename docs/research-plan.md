# Overnight Directional Alpha — research plan v0.1

Date: 2026-12-11. Status: unvalidated hypotheses; no observed trading performance.

## Research question
Under what point-in-time conditions can a long NIFTY or SENSEX CE/PE reach a 50% or 100% premium gain after at least one overnight session, before expiry, with positive realized net expectancy? Compare early intraday target hits separately; do not silently include them as overnight successes.

## Feature inventory
- Technical: EMA 9/20/50/200, RSI, MACD, ADX, ATR, VWAP, anchored VWAP, Bollinger bandwidth, Keltner channel.
- Patterns: bull/bear flags, ascending/descending/symmetrical triangles, double bottom/top, head-and-shoulders and inverse, inside bar, NR4/NR7, engulfing, failed breakout, liquidity sweep.
- Derivatives: IV, IV percentile/rank, realized volatility, IV term structure/skew, delta/gamma/theta/vega, PCR, OI changes, futures price/OI and basis, bid/ask spread and volume.
- Global: GIFT NIFTY, S&P 500, Nasdaq 100, Dow, VIX, DXY, US 10-year yield, Brent, USD/INR, Nikkei, Hang Seng, DAX and relevant futures where available.
- Domestic: FII/DII cash flows, FII index futures positions, advance-decline, percentage above EMA20, sector rotation, heavyweight contribution.
- Events: RBI/Fed, inflation/GDP/employment, geopolitical/trade events, index constituent earnings, expiry/weekends/holidays.

Use exact point-in-time availability, not reporting date alone. Define each feature mathematically, and compare with simple baselines and ablation. News interpretation is a hypothesis, not proof of direction.

## Five candidate setups
| ID | Hypothesis | Candidate inputs |
|---|---|---|
| S1 | Volatility compression breakout | bandwidth/ATR/inside bar, IV, confirmed direction |
| S2 | Trend continuation after pullback | EMA and structure, ADX, breadth |
| S3 | Confirmed reversal | failed breakout, RSI and breadth divergence |
| S4 | Next opening gap prediction | pre-entry global futures, domestic breadth, FX and oil |
| S5 | Event surprise | timestamped expectations, actual release, reaction and IV |

Prioritize S1/S2/S4 for research, not live trading. Evaluate S5 separately around scheduled releases.

## Initial experiment grid
- Long CE and PE separately; ATM, ITM, OTM; absolute delta 0.30–0.60.
- DTE at entry: 5–21 calendar days. Study 7–14 as a narrower hypothesis.
- Holding: 1/2/3/5 trading days, including at least one overnight; force exit before expiry.
- Targets: +50%, +100% separately; exploratory +75%, +150%.
- Stops: 20/25/30/40%, filled at next executable price, including gaps.
- Compare fixed time exits, target exits, and partial exits only if feasible with lot size.
- Entry windows: compare pre-close and earlier signals; use historical exchange calendars and session times.

## Valuation
Estimate scenario prices under underlying moves, elapsed time and IV changes; compare model values to executable ask/bid. Low premium does not mean undervalued. Expected movement approximation: underlying × annualized IV × sqrt(calendar days / 365). This is not a price guarantee or a target probability. Estimate conditional target probability empirically with out-of-sample calibration.

## Data and evaluation
Use exact exchange/underlying/expiry/strike/type identity. Verify Dhan rolling data coverage and whether contract continuity can be reconstructed; do not assume it. Obtain separate global and news data with lawful usage rights.
Enumerate all eligible entry candidates, including failures. Record target hit, time to hit, MFE/MAE, gap and realized fill outcomes. Match controls by date/regime/delta/DTE where feasible. Never use post-entry events in entry features.
Use 3–5 years where available; chronological train/validation/locked test, purging/embargo for overlapping horizons, multiple-testing control, grouped uncertainty intervals. Model brokerage, STT, fees, tax, slippage, missing data, lot sizes, and ambiguous same-bar stops/targets conservatively.
Report hit rate separately from net win rate, profit factor, expectancy, drawdown, tail loss, coverage, calibration and benchmark performance. Proposed research gates: positive net expectancy, profit factor >1.5, preferably 300+ independent holdout trades, stability across regimes, and 60 trading days of paper trading. These are not results and may need revision before preregistration.

## Architecture
Data ingestion -> timestamped feature store -> opportunity discovery -> strategy experiments -> option valuation -> deterministic risk checker -> paper execution -> performance reports. Use scripts for calculations and LLMs only for bounded qualitative news analysis; retain source timestamps and reasoning audit logs. No live order routing in this phase.

## Backlog
- #1 data feasibility; #2 opportunity discovery; #3 features; #4 global/news; #5 valuation; #6 hypotheses; #7 backtest; #8 paper trading.

## Open risks
Full premium loss, gap-through stops, IV crush, correlated NIFTY/SENSEX positions, unreliable historical quotes, model overfitting, publication lags and licensing. No claim of a proven edge.
