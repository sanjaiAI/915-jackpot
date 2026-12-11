# Implementation v0.1 — research only

## Run
Python 3.11+, standard library only. Prepare a text file containing one ISO date per actual official exchange trading session (no weekends/holidays guessed). Keep data outside Git.

    python -m unittest discover -s tests -v
    python -m jackpot collect-nse data/sessions.txt data/raw/nse
    python -m jackpot normalize NSE data/raw/nse data/nifty.csv
    python -m jackpot research data/nifty.csv data/sessions.txt reports/local/nifty --split 2026-07-01

For SENSEX obtain BSE derivatives UDiFF bhavcopies through the official BSE reports archive and use normalize BSE. Run separately with its verified session calendar. Input schema: session, exchange, symbol, expiry, strike, side, open, high, low, close, volume, oi, spot, lot, source. Data must include full historical chains; do not combine incompatible vendors or duplicate keys.

Dhan rolling request capture (user-supplied request JSON following Dhan docs, local DHAN_ACCESS_TOKEN environment variable):

    python -m jackpot dhan-raw data/dhan-request.json data/raw/dhan-response.json

Do not join rolling ATM labels across days. An audited mapping from actual strike and historical expiry schedule is required before using those records. No credentials or raw market data committed.

## Method and limitations
- EOD close decision with next session open entry; not an intraday pre-close or 9:15 entry signal. A trade cannot exit until a subsequent session. Daily high/low does not prove an executable fill; modeled stop-first if both crossed, gap exits use opening price.
- Contract identity is exchange + index + expiry + strike + side. Missing bars censored, not forward filled; one concurrent position across indices within a run. Entry 5–21 calendar DTE, within 1.2% of spot, minimum 10 volume and 5 premium points. One lot; assumed round-trip fee 1% premium and 1% slippage each side; not actual statutory cost or bid/ask. Full premium budget 1% of equity, configurable.
- Discovery includes all eligible entries (including failures) at 1/2/3/5 holding sessions; excludes incomplete horizons, reports censor counts. Target flags are whole-bar reachable proxy, not executed profit.
- S1/S2/S3 are intentionally simple price-only hypotheses. S4/S5, real IV/Greeks, futures/global/news, breadth, pricing and intraday features not implemented. Need point-in-time market data; no artificial news/IV. No option pricing model or validated fair-value filter yet.
- Chronological development/holdout split without shared trades, separate warmup; holdout is not a walk-forward optimizer or statistically independent sample. Candidate selection and threshold fixed in code. Do not tune on holdout; future work includes purge/embargo, fee schedule, tail risk, benchmarks, confidence intervals, regime analysis and matched controls.
- Data provenance: exchange files, manifest SHA256 for downloaded NSE ZIPs; verify license and access rights before collection. Data not redistributed. Actual file format and coverage need validation on real samples.
- No live orders. No historical returns claimed until real data is available and replayed.

Sources: https://www.nseindia.com/all-reports-derivatives ; https://www.bseindia.com/ ; https://dhan.co/support/platforms/dhanhq-api/do-dhan-provides-expired-options-data-via-the-api-s/ .
