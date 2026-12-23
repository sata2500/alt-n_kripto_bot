"""Test verisini indirir: python3 research/fetch_data.py research/data"""
import json,sys,time,urllib.request as u
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; B='https://data-api.binance.vision/api/v3/'; H={'User-Agent':'Mozilla/5.0'}
def get(url): return u.urlopen(u.Request(url,headers=H),timeout=30).read()
def klines(job):
    s,i,out,start=job; st,o=start,[]
    while True:
        k=json.loads(get(f'{B}klines?symbol={s}&interval={i}&limit=1000&startTime={st}')); o+=k
        if len(k)<1000: break
        st=k[-1][0]+1
    json.dump(o,open(f'{D}/{out}.json','w')); return f'{out}: {len(o)} mum'
def yahoo(job):
    s,out=job
    open(f'{D}/{out}.json','wb').write(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1388534400&period2={int(time.time())}&interval=1d')); return out
def spread(s):
    d=json.loads(get(f'{B}depth?limit=1000&symbol={s}')); b,a=float(d['bids'][0][0]),float(d['asks'][0][0]); m=(a+b)/2
    q=lambda x:round(sum(float(p)*float(v) for p,v in x if abs(float(p)/m-1)<.001),2)
    return f"{s}: spread {(a-b)/m*1e4:.2f} bp, %0,1 derinlik {q(d['bids'])} / {q(d['asks'])}"
Y20=1597536000000
jobs=[(s,i,f'{s}_{i}',Y20 if s=='BTCUSDT' else 0) for s in ('PAXGBTC','PAXGUSDT','BTCUSDT','XAUTUSDT') for i in ('1d','1h')]
jobs+=[('USDTTRY','1d','USDTTRY_1d',0),('BTCUSDT','1d','BTCUSDT_full_1d',0)]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(klines,jobs): print(r)
    for r in ex.map(yahoo,(('GC=F','gc'),('BTC-USD','btcy'))): print(r)
    for r in ex.map(spread,('BTCUSDT','PAXGUSDT','XAUTUSDT','PAXGBTC')): print(r)
