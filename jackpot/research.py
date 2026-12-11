"""EOD research baseline: close signal -> following open -> later-session exit."""
import csv, math, statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

@dataclass(frozen=True)
class Bar:
    session: date
    exchange: str
    symbol: str
    expiry: date
    strike: float
    side: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    oi: float
    spot: float
    lot: int

    @property
    def key(self):
        return self.exchange,self.symbol,self.expiry,self.strike,self.side
    @property
    def market(self):
        return self.exchange,self.symbol

def load(path):
    bars=[]; seen=set()
    with open(path,newline="") as f:
        for r in csv.DictReader(f):
            # Non-traded contracts are not executable.
            if float(r["volume"] or 0) <= 0:
                continue
            b=Bar(date.fromisoformat(r["session"]),r["exchange"],r["symbol"],
                date.fromisoformat(r["expiry"]),float(r["strike"]),r["side"],
                *[float(r[k]) for k in ("open","high","low","close","volume")],
                float(r["oi"] or 0),float(r["spot"] or 0),int(float(r["lot"] or 0)))
            if (b.exchange,b.symbol) not in {("NSE","NIFTY"),("BSE","SENSEX")} or b.side not in {"CE","PE"}:
                raise ValueError("Invalid instrument")
            if b.session>b.expiry or b.lot<=0 or b.strike<=0 or not all(math.isfinite(x) for x in (b.open,b.high,b.low,b.close,b.spot,b.strike,b.volume,b.oi)):
                raise ValueError("Invalid contract metadata")
            if not 0<b.low<=min(b.open,b.close)<=max(b.open,b.close)<=b.high:
                raise ValueError("Invalid OHLC")
            if (b.key,b.session) in seen:
                raise ValueError("Duplicate exact contract/session")
            seen.add((b.key,b.session)); bars.append(b)
    if not bars:
        raise ValueError("No tradable data")
    return sorted(bars,key=lambda b:(b.session,b.key))

def ema(values,n):
    a=2/(n+1); result=values[0]
    for v in values[1:]:
        result=a*v+(1-a)*result
    return result

def features(history):
    if len(history)<21:
        return None
    p=history[-1]; prev=history[:-1]
    rets=[b/a-1 for a,b in zip(history[-21:-1],history[-20:])]
    recent=statistics.pstdev(rets[-5:]); older=statistics.pstdev(rets[:-5])
    return dict(spot=p,ema9=ema(history[-21:],9),ema20=ema(history[-21:],20),
        compression=recent/max(older,1e-9),break_up=p>max(prev[-5:]),
        break_down=p<min(prev[-5:]),momentum=p/prev[-3]-1,
        prior_change=prev[-1]/prev[-2]-1,change=p/prev[-1]-1,
        volatility=statistics.pstdev(rets))

def signal(f, strategy):
    if strategy=="all":
        return {"CE","PE"}
    if not f:
        return set()
    bull=f["ema9"]>f["ema20"]
    if strategy=="s1":
        return {"CE"} if f["compression"]<0.9 and f["break_up"] else {"PE"} if f["compression"]<0.9 and f["break_down"] else set()
    if strategy=="s2":
        return {"CE"} if bull and f["prior_change"]<0<f["change"] else {"PE"} if not bull and f["prior_change"]>0>f["change"] else set()
    if strategy=="s3":
        return {"CE"} if f["momentum"]<0 and f["change"]>0.008 else {"PE"} if f["momentum"]>0 and f["change"]< -0.008 else set()
    raise ValueError("Unknown strategy; S4/S5 need external point-in-time data")

def candidates(bars,strategy="all"):
    by_market=defaultdict(lambda:defaultdict(list))
    for b in bars:
        by_market[b.market][b.session].append(b)
    for market,days in sorted(by_market.items()):
        history=[]
        for day,chain in sorted(days.items()):
            spots={b.spot for b in chain if b.spot>0}
            if not spots:
                history=[]; continue
            spot=statistics.median(spots)
            if max(spots)-min(spots)>spot*.002:
                raise ValueError("Inconsistent underlying close within chain")
            history.append(spot)
            f=features(history)
            sides=signal(f,strategy)
            eligible=[b for b in chain if b.side in sides and 5<=(b.expiry-day).days<=21 and
                      abs(b.strike/spot-1)<=.012 and b.volume>=10 and b.close>=5]
            # Discovery includes all eligible contracts. Strategy selects one candidate per market-day.
            if strategy!="all":
                eligible=sorted(eligible,key=lambda b:(abs(b.strike/spot-1),abs((b.expiry-day).days-10),-b.volume,b.key))[:1]
            for b in eligible:
                yield b,f

def index_bars(bars):
    by=defaultdict(dict); dates=defaultdict(set)
    for b in bars:
        by[b.key][b.session]=b; dates[b.market].add(b.session)
    return by,{k:sorted(v) for k,v in dates.items()}

def simulate(signal_bar, by, sessions, horizon=3,target=.5,stop=.3,slip=.01,cost_pct=.01):
    """Approximate one-lot EOD OHLC fills; no same-entry-session exit.
    Missing contract bars -> censored, never skip to a later executable date.
    Calendar completeness is caller's responsibility.
    """
    if not (0 <= slip < 1 and 0 <= cost_pct < 1 and 0 < stop < 1 and target > 0 and horizon >= 1):
        raise ValueError("Invalid simulation parameters")
    d=signal_bar.session
    idx=sessions.index(d)
    if idx+1>=len(sessions):
        return {"status":"censored","reason":"no_entry_session"}
    entry_day=sessions[idx+1]
    path=by[signal_bar.key]
    entry=path.get(entry_day)
    if entry is None or entry_day>=signal_bar.expiry:
        return {"status":"censored","reason":"no_entry"}
    if entry.lot!=signal_bar.lot:
        return {"status":"censored","reason":"lot_change"}
    price=entry.open*(1+slip)
    upper=price*(1+target+cost_pct)/(1-slip)
    lower=price*(1-stop+cost_pct)/(1-slip)
    mfe=-1.; mae=math.inf; gap=None
    for n in range(1,horizon+1):
        i=idx+1+n
        if i>=len(sessions):
            return {"status":"censored","reason":"incomplete_horizon"}
        day=sessions[i]
        if day>=entry.expiry:
            return {"status":"censored","reason":"expiry_without_preexpiry_exit"}
        b=path.get(day)
        if b is None or b.lot!=entry.lot:
            return {"status":"censored","reason":"missing_bar_or_lot_change"}
        if gap is None: gap=b.open/price-1
        # MFE/MAE are whole-bar research bounds, not realized excursion before exit.
        mfe=max(mfe,b.high/price-1); mae=min(mae,b.low/price-1)
        if b.open<=lower:
            raw,why=b.open,"gap_stop"
        elif b.open>=upper:
            raw,why=b.open,"gap_target"
        elif b.low<=lower:
            raw,why=lower,"stop"  # conservative if both barriers are touched
        elif b.high>=upper:
            raw,why=upper,"target"
        elif n==horizon or (i+1<len(sessions) and sessions[i+1]>=entry.expiry):
            raw,why=b.close,"time_exit"
        else:
            continue
        sell=raw*(1-slip)
        ret=sell/price-1-cost_pct
        return dict(status="closed",entry_day=entry_day.isoformat(),exit_day=day.isoformat(),
            entry=price,exit=sell,reason=why,net_return=ret,net_pnl=ret*price*entry.lot,
            mfe_bound=mfe,mae_bound=mae,first_gap=gap,lot=entry.lot)
    raise AssertionError("Unreachable")

def discover(bars,horizon=3,slip=.01):
    by,dates=index_bars(bars)
    for b,f in candidates(bars,"all"):
        sessions=dates[b.market]; i=sessions.index(b.session)
        future=sessions[i+1:i+2+horizon]
        # Full horizon only; entry plus at least one subsequent session, before expiry.
        path=[by[b.key].get(d) for d in future]
        if len(path)!=horizon+1 or any(x is None or x.session>=b.expiry or x.lot!=b.lot for x in path):
            yield dict(signal_day=b.session.isoformat(),contract=str(b.key),status="censored")
            continue
        entry=path[0].open*(1+slip)
        highs=[x.high*(1-slip)/entry-1 for x in path[1:]]
        lows=[x.low*(1-slip)/entry-1 for x in path[1:]]
        yield dict(signal_day=b.session.isoformat(),contract=str(b.key),status="labelled",
            side=b.side,symbol=b.symbol,dte=(b.expiry-b.session).days,entry=entry,
            max_return=max(highs),min_return=min(lows),
            **{f"hit_{t}":int(max(highs)>=t/100) for t in (50,75,100,150)},
            **{f"days_to_{t}":next((i+1 for i,v in enumerate(highs) if v>=t/100),None) for t in (50,75,100,150)})

def backtest(bars,strategy,horizon,target,stop,capital=100000,risk=.01,slip=.01,cost=.01):
    if not (capital>0 and 0<risk<=1):
        raise ValueError("Invalid capital or risk")
    by,dates=index_bars(bars); out=[]; blocked_until=None; equity=capital
    # Globally one concurrent position (NIFTY and SENSEX correlated).
    for b,f in sorted(candidates(bars,strategy),key=lambda x:(x[0].session,x[0].key)):
        if blocked_until and b.session<=blocked_until:
            continue
        r=simulate(b,by,dates[b.market],horizon,target,stop,slip,cost)
        if r["status"]!="closed":
            out.append(dict(signal_day=b.session.isoformat(),contract=str(b.key),**r))
            # A missing exit must not allow future positions or optimistic equity.
            if r["reason"] not in {"no_entry","no_entry_session"}:
                break
            continue
        # The budget is evaluated on actual modeled entry; a rejected open is not a fill.
        if r["entry"]*r["lot"]*(1+cost)>equity*risk:
            out.append(dict(signal_day=b.session.isoformat(),contract=str(b.key),status="rejected",reason="premium_budget"))
            continue
        equity+=r["net_pnl"]; blocked_until=date.fromisoformat(r["exit_day"])
        out.append(dict(signal_day=b.session.isoformat(),contract=str(b.key),equity=equity,**r))
    return out

def metrics(rows,capital):
    closed=[r for r in rows if r["status"]=="closed"]
    wins=[r["net_pnl"] for r in closed if r["net_pnl"]>0]
    losses=[r["net_pnl"] for r in closed if r["net_pnl"]<0]
    peak=capital; dd=0
    for r in closed:
        peak=max(peak,r["equity"]); dd=max(dd,1-r["equity"]/peak)
    return dict(trades=len(closed),censored=sum(r["status"]=="censored" for r in rows),
        rejected=sum(r["status"]=="rejected" for r in rows),net_pnl=sum(r["net_pnl"] for r in closed),
        win_rate=len(wins)/len(closed) if closed else None,
        profit_factor=sum(wins)/-sum(losses) if losses else None,
        mean_return=statistics.mean(r["net_return"] for r in closed) if closed else None,
        target_hit_rate=sum(r["reason"] in {"target","gap_target"} for r in closed)/len(closed) if closed else None,
        realized_drawdown=dd,worst_return=min((r["net_return"] for r in closed),default=None))
