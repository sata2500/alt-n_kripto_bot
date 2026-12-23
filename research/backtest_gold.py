"""Altın (gram) cinsinden test: getiri 1.0 = hiç işlem yapmadan altın tutmak."""
import json,sys,numpy as np,pandas as pd
D=sys.argv[1]
def Y(f):
    r=json.load(open(f'{D}/{f}'))['chart']['result'][0]
    s=pd.Series(r['indicators']['quote'][0]['close'],index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna(); return s[~s.index.duplicated(keep='last')]
def K(f):
    k=json.load(open(f'{D}/{f}')); s=pd.Series([float(r[4]) for r in k],index=pd.to_datetime([r[0] for r in k],unit='ms')); return s[~s.index.duplicated()]
def sig(x,N,buf=.03):
    m=x.rolling(N).mean(); d=(x-m).values; o=np.zeros(len(x)); c=False
    for t in range(len(x)):
        if not np.isnan(d[t]):
            if d[t]>buf: c=True
            elif d[t]<-buf: c=False
        o[t]=c
    return o
def sim(ratio,s,w,cost=.003,lag=0,band=.1):
    """ratio=BTC/altın. cost: BTC<->altın çevriminin toplam maliyeti (2 bacak x 15bp). Altın cinsinden sermaye."""
    r=ratio.pct_change().shift(-1).fillna(0).values; s=np.r_[np.zeros(lag),s[:len(s)-lag]] if lag else s
    e=1;x=0;E=np.empty(len(r));n=0
    for t in range(len(r)):
        g=w*s[t]
        if (g==0 and x>0) or (g>0 and x==0) or abs(g-x)>band: e*=1-abs(g-x)*cost; x=g; n+=1
        p=1+x*r[t]; e*=p; x=x*(1+r[t])/p; E[t]=e
    return pd.Series(E,ratio.index),n
def st(E):
    y=len(E)/365; roll=(E/E.shift(365)-1).dropna()
    base=np.r_[1,E.values]
    return [ (E.iloc[-1])**(1/y)-1,(base/np.maximum.accumulate(base)-1).min(),roll.median(),roll.min(),(roll<0).mean(),(roll>=.10).mean()]
def cut(E,a,b): x=E[a:b]; return x/x.iloc[0]
H=f"{'':30}{'yıllık':>8}{'düşüş':>7}{'1y med':>8}{'1y en kötü':>11}{'1y<0':>6}{'>=%10':>6}  işlem"
def row(k,E,n=''): a=st(E); print(f'{k:30}{a[0]:8.1%}{a[1]:7.0%}{a[2]:8.1%}{a[3]:11.0%}{a[4]:6.0%}{a[5]:6.0%}  {n}')
g=Y('gc.json'); b=Y('btcy.json'); long=(b/g.reindex(b.index,method='ffill')).dropna()
long=long[:'2026-12-21']
p=K('PAXGUSDT_1d.json'); bb=K('BTCUSDT_full_1d.json'); tok=(bb/p).dropna()[:'2026-12-21']
W=(.1,.2,.3,.5,1)
if 1:
    s=sig(np.log(long),100)
    for nm,a,z in (('2014-09..2020-08 (kural seçilirken bakılmamış)','2014','2020-08-27'),('2020-08..2026-12','2020-08-28','2026'),('tümü','2014','2026')):
        print('\n== gerçek altın',nm); print(H)
        bh=long/long.iloc[0]
        for w in W:
            E,n=sim(long,s,w); row(f'altın + trendde BTC %{w*100:.0f}',cut(E,a,z),n if a=='2014' and z=='2026' else '')
        row('sürekli %20 BTC (dengeli)',cut(sim(long,np.ones(len(long)),.2,band=.05)[0],a,z)); row('hep BTC',cut(bh,a,z))
    s=sig(np.log(tok),100); print('\n== PAXG token verisi'); print(H)
    for w in W: E,n=sim(tok,s,w); row(f'PAXG + trendde BTC %{w*100:.0f}',E,n)
    print('\nyıl yıl gram değişimi (gerçek altın)')
    s=sig(np.log(long),100)
    for w in (.2,.3,.5): 
        E,_=sim(long,s,w); y=E.groupby(E.index.year).last(); print(w,' '.join(f'{i}:{v:+.0%}' for i,v in (y/y.shift(1).fillna(1)-1).items()))
    print('\nparametre: N -> yıllık, düşüş [2014-20 | 2020-26], w=%30')
    for N in (30,50,75,100,150,200):
        E,n=sim(long,sig(np.log(long),N),.3); a,c=st(cut(E,'2014','2020-08-27')),st(cut(E,'2020-08-28','2026')); print(N,f'{a[0]:.1%} {a[1]:.0%} | {c[0]:.1%} {c[1]:.0%} n={n}')
    print('\nduyarlılık w=%30 N=100 (2020-26 yıllık):',{f'cost{c} lag{l}':f"{st(cut(sim(long,s,.3,c,l)[0],'2020-08-28','2026'))[0]:.1%}" for c in (.002,.003,.006) for l in (0,1)})
    # blok bootstrap: 1 yıllık ve 3 yıllık gram sonucu, 2020-26 ve tümü
    rng=np.random.default_rng(1)
    for nm,a in (('2018-26','2018'),('2020-26','2020-08-28')):
        for w in (.2,.3,.5):
            x=np.diff(np.log(cut(sim(long,s,w)[0],a,'2026').values))
            for yr in (1,3):
                L=365*yr; q=np.array([x[((rng.integers(0,len(x),L//30+1)[:,None]+np.arange(30)).ravel()[:L])%len(x)].sum() for _ in range(5000)])/yr
                print('bootstrap',nm,f'w={w} {yr}y yıllık %5/50/95',(np.exp(np.percentile(q,[5,50,95]))-1).round(3),'P(<0)',round((q<0).mean(),2),'P(>=10%)',round((q>=np.log(1.1)).mean(),2))
# takip kalitesi
print('\n== token vs gerçek altın (COMEX, işlem günleri)')
x=K('XAUTUSDT_1d.json')
for nm,t in (('PAXG',p),('XAUT',x)):
    j=g.index.intersection(t.index); j=j[j>='2020-09']; d=t[j]/g[j]-1; wk=lambda z:z[j].iloc[::5].pct_change().dropna()
    print(nm,'fark medyan/%5/%95/min/max bp',(d.quantile([.5,.05,.95,0,1])*1e4).round(0).tolist(),'haftalık korelasyon',round(np.corrcoef(wk(t),wk(g))[0,1],3),'dönem getirisi token/altın',round(t[j].iloc[-1]/t[j].iloc[0]-1,3),round(g[j].iloc[-1]/g[j].iloc[0]-1,3))
j=g.index.intersection(p.index);d=(p[j]/g[j]-1).abs()
print('yıllık |fark| medyan bp',(d.groupby(d.index.year).median()*1e4).round(0).to_dict())
u=K('USDTTRY_1d.json'); gt=(p*u).dropna(); 
print('\n== TL: yıl sonu değişim'); y=lambda z:(z.groupby(z.index.year).last().pct_change()*100).round(0).to_dict()
print('USD/TL',y(u));print('gram altın TL (PAXG)',y(gt)); 
for q in (1,2,3): print(q,'yıl yıllık: USDTRY',round((u.iloc[-1]/u.iloc[-1-365*q])**(1/q)-1,3),'altın TL',round((gt.iloc[-1]/gt.iloc[-1-365*q])**(1/q)-1,3))
