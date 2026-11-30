"""Download free HistData.com spot gold (XAUUSD) 1-minute bars, one yearly file per year 2010-2024, into data/xau_hist/
(a separate folder, so no existing backtest that globs data/histdata changes). For lab batch 54.
Raw files go to the private repo only (HistData publishes no licence to redistribute); data/xau_hist/MANIFEST.json
records names, sizes and hashes."""
import os, sys, re, json, time, hashlib, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_data import get, ROOT
OUT = os.path.join(ROOT, 'data', 'xau_hist'); os.makedirs(OUT, exist_ok=True); MAN = os.path.join(OUT, 'MANIFEST.json')
man = json.load(open(MAN)) if os.path.exists(MAN) else {'source': 'HistData.com XAUUSD 1-minute bars (free). Times are EST, no daylight saving. Raw files in the private repo drusiyani/argon-data.', 'files': {}}
bad = 0
for y in range(2010, 2025):
    name = f'XAUUSD_{y}.zip'; p = os.path.join(OUT, name)
    if name in man['files'] and os.path.exists(p): continue
    page = f'https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/xauusd/{y}'
    try:
        tk = re.search(r'id="tk" value="([^"]+)"', get(page).decode()).group(1)
        z = get('https://www.histdata.com/get.php', urllib.parse.urlencode(dict(tk=tk, date=y, datemonth=y, platform='ASCII', timeframe='M1', fxpair='XAUUSD')).encode(), page)
    except Exception as e: print('failed', y, e, flush=True); bad += 1; continue
    if z[:2] != b'PK': print('not a zip', y, len(z), flush=True); bad += 1; continue
    open(p, 'wb').write(z); man['files'][name] = dict(bytes=len(z), sha256=hashlib.sha256(z).hexdigest())
    json.dump(man, open(MAN, 'w'), indent=1); print('ok', name, len(z), flush=True); time.sleep(2)
sys.exit(1 if bad else 0)
