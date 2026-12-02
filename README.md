# Euro-area sovereign stress and the Danish krone

Two notebooks that extend Grønlund and Steffensen (2026), *Global uncertainty, Danish kroner and safe havens*, Danmarks Nationalbank Staff Paper No. 5. Public data only.

## Contents

| File | What |
|---|---|
| `krone_periphery_core.ipynb` | Reproduces the paper's VSTOXX and CISS results, splits the CISS and the SovCISS into periphery and core, DNB's reaction, conclusions |
| `target_krone.ipynb` | Periphery capital flight (ECB TARGET balances) against krone strengthening and DNB FX purchases, monthly |
| `fetch_data.py` | Downloads every input into `data/raw/` and writes `data/raw/MANIFEST.json` (URL, time, size, SHA-256) |
| `requirements.txt` | Python packages |

## How to run

```
pip install -r requirements.txt
python fetch_data.py          # optional: the notebooks run it if data/raw/ is missing
jupyter notebook krone_periphery_core.ipynb
jupyter notebook target_krone.ipynb
```

Run the notebooks from this folder. They rebuild every table and chart from the raw files.

## Data

All inputs are public and need no key:

- ECB Data Portal: EUR/DKK reference rate, CISS and SovCISS by country, 1-year AAA government yield, deposit facility rate, TARGET balances by country.
- Danmarks Nationalbank tables on Statistics Denmark's StatBank: FX interventions, current-account rate.
- Cboe: VIX.
- STOXX: VSTOXX.

Series keys and URLs are in `fetch_data.py`. `data/raw/` is excluded from version control; `fetch_data.py` recreates it. Providers revise past data, so a fresh download can move some results in the second decimal. Check each provider's terms before redistributing the downloaded files.
