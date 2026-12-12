"""Synthetic tests for the S6-OD2 engine (jackpot/s6.py). No real data."""
import unittest
from datetime import date, timedelta

from jackpot.s6 import (Bar, EngineInputs, FeeComponent, FeeSchedule, LotTick,
                        lot_tick_for_expiry,
                        Session, build_expiry_list, build_report, censoring,
                        kill_rule, ledger_rows, phase_b_gate, run_engine,
                        select_expiry, select_strike, COUNTS_FIELDS)

ZERO_FEES = FeeSchedule(components=(), gst_pct=0.0)
EXPIRY = date(2025, 1, 16)  # Thursday, DTE 10 from 2025-01-06


def bar(m, o, h=None, l=None, c=None):
    c = o if c is None else c
    h = max(o, c) if h is None else h
    l = min(o, c) if l is None else l
    return Bar(minute=m, open=o, high=h, low=l, close=c)


def spot_day(open_px=25000.0, signal_close=25100.0):
    return {555: bar(555, open_px, c=open_px + 10), 919: bar(919, signal_close - 5, c=signal_close)}


def entry_bars(p_e=100.0):
    return {920: bar(920, 99.0), 921: bar(921, p_e), 922: bar(922, 999.0)}


def exit_bars(trigger_minute=None, exec_open=100.0, omit=(), trigger_high=200.0):
    bars = {}
    for m in range(560, 571):
        if m in omit:
            continue
        if m == trigger_minute:
            bars[m] = bar(m, 120.0, h=trigger_high, l=110.0, c=150.0)
        elif m == 570 or (trigger_minute is not None and m == trigger_minute + 1):
            bars[m] = bar(m, exec_open)
        else:
            bars[m] = bar(m, 100.0, h=101.0, l=99.0, c=100.0)
    return bars


def world(sessions, spot, options, expiries=None, h=0.1, tick=0.05, fees=ZERO_FEES):
    return EngineInputs(sessions=sessions, spot=spot, options=options,
                        expiries=expiries or [EXPIRY],
                        lot_tick=[LotTick(date(2020, 1, 1), 25, tick)],
                        h=h, fees=fees)


def three_sessions():
    return [Session(date(2025, 1, 6)), Session(date(2025, 1, 7)),
            Session(date(2025, 1, 8)), Session(date(2025, 1, 9))]


def single_trade(exitb, entryb=None, spot=None, h=0.1, tick=0.05, fees=ZERO_FEES):
    """One entry on 2025-01-06, exit session 2025-01-07 (spot there is inert)."""
    d1, d2 = date(2025, 1, 6), date(2025, 1, 7)
    spot = spot or {d1: spot_day(), d2: spot_day(25100.0, 25100.0)}  # d2 equality: no 2nd trade
    strike = select_strike(25100.0)
    options = {(EXPIRY, strike, "CE", d1): entryb if entryb is not None else entry_bars(),
               (EXPIRY, strike, "CE", d2): exitb}
    rows = run_engine(world(three_sessions(), spot, options, h=h, tick=tick, fees=fees))
    return rows[0], rows


class TestExecution(unittest.TestCase):
    def test_entry_fill_exactness_no_later_bar(self):
        r, _ = single_trade(exit_bars())
        self.assertEqual(r.classification, "completed_trade")
        self.assertAlmostEqual(r.p_e, 100.0)               # 15:21 open, not 15:22's 999
        self.assertAlmostEqual(r.f_e, 110.05)              # 100*1.1 + 0.05
        self.assertAlmostEqual(r.target, 165.075)          # 1.50 * f_e
        self.assertEqual(r.exit_reason, "time")
        self.assertAlmostEqual(r.f_x, 89.95)               # V(100)=100*0.9-0.05

    def test_target_trigger_and_cap(self):
        r, _ = single_trade(exit_bars(trigger_minute=562, exec_open=300.0))
        self.assertEqual(r.exit_reason, "target")
        self.assertEqual(r.trigger_bar, 562)
        self.assertEqual(r.exec_bar, 563)
        self.assertAlmostEqual(r.f_x, 165.075)             # capped at T
        self.assertAlmostEqual(r.p_x, (165.075 + 0.05) / 0.9)
        self.assertAlmostEqual(r.cap_loss, (269.95 - 165.075) * 25)
        self.assertAlmostEqual(r.r, 0.5)                   # zero fees

    def test_gap_through_target_is_a_loss(self):
        r, _ = single_trade(exit_bars(trigger_minute=562, exec_open=50.0))
        self.assertEqual(r.exit_reason, "target")
        self.assertAlmostEqual(r.f_x, 44.95)               # V(50)
        self.assertLess(r.net_pnl, 0)

    def test_final_bar_target_precedence(self):
        r, _ = single_trade(exit_bars(trigger_minute=569, exec_open=300.0))
        self.assertEqual(r.exit_reason, "target")          # not time, same 09:30 open
        self.assertEqual(r.exec_bar, 570)
        self.assertAlmostEqual(r.f_x, 165.075)
        r2, _ = single_trade(exit_bars(trigger_minute=None, exec_open=300.0))
        self.assertEqual(r2.exit_reason, "time")
        self.assertAlmostEqual(r2.f_x, 269.95)

    def test_missing_execution_bar_unresolved_and_blocks(self):
        r, rows = single_trade(exit_bars(trigger_minute=562, omit=(563,)))
        self.assertEqual(r.classification, "unresolved_trade")
        self.assertAlmostEqual(r.r, -1.0)                  # zero recovery
        self.assertEqual(rows[1].classification, "rule_ignored")   # 01-07 15:20 blocked
        self.assertEqual(rows[1].blocked_by, date(2025, 1, 6))
        self.assertEqual(rows[2].classification, "rule_ignored")   # still unresolved

    def test_missing_detection_bar_unresolved(self):
        r, _ = single_trade(exit_bars(omit=(565,)))
        self.assertEqual(r.classification, "unresolved_trade")
        self.assertIn("exit_detection_bar_missing:09:25", r.flags)

    def test_invalid_detection_bar_is_not_no_touch(self):
        bars = exit_bars()
        bars[561] = Bar(minute=561, open=100.0, high=90.0, low=110.0, close=100.0)  # invalid
        r, _ = single_trade(bars)
        self.assertEqual(r.classification, "unresolved_trade")
        self.assertIn("exit_detection_bar_invalid:09:21", r.flags)

    def test_entry_validity_bar_missing_indeterminate(self):
        eb = entry_bars(); del eb[920]
        r, _ = single_trade(exit_bars(), entryb=eb)
        self.assertEqual(r.classification, "indeterminate_execution")
        self.assertEqual(r.funnel_step, 5)

    def test_is_and_stress_arithmetic(self):
        r, _ = single_trade(exit_bars(trigger_minute=562, exec_open=300.0))
        p_x = (165.075 + 0.05) / 0.9
        expected_is = 25 * ((110.05 - 100.0) + (p_x - 165.075))
        self.assertAlmostEqual(r.ishortfall, expected_is)
        self.assertAlmostEqual(r.s1_f_e, 110.10)           # 2 ticks, h not doubled
        self.assertAlmostEqual(r.s1_f_x, p_x * 0.9 - 0.10)
        self.assertAlmostEqual(r.s1_net_pnl, (r.s1_f_x - 110.10) * 25)
        self.assertAlmostEqual(r.s2_net_pnl, r.net_pnl - expected_is)
        self.assertAlmostEqual(r.s1_r, r.s1_net_pnl / r.denominator)  # base denominator
        self.assertAlmostEqual(r.denominator, 110.05 * 25)


class TestFunnel(unittest.TestCase):
    def test_equality_no_signal(self):
        d1 = date(2025, 1, 6)
        spot = {d1: spot_day(25000.0, 25000.0)}
        rows = run_engine(world(three_sessions(), spot, {}))
        self.assertEqual(rows[0].classification, "no_signal_equality")
        self.assertEqual(rows[0].funnel_step, 3)

    def test_missing_signal_input_indeterminate(self):
        d1 = date(2025, 1, 6)
        spot = {d1: {555: bar(555, 25000.0)}}  # no [15:19,15:20) bar
        rows = run_engine(world(three_sessions(), spot, {}))
        self.assertEqual(rows[0].classification, "indeterminate_signal")

    def test_special_session_calendar_exclusion(self):
        sessions = [Session(date(2025, 2, 1), "special"), Session(date(2025, 2, 3)),
                    Session(date(2025, 2, 4))]
        rows = run_engine(world(sessions, {}, {}))
        self.assertEqual(rows[0].classification, "calendar_exclusion")
        self.assertEqual(rows[0].funnel_step, 0)

    def test_strike_tie_selects_lower(self):
        self.assertEqual(select_strike(25025.0), 25000.0)
        self.assertEqual(select_strike(25026.0), 25050.0)
        self.assertEqual(select_strike(25025.0, listed=[25000.0, 25050.0]), 25000.0)

    def test_expiry_selection_with_holiday_shift(self):
        expiries = build_expiry_list(date(2023, 6, 1), date(2023, 7, 31),
                                     weekday=3, holidays={date(2023, 6, 29)})
        self.assertIn(date(2023, 6, 28), expiries)         # Bakri Id shift
        self.assertNotIn(date(2023, 6, 29), expiries)
        self.assertEqual(select_expiry(expiries, date(2023, 6, 19), date(2023, 6, 20)),
                         date(2023, 6, 28))                # DTE 9, earliest in window
        self.assertIsNone(select_expiry([date(2025, 1, 9)], date(2025, 1, 6), date(2025, 1, 7)))

    def test_censoring_boundary(self):
        # 100 opportunities: 99 completed + 1 indeterminate -> U/D = 1% passes
        rows = many_trades(100, bad_entry_days={50})
        cens = censoring(rows)
        self.assertEqual((cens["D"], cens["U"]), (100, 1))
        self.assertFalse(cens["blocked"])
        rows2 = many_trades(100, bad_entry_days={50, 51})
        self.assertTrue(censoring(rows2)["blocked"])       # 2% > 1%
        gate = phase_b_gate(rows, [2025])
        self.assertTrue(gate["passed"])
        self.assertFalse(phase_b_gate(rows2, [2025])["passed"])


class TestKillRule(unittest.TestCase):
    def test_insufficient_trades(self):
        kr = kill_rule(many_trades(99))
        self.assertEqual(kr["decision"], "do_not_advance_insufficient_trades")

    def test_mean_zero_kills(self):
        kr = kill_rule(many_trades(100, exit_open=101.0))  # V=100.5=f_e -> R=0
        self.assertAlmostEqual(kr["mean_R_completed"], 0.0)
        self.assertEqual(kr["decision"], "kill")

    def test_positive_mean_survives(self):
        kr = kill_rule(many_trades(100, exit_open=102.0))
        self.assertGreater(kr["mean_R_completed"], 0)
        self.assertEqual(kr["decision"], "survives_development_zero_credit")

    def test_unresolved_blocks(self):
        rows = many_trades(101, unresolved_days={101})  # 100 completed + 1 unresolved
        kr = kill_rule(rows)
        self.assertEqual(kr["decision"], "blocked_data_quality")


class TestFeesAndCountsMode(unittest.TestCase):
    def test_fee_schedule(self):
        fees = FeeSchedule(components=(
            FeeComponent("brokerage", "both", flat=20.0, gst_applies=True),
            FeeComponent("exchange", "both", rate_pct=0.035, gst_applies=True),
            FeeComponent("stt", "sell", rate_pct=0.1)), gst_pct=18.0)
        buy = fees.charges("buy", 100.0, 25)               # turnover 2500
        self.assertAlmostEqual(buy["exchange"], 0.88)      # 0.875 -> paise round
        self.assertAlmostEqual(buy["gst"], round((20.0 + 0.88) * 0.18, 2))
        self.assertNotIn("stt", buy)
        sell = fees.charges("sell", 100.0, 25)
        self.assertAlmostEqual(sell["stt"], 2.50)
        r, _ = single_trade(exit_bars(), fees=fees)
        self.assertAlmostEqual(r.denominator, r.entry_premium + r.entry_charges)
        self.assertAlmostEqual(r.net_pnl, r.gross_pnl - r.entry_charges - r.exit_charges)

    def test_counts_mode_suppresses_pnl(self):
        r, rows = single_trade(exit_bars(trigger_minute=562, exec_open=300.0))
        led = ledger_rows(rows, "counts")
        self.assertEqual(list(led[0].keys()), COUNTS_FIELDS)
        for banned in ("net_pnl", "R", "f_e", "f_x", "exit_reason", "target_T"):
            self.assertNotIn(banned, led[0])
        report = build_report(rows, "counts", {"start": "2025-01-06", "end": "2025-01-08", "h": 0.1})
        self.assertNotIn("Mean net R", report)
        self.assertNotIn("target/time", report.split("Counts mode")[0].split("Funnel")[1])
        dev = build_report(rows, "dev", {"start": "2025-01-06", "end": "2025-01-08", "h": 0.1})
        self.assertIn("Development kill rule", dev)


def many_trades(n_entries, exit_open=102.0, bad_entry_days=(), unresolved_days=()):
    """n sequential weekday entries (h=0, tick=0.5: exact binary arithmetic).
    Entry days are 1..n; exit is the next session. Extra trailing session
    included so the last entry has a next regular session."""
    days = []
    d = date(2025, 1, 6)
    while len(days) < n_entries + 1:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    sessions = [Session(x) for x in days]
    expiries = build_expiry_list(date(2025, 1, 1), date(2025, 12, 31), weekday=3)
    spot, options = {}, {}
    for i, day in enumerate(days):
        spot[day] = spot_day()
        if i >= n_entries:
            continue
        expiry = select_expiry(expiries, day, days[i + 1])
        strike = select_strike(25100.0)
        eb = entry_bars()
        if (i + 1) in bad_entry_days:
            del eb[921]
        # entry bars (15:20/15:21) and next-day exit bars (09:20-09:30) can
        # share a contract/date key: merge, never overwrite
        options.setdefault((expiry, strike, "CE", day), {}).update(eb)
        omit = (565,) if (i + 1) in unresolved_days else ()
        options.setdefault((expiry, strike, "CE", days[i + 1]), {}).update(
            exit_bars(exec_open=exit_open, omit=omit))
    inp = world(sessions, spot, options, expiries=expiries, h=0.0, tick=0.5)
    return run_engine(inp, days[0], days[n_entries - 1])


class TestFeeRegimesAndLotByExpiry(unittest.TestCase):
    def regime_fees(self):
        return FeeSchedule.from_json({
            "gst_pct": 18.0, "gst_rounding": "ceil_paisa",
            "regimes": [
                {"from": "2023-01-01", "to": "2024-09-30", "components": [
                    {"name": "brokerage", "side": "both", "flat": 20.0,
                     "gst_applies": True, "rounding": "none"},
                    {"name": "stt", "side": "sell", "rate_pct": 0.0625,
                     "rounding": "ceil_rupee"}]},
                {"from": "2024-10-01", "to": None, "components": [
                    {"name": "brokerage", "side": "both", "flat": 20.0,
                     "gst_applies": True, "rounding": "none"},
                    {"name": "stt", "side": "sell", "rate_pct": 0.10,
                     "rounding": "ceil_rupee"}]}]})

    def test_regime_selected_by_leg_date(self):
        fees = self.regime_fees()
        # turnover 100*25=2500: STT 0.0625% = 1.5625 -> ceil rupee 2.0
        early = fees.charges("sell", 100.0, 25, day=date(2024, 6, 3))
        self.assertEqual(early["stt"], 2.0)
        # STT 0.10% = 2.5 -> ceil rupee 3.0
        late = fees.charges("sell", 100.0, 25, day=date(2025, 6, 2))
        self.assertEqual(late["stt"], 3.0)
        # GST 18% of brokerage 20 = 3.6 exact
        self.assertEqual(early["gst"], 3.6)
        self.assertEqual(early["total"], 20.0 + 2.0 + 3.6)

    def test_regime_requires_day_and_coverage(self):
        fees = self.regime_fees()
        with self.assertRaises(ValueError):
            fees.charges("sell", 100.0, 25)
        with self.assertRaises(ValueError):
            fees.charges("sell", 100.0, 25, day=date(2022, 6, 1))

    def test_lot_by_expiry_with_single_expiry_override(self):
        table = [
            LotTick(date(2023, 1, 1), 50, 0.05, expiry_to=date(2024, 4, 25)),
            LotTick(date(2024, 4, 26), 25, 0.05, expiry_to=date(2025, 1, 30)),
            LotTick(date(2025, 1, 2), 75, 0.05, expiry_to=date(2025, 12, 30)),
            LotTick(date(2025, 1, 30), 25, 0.05, expiry_to=date(2025, 1, 30)),
            LotTick(date(2026, 1, 6), 65, 0.05),
        ]
        self.assertEqual(lot_tick_for_expiry(table, date(2024, 4, 25)).lot, 50)
        self.assertEqual(lot_tick_for_expiry(table, date(2024, 5, 2)).lot, 25)
        self.assertEqual(lot_tick_for_expiry(table, date(2025, 1, 23)).lot, 75)
        # Jan-2025 monthly kept lot 25 (NSE/FAOP/64625 annexure)
        self.assertEqual(lot_tick_for_expiry(table, date(2025, 1, 30)).lot, 25)
        self.assertEqual(lot_tick_for_expiry(table, date(2025, 12, 30)).lot, 75)
        self.assertEqual(lot_tick_for_expiry(table, date(2026, 1, 6)).lot, 65)
        self.assertIsNone(lot_tick_for_expiry(table, date(2022, 1, 6)))


if __name__ == "__main__":
    unittest.main()
