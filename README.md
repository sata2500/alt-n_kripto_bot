# Altın Kripto Bot

Bitcoin ile altın destekli token (PAXG / XAUT) arasında otomatik geçiş yaparak **altın miktarını artırmayı** hedefleyen bot. **Aşama: araştırma ve planlama.** Henüz emir gönderen kod yok.

- [Araştırma ve plan](docs/PLAN.md)
- Geriye dönük testi tekrar çalıştırma (Python 3, numpy, pandas):

```bash
mkdir -p research/data
python3 research/fetch_data.py research/data
python3 research/backtest_gold.py research/data   # altın cinsinden (asıl hedef)
python3 research/backtest.py research/data        # dolar cinsinden
```
