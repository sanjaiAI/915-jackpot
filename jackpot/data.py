"""Normalize exchange end-of-day data without inferring contract expiry."""
import csv, io, json, hashlib, os, time, urllib.request, zipfile
from datetime import date
from pathlib import Path

FIELDS = ("session","exchange","symbol","expiry","strike","side","open","high","low","close","volume","oi","spot","lot","source")
URL = "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{}_F_0000.csv.zip"

def read_udiff(path, exchange):
    path = Path(path)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".csv")]
            if len(names) != 1:
                raise ValueError(f"Expected one CSV: {path}")
            content = z.read(names[0]).decode("utf-8-sig")
    else:
        content = path.read_text(encoding="utf-8-sig")
    for r in csv.DictReader(io.StringIO(content)):
        sym = r["TckrSymb"].strip().upper()
        side = r["OptnTp"].strip().upper()
        if sym not in {"NIFTY","SENSEX"} or side not in {"CE","PE"}:
            continue
        if (exchange, sym) not in {("NSE","NIFTY"),("BSE","SENSEX")}:
            continue
        row = dict(session=r["TradDt"], exchange=exchange, symbol=sym,
                   expiry=r["XpryDt"], strike=r["StrkPric"], side=side,
                   open=r["OpnPric"], high=r["HghPric"], low=r["LwPric"],
                   close=r["ClsPric"], volume=r["TtlTradgVol"], oi=r["OpnIntrst"],
                   spot=r.get("UndrlygPric",""), lot=r.get("NewBrdLotQty",""),
                   source=path.name)
        yield row

def collect_nse(sessions, directory):
    """Explicit official session list, no guessing holidays; fail on missing file."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for session in sessions:
        day = date.fromisoformat(session)
        url = URL.format(day.strftime("%Y%m%d"))
        path = directory / url.rsplit("/",1)[-1]
        if not path.exists():
            request = urllib.request.Request(url, headers={"User-Agent":"915-jackpot research/0.1"})
            with urllib.request.urlopen(request, timeout=30) as resp:
                raw = resp.read()
            if not zipfile.is_zipfile(io.BytesIO(raw)):
                raise ValueError(f"Not an exchange ZIP: {session}")
            path.write_bytes(raw)
            time.sleep(1)
        rows = list(read_udiff(path, "NSE"))
        if not rows or {r["session"] for r in rows} != {session}:
            raise ValueError(f"Missing or wrong-date records: {session}")
    manifest = [{"file":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in sorted(directory.glob("*.zip"))]
    (directory/"manifest.json").write_text(json.dumps(manifest,indent=2))

def normalize(directory, exchange, output):
    directory, output = Path(directory), Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    paths = sorted(p for p in directory.iterdir() if p.suffix in {".zip",".csv"})
    if not paths:
        raise ValueError("No exchange files")
    count = 0
    with output.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader()
        for path in paths:
            for row in read_udiff(path,exchange):
                w.writerow(row); count += 1
    if not count:
        raise ValueError("No matching index options")
    return count

def dhan_raw(request_file, output):
    """Save authenticated rolling response locally only; expiry mapping not guessed."""
    token=os.environ["DHAN_ACCESS_TOKEN"]
    payload=json.loads(Path(request_file).read_text())
    request=urllib.request.Request("https://api.dhan.co/v2/charts/rollingoption",
        data=json.dumps(payload).encode(),headers={"access-token":token,"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=60) as response:
        raw=response.read()
    obj=json.loads(raw)
    if not obj.get("data"):
        raise ValueError("No Dhan data returned")
    path=Path(output); path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw)
