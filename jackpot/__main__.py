import argparse, csv, json
from pathlib import Path
from datetime import date
from .data import collect_nse, normalize, dhan_raw
from .research import load, discover, backtest, metrics

def write_rows(path,rows):
    rows=list(rows); path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fields=sorted(set().union(*(r.keys() for r in rows))) if rows else ["status"]
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return rows

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    c=sub.add_parser("collect-nse"); c.add_argument("sessions"); c.add_argument("directory")
    n=sub.add_parser("normalize"); n.add_argument("exchange",choices=["NSE","BSE"]); n.add_argument("directory"); n.add_argument("output")
    d=sub.add_parser("dhan-raw"); d.add_argument("request"); d.add_argument("output")
    r=sub.add_parser("research"); r.add_argument("input"); r.add_argument("sessions"); r.add_argument("output"); r.add_argument("--split",required=True); r.add_argument("--capital",type=float,default=100000); r.add_argument("--risk",type=float,default=.01)
    a=p.parse_args()
    if a.cmd=="collect-nse": collect_nse(Path(a.sessions).read_text().split(),a.directory)
    elif a.cmd=="normalize": print(normalize(a.directory,a.exchange,a.output))
    elif a.cmd=="dhan-raw": dhan_raw(a.request,a.output)
    else:
        bars=load(a.input)
        expected={date.fromisoformat(d) for d in Path(a.sessions).read_text().split()}
        for market in {b.market for b in bars}:
            observed={b.session for b in bars if b.market==market}
            if observed!=expected:
                raise ValueError(f"Incomplete or extra sessions for {market}: {sorted(expected-observed)}")
        split=date.fromisoformat(a.split); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
        # Disjoint periods prevent crossing the split; 21-session warmup required separately.
        report={"mode":"EOD proxy, not executable intraday or validated alpha","split":a.split,"capital":a.capital,"risk":a.risk,"results":{}}
        for name,period in (("development",[b for b in bars if b.session<split]),("holdout",[b for b in bars if b.session>=split])):
            if not period: raise ValueError("Empty split")
            for h in (1,2,3,5):
                labels=write_rows(out/f"{name}-opportunities-{h}.csv",discover(period,h))
                valid=[x for x in labels if x["status"]=="labelled"]
                report["results"][f"{name}/discovery/{h}"]={"labelled":len(valid),"censored":len(labels)-len(valid),**{f"hit_{t}":sum(x[f"hit_{t}"] for x in valid) for t in (50,75,100,150)}}
            for s in ("s1","s2","s3"):
                for t in (.5,1.):
                    rows=backtest(period,s,3,t,.3,a.capital,a.risk)
                    key=f"{name}-{s}-{int(t*100)}"
                    write_rows(out/f"{key}.csv",rows)
                    report["results"][key]=metrics(rows,a.capital)
        (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
        print(json.dumps(report,indent=2,allow_nan=False))
if __name__=="__main__": main()
