# Fee schedule freeze — Dhan, NSE NIFTY index options (S6-OD2 §4 gate 2)

**Status:** FROZEN for development computation. Any change requires a new freeze commit before P&L is recomputed; rates must never be edited after seeing results.
**Spec:** `docs/round2/S6-OD2-spec.md` at `91b944d507ee5dee3097ed093278d900c6458431`, §4 gate 2 and §5.
**Named broker:** Dhan (Raise Securities Pvt Ltd), retail individual tariff, online orders.
**Instrument scope:** NSE equity index options on NIFTY only. BSE/SENSEX, stock options, futures, currency and commodity schedules are out of scope.
**Coverage:** development window 2023-01-01–2025-12-31 and the prospective window from 2027-01-01 (rates in force at freeze date; re-freeze required if a Finance Act or exchange circular changes any rate before confirmatory collection ends).
**Frozen:** 2026-12-12. Ambiguities are resolved conservatively (higher cost) and flagged in §7.

## 1. Charge-by-charge schedule

All percentage rates for options are on **premium turnover** (fill price × quantity) unless stated otherwise. "Per side" means the charge applies independently to the buy order and to the sell order.

| # | Charge | Rate | Basis | Side | Effective period | Source |
|---|---|---|---|---|---|---|
| 1 | Brokerage (Dhan) | **₹20 per executed order**, flat | per order | buy and sell (₹40 round trip) | entire coverage; no dated change found (A1) | Dhan tariff sheet + pricing page [S1][S2] |
| 2 | Brokerage on expired / exercised / assigned options (Dhan) | **₹20 per contract event** | per contract | holder on expiry/exercise/assignment | entire coverage | Dhan tariff sheet [S1] |
| 3 | Exchange transaction charge (NSE) | see §2 regimes | premium turnover | per side | date-effective, §2 | NSE circulars [S3][S4][S5] |
| 4 | NSE IPFT contribution | see §2 regimes | premium turnover | per side | date-effective, §2 | NSE circulars [S3][S4] |
| 5 | STT — sale of option | see §2 regimes | sell premium turnover | sell only | date-effective, §2 | Finance Acts via NSE FATAX circulars [S6][S7] |
| 6 | STT — option exercised (ITM) | **0.125%** to 2026-03-31; **0.15%** from 2026-04-01 | intrinsic (settlement) value | buyer (holder) | as stated | NSE/FATAX/73524 [S6] |
| 7 | SEBI turnover fee | **₹10 per crore = 0.0001%** | premium turnover | per side | entire coverage (in force since 2019-04-01; no change found) | SEBI fee notification via NSE/FA/40632 [S8] |
| 8 | Stamp duty | **0.003%** (₹300 per crore) | buy premium turnover | buy only | entire coverage (uniform national rate since 2020-07-01; no change found) | Indian Stamp Act Schedule I as amended 2020 [S9] |
| 9 | GST | **18%** | brokerage + exchange txn + IPFT + SEBI fee (per side) | per side | entire coverage | GST on stock-broking services [S10] |
| 10 | Clearing charges (separate client line) | **₹0** | — | — | entire coverage | A3 |
| 11 | DP charges | **₹0** for F&O (DP debit charges apply to delivery equity only) | — | — | entire coverage | Dhan tariff sheet [S1] |

GST is **not** charged on STT or stamp duty.

Excluded from per-trade P&L, with reasons: account opening/AMC (₹0 for individuals at Dhan; account-level, not per-trade), platform/API fees (₹0), margin interest (long options are fully premium-paid; no margin funding), auto square-off (₹20 + GST) and call-&-trade (₹50 + GST) — non-strategy broker events; if either occurs live it is an operational exception, not a modeled fill. Physical-delivery brokerage (0.1% of contract value) does not apply: NIFTY index options are cash-settled.

## 2. Date-effective regimes (STT + exchange/IPFT)

Rate changes in 2023–2026 cluster on four boundaries. The engine must select rates by **trade date** (each leg by its own execution date).

| Regime | Trade dates | STT sell | NSE txn charge | IPFT | Exchange+IPFT combined |
|---|---|---|---|---|---|
| R1 | 2023-01-01 – 2023-03-31 | 0.05% | 0.053% (₹5,300/cr) | ₹0.01/cr | 0.0530001% |
| R2 | 2023-04-01 – 2024-09-30 | 0.0625% | 0.05% (₹5,000/cr) | ₹50/cr (0.0005%) | **0.0505%** (A2) |
| R3 | 2024-10-01 – 2026-03-31 | 0.10% | 0.03503% (₹3,503/cr) to 2026-02-28; ₹3,552.99/cr from 2026-03-01 | ₹50/cr to 2026-02-28; ₹0.01/cr from 2026-03-01 | **0.03553%** (₹3,553/cr; total unchanged across the 2026-03-01 split change) |
| R4 | from 2026-04-01 | 0.15% | ₹3,552.99/cr | ₹0.01/cr | **0.03553%** |

Change provenance:

- **2023-04-01:** Budget 2023 raised options STT 0.05% → 0.0625% (NSE/FATAX/56235, cited in [S11]). NSE circular NSE/FA/56129 (2023-03-24) cut the options transaction charge by ₹300/cr (₹5,300 → ₹5,000) and raised IPFT from ₹0.01/cr to ₹50/cr [S3][S4].
- **2024-10-01:** Finance (No. 2) Act 2024 raised options STT 0.0625% → 0.10% (NSE/FATAX/63809) [S6][S7]. SEBI "true to label" circular SEBI/HO/MRD/TPD-1/P/CIR/2024/92 (2024-07-01) ended volume-slab exchange pricing; NSE set a uniform flat options charge of ₹35.03 per lakh of premium (₹3,503/cr) per side (NSE circular dated 2024-09-27; cited as NSE/FA/64232 in [S7] and as NSE/FA/64323 in [S4] — number discrepancy flagged, rate identical in both) [S4][S5][S7].
- **2026-03-01:** NSE/FA/73061 rolled IPFT back to ₹0.01/cr and raised the transaction charge by the same amount; combined outflow unchanged at ₹3,553/cr [S4].
- **2026-04-01:** Finance Act 2026 raised options STT 0.10% → 0.15% and exercise STT 0.125% → 0.15% (NSE/FATAX/73524, 2026-03-31) [S6].

Before 2024-10-01, exchange charges were volume-slabbed at member level, so the client-facing pass-through varied by broker. The frozen R1/R2 exchange figures are the NSE headline member outflows (transaction charge + IPFT), which are at or above the documented large-broker client pass-through of the period (0.0495% + ₹50/cr IPFT = 0.05% combined in R2) — see A2.

## 3. Application rules (engine contract)

1. **Per-order computation.** Charges are computed separately for the entry (buy) order and the exit (sell) order, each on its own premium turnover = modeled fill price × quantity (`f_e·q` for entry, `f_x·q` for exit, fills as defined in spec §3). One modeled order per side; brokerage is charged once per side.
2. **Entry charges** (for the `R` denominator, spec §5) = buy-side brokerage + exchange + IPFT + SEBI + stamp duty + GST on the buy-side taxable lines.
3. **Exit charges** = sell-side brokerage + exchange + IPFT + SEBI + STT + GST on the sell-side taxable lines.
4. **Net P&L** = `q·(f_x − f_e) − entry_charges − exit_charges`. `R = net P&L / (f_e·q + entry_charges)`.
5. **Rate selection by leg date.** Entry leg uses the regime of the entry date; exit leg uses the regime of the exit date (a trade spanning 2024-09-30/2024-10-01 therefore mixes regimes).
6. **Expiry/exercise exception costing.** S6-OD2 exits next morning with 7–14 DTE, so expiry is reached only on the unresolved path. If an unresolved long option expires: charge Dhan expiry/exercise brokerage ₹20 (+ GST); if exercised ITM, additionally charge exercise STT at the §1 row-6 rate on intrinsic value (settlement price × q). Expired-worthless OTM: brokerage ₹20 (+ GST) only. These amounts enter the conservative zero-recovery accounting of spec §6 in addition to entry charges already booked.
7. **Stresses (spec §5) do not change booked charges.** Stress 1 reprices fills (two ticks/side); charges are recomputed on the stressed fills with the same schedule (brokerage unchanged; turnover-based lines follow the stressed turnover). Stress 2 leaves all booked charges unchanged and deducts `IS` a second time. *(Stress-1 charge recomputation is the conservative reading of "keep base trade identities, trigger times, reference prices, quantities and return denominators fixed" — denominators stay at base values per spec; only the P&L numerator's fill prices and their turnover-based charges move.)*

## 4. Rounding freeze

Contract-note practice rounds STT (and, on many notes, stamp duty) to the nearest rupee and other lines to the nearest paisa, typically aggregated per contract note [S12]. The frozen engine rule is per-order and conservative (rounds up):

- STT (sell and exercise) and stamp duty: round **up** to the nearest ₹1 per order.
- Brokerage: exact ₹20.00 (no rounding).
- Exchange, IPFT, SEBI: round **up** to the nearest ₹0.01 per order.
- GST: 18% × (rounded brokerage + rounded exchange + rounded IPFT + rounded SEBI) for that side, rounded **up** to the nearest ₹0.01.
- Side total = sum of rounded lines. No further rounding; trade totals are exact sums of side totals.

Per-order round-up overstates STT/stamp by < ₹1 per order versus daily-aggregate nearest-rupee practice; the bias is one-directional (higher cost) and uniform across trades.

## 5. Worked examples (buy and sell at ₹100 premium, 1 lot, flat trade)

Flat ₹100 → ₹100 isolates charges (gross P&L ₹0). Lot sizes are the NIFTY lot in force for the example date (lot history is a separate §4 gate-3 artifact; shown here only to size the example): 50 until Apr-2024 series, 25 from May-2024 series (NSE/FAOP/61372), 75 for new contracts from 2024-11-20 (NSE/FAOP/64625), 65 for Jan-2026 series onward (NSE/FAOP/70616) [S13].

**Main example — R4 (prospective-era rates), 1 lot = 65, buy ₹100, sell ₹100:**

| Line | Buy side | Sell side |
|---|---|---|
| Premium turnover | ₹6,500.00 | ₹6,500.00 |
| Brokerage | ₹20.00 | ₹20.00 |
| Exchange txn (₹3,552.99/cr) | ₹2.31 | ₹2.31 |
| IPFT (₹0.01/cr) | ₹0.01 | ₹0.01 |
| SEBI (₹10/cr) | ₹0.01 | ₹0.01 |
| Stamp duty 0.003% (ceil ₹1) | ₹1.00 | — |
| STT 0.15% (ceil ₹1) | — | ₹10.00 |
| GST 18% (ceil paisa) | ₹4.02 | ₹4.02 |
| **Side total** | **₹27.35** | **₹36.35** |

Round-trip charges **₹63.70**; breakeven premium move **0.98 points** (₹63.70 / 65). Entry charges (R denominator add-on) = ₹27.35.

**Same flat trade under each regime:**

| Example | Regime | Lot | Entry charges | Exit charges | Round trip | Breakeven (pts) |
|---|---|---|---|---|---|---|
| 2023-02 (R1) | STT 0.05%, exch 0.053% | 50 | ₹27.76 | ₹29.76 | ₹57.52 | 1.15 |
| 2024-06 (R2) | STT 0.0625%, exch 0.0505% | 25 | ₹26.12 | ₹27.12 | ₹53.24 | 2.13 |
| 2025-06 (R3) | STT 0.10%, exch 0.03553% | 75 | ₹27.77 | ₹34.77 | ₹62.54 | 0.83 |
| 2026-04+ (R4) | STT 0.15%, exch 0.03553% | 65 | ₹27.35 | ₹36.35 | ₹63.70 | 0.98 |

Brokerage + its GST (₹47.20) dominates every regime; the Oct-2024 exchange cut roughly offset the STT hike, and the Apr-2026 STT hike lands in full.

## 6. Machine-readable schedule

```json
{
  "freeze_id": "dhan-nse-nifty-options-20261212",
  "broker": "Dhan (Raise Securities Pvt Ltd)",
  "exchange": "NSE",
  "instrument": "NIFTY index options",
  "currency": "INR",
  "brokerage_per_order": 20.0,
  "brokerage_on_expiry_exercise_assignment": 20.0,
  "sebi_fee_pct": 0.0001,
  "stamp_duty_buy_pct": 0.003,
  "gst_pct": 18.0,
  "gst_base": ["brokerage", "exchange_txn", "ipft", "sebi_fee"],
  "clearing_charges_separate": 0.0,
  "dp_charges_fo": 0.0,
  "stt_exercise": [
    {"from": "2023-01-01", "to": "2026-03-31", "rate_pct": 0.125, "basis": "intrinsic_value", "side": "buyer"},
    {"from": "2026-04-01", "to": null, "rate_pct": 0.15, "basis": "intrinsic_value", "side": "buyer"}
  ],
  "regimes": [
    {"id": "R1", "from": "2023-01-01", "to": "2023-03-31",
     "stt_sell_pct": 0.05, "exchange_txn_pct": 0.053, "ipft_pct": 0.0000001},
    {"id": "R2", "from": "2023-04-01", "to": "2024-09-30",
     "stt_sell_pct": 0.0625, "exchange_txn_pct": 0.05, "ipft_pct": 0.0005},
    {"id": "R3", "from": "2024-10-01", "to": "2026-02-28",
     "stt_sell_pct": 0.10, "exchange_txn_pct": 0.03503, "ipft_pct": 0.0005},
    {"id": "R3b", "from": "2026-03-01", "to": "2026-03-31",
     "stt_sell_pct": 0.10, "exchange_txn_pct": 0.0355299, "ipft_pct": 0.0000001},
    {"id": "R4", "from": "2026-04-01", "to": null,
     "stt_sell_pct": 0.15, "exchange_txn_pct": 0.0355299, "ipft_pct": 0.0000001}
  ],
  "rounding": {
    "per_order": true,
    "stt": "ceil_rupee",
    "stamp_duty": "ceil_rupee",
    "exchange_txn": "ceil_paisa",
    "ipft": "ceil_paisa",
    "sebi_fee": "ceil_paisa",
    "gst": "ceil_paisa_on_rounded_base",
    "brokerage": "exact"
  },
  "application": {
    "turnover_basis": "modeled_fill_price_x_quantity",
    "rate_selection": "by_leg_execution_date",
    "entry_charges": "buy brokerage+exchange+ipft+sebi+stamp+gst",
    "exit_charges": "sell brokerage+exchange+ipft+sebi+stt+gst"
  }
}
```

## 7. Ambiguities and conservative resolutions

- **A1 — Dhan brokerage history.** Current Dhan pricing (₹20 flat F&O) is verified against the live pricing page and tariff sheet as of Dec 2026 [S1][S2]; no dated 2023–2025 Dhan tariff archive was retrieved. Frozen: ₹20 across all regimes. Any historical Dhan promo below ₹20 would make the freeze conservative; a historical rate above ₹20 is not evidenced anywhere. Re-freeze trigger: a dated Dhan tariff showing a different F&O rate in 2023–2025.
- **A2 — Pre-Oct-2024 exchange pass-through.** Slab-era client pass-through varied by broker; Dhan's own 2023–24 pass-through is not evidenced by a dated Dhan contract note. Frozen at NSE headline member outflow (R2 combined 0.0505%), above the documented large-broker client total (0.05%). Re-freeze trigger: a dated Dhan contract note or tariff showing its actual 2023–24 exchange line.
- **A3 — Clearing charges.** Dhan's tariff names "Clearing Charges — levied by the Clearing Member" without a rate [S1]. No separate retail clearing line was found in Dhan's published charge stack or peer tariffs (peer tariff lists ₹0); clearing-corporation costs at member level are recovered through the exchange charge structure. Frozen: ₹0 separate line. Re-freeze trigger: a Dhan contract note showing a clearing line for NIFTY options.
- **A4 — Rounding practice.** Sources conflict on stamp duty (nearest rupee vs nearest paisa) and aggregation level (per note vs per order) [S12]. Frozen: per-order round-up (rupee for STT/stamp, paisa otherwise) — uniformly ≥ contract-note practice.
- **A5 — NSE circular number for the Oct-2024 flat charge.** Cited as NSE/FA/64232 (2024-09-27) in [S7] and NSE/FA/64323 in NSE's own later circular [S4]. Rate (₹3,503/cr) is identical in both and confirmed by the R3 outflow table in [S4]; the freeze relies on the rate, not the number.
- **A6 — Prospective rates.** R4 rates are those in force at freeze (post Finance Act 2026). STT/exchange rates for 2027+ may change by future Finance Acts/circulars. The confirmatory analysis must use rates actually in force on each trade date; any post-freeze change requires a dated addendum freeze before confirmatory P&L is computed — never a retroactive edit.

## 8. Sources

- [S1] Dhan account-opening form incl. tariff sheet (Raise Securities): https://dhan.co/download-centre-pdf/account-opening-form.pdf
- [S2] Dhan homepage pricing FAQ (₹20 options): https://dhan.co:443/ — corroborated against dhan.co/pricing by independent checks dated 2026-11-05 and 2026-12-11: https://dalalscope.com/brokers/dhan/ ; https://www.indfolio.com/calculators/dhan-brokerage-calculator
- [S3] NSE press release 2023-03-24 (NSE/FA/56129: txn −₹300/cr options, IPFT ₹0.01→₹50/cr): https://nsearchives.nseindia.com/web/sites/default/files/inline-files/PR%20NSE%20rolls%20back%20increase%20in%20transaction%20charges.pdf
- [S4] NSE/FA/73061 (2026-02-27; R3 outflow table ₹3,503+₹50=₹3,553/cr; 2026-03-01 split change): https://archives.nseindia.com/content/circulars/FA73061.pdf
- [S5] Oct-2024 flat-rate revision reporting (₹35.03/lakh options): https://legal.economictimes.indiatimes.com/news/regulators/nse-bse-revise-transaction-charges-effective-from-oct-1/113748265?utm_source=tagListing&utm_medium=tagListing
- [S6] STT rate history with FATAX references (63809, 73524): https://onetradejournal.com/glossary/securities-transaction-tax-stt
- [S7] Trading-charges changelog (true-to-label, flat rates, pass-through history): https://onetradejournal.com/brokers/charges-changelog
- [S8] SEBI fee notification (₹10/cr equity derivatives) via NSE/FA/40632: https://nsearchives.nseindia.com/content/circulars/FA40632.pdf
- [S9] Stamp duty uniform rates since 2020-07-01 (options 0.003% buy): https://gale.in/stamp-duty-on-shares/ ; https://algostok.com/guides/market-basics/trading-charges-india
- [S10] GST 18% base (brokerage + exchange + SEBI/IPFT; not STT/stamp): https://onetradejournal.com/tools/gst-on-brokerage-calculator
- [S11] Apr-2023 STT/txn revision (STT 0.05%→0.0625%; txn 0.053%→0.05%): https://zerodha.com/marketintel/bulletin/347967/revision-in-transaction-charges-and-stt-from-1st-april-2023
- [S12] Rounding practice (STT/stamp nearest rupee; others 2 decimals): https://www.t7trade.com/pricing/ ; https://pcjholdings.in/blog-brokerage-charges-explained
- [S13] NIFTY lot-size history (FAOP/61372, 64625, 70616): https://ezyoptions.com/education/lot-size ; https://www.monetyra.com/trading-strategies/futures-and-options-trading/nifty-lot-size-current-nse-units-margin-and-rules

*Research note: secondary sources [S2][S5][S6][S7][S9][S10][S12][S13] were used only where they cite or restate primary circulars/tariffs; every frozen rate traces to a primary circular, tariff, or statute named above. No live orders were placed and no account was accessed.*
