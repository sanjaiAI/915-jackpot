"""Archive loaders for the S6-OD2 engine (jackpot/s6.py).

Reads the recorded-data archive layout used on fewg-vm
(/opt/fewg/recorded-data/915-dev/):

  spot/<YYYY-MM-DD>.json.gz
      {"kind":"nifty_spot_candles", "columns":["timestamp","open","high",
       "low","close","volume"], "candles":[[epoch,...], ...]}
      Spot epochs are interval-END stamps (09:16..15:29): the 09:16-stamped
      candle covers [09:15,09:16) (spec s.2). Loader converts stamp T to
      interval start T-60s.

  rolling/<YYYY-MM-DD>/off{+00|-03}_<CE|PE>_c<1|2>.json.gz
      {"kind":"nifty_rolling_option_candles", "columns":["timestamp","open",
       "high","low","close","volume","oi","iv","spot","strike"], ...}
      Rolling epochs are interval-START stamps (09:15..15:29). Fixed-contract
      series are reconstructed per minute by selecting, across offset files of
      the correct expiry code, the candle whose strike column equals the
      target strike. A minute with no matching strike is absent (out of the
      ATM+-500 reconstruction band); conflicting duplicates across offsets mark
      the minute invalid (never silently chosen).

  options_fixed/<YYYY-MM-DD>/<expiry>_<strike>_<side>.json.gz   (optional)
      Same candle-array shape as spot but interval-START stamps. Preferred
      over rolling reconstruction when present for a contract/date.

Expiry code for reconstruction: code(expiry, session) = 1 + number of listed
expiries in [session, expiry). Code 1 is the nearest expiry on/after the
session date (on expiry day, that day's expiry is code 1).

All loaders are read-only and offline. No raw archive data is copied into the
repository; only derived ledgers/reports are outputs.
"""
from __future__ import annotations

import gzip
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .s6 import Bar, EngineInputs, FeeSchedule, LotTick, Session

IST = ZoneInfo("Asia/Kolkata")


def _load_json_gz(path: Path) -> dict:
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as f:
            return json.load(f)
    return json.loads(path.read_text())


def _minute_of_day(epoch: int) -> int:
    dt = datetime.fromtimestamp(epoch, IST)
    return dt.hour * 60 + dt.minute


def _bars_from_candles(obj: dict, end_stamped: bool) -> dict[int, Bar]:
    cols = obj["columns"]
    idx = {c: i for i, c in enumerate(cols)}
    out: dict[int, Bar] = {}
    for c in obj["candles"]:
        m = _minute_of_day(int(c[idx["timestamp"]]))
        if end_stamped:
            m -= 1
        bar = Bar(minute=m, open=float(c[idx["open"]]), high=float(c[idx["high"]]),
                  low=float(c[idx["low"]]), close=float(c[idx["close"]]))
        if m in out and out[m] != bar:
            # conflicting duplicate: mark unusable, never pick a winner
            out[m] = Bar(minute=m, open=float("nan"), high=float("nan"),
                         low=float("nan"), close=float("nan"))
        else:
            out[m] = bar
    return out


def load_spot(archive: Path) -> dict[date, dict[int, Bar]]:
    spot: dict[date, dict[int, Bar]] = {}
    spot_dir = archive / "spot"
    if not spot_dir.is_dir():
        return spot
    for p in sorted(spot_dir.glob("*.json.gz")) + sorted(spot_dir.glob("*.json")):
        try:
            d = date.fromisoformat(p.name.split(".")[0])
        except ValueError:
            continue
        spot[d] = _bars_from_candles(_load_json_gz(p), end_stamped=True)
    return spot


def expiry_code(expiries: list[date], expiry: date, session: date) -> int:
    return 1 + sum(1 for e in expiries if session <= e < expiry)


def reconstruct_fixed_day(archive: Path, expiries: list[date], expiry: date,
                          strike: float, side: str, session: date) -> dict[int, Bar] | None:
    """Reconstruct one fixed contract's bars for one session from rolling
    offset files. Returns None when the rolling directory/files are absent."""
    fixed = archive / "options_fixed" / session.isoformat() / \
        f"{expiry.isoformat()}_{int(strike)}_{side}.json.gz"
    if fixed.exists():
        return _bars_from_candles(_load_json_gz(fixed), end_stamped=False)
    day_dir = archive / "rolling" / session.isoformat()
    if not day_dir.is_dir():
        return None
    code = expiry_code(expiries, expiry, session)
    files = sorted(day_dir.glob(f"off*_{side}_c{code}.json.gz"))
    if not files:
        return None
    out: dict[int, Bar] = {}
    for p in files:
        obj = _load_json_gz(p)
        cols = obj["columns"]
        idx = {c: i for i, c in enumerate(cols)}
        if "strike" not in idx:
            continue
        for c in obj["candles"]:
            if float(c[idx["strike"]]) != float(strike):
                continue
            m = _minute_of_day(int(c[idx["timestamp"]]))
            bar = Bar(minute=m, open=float(c[idx["open"]]), high=float(c[idx["high"]]),
                      low=float(c[idx["low"]]), close=float(c[idx["close"]]))
            if m in out and out[m] != bar:
                out[m] = Bar(minute=m, open=float("nan"), high=float("nan"),
                             low=float("nan"), close=float("nan"))
            else:
                out[m] = bar
    return out


class RollingOptions(dict):
    """Lazy options mapping: reconstructs (expiry, strike, side, date) on first
    access so a multi-year run only reads files it actually needs."""

    def __init__(self, archive: Path, expiries: list[date]):
        super().__init__()
        self.archive = archive
        self.expiries = expiries

    def get(self, key, default=None):  # type: ignore[override]
        if key not in self:
            expiry, strike, side, session = key
            bars = reconstruct_fixed_day(self.archive, self.expiries, expiry,
                                         strike, side, session)
            if bars is None:
                return default
            self[key] = bars
        return super().get(key, default)


def load_inputs(archive: Path, sessions_path: Path, expiry_map_path: Path,
                lot_tick_path: Path, fees_path: Path, h: float,
                contracts_path: Path | None = None,
                listed_strikes_path: Path | None = None) -> EngineInputs:
    sessions = [Session(day=date.fromisoformat(s["date"]), kind=s.get("kind", "regular"))
                for s in json.loads(sessions_path.read_text())]
    expiries = [date.fromisoformat(e) for e in json.loads(expiry_map_path.read_text())]
    lot_tick = [LotTick(
                    effective_from=date.fromisoformat(
                        x.get("expiry_from") or x["effective_from"]),
                    lot=int(x["lot"]), tick=float(x["tick"]),
                    expiry_to=(date.fromisoformat(x["expiry_to"])
                               if x.get("expiry_to") else None))
                for x in json.loads(lot_tick_path.read_text())]
    fees = FeeSchedule.from_json(json.loads(fees_path.read_text()))
    contracts = None
    if contracts_path:
        contracts = {(date.fromisoformat(e), float(s), side)
                     for e, s, side in json.loads(contracts_path.read_text())}
    listed = None
    if listed_strikes_path:
        listed = {date.fromisoformat(k): [float(x) for x in v]
                  for k, v in json.loads(listed_strikes_path.read_text()).items()}
    return EngineInputs(sessions=sessions, spot=load_spot(archive),
                        options=RollingOptions(archive, expiries), expiries=expiries,
                        lot_tick=lot_tick, h=h, fees=fees, contracts=contracts,
                        listed_strikes=listed)
