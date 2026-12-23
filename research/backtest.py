import json,sys,numpy as np,pandas as pd
D=sys.argv[1]
def L(s,i='1d'):
    k=json.load(open(f'{D}/{s}_{i}.json')); d=pd.DataFrame([[float(x) for x in r[1:6]] for r in k],columns=list('ohlcv'),index=pd.to_datetime([r[0] for r in k],unit='ms')); return d[~d.index.duplicated()]
b,g=L('BTCUSDT'),L('PAXGUSDT'); ix=b.index.intersection(g.index)[:-1]; b,g=b.loc[ix],g.loc[ix]
R=np.c_[(b.o.shift(-1)/b.o-1),(g.o.shift(-1)/g.o-1)][:-1]   # open->open
C=np.c_[b.c,g.c][:len(R)]; T=ix[:len(R)]; n=len(R)
lr=np.log(C[:,0]/C[:,1])
print('period',T[0].date(),T[-1].date(),'corr daily',round(np.corrcoef(R.T)[0,1],3),'annvol',(R.std(0)*np.sqrt(365)).round(3))
def sim(target,band=0.,cost=.0015):
    """target[t] uses closes<=t-1, executed at open t. weights (btc,gold), rest USDT. cost per unit turnover (each leg)."""
    w=np.zeros(2); eq=1.; E=np.empty(n); tr=0; to=0
    for t in range(n):
        x=target[t]
        if t==0 or np.abs(x-w).max()>band+1e-9:
            # all trades route through USDT
            q=np.abs(x-w).sum(); eq*=1-q*cost; to+=q; tr+=1; w=x.copy()
        p=1+w@R[t]; eq*=p; w=w*(1+R[t])/p; E[t]=eq
    return E,tr,to
def st(E,a=0,z=None):
    e=np.r_[1. if a==0 else E[a-1],E[a:z]]; r=e[1:]/e[:-1]-1; y=len(r)/365
    return dict(cagr=(e[-1]/e[0])**(1/y)-1,vol=r.std()*365**.5,sharpe=r.mean()/r.std()*365**.5,mdd=(e/np.maximum.accumulate(e)-1).min(),mult=e[-1]/e[0])
con=lambda x:np.tile(x,(n,1)).astype(float)
def shift(sig,d): # sig at close t -> open t+1
    o=np.tile(d,(n,1)).astype(float); o[1:]=sig[:-1]; return o
def switch(N,buf=0.):
    s=pd.Series(lr); m=s.rolling(N).mean(); o=np.tile([.5,.5],(n,1)); cur=None
    for t in range(n):
        if np.isnan(m[t]): continue
        d=s[t]-m[t]
        if cur is None: cur=d>0
        elif d>buf: cur=True
        elif d<-buf: cur=False
        o[t]=[1,0] if cur else [0,1]
    return shift(o,[.5,.5])
def tilt(N,lo=.2,hi=.8,buf=.03):
    x=switch(N,buf); return np.where(x==1,hi,np.where(x==0,lo,x))
def dual(N): # each asset in only when above own MA, else USDT; 50/50 sleeves
    m=pd.DataFrame(C).rolling(N).mean().values; o=np.where(np.isnan(m),.5,.5*(C>m)); return shift(o,[.5,.5])
def rp(N): 
    v=pd.DataFrame(np.log(C)).diff().rolling(N).std().values; w=1/v; w/=w.sum(1,keepdims=True); return shift(np.where(np.isnan(w),.5,w),[.5,.5])
def mr(N,z=1.): # mean reversion on the ratio
    s=pd.Series(lr);Z=((s-s.rolling(N).mean())/s.rolling(N).std()).values
    w=np.where(np.isnan(Z),.5,np.clip(.5-.25*Z/z,.1,.9)); return shift(np.c_[w,1-w],[.5,.5])
S={'BTC al-tut':(con([1,0]),9),'PAXG al-tut':(con([0,1]),9),'50/50 al-tut':(con([.5,.5]),9),
'50/50 band5':(con([.5,.5]),.05),'50/50 band10':(con([.5,.5]),.10),'30/70 band10':(con([.3,.7]),.10),'50/50 gunluk':(con([.5,.5]),0),
'risk parity60 band10':(rp(60),.1),'ortalamaya donus30 b10':(mr(30),.1),
'trend switch100 b3%':(switch(100,.03),.1),'trend tilt100 20-80':(tilt(100),.1),'dual trend100':(dual(100),.1)}
h=n//2
print('split',T[h].date()); print(f"{'':24}{'CAGR':>7}{'vol':>6}{'Shrp':>6}{'MDD':>7}{'x':>6} | {'S-ilk':>6}{'S-son':>6}{'CAGRson':>8}{'MDDson':>7} islem ciro")
for k,(w,bd) in S.items():
    E,tr,to=sim(w,bd); a,f,l=st(E),st(E,0,h),st(E,h)
    print(f"{k:24}{a['cagr']:7.1%}{a['vol']:6.0%}{a['sharpe']:6.2f}{a['mdd']:7.0%}{a['mult']:6.2f} | {f['sharpe']:6.2f}{l['sharpe']:6.2f}{l['cagr']:8.1%}{l['mdd']:7.0%} {tr:5}{to:6.1f}")
print('\nyearly'); 
for k in ['BTC al-tut','PAXG al-tut','50/50 band10','trend switch100 b3%','trend tilt100 20-80','dual trend100']:
    E=pd.Series(sim(*S[k])[0],T); y=E.groupby(E.index.year).last(); print(f'{k:24}',' '.join(f'{a}:{v:.0%}' for a,v in (y/y.shift(1).fillna(1)-1).items()))
print('\nparam robustness (Sharpe full/first/second, MDD, mult)')
for nm,f in [('switch',lambda N:switch(N,.03)),('tilt',tilt),('dual',dual),('mr',mr)]:
    for N in [20,30,50,75,100,150,200]:
        E,tr,_=sim(f(N),.1); a,x,y=st(E),st(E,0,h),st(E,h); print(f"{nm:7}{N:4} {a['sharpe']:.2f} {x['sharpe']:.2f} {y['sharpe']:.2f} {a['mdd']:.0%} x{a['mult']:.2f} n={tr}")
print('\ncost sensitivity mult @ 0/10/20/40bp')
for k in ['50/50 gunluk','50/50 band5','50/50 band10','trend tilt100 20-80','dual trend100','ortalamaya donus30 b10']:
    print(f'{k:24}',[round(st(sim(*S[k],cost=c)[0])['mult'],2) for c in (0,.001,.002,.004)])
# paired block bootstrap vs 50/50 band10
rng=np.random.default_rng(1); r=lambda k:np.diff(np.log(np.r_[1,sim(*S[k])[0]])); base=r('50/50 band10')
idx=[(rng.integers(0,n,n//30+1)[:,None]+np.arange(30)).ravel()[:n]%n for _ in range(4000)]
print('\nblock bootstrap Sharpe diff vs 50/50 band10 [2.5,50,97.5], P(>0)')
sh=lambda x:x.mean()/x.std()*365**.5
for k in ['BTC al-tut','PAXG al-tut','risk parity60 band10','trend switch100 b3%','trend tilt100 20-80','dual trend100','ortalamaya donus30 b10']:
    q=r(k); d=np.array([sh(q[i])-sh(base[i]) for i in idx]); print(f'{k:24}',np.percentile(d,[2.5,50,97.5]).round(2),round((d>0).mean(),2))
# grid / tight rebalance on hourly direct pair
B,G=L('BTCUSDT','1h'),L('PAXGUSDT','1h'); i=B.index.intersection(G.index)[:-1]; P=np.c_[B.o[i],G.o[i]]; Q=P[1:]/P[:-1]-1
print('\nhourly 50/50 band (mult by cost 0/15bp)')
for bd in (.01,.02,.05,.1):
    o=[]
    for c in (0,.0015):
        w=np.array([.5,.5]);e=1;t=0
        for q in Q:
            if abs(w[0]-.5)>bd: e*=1-2*abs(w[0]-.5)*c; w=np.array([.5,.5]); t+=1
            p=1+w@q; e*=p; w=w*(1+q)/p
        o.append(round(e,3))
    print(bd,o,'trades',t)
x=L('PAXGBTC').loc[ix]; syn=g.c/b.c; dv=(x.c/syn-1); print('\nPAXGBTC vs synthetic abs dev bps median/95/99',(dv.abs().quantile([.5,.95,.99])*1e4).round(1).tolist())
xa=L('XAUTUSDT'); j=xa.index.intersection(g.index); d=xa.c[j]/g.c[j]-1; print('XAUT/PAXG dev bps mean,min,max',(d.mean()*1e4).round(1),(d.min()*1e4).round(1),(d.max()*1e4).round(1))
print('hourly PAXG biggest abs moves',G.c.pct_change().abs().nlargest(4).round(3).to_dict())
