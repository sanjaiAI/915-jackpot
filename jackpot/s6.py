"""Deterministic S6-OD2 backtest engine (spec docs/round2/S6-OD2-spec.md @91b944d).

Pure core: no network, no randomness, no wall-clock reads. All market inputs are
passed in as data structures (see docs/round2/S6-OD2-engine.md for the input
contract and archive loaders in jackpot/s6_data.py).

Implements spec sections 2 (rule table), 3 (candle execution), 5 (R / IS /
stresses), 6 (funnel + censoring), 7 Phase B (execution-aware counts) and 8
(development kill rule). Section 10 holdout inference (bootstrap/BCa/ESS) is
prospective-registration machinery and is intentionally not implemented here.

Times are Asia/Kolkata minutes-of-day for half-open one-minute intervals:
minute m denotes [m, m+1). Key minutes:
  09:15 = 555 (session-open bar start), 15:19 = 919 (signal bar start),
  15:20 = 920 (entry-validity bar start), 15:21 = 921 (entry fill bar start),
  09:20 = 560 .. 09:29 = 569 (target-detection bars), 09:30 = 570 (time exit).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from pathlib import Path

# --- frozen constants (spec section 2/3) ------------------------------------
OPEN_BAR = 9 * 60 + 15          # [09:15,09:16)
SIGNAL_BAR = 15 * 60 + 19       # [15:19,15:20)
VALIDITY_BAR = 15 * 60 + 20     # [15:20,15:21)
ENTRY_BAR = 15 * 60 + 21        # [15:21,15:22)
TARGET_FIRST = 9 * 60 + 20      # [09:20,09:21)
TARGET_LAST = 9 * 60 + 29       # [09:29,09:30)
TIME_EXIT_BAR = 9 * 60 + 30     # [09:30,09:31) open is the time-exit price
TARGET_MULT = 1.50
DTE_MIN, DTE_MAX = 7, 14
CENSOR_LIMIT = 0.01             # U/D > 1% blocks validation (spec section 6)
PHASE_B_MIN_ENTRIES = 80        # per development year (spec section 7)
DEV_MIN_TRADES = 100            # development kill rule (spec section 8)


def hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


# --- input data structures ---------------------------------------------------
@dataclass(frozen=True)
class Bar:
    """One-minute OHLC bar for interval [minute, minute+1) IST."""
    minute: int
    open: float
    high: float
    low: float
    close: float

    def valid(self) -> bool:
        vals = (self.open, self.high, self.low, self.close)
        return (all(math.isfinite(v) and v > 0 for v in vals)
                and self.low <= min(self.open, self.close)
                <= max(self.open, self.close) <= self.high)


@dataclass(frozen=True)
class Session:
    """One scheduled session. kind: 'regular' | 'special' | 'shortened'."""
    day: date
    kind: str = "regular"


@dataclass(frozen=True)
class LotTick:
    """Lot/tick for a contract. NSE lot revisions apply per contract
    (by expiry/introduction), not by trade date — e.g. the 2025-01-30
    monthly kept lot 25 while January-2025 weeklies traded at 75
    (NSE/FAOP/64625). Lookup is therefore expiry-keyed: an entry covers
    expiries in [expiry_from, expiry_to] (expiry_to None = open-ended).
    `effective_from` is retained as the legacy alias of expiry_from."""
    effective_from: date
    lot: int
    tick: float
    expiry_to: date | None = None

    @property
    def expiry_from(self) -> date:
        return self.effective_from


@dataclass(frozen=True)
class FeeComponent:
    name: str
    side: str                    # 'buy' | 'sell' | 'both'
    rate_pct: float = 0.0        # % of turnover (price * quantity)
    flat: float = 0.0            # flat INR per order
    cap: float | None = None     # cap on the pct part, INR
    gst_applies: bool = False
    rounding: str = ""           # '' = legacy (paise half-up when the schedule
    # flag is set, else unrounded); 'ceil_rupee' | 'ceil_paisa' |
    # 'half_up_paisa' | 'none' apply regardless of the legacy flag.


def _round_amt(amt: float, mode: str) -> float:
    d = Decimal(str(amt))
    if mode == "ceil_rupee":
        return float(d.quantize(Decimal("1"), rounding=ROUND_CEILING))
    if mode == "ceil_paisa":
        return float(d.quantize(Decimal("0.01"), rounding=ROUND_CEILING))
    if mode == "half_up_paisa":
        return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    if mode == "none":
        return amt
    raise ValueError(f"unknown rounding mode: {mode!r}")


@dataclass(frozen=True)
class FeeSchedule:
    """Charges for one order leg. Supports date-effective regimes
    (spec section 4 gate 2 freezes a date-effective schedule; the
    frozen Dhan schedule selects rates by leg execution date):
    `regimes` is a tuple of (from_date, to_date_or_None, components).
    When regimes are present, `charges(..., day=...)` must be given
    the leg date and raises if no regime covers it. Without regimes,
    the flat `components` apply to every leg (legacy behavior)."""
    components: tuple[FeeComponent, ...] = ()
    gst_pct: float = 0.0
    round_components_to_paise: bool = True
    regimes: tuple = ()          # tuple[tuple[date, date | None, tuple[FeeComponent, ...]], ...]
    gst_rounding: str = ""       # '' = legacy; else a _round_amt mode

    def _components_for(self, day: date | None) -> tuple[FeeComponent, ...]:
        if not self.regimes:
            return self.components
        if day is None:
            raise ValueError("date-effective fee schedule requires the leg date")
        for frm, to, comps in self.regimes:
            if frm <= day and (to is None or day <= to):
                return comps
        raise ValueError(f"no fee regime covers {day.isoformat()}")

    def charges(self, side: str, price: float, qty: int,
                day: date | None = None) -> dict:
        """Per-side charges for one order. Returns {component: amount, 'gst': g,
        'total': t}. GST applies to the sum of gst_applies components."""
        turnover = price * qty
        out: dict[str, float] = {}
        gst_base = 0.0
        for c in self._components_for(day):
            if c.side not in (side, "both"):
                continue
            amt = turnover * c.rate_pct / 100.0
            if c.cap is not None:
                amt = min(amt, c.cap)
            amt += c.flat
            if c.rounding:
                amt = _round_amt(amt, c.rounding)
            elif self.round_components_to_paise:
                amt = _round_amt(amt, "half_up_paisa")
            out[c.name] = amt
            if c.gst_applies:
                gst_base += amt
        gst = gst_base * self.gst_pct / 100.0
        if self.gst_rounding:
            gst = _round_amt(gst, self.gst_rounding)
        elif self.round_components_to_paise:
            gst = _round_amt(gst, "half_up_paisa")
        out["gst"] = gst
        out["total"] = sum(out.values())
        return out

    @classmethod
    def from_json(cls, obj: dict) -> "FeeSchedule":
        def comps_of(lst) -> tuple[FeeComponent, ...]:
            return tuple(FeeComponent(
                name=c["name"], side=c["side"], rate_pct=float(c.get("rate_pct", 0.0)),
                flat=float(c.get("flat", 0.0)),
                cap=(float(c["cap"]) if c.get("cap") is not None else None),
                gst_applies=bool(c.get("gst_applies", False)),
                rounding=str(c.get("rounding", ""))) for c in lst)
        regimes = tuple(
            (date.fromisoformat(r["from"]),
             date.fromisoformat(r["to"]) if r.get("to") else None,
             comps_of(r["components"]))
            for r in obj.get("regimes", []))
        return cls(components=comps_of(obj.get("components", [])),
                   gst_pct=float(obj.get("gst_pct", 0.0)),
                   round_components_to_paise=bool(obj.get("round_components_to_paise", True)),
                   regimes=regimes,
                   gst_rounding=str(obj.get("gst_rounding", "")))


@dataclass
class EngineInputs:
    sessions: list[Session]                                  # scheduled sessions, any order
    spot: dict[date, dict[int, Bar]]                         # date -> minute -> bar
    options: dict[tuple[date, float, str, date], dict[int, Bar]]
    # options key: (expiry, strike, side, session_date) -> minute -> bar.
    # A missing key or missing minute means "no bar"; an invalid Bar means
    # "bar present but unusable" (spec section 3: invalid != no-touch).
    expiries: list[date]                                     # all listed NIFTY expiries
    lot_tick: list[LotTick]                                  # date-effective table
    h: float                                                 # calibrated half-spread, 0<=h<1
    fees: FeeSchedule
    strike_grid: float = 50.0
    listed_strikes: dict[date, list[float]] | None = None    # expiry -> listed strikes
    contracts: set[tuple[date, float, str]] | None = None    # (expiry, strike, side) listed


# --- execution primitives (spec section 3) -----------------------------------
def buy_fill(p: float, h: float, tick: float) -> float:
    return p * (1.0 + h) + tick


def sell_fill(p: float, h: float, tick: float) -> float:
    return max(0.0, p * (1.0 - h) - tick)


def select_expiry(expiries: list[date], entry: date, exit_day: date) -> date | None:
    """Earliest listed expiry with 7-14 calendar DTE on entry date, strictly
    after the scheduled exit session (spec section 2)."""
    for e in sorted(expiries):
        dte = (e - entry).days
        if dte > DTE_MAX:
            break
        if DTE_MIN <= dte <= DTE_MAX and e > exit_day:
            return e
    return None


def select_strike(signal_close: float, grid: float = 50.0,
                  listed: list[float] | None = None) -> float:
    """Nearest listed strike; midpoint tie selects the lower strike."""
    if listed:
        return min(listed, key=lambda s: (abs(s - signal_close), s))
    lower = math.floor(signal_close / grid) * grid
    upper = lower + grid
    return lower if (signal_close - lower) <= (upper - signal_close) else upper


def lot_tick_on(table: list[LotTick], day: date) -> LotTick | None:
    best = None
    for lt in table:
        if lt.effective_from <= day and (best is None or lt.effective_from > best.effective_from):
            best = lt
    return best


def lot_tick_for_expiry(table: list[LotTick], expiry: date) -> LotTick | None:
    """Expiry-keyed lot/tick lookup. Among entries covering `expiry`
    (expiry_from <= expiry <= expiry_to, open-ended when expiry_to is
    None), the one with the greatest expiry_from wins; ties break to
    the narrowest span, so a single-expiry override (e.g. the
    2025-01-30 monthly at lot 25) beats a surrounding range."""
    best = None
    for lt in table:
        if lt.expiry_from <= expiry and (lt.expiry_to is None or expiry <= lt.expiry_to):
            if best is None:
                best = lt
                continue
            if lt.expiry_from > best.expiry_from:
                best = lt
            elif lt.expiry_from == best.expiry_from:
                lt_span = (lt.expiry_to or date.max) - lt.expiry_from
                best_span = (best.expiry_to or date.max) - best.expiry_from
                if lt_span < best_span:
                    best = lt
    return best


def build_expiry_list(first: date, last: date, weekday: int = 3,
                      holidays: set[date] | None = None,
                      weekday_change: tuple[date, int] | None = None) -> list[date]:
    """Helper: weekly expiries on `weekday` (Mon=0..Sun=6; Thu=3, Tue=1),
    shifted to the previous trading day when the nominal day is a holiday.
    `weekday_change` = (first_date_with_new_weekday, new_weekday), e.g. the
    Sep-2025 Thu->Tue change. Production runs should pass a frozen expiry map
    (spec section 4); this helper exists for tests and map construction."""
    holidays = holidays or set()
    out: list[date] = []
    d = first
    while d <= last:
        wd = weekday_change[1] if (weekday_change and d >= weekday_change[0]) else weekday
        if d.weekday() == wd:
            e = d
            while e in holidays or e.weekday() >= 5:
                e -= timedelta(days=1)
            if not out or out[-1] != e:
                out.append(e)
        d += timedelta(days=1)
    return out


# --- per-session simulation --------------------------------------------------
@dataclass
class Row:
    day: date
    funnel_step: int
    classification: str
    flags: list[str] = field(default_factory=list)
    direction: str = ""
    session_open: float | None = None
    signal_close: float | None = None
    expiry: date | None = None
    dte: int | None = None
    strike: float | None = None
    lot: int | None = None
    tick: float | None = None
    exit_day: date | None = None
    # entry / exit economics (dev mode only in outputs)
    p_e: float | None = None
    f_e: float | None = None
    target: float | None = None
    entry_premium: float | None = None
    entry_charges: float | None = None
    entry_charge_detail: dict | None = None
    exit_status: str = ""            # completed | unresolved | ""
    exit_reason: str = ""            # target | time | unresolved | ""
    trigger_bar: int | None = None
    exec_bar: int | None = None
    exec_open: float | None = None
    p_x: float | None = None
    f_x: float | None = None
    cap_loss: float | None = None    # INR, vs uncapped V(O)
    exit_premium: float | None = None
    exit_charges: float | None = None
    exit_charge_detail: dict | None = None
    gross_pnl: float | None = None
    net_pnl: float | None = None
    ishortfall: float | None = None
    denominator: float | None = None
    r: float | None = None
    s1_f_e: float | None = None
    s1_f_x: float | None = None
    s1_net_pnl: float | None = None
    s1_r: float | None = None
    s2_net_pnl: float | None = None
    s2_r: float | None = None
    blocked_by: date | None = None   # entry date of the unresolved position


def _get_bar(bars: dict[int, Bar] | None, minute: int) -> tuple[Bar | None, str]:
    """Returns (bar, state): state in {'ok','missing','invalid'}."""
    if not bars or minute not in bars:
        return None, "missing"
    b = bars[minute]
    return (b, "ok") if b.valid() else (b, "invalid")


def simulate_exit(bars: dict[int, Bar] | None, f_e: float, h: float, tick: float,
                  qty: int, fees: FeeSchedule, entry_premium: float,
                  entry_charges: float, exit_day: date | None = None) -> dict:
    """Exit simulation on the next regular session (spec sections 2-3, 5).

    Returns a dict with exit_status completed|unresolved and, when completed,
    all economics. Missing/invalid detection or execution bars make the exit
    unresolved with zero recovery (never a later-bar substitution)."""
    target = TARGET_MULT * f_e
    res: dict = {"target": target}
    trigger: int | None = None
    for m in range(TARGET_FIRST, TARGET_LAST + 1):
        b, state = _get_bar(bars, m)
        if state != "ok":
            res.update(exit_status="unresolved", exit_reason="unresolved",
                       flags=[f"exit_detection_bar_{state}:{hhmm(m)}"])
            return _finish_unresolved(res, entry_premium, entry_charges)
        if sell_fill(b.high, h, tick) >= target:
            trigger = m
            break
    exec_minute = (trigger + 1) if trigger is not None else TIME_EXIT_BAR
    eb, state = _get_bar(bars, exec_minute)
    if state != "ok":
        res.update(exit_status="unresolved", exit_reason="unresolved",
                   trigger_bar=trigger, exec_bar=exec_minute,
                   flags=[f"exit_execution_bar_{state}:{hhmm(exec_minute)}"])
        return _finish_unresolved(res, entry_premium, entry_charges)
    o = eb.open
    if trigger is not None:
        # final-bar trigger (09:29) lands here too: exec bar is 09:30 and the
        # capped target fill takes precedence over the time exit (spec s.2).
        p_x = min(o, (target + tick) / (1.0 - h))
        f_x = min(target, sell_fill(o, h, tick))
        reason = "target"
    else:
        p_x = o
        f_x = sell_fill(o, h, tick)
        reason = "time"
    exit_ch = fees.charges("sell", f_x, qty, day=exit_day)
    exit_premium = f_x * qty
    gross = exit_premium - entry_premium
    net = gross - entry_charges - exit_ch["total"]
    denom = entry_premium + entry_charges
    p_e = None  # filled by caller (entry reference price)
    res.update(exit_status="completed", exit_reason=reason, trigger_bar=trigger,
               exec_bar=exec_minute, exec_open=o, p_x=p_x, f_x=f_x,
               cap_loss=(sell_fill(o, h, tick) - f_x) * qty if trigger is not None else 0.0,
               exit_premium=exit_premium, exit_charges=exit_ch["total"],
               exit_charge_detail=exit_ch, gross_pnl=gross, net_pnl=net,
               denominator=denom, r=(net / denom if denom > 0 else None), flags=[])
    # stresses (spec section 5): denominators stay at base values
    res["_stress_pending"] = True
    res["_p_e_ref"] = p_e
    return res


def _finish_unresolved(res: dict, entry_premium: float, entry_charges: float) -> dict:
    """Zero recovery plus known (entry) charges; R = -1 by construction."""
    denom = entry_premium + entry_charges
    res.update(exit_premium=0.0, exit_charges=0.0, exit_charge_detail={"total": 0.0},
               gross_pnl=-entry_premium, net_pnl=-denom, denominator=denom,
               r=-1.0, cap_loss=None, p_x=None, f_x=None, exec_open=res.get("exec_open"),
               ishortfall=None, s1_f_e=None, s1_f_x=None, s1_net_pnl=None, s1_r=None,
               s2_net_pnl=None, s2_r=None)
    return res


def apply_stresses(res: dict, p_e: float, h: float, tick: float, qty: int,
                   fees: FeeSchedule, entry_day: date | None = None,
                   exit_day: date | None = None) -> dict:
    """Fill IS and both frozen stresses for a completed exit (spec section 5)."""
    f_e, f_x, p_x = res["_f_e"], res["f_x"], res["p_x"]
    ishort = qty * ((f_e - p_e) + (p_x - f_x))
    res["ishortfall"] = ishort
    # stress 1: two ticks per side, h NOT doubled; charges recomputed on the
    # stressed fills; return denominator stays at the base value.
    s1_f_e = p_e * (1.0 + h) + 2.0 * tick
    s1_f_x = max(0.0, p_x * (1.0 - h) - 2.0 * tick)
    s1_entry_ch = fees.charges("buy", s1_f_e, qty, day=entry_day)["total"]
    s1_exit_ch = fees.charges("sell", s1_f_x, qty, day=exit_day)["total"]
    s1_net = (s1_f_x - s1_f_e) * qty - s1_entry_ch - s1_exit_ch
    res.update(s1_f_e=s1_f_e, s1_f_x=s1_f_x, s1_net_pnl=s1_net,
               s1_r=s1_net / res["denominator"])
    # stress 2: base net P&L minus IS (exactly doubled modeled shortfall)
    s2_net = res["net_pnl"] - ishort
    res.update(s2_net_pnl=s2_net, s2_r=s2_net / res["denominator"])
    return res


def run_engine(inp: EngineInputs, start: date | None = None,
               end: date | None = None) -> list[Row]:
    """Run the full funnel over scheduled sessions in [start, end].

    Sessions outside the window still serve as next-session/exit context only
    via the sessions list ordering; entries are considered only inside it."""
    if not (0.0 <= inp.h < 1.0):
        raise ValueError(f"h must satisfy 0<=h<1, got {inp.h}")
    sessions = sorted(inp.sessions, key=lambda s: s.day)
    regular = [s.day for s in sessions if s.kind == "regular"]
    next_regular: dict[date, date | None] = {}
    for i, d in enumerate(regular):
        next_regular[d] = regular[i + 1] if i + 1 < len(regular) else None

    rows: list[Row] = []
    open_position_entry: date | None = None   # unresolved entered position

    for s in sessions:
        d = s.day
        if (start and d < start) or (end and d > end):
            continue
        row = Row(day=d, funnel_step=-1, classification="")
        exit_day = next_regular.get(d)
        # step 0: determinate calendar exclusion
        if s.kind != "regular" or exit_day is None:
            row.funnel_step = 0
            row.classification = "calendar_exclusion"
            row.flags.append(f"session_kind:{s.kind}" if s.kind != "regular"
                             else "no_next_regular_session")
            rows.append(row)
            continue
        row.exit_day = exit_day
        # step 1: position open at 15:20 -> rule-ignored
        if open_position_entry is not None:
            row.funnel_step = 1
            row.classification = "rule_ignored"
            row.blocked_by = open_position_entry
            row.flags.append(f"unresolved_position_from:{open_position_entry.isoformat()}")
            rows.append(row)
            continue
        # step 2: signal inputs
        spot_bars = inp.spot.get(d)
        ob, ostate = _get_bar(spot_bars, OPEN_BAR)
        sb, sstate = _get_bar(spot_bars, SIGNAL_BAR)
        if ostate != "ok" or sstate != "ok":
            row.funnel_step = 2
            row.classification = "indeterminate_signal"
            if ostate != "ok":
                row.flags.append(f"session_open_bar_{ostate}")
            if sstate != "ok":
                row.flags.append(f"signal_bar_{sstate}")
            rows.append(row)
            continue
        row.session_open = ob.open
        row.signal_close = sb.close
        # step 3: direction / exact equality
        if sb.close == ob.open:
            row.funnel_step = 3
            row.classification = "no_signal_equality"
            rows.append(row)
            continue
        row.direction = "CE" if sb.close > ob.open else "PE"
        # step 4: determinate contract/calendar rejection (expiry, listing)
        expiry = select_expiry(inp.expiries, d, exit_day)
        if expiry is None:
            row.funnel_step = 4
            row.classification = "determinate_rejection"
            row.flags.append("no_expiry_in_7_14_dte_after_exit")
            rows.append(row)
            continue
        row.expiry = expiry
        row.dte = (expiry - d).days
        listed = inp.listed_strikes.get(expiry) if inp.listed_strikes else None
        row.strike = select_strike(sb.close, inp.strike_grid, listed)
        if inp.contracts is not None and (expiry, row.strike, row.direction) not in inp.contracts:
            row.funnel_step = 4
            row.classification = "determinate_rejection"
            row.flags.append("contract_not_listed")
            rows.append(row)
            continue
        # step 5: missing contract/execution inputs -> indeterminate
        lt = lot_tick_for_expiry(inp.lot_tick, expiry)
        if lt is None or lt.lot <= 0 or lt.tick <= 0:
            row.funnel_step = 5
            row.classification = "indeterminate_execution"
            row.flags.append("lot_tick_unavailable")
            rows.append(row)
            continue
        row.lot, row.tick = lt.lot, lt.tick
        key = (expiry, row.strike, row.direction, d)
        entry_bars = inp.options.get(key)
        vb, vstate = _get_bar(entry_bars, VALIDITY_BAR)
        if vstate != "ok":
            row.funnel_step = 5
            row.classification = "indeterminate_execution"
            row.flags.append(f"entry_validity_bar_{vstate}")
            rows.append(row)
            continue
        eb, estate = _get_bar(entry_bars, ENTRY_BAR)
        if estate != "ok":
            row.funnel_step = 5
            row.classification = "indeterminate_execution"
            row.flags.append(f"entry_bar_{estate}")
            rows.append(row)
            continue
        # step 6: modeled entry (exact 15:21 open via B(O))
        row.funnel_step = 6
        row.classification = "modeled_entry"
        p_e = eb.open
        f_e = buy_fill(p_e, inp.h, lt.tick)
        entry_ch = fees_ch = inp.fees.charges("buy", f_e, lt.lot, day=d)
        row.p_e, row.f_e = p_e, f_e
        row.entry_premium = f_e * lt.lot
        row.entry_charges = entry_ch["total"]
        row.entry_charge_detail = entry_ch
        # step 7: exit on next regular session
        exit_bars = inp.options.get((expiry, row.strike, row.direction, exit_day))
        res = simulate_exit(exit_bars, f_e, inp.h, lt.tick, lt.lot, inp.fees,
                            row.entry_premium, row.entry_charges,
                            exit_day=exit_day)
        res["_f_e"] = f_e
        if res["exit_status"] == "completed":
            apply_stresses(res, p_e, inp.h, lt.tick, lt.lot, inp.fees,
                           entry_day=d, exit_day=exit_day)
        row.funnel_step = 7
        row.classification = ("completed_trade" if res["exit_status"] == "completed"
                              else "unresolved_trade")
        row.target = res["target"]
        row.exit_status = res["exit_status"]
        row.exit_reason = res["exit_reason"]
        row.trigger_bar = res.get("trigger_bar")
        row.exec_bar = res.get("exec_bar")
        row.exec_open = res.get("exec_open")
        row.p_x = res.get("p_x")
        row.f_x = res.get("f_x")
        row.cap_loss = res.get("cap_loss")
        row.exit_premium = res.get("exit_premium")
        row.exit_charges = res.get("exit_charges")
        row.exit_charge_detail = res.get("exit_charge_detail")
        row.gross_pnl = res.get("gross_pnl")
        row.net_pnl = res.get("net_pnl")
        row.ishortfall = res.get("ishortfall")
        row.denominator = res.get("denominator")
        row.r = res.get("r")
        row.s1_f_e = res.get("s1_f_e")
        row.s1_f_x = res.get("s1_f_x")
        row.s1_net_pnl = res.get("s1_net_pnl")
        row.s1_r = res.get("s1_r")
        row.s2_net_pnl = res.get("s2_net_pnl")
        row.s2_r = res.get("s2_r")
        row.flags.extend(res.get("flags", []))
        if res["exit_status"] == "unresolved":
            open_position_entry = d
        rows.append(row)
    return rows


# --- aggregation: censoring, Phase B gate, kill rule -------------------------
def censoring(rows: list[Row]) -> dict:
    """Spec section 6: D = determinate raw signals + indeterminate-signal
    sessions; U = opportunities with indeterminate eligibility/execution.
    Calendar exclusions and rule-ignored sessions are outside D."""
    d_count = u_count = 0
    for r in rows:
        if r.funnel_step in (0, 1, 3):
            continue
        # steps 2,4,5,6,7 are signal opportunities
        d_count += 1
        if r.funnel_step in (2, 5) or r.classification == "unresolved_trade":
            u_count += 1
    ratio = (u_count / d_count) if d_count else None
    return {"D": d_count, "U": u_count, "U_over_D": ratio,
            "blocked": (d_count == 0 or ratio is None or ratio > CENSOR_LIMIT)}


def phase_b_gate(rows: list[Row], years: list[int]) -> dict:
    """Spec section 7 Phase B: every year >=80 eligible (modeled) entries and
    censoring gates pass (U/D<=1% and no unresolved entered trade)."""
    per_year = {}
    for y in years:
        yr = [r for r in rows if r.day.year == y]
        per_year[y] = {
            "eligible_entries": sum(1 for r in yr if r.funnel_step >= 6),
            "completed": sum(1 for r in yr if r.classification == "completed_trade"),
            "unresolved": sum(1 for r in yr if r.classification == "unresolved_trade"),
            "ce": sum(1 for r in yr if r.funnel_step >= 6 and r.direction == "CE"),
            "pe": sum(1 for r in yr if r.funnel_step >= 6 and r.direction == "PE"),
        }
    cens = censoring(rows)
    unresolved_total = sum(v["unresolved"] for v in per_year.values())
    passed = (all(v["eligible_entries"] >= PHASE_B_MIN_ENTRIES for v in per_year.values())
              and not cens["blocked"] and unresolved_total == 0)
    return {"per_year": per_year, "censoring": cens,
            "unresolved_total": unresolved_total, "passed": passed}


def kill_rule(rows: list[Row]) -> dict:
    """Spec section 8 development kill rule. Precedence: insufficient sample,
    then data blockers (censoring/unresolved prevent advancement), then the
    mean-R kill test. Positive development mean earns zero validation credit."""
    completed = [r for r in rows if r.classification == "completed_trade"]
    unresolved = [r for r in rows if r.classification == "unresolved_trade"]
    cens = censoring(rows)
    mean_r = (sum(r.r for r in completed) / len(completed)) if completed else None
    mean_r_conservative = None
    entered = completed + unresolved
    if entered:
        mean_r_conservative = sum(r.r for r in entered) / len(entered)
    if len(completed) < DEV_MIN_TRADES:
        decision = "do_not_advance_insufficient_trades"
    elif cens["blocked"] or unresolved:
        decision = "blocked_data_quality"
    elif mean_r is not None and mean_r <= 0:
        decision = "kill"
    else:
        decision = "survives_development_zero_credit"
    return {"completed_trades": len(completed), "unresolved_trades": len(unresolved),
            "mean_R_completed": mean_r, "mean_R_conservative_incl_unresolved": mean_r_conservative,
            "censoring": cens, "decision": decision}


# --- outputs -----------------------------------------------------------------
DEV_FIELDS = ["date", "year", "funnel_step", "classification", "flags", "direction",
              "session_open", "signal_close", "expiry", "dte", "strike", "lot", "tick",
              "exit_date", "p_e", "f_e", "target_T", "entry_premium", "entry_charges",
              "exit_status", "exit_reason", "trigger_bar", "exec_bar", "exec_open",
              "p_x", "f_x", "cap_loss_inr", "exit_premium", "exit_charges", "gross_pnl",
              "net_pnl", "implementation_shortfall", "denominator", "R",
              "stress1_f_e", "stress1_f_x", "stress1_net_pnl", "stress1_R",
              "stress2_net_pnl", "stress2_R", "blocked_by"]

# Counts mode releases operational counts only: no prices, fills, P&L, R, and no
# target/time exit split (that would release a target-hit rate, spec section 7).
COUNTS_FIELDS = ["date", "year", "funnel_step", "classification", "flags", "direction",
                 "expiry", "dte", "strike", "exit_date", "entry_status", "exit_status",
                 "blocked_by"]


def _fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:.6f}"
    if isinstance(v, date):
        return v.isoformat()
    return v


def ledger_rows(rows: list[Row], mode: str) -> list[dict]:
    out = []
    for r in rows:
        base = {"date": r.day.isoformat(), "year": r.day.year, "funnel_step": r.funnel_step,
                "classification": r.classification, "flags": ";".join(r.flags),
                "direction": r.direction, "expiry": _fmt(r.expiry), "dte": _fmt(r.dte),
                "strike": _fmt(r.strike), "exit_date": _fmt(r.exit_day),
                "blocked_by": _fmt(r.blocked_by)}
        if mode == "counts":
            base["entry_status"] = ("entered" if r.funnel_step >= 6 else
                                    "not_entered")
            base["exit_status"] = r.exit_status
            out.append({k: base.get(k, "") for k in COUNTS_FIELDS})
        else:
            base.update({
                "session_open": _fmt(r.session_open), "signal_close": _fmt(r.signal_close),
                "lot": _fmt(r.lot), "tick": _fmt(r.tick), "p_e": _fmt(r.p_e),
                "f_e": _fmt(r.f_e), "target_T": _fmt(r.target),
                "entry_premium": _fmt(r.entry_premium), "entry_charges": _fmt(r.entry_charges),
                "exit_status": r.exit_status, "exit_reason": r.exit_reason,
                "trigger_bar": hhmm(r.trigger_bar) if r.trigger_bar is not None else "",
                "exec_bar": hhmm(r.exec_bar) if r.exec_bar is not None else "",
                "exec_open": _fmt(r.exec_open), "p_x": _fmt(r.p_x), "f_x": _fmt(r.f_x),
                "cap_loss_inr": _fmt(r.cap_loss), "exit_premium": _fmt(r.exit_premium),
                "exit_charges": _fmt(r.exit_charges), "gross_pnl": _fmt(r.gross_pnl),
                "net_pnl": _fmt(r.net_pnl), "implementation_shortfall": _fmt(r.ishortfall),
                "denominator": _fmt(r.denominator), "R": _fmt(r.r),
                "stress1_f_e": _fmt(r.s1_f_e), "stress1_f_x": _fmt(r.s1_f_x),
                "stress1_net_pnl": _fmt(r.s1_net_pnl), "stress1_R": _fmt(r.s1_r),
                "stress2_net_pnl": _fmt(r.s2_net_pnl), "stress2_R": _fmt(r.s2_r)})
            out.append({k: base.get(k, "") for k in DEV_FIELDS})
    return out


def write_ledger(rows: list[Row], mode: str, path: Path) -> None:
    fields = COUNTS_FIELDS if mode == "counts" else DEV_FIELDS
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(ledger_rows(rows, mode))


def funnel_table(rows: list[Row], years: list[int]) -> dict[int, dict[str, int]]:
    classes = ["calendar_exclusion", "rule_ignored", "indeterminate_signal",
               "no_signal_equality", "determinate_rejection", "indeterminate_execution",
               "completed_trade", "unresolved_trade"]
    return {y: {c: sum(1 for r in rows if r.day.year == y and r.classification == c)
                for c in classes} for y in years}


def build_report(rows: list[Row], mode: str, meta: dict) -> str:
    years = sorted({r.day.year for r in rows})
    cens = censoring(rows)
    gate = phase_b_gate(rows, years)
    blocked_sessions = [r for r in rows if r.classification == "rule_ignored"]
    lines = [
        "# S6-OD2 backtest report",
        "",
        f"- Mode: **{'counts Phase B' if mode == 'counts' else 'development'}**",
        f"- Spec: `docs/round2/S6-OD2-spec.md` @ `91b944d`",
        f"- Engine: `jackpot/s6.py` (deterministic; no network, no randomness)",
        f"- Window: {meta.get('start')} .. {meta.get('end')}",
        f"- h (calibrated half-spread): {meta.get('h')}",
        f"- Inputs are final-bar reconstruction unless decision-time captures are supplied (spec s.6).",
        "",
        "## Funnel (spec s.6 order)",
        "",
        "| Year | " + " | ".join(["Calendar excl.", "Rule-ignored", "Indet. signal",
                                  "Equality no-signal", "Determ. rejection",
                                  "Indet. execution", "Completed", "Unresolved"]) + " |",
        "|---|" + "---|" * 8,
    ]
    ft = funnel_table(rows, years)
    for y in years:
        v = ft[y]
        lines.append(f"| {y} | {v['calendar_exclusion']} | {v['rule_ignored']} | "
                     f"{v['indeterminate_signal']} | {v['no_signal_equality']} | "
                     f"{v['determinate_rejection']} | {v['indeterminate_execution']} | "
                     f"{v['completed_trade']} | {v['unresolved_trade']} |")
    lines += [
        "",
        "## Censoring (spec s.6)",
        "",
        f"- D (signal opportunities): {cens['D']}",
        f"- U (indeterminate eligibility/execution): {cens['U']}",
        f"- U/D: {('n/a' if cens['U_over_D'] is None else format(cens['U_over_D'], '.4%'))} "
        f"(blocks validation above 1%)",
        f"- Censoring blocked: **{cens['blocked']}**",
        "",
        "## Sessions blocked by unresolved positions (spec s.7 Phase B)",
        "",
        f"- Count: {len(blocked_sessions)}",
    ]
    if blocked_sessions:
        lines.append("- Dates: " + ", ".join(
            f"{r.day.isoformat()} (blocked by {r.blocked_by})" for r in blocked_sessions))
    lines += [
        "",
        "## Phase B counts gate (spec s.7)",
        "",
        "| Year | Eligible entries | Completed | Unresolved | CE | PE |",
        "|---|---|---|---|---|---|",
    ]
    for y in years:
        v = gate["per_year"][y]
        lines.append(f"| {y} | {v['eligible_entries']} | {v['completed']} | "
                     f"{v['unresolved']} | {v['ce']} | {v['pe']} |")
    lines.append("")
    lines.append(f"**Phase B gate passed: {gate['passed']}** "
                 f"(needs >={PHASE_B_MIN_ENTRIES} eligible entries every year, "
                 f"U/D<=1%, zero unresolved).")
    if mode == "dev":
        kr = kill_rule(rows)
        completed = [r for r in rows if r.classification == "completed_trade"]
        lines += [
            "",
            "## Development kill rule (spec s.8)",
            "",
            f"- Completed trades: {kr['completed_trades']} (minimum {DEV_MIN_TRADES})",
            f"- Unresolved trades: {kr['unresolved_trades']}",
            f"- Mean net R (completed): "
            f"{('n/a' if kr['mean_R_completed'] is None else format(kr['mean_R_completed'], '.6f'))}",
            f"- Mean net R (conservative, incl. unresolved at R=-1): "
            f"{('n/a' if kr['mean_R_conservative_incl_unresolved'] is None else format(kr['mean_R_conservative_incl_unresolved'], '.6f'))}",
            f"- Total net P&L (completed): "
            f"{sum(r.net_pnl or 0 for r in completed):.2f} INR",
            f"- Stress 1 (two ticks/side) mean R: "
            f"{(format(sum(r.s1_r for r in completed)/len(completed), '.6f') if completed else 'n/a')}",
            f"- Stress 2 (2x IS) mean R: "
            f"{(format(sum(r.s2_r for r in completed)/len(completed), '.6f') if completed else 'n/a')}",
            f"- **Decision: {kr['decision']}**",
            "",
            "Positive development performance earns zero validation credit (spec s.8).",
        ]
    else:
        lines += ["", "Counts mode: no P&L, fills, R, or target/time exit split is "
                      "released (spec s.7)."]
    lines += ["", "## Non-claims", "",
              "This report is a mechanical application of the frozen spec to the "
              "supplied inputs. It claims no edge. Pre-P&L gates (calibration freeze, "
              "fee freeze, metadata freezes) are external to the engine and must be "
              "satisfied before any development P&L is treated as evidence."]
    return "\n".join(lines) + "\n"


# --- CLI ---------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="jackpot.s6", description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--counts-phaseB", action="store_true",
                      help="Phase B counts only; suppresses all P&L fields")
    mode.add_argument("--dev", action="store_true",
                      help="full development ledger + kill-rule evaluation")
    p.add_argument("--archive-dir", required=True,
                   help="recorded-data archive root (spot/ + rolling/ or options_fixed/)")
    p.add_argument("--sessions", required=True, help="sessions JSON (see engine doc)")
    p.add_argument("--expiry-map", required=True, help="JSON list of expiry dates")
    p.add_argument("--lot-tick", required=True, help="JSON lot/tick table")
    p.add_argument("--fees", required=True, help="JSON fee schedule")
    p.add_argument("--h", type=float, required=True, help="calibrated half-spread, 0<=h<1")
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--out", required=True, help="output directory for ledger.csv + report.md")
    p.add_argument("--contracts", help="optional JSON list of [expiry, strike, side] listed contracts")
    p.add_argument("--listed-strikes", help="optional JSON {expiry: [strikes]}")
    a = p.parse_args(argv)

    from .s6_data import load_inputs  # local import: loaders are file-IO only
    inp = load_inputs(Path(a.archive_dir), Path(a.sessions), Path(a.expiry_map),
                      Path(a.lot_tick), Path(a.fees), a.h,
                      Path(a.contracts) if a.contracts else None,
                      Path(a.listed_strikes) if a.listed_strikes else None)
    start, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    rows = run_engine(inp, start, end)
    mode_name = "counts" if a.counts_phaseB else "dev"
    out = Path(a.out)
    write_ledger(rows, mode_name, out / "ledger.csv")
    report = build_report(rows, mode_name,
                          {"start": a.start, "end": a.end, "h": a.h})
    (out / "report.md").write_text(report)
    gate = phase_b_gate(rows, sorted({r.day.year for r in rows}))
    print(json.dumps({"mode": mode_name, "rows": len(rows),
                      "phase_b_passed": gate["passed"],
                      "censoring": gate["censoring"]}, indent=2))
    if mode_name == "dev":
        print(json.dumps(kill_rule(rows), indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
