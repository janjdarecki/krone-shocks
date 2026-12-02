"""Download every input of the notebook into data/raw/ and record what was downloaded.

All sources are public and need no key:
- ECB Data Portal API: EUR/DKK reference rate, country and euro-area CISS and SovCISS (new methodology),
  1-year AAA government spot yield, ECB deposit facility rate, TARGET balances by country.
- Danmarks Nationalbank tables on Statistics Denmark's StatBank API: FX interventions, current-account rate.
- Cboe: VIX daily history.
- STOXX: VSTOXX daily history.

One request at a time, with a pause between requests. Re-running overwrites the files and the manifest.
Usage: python fetch_data.py
"""
import hashlib
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAW = Path(__file__).resolve().parent / "data" / "raw"
UA = {"User-Agent": "research-script"}
ECB = "https://data-api.ecb.europa.eu/service/data/"

COUNTRIES = ["DE", "ES", "FR", "IT", "NL"]   # the five countries in the paper's spread measure

ECB_SERIES = {
    "eurdkk": "EXR/D.DKK.EUR.SP00.A",                                  # DKK per EUR, reference rate
    "ciss_ea": "CISS/D.U2.Z0Z.4F.EC.SS_CIN.IDX",                       # new CISS, euro area
    **{f"ciss_{c.lower()}": f"CISS/D.{c}.Z0Z.4F.EC.SS_CIN.IDX" for c in COUNTRIES},
    "sovciss_ea": "CISS/D.U2.Z0Z.4F.EC.SOV_GDPWN.IDX",                 # new SovCISS, euro area, GDP-weighted
    **{f"sovciss_{c.lower()}": f"CISS/D.{c}.Z0Z.4F.EC.SOV_CIN.IDX" for c in COUNTRIES},
    "aaa_1y": "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_1Y",                    # 1y spot yield, AAA euro-area governments
    "ecb_dfr": "FM/D.U2.EUR.4F.KR.DFR.LEV",                            # ECB deposit facility rate
    **{f"tgb_{c.lower()}": f"TGB/M.{c}.N.A094T.U2.EUR.A" for c in COUNTRIES},  # TARGET balance, EUR mn, monthly average
}
# DNB tables on StatBank: {file: (table, variables)}
STATBANK = {
    "dnb_interventions": ("DNVALI", {"INSTRUMENT": ["N7"], "Tid": ["*"]}),  # net purchase of foreign currency
    "dnb_rates": ("DNRENTD", {"INSTRUMENT": ["OFONAA"], "LAND": ["DK"], "OPGOER": ["E"], "Tid": ["*"]}), # current-account rate
}
FILES = {
    "vix.csv": "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
    "vstoxx.txt": "https://www.stoxx.com/document/Indices/Current/HistoricalData/h_v2tx.txt",
}


def get(url, timeout=180, data=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **({"Content-Type": "application/json"} if data else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = r.read()
    time.sleep(1.0)
    return out


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {"downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": {}}
    jobs = [(f"{n}.csv", f"{ECB}{k}?format=csvdata&detail=dataonly") for n, k in ECB_SERIES.items()]
    jobs += list(FILES.items())
    for name, (table, variables) in STATBANK.items():
        body = {"table": table, "format": "BULK", "lang": "en", "variables": [{"code": k, "values": v} for k, v in variables.items()]}
        jobs.append((f"{name}.csv", ("https://api.statbank.dk/v1/data", json.dumps(body).encode())))
    for fname, url in jobs:
        url, data = url if isinstance(url, tuple) else (url, None)
        b = get(url, data=data)
        (RAW / fname).write_bytes(b)
        manifest["files"][fname] = {"url": url, "post": data.decode() if data else None, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
        print(f"{fname:20s} {len(b):>10,} bytes")
    (RAW / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
