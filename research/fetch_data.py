import json,urllib.request as u,sys,time
B='https://data-api.binance.vision/api/v3/'
def g(p): return json.load(u.urlopen(B+p,timeout=30))
info=g('exchangeInfo?permissions=SPOT')['symbols']
gold=[s for s in info if s['baseAsset'] in('PAXG','XAUT') or 'XAU' in s['symbol']]
for s in gold: print(s['symbol'],s['status'],[f for f in s['filters'] if f['filterType'] in('PRICE_FILTER','LOT_SIZE','NOTIONAL')])
for s in [x['symbol'] for x in gold if x['status']=='TRADING']+['BTCUSDT']:
  t=g('ticker/24hr?symbol='+s); d=g('depth?limit=1000&symbol='+s)
  b,a=float(d['bids'][0][0]),float(d['asks'][0][0]); m=(a+b)/2
  dep=lambda x,k:sum(float(p)*float(q) for p,q in x if abs(float(p)/m-1)<k)
  print(s,'last',t['lastPrice'],'qv',t['quoteVolume'],'n',t['count'],'spread_bps',round((a-b)/m*1e4,2),'depth .1%/.5%',dep(d['bids'],.001),dep(d['asks'],.001),dep(d['bids'],.005),dep(d['asks'],.005))
for s in ['PAXGBTC','PAXGUSDT','BTCUSDT','XAUTUSDT']:
 for i in ['1d','1h']:
  st=0 if s!='BTCUSDT' else 1597536000000
  o=[]
  try:
   while True:
    k=g(f'klines?symbol={s}&interval={i}&limit=1000&startTime={st}')
    o+=k
    if len(k)<1000: break
    st=k[-1][0]+1
  except Exception as e: print(s,e)
  if o: json.dump(o,open(f'{sys.argv[1]}/{s}_{i}.json','w')); print(s,i,len(o),time.strftime('%F',time.gmtime(o[0][0]/1e3)),time.strftime('%F',time.gmtime(o[-1][0]/1e3)))
