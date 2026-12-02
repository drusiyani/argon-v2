"""Download DAILY bars (DAILY_SET=gc_zn: gold + 10y Treasury, front by volume; DAILY_SET=fx: five CME currency futures,
front by volume plus nearest/next by calendar for the carry basis), June 2010 to end of
last month, into data/extra/ (not read by the book or farm). For the trend-sleeve lab idea.
Quote first, stop above DAILY_MAX_USD (default $1; quoted $0.10 on 28 Nov 2026). Each file checked (symbol, no
duplicate days, enough rows) before saving; never downloaded twice (data/extra/MANIFEST.json)."""
import os,sys,json,gzip,hashlib,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fetch_databento as fd
OUT=os.path.join(fd.ROOT,'data','commod' if os.environ.get('DAILY_SET')=='commod' else 'extra'); os.makedirs(OUT,exist_ok=True); MAN=os.path.join(OUT,'MANIFEST.json')
MAX=float(os.environ.get('DAILY_MAX_USD','2.5' if os.environ.get('DAILY_SET')=='commod' else '1'))   # commod quoted $2.09 on 2 Dec 2026 (Dru OK'd the download)
A='2010-06-07'; B=dt.date.today().replace(day=1).isoformat()
FX=('6E','6J','6B','6A','6C')   # euro, yen, pound, Aussie, Canadian dollar vs USD (CME currency futures)
# 16 CME physical commodities, first three contracts by calendar (c.0/c.1/c.2) for the basis tests (b61, Gemini 2 Dec 2026)
COM=('CL','HO','RB','NG','GC','SI','HG','PL','ZC','ZS','ZW','KE','ZM','ZL','LE','HE')
SETS={'curve':[('ZT','ZT.v.0','ZT_daily.csv.gz'),('ZB','ZB.v.0','ZB_daily.csv.gz')],
      'gc_zn':[('GC','GC.v.0','GC_daily.csv.gz'),('ZN','ZN.v.0','ZN_daily.csv.gz')],
      'fx':[(m,f'{m}.v.0',f'{m}_daily.csv.gz') for m in FX]+[(m,f'{m}.c.{i}',f'{m}_c{i}_daily.csv.gz') for m in FX for i in (0,1)],
      'commod':[(m,f'{m}.c.{i}',f'{m}_c{i}_daily.csv.gz') for m in COM for i in (0,1,2)]}
JOBS=SETS[os.environ.get('DAILY_SET','gc_zn')]
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
P=lambda sym:dict(fd.params(sym,A,B),schema='ohlcv-1d')
def check(raw,sym):
    lines=raw.decode().splitlines();h=lines[0].split(',');it,isym=h.index('ts_event'),h.index('symbol');ts=[];syms=set()
    for ln in lines[1:]: r=ln.split(',');ts.append(r[it][:10]);syms.add(r[isym])
    if syms!={sym}: return None,f'symbols {sorted(syms)[:3]}'
    if len(set(ts))!=len(ts): return None,'duplicate days'
    if len(ts)<3500: return None,f'only {len(ts)} rows'
    return dict(rows=len(ts),first=min(ts),last=max(ts),schema='ohlcv-1d'),None
if __name__=='__main__':
    if not fd.KEY: print('No DATABENTO_API_KEY'); sys.exit(1)
    man=json.load(open(MAN)) if os.path.exists(MAN) else {'files':{}}
    todo=[j for j in JOBS if not (j[2] in man['files'] and os.path.exists(os.path.join(OUT,j[2])))]
    if not todo: print('already downloaded'); sys.exit(0)
    # Group by symbol type (.v.0 / .c.0 / .c.1): in one call, two aliases for the SAME contract (e.g. 6B.v.0 and 6B.c.0)
    # come back as one row under one name, so the other file loses those days. Different roots never clash.
    groups={}
    for j in todo: groups.setdefault(j[1].split('.',1)[1],[]).append(j)
    cost=sum(float(fd.call('metadata.get_cost',P(','.join(s for m,s,n in g)))) for g in groups.values())
    print(f'quote ${cost:.4f} for {len(todo)} files in {len(groups)} calls',flush=True)
    if cost>MAX: print('over the cap, stopping'); sys.exit(1)
    bad=0
    def get(syms,a,b):                                       # long calls time out mid-stream: 4-year chunks, 3 tries each
        for t in range(3):
            try: return fd.call('timeseries.get_range',dict(fd.params(syms,a,b),schema='ohlcv-1d',encoding='csv',pretty_px='true',pretty_ts='true',map_symbols='true',compression='none'),raw=True).decode().splitlines()
            except Exception as e: print('retry',a,b,type(e).__name__,flush=True)
        raise SystemExit(f'download failed {a}..{b}')
    cuts=[A]+[f'{y}-01-01' for y in range(2014,int(B[:4])+1,4)]+[B]
    for g in groups.values():
        lines=[]
        for a,b in zip(cuts,cuts[1:]):
            part_lines=get(','.join(s for m,s,n in g),a,b); print('chunk',a,b,len(part_lines)-1,'rows',flush=True)
            lines+=part_lines if not lines else part_lines[1:]
        head=lines[0]; isym=head.split(',').index('symbol'); by={}
        for ln in lines[1:]: by.setdefault(ln.split(',')[isym],[]).append(ln)
        for m,s,name in g:
            part=('\n'.join([head]+by.get(s,[]))+'\n').encode()
            info,err=check(part,s)
            if not info: print('check failed',name,err,flush=True); bad+=1; continue
            p=os.path.join(OUT,name)
            with gzip.open(p,'wb') as f: f.write(part)
            man['files'][name]=dict(info,sha256=sha(p)); json.dump(man,open(MAN,'w'),indent=1); print('ok',name,info,flush=True)
    man['daily_quote_usd_'+os.environ.get('DAILY_SET','gc_zn')]=round(cost,4); json.dump(man,open(MAN,'w'),indent=1); sys.exit(1 if bad else 0)
