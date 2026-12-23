# BTC ↔ Altın Botu: Araştırma ve Plan

Tarih: 23 Aralık 2026. Piyasa verileri Binance'in herkese açık API'sinden alındı. Bu belge yatırım tavsiyesi değildir; geçmiş sonuçlar geleceği garanti etmez.

## 0. Hedef: gram altın biriktirmek

**Başarı ölçüsü dolar veya TL değil, altın miktarıdır.** Hiç işlem yapmamak, yani altında durmak, %0 demektir. Hedef yılda %10–15 daha fazla altın.

### Seçilen yaklaşım: altın çekirdek + trendde BTC
- Sermayenin çoğu (öneri: %70) **her zaman altın tokenında** durur.
- Kalan %30, BTC/altın oranı 100 günlük ortalamasının üstündeyse BTC'ye geçer, altına inince altına döner. Sinyal için %3 tampon var.
- BTC'de kazanılan fark altına çevrilir. USDT yalnızca işlem anında köprüdür, bekleme yeri değildir.

### Altın cinsinden test
Gerçek altın (COMEX) ve BTC, Eylül 2014 – Aralık 2026. BTC↔altın çevrimi başına %0,30 maliyet. Kod: `research/backtest_gold.py`. Kural 2020 sonrası veriye bakılarak seçildi; 2014–2020 dönemi seçimde kullanılmadı.

| Trendde BTC payı | Yıllık gram artışı 2014–20 | 2020–26 | En büyük gram kaybı 2014–20 / 2020–26 |
|---|---|---|---|
| %10 | %8,1 | %5,1 | -%10 / -%8 |
| %20 | %14,9 | %8,2 | -%18 / -%15 |
| **%30** | **%20,6** | **%12,4** | **-%29 / -%18** |
| %50 | %32,3 | %19,0 | -%44 / -%29 |
| %100 | %56,5 | %33,7 | -%70 / -%52 |
| Hep BTC | %59,0 | %12,6 | -%83 / -%76 |

%30 pay için yıl yıl gram değişimi: 2015 +%9, 2016 +%24, 2017 +%119, 2018 -%17, 2019 +%26, 2020 +%36, 2021 +%35, 2022 -%11, 2023 +%15, 2024 +%16, **2025 -%2, 2026 -%1**.

**Doğru beklenti**
- Getiri düzenli gelmez. 2020–26'da bir yıllık dönemlerin %36'sı gram kaybıyla bitti; medyan yalnızca +%3. Ortalamayı birkaç güçlü BTC yükselişi taşıyor.
- 2020–26 verisinden yeniden örneklemeyle (30 günlük bloklar) 3 yıllık sonuç: yıllık -%3 ile +%31 arası (%90 aralık), medyan %12. Gram kaybetme olasılığı ~%9, yılda %10'u geçme olasılığı ~%57. 2018–26 verisiyle bunlar ~%18 ve ~%43.
- PAXG verisiyle aynı dönem %8,7 çıkıyor; fark, 100 günlük ısınma süresinin 2020 sonundaki yükselişi kaçırmasından geliyor.
- 30–200 günlük pencerelerin hepsi iki dönemde de artıda: 2020–26'da %7,1–13,3.
- BTC'nin altına karşı bir daha uzun süre yükselmemesi halinde bu yöntem gram biriktirmez. Asıl varsayım budur.

### Altın tokenı altını takip ediyor mu?
| | Eylül 2020'den beri token / altın | COMEX farkı (medyan, %5–%95) | Haftalık korelasyon |
|---|---|---|---|
| PAXG | +%81,3 / +%82,3 | -%0,27 (-%1,85 … +%0,95) | 0,94 |
| XAUT (Mart 2026'dan beri) | -%18,4 / -%17,6 | -%0,68 (-%1,99 … +%0,42) | 0,96 |

Kıyas vadeli kontratla ve farklı kapanış saatleriyle yapıldı; farkın bir kısmı bundan kaynaklanır. Uzun vadede takip iyi, kısa süreli sapmalar oluyor. Her iki token da 1 ons fiziksel altına dayanır ve ihraççı riski taşır. İkincil kaynaklara göre PAXG New York düzenlemesine tabi Paxos tarafından çıkarılıyor ve rezerv raporları daha sık; XAUT daha likit. Öneri: **ana birikim PAXG**, XAUT fiyat sağlaması ve yedek. Paxos'un güncel rezerv raporu canlıya geçmeden okunmalı.

## 1. Özet kararlar

| Konu | Öneri | Neden |
|---|---|---|
| Piyasa | Sadece spot; kaldıraç ve vadeli yok | Tasfiye riski olmaz |
| İşlem yolu | BTC/USDT + altın/USDT (iki bacak) | Doğrudan PAXG/BTC çok sığ |
| Altın tokenı | Sinyal PAXG, işlem PAXG veya XAUT (yapılandırılabilir) | PAXG geçmişi uzun, XAUT şu an daha likit |
| Strateji | %70 sabit altın + %30 trendde BTC; kıyas ölçütü altını tutmak | Hedef gram artışı (bölüm 0) |
| Panel | Next.js, Vercel (`fra1`) + Postgres | Vercel'in güçlü olduğu iş |
| Emir gönderen işçi | Sabit IP'li küçük bir VPS | API anahtarı IP'ye kilitlenebilir |
| İlk canlı aşama | Kâğıt işlem, testnet, sonra çok küçük sermaye | Hatanın bedelini düşük tutar |

## 2. Piyasa bulguları

23 Aralık 2026 anlık görüntüsü. Derinlik, orta fiyatın %0,1 yakınındaki alış / satış emirleridir.

| Parite | 24s hacim | Spread | Derinlik (%0,1) |
|---|---|---|---|
| BTC/USDT | 1,59 milyar $ | ~0 bp | 3,0M / 3,0M $ |
| XAUT/USDT | 9,2M $ | 0,03 bp | 211K / 185K $ |
| PAXG/USDT | 5,4M $ | 0,03 bp | 116K / 126K $ |
| PAXG/BTC | 8,76 BTC (~415K $) | 1,3 bp | 0,05 / 0,18 BTC (~2,4K / 8,4K $) |

- XAUT/BTC kapalı (`BREAK`). XAUT/USDT geçmişi yalnızca Mart 2026'dan beri var, tek başına test için kısa.
- Doğrudan parite, birkaç bin dolardan küçük emirlerde tek komisyonla avantajlı olabilir. Emir yönlendirici bunu ileride seçenek olarak değerlendirebilir.
- BTC ile PAXG günlük getiri korelasyonu 0,155. Çeşitlendirme etkisinin kaynağı bu.
- **Token, altının kendisi değildir.** 13 Nisan 2024'te PAXG/USDT bir saat içinde 2.389'dan 3.295'e çıktı ve birkaç saatte 2.400 civarına döndü. Bot böyle bir anda piyasa emri verirse ciddi zarar eder. Fiyat sağlaması (bölüm 5) bu yüzden zorunlu.
- XAUT ile PAXG arasındaki fark -50 ile +23 bp arasında gezindi.

## 3. İlk testler (dolar cinsinden)

> Hedef gram altına çevrildiği için strateji seçimi artık bölüm 0'a dayanıyor. Bu bölüm, sık al-satın neden elendiğini gösteren arka plandır.

28 Ağustos 2020 – 21 Aralık 2026, günlük veri. Sinyal kapanışta hesaplanır, işlem ertesi günün açılışında yapılır. Bacak başına 15 bp maliyet (komisyon + kayma). Kod: `research/backtest.py`.

| Strateji | Yıllık getiri | Sharpe | En büyük düşüş | Sharpe ilk / son yarı | İşlem |
|---|---|---|---|---|---|
| BTC al-tut | %24,4 | 0,67 | -%77 | 0,86 / 0,43 | 1 |
| PAXG al-tut | %10,2 | 0,61 | -%36 | 0,08 / 0,99 | 1 |
| 50/50, %10 bant | %23,6 | 0,83 | -%50 | 0,88 / 0,77 | 15 |
| Trend geçişi (oran, 100g) | %42,3 | 1,05 | -%55 | 1,03 / 1,09 | 34 |
| **Çift trend (100g, USDT'ye kaçışlı)** | **%30,3** | **1,27** | **-%22** | 1,24 / 1,33 | 155 |
| Ortalamaya dönüş (30g) | -%2,3 | 0,12 | -%65 | 0,20 / 0,03 | 649 |

**Çift trend kuralı:** sermaye iki eşit bölmeye ayrılır. Varlık kendi 100 günlük ortalamasının üstündeyse o bölme varlıkta, değilse USDT'de durur.

### Ne öğrendik?

1. **Sık al-sat ve "ucuzlayanı al" bu ikilide çalışmadı.** Ortalamaya dönüş maliyetsiz halde bile zayıf (6 yılda 1,26x), 15 bp maliyetle zararda.
2. **Dengelemeyi sıklaştırmak kazandırmıyor.** Saatlik veride %1 bant 947 işlemle 3,55x, %5 bant 55 işlemle 3,75x verdi.
3. **Nakde kaçış düşüşü sınırladı.** Hem BTC'nin hem altının düştüğü 2026'da çift trend +%2, BTC -%49, PAXG -%17.
4. Sonuç tek bir parametreye bağlı değil: 50–150 günlük pencerelerde Sharpe 1,25–1,32. 20–30 günde 0,70–0,77'ye, 200 günde 0,99'a düşüyor.

### Bu sonuçlara ne kadar güvenmeli?

- Çift trendin 50/50'ye Sharpe üstünlüğü 0,48; %95 aralığı **-0,02 ile +1,02**. Umut verici, kanıtlanmış değil. Birçok strateji ve parametre aynı veride denendiği için gerçek beklenti daha da düşük tutulmalı.
- Tek bir 6 yıllık dönem var. Saf BTC/altın geçişinde (USDT'siz) düşüş hâlâ -%55.
- Model vergi, USDT'nin değer kaybı ve borsa kesintisi içermiyor. USDT faizi de sıfır alındı.
- Canlıya geçmeden önce: ileri yürüyen (walk-forward) test, farklı işlem saatleri ve 2020 öncesi spot altın verisi eklenecek.

## 4. Mimari

```
Tarayıcı ─► Next.js panel (Vercel, fra1) ─► Postgres ◄─ İşçi (sabit IP, VPS) ─► Binance
             ayar, izleme, durdurma                    strateji + risk + emir     └► Telegram / e-posta uyarısı
```

Panel hiçbir zaman emir göndermez ve Binance anahtarını görmez; yalnızca istenen durumu (çalış / durdur / ayar) veritabanına yazar. Panel ele geçirilse bile anahtar sızmaz.

### İşçi nerede çalışmalı?

| Seçenek | Sabit IP | Maliyet | Değerlendirme |
|---|---|---|---|
| **VPS** | Evet | Genelde ayda birkaç dolar (sağlayıcıya göre) | **Öneri** |
| Vercel Pro + Static IPs | Evet, ama başka müşterilerle paylaşımlı | Proje başına 100 $/ay + Pro + trafik | Tek platform, küçük sermayede pahalı |
| Vercel Hobby zamanlayıcı | Hayır | Ücretsiz | Yalnızca kâğıt işlem için uygun |
| Vercel Daemons | Belgede Static IP desteği belirtilmemiş | Kullanım bazlı; Hobby kotası sürekli çalışmaya yetmiyor | Beta; günlük strateji için gereksiz |

- Hobby'de en sık çalışma 15 dakikada bir, 15 dakikaya kadar sapmayla. Günlük strateji için yeterli.
- `api.binance.com` bölgeye göre erişim engelliyor: araştırma sunucusundan HTTP 451 döndü. İşçinin bölgesi seçilir seçilmez erişim test edilmeli.
- Hobby'nin ticari kullanım koşulları okunan belgelerde yer almıyordu; canlıya geçmeden Vercel hizmet şartlarından teyit edilmeli.

### Teknoloji
TypeScript (tek dil, panel ve işçi ortak çekirdek paketi), Next.js, Postgres (Neon) + Drizzle, `decimal.js` (parada kayan nokta kullanılmaz), Vitest.

Paketler: `core` (saf strateji + risk hesapları, ağ yok), `exchange` (kâğıt / testnet / canlı adaptörleri), `worker`, `web`. Aynı `core` kodu geriye dönük testte ve canlıda çalışır. Araştırma sonuçları TypeScript motorunda yeniden üretilip Python ile karşılaştırılır.

Ana tablolar: `candles`, `signals`, `orders`, `fills`, `balances`, `bot_state`, `settings` (sürümlü), `audit_log`.

## 5. Güvenilirlik ve risk kuralları

**Emir akışı**
1. Karar önce veritabanına yazılır, sonra emir gönderilir. Bir gün + strateji için tek karar (benzersiz kısıt) ve tek çalışan işçi (veritabanı kilidi).
2. Zaman aşımı veya 5xx "başarısız" demek değildir; Binance bunu "durum bilinmiyor" diye tanımlar. Önce `newClientOrderId` ile sorgulanır, sonuç netleşmeden yeniden gönderilmez. Aynı kimlik, ilk emir dolduktan sonra tekrar kabul edilebildiği için kör tekrar **çift alım** yapabilir.
3. Her döngüde borsa bakiyesi ile veritabanı karşılaştırılır; uyuşmazsa bot durur ve uyarır.
4. Fiyat sınırlı emir (LIMIT IOC) kullanılır. Kısmi dolum ve ilk bacağın dolup ikincinin dolmaması ayrı durumlar olarak ele alınır: yarıda kalırsa ikinci bacak sınırlı fiyatla tekrar denenir ve uyarı gönderilir.
5. Miktarlar borsanın `LOT_SIZE`, `PRICE_FILTER` ve `NOTIONAL` (5 USDT) filtrelerine göre yuvarlanır.

**Koruma sınırları (başlangıç önerisi)**
- PAXG ile XAUT fiyatı %1,5'ten fazla ayrışırsa altın işlemi yapılmaz.
- Veri 5 dakikadan eskiyse veya eksik mum varsa işlem yapılmaz.
- Beklenen kayma 20 bp'yi aşarsa emir bölünür veya ertelenir.
- Günde en fazla 4 emir; bot sermayesi için üst sınır.
- Altın cinsinden tepe değerden -%25 düşüşte BTC alımı durur, sermaye altında kalır, insan onayı beklenir.
- Panelde iki ayrı düğme: "Durdur" ve "Durdur + hepsini altına çevir".

**Güvenlik**
- Bot için ayrı alt hesap (hesap uygunsa) ve ayrı API anahtarı. **Çekim izni kapalı**, IP kısıtlaması açık.
- Global Binance'te Ed25519 anahtar (Binance'in önerdiği tür; HMAC kullanımdan kaldırılıyor).
- Panelde tek kullanıcı, iki adımlı giriş. Ayar değişiklikleri denetim kaydına yazılır.
- Anahtar koda, sohbete veya repoya asla yazılmaz.

## 6. Hukuk ve borsa seçimi (Türkiye'de yerleşikseniz)

- **Binance TR**, SPK'nın 10 Aralık 2026 tarihli "faaliyette bulunanlar" listesinde; bu liste bir yetki belgesi **değil**. Aynı takip sitesine göre henüz hiçbir alım satım platformuna izin verilmemiş ([VASP Tracker](https://vasptracker.com/en/tr/)).
- **Binance.com**'un Türkiye'de yerleşik kişilerce kullanımının hukuki durumu için güvenilir bir kaynak bulamadım. Avukata sorulmalı.
- Fark teknik olarak da önemli: Binance TR'nin API'si ayrıdır (`/open/v1/...`, `BTC_USDT` biçimi, HMAC). Belgesinde testnet geçmiyor ve istemci emir kimliğinin benzersizliği sunucuda **denetlenmiyor** ([belge](https://www.binance.tr/apidocs)). PAXG ve XAUT'un orada listelendiğini doğrulayamadım.
- **Vergi:** 2026'daki işlem vergisi ve %10 stopaj maddeleri "yeniden değerlendirilmek üzere" tekliften çıkarıldı; Kasım 2026 itibarıyla kriptoya özel vergi yok ([Vircon](https://virconlegal.com/tr/kripto-varlik-vergilendirme-turkiye-2026/)). Genel vergi kuralları açısından mali müşavire danışın. Bot tüm işlemleri dışa aktarılabilir tutacak.
- Bot yalnızca sahibinin parasını yönetecek şekilde tasarlandı. Başkalarının parasını yönetmek ayrı bir izin konusudur.

## 7. Yol haritası

| Aşama | İçerik | Geçiş koşulu |
|---|---|---|
| 0. Kararlar | Bölüm 8'deki sorular | Yanıtlar net |
| 1. Çekirdek | Veri toplama, strateji, risk, TypeScript geriye dönük test | Python sonuçlarıyla eşleşir; ileri yürüyen test geçer |
| 2. Kâğıt işlem + panel | Vercel'de canlı veri, sanal para, uyarılar | En az 4 hafta kesintisiz; kararlar testle birebir aynı |
| 3. Testnet | Gerçek emir akışı, hata senaryoları | Zaman aşımı, kısmi dolum ve yeniden başlatma testleri geçer |
| 4. Küçük canlı | Kaybı sorun olmayacak küçük tutar | En az 8 hafta; gerçek kayma ≤ 15 bp; mutabakat hatası yok |
| 5. Kademeli artış | Sermaye adım adım | Her adımda gözden geçirme |

Testnet yaklaşık ayda bir sıfırlanır; altın paritelerinin orada bulunduğu ayrıca doğrulanmalı. Kâğıt işlem kısa sürede kârlılığı kanıtlamaz, yalnızca yazılımın doğru çalıştığını gösterir.

## 8. Karar bekleyen sorular

1. Hesap Binance.com'da mı, Binance TR'de mi? Hangi ülkede yerleşiksiniz?
2. Yaklaşık başlangıç sermayesi ve kabul edilebilir en büyük **gram** kaybı (BTC payını belirler: %20 / %30 / %50)?
3. Emir gönderen kısım için küçük bir VPS uygun mu?

## Kaynaklar

- Binance: [API anahtar türleri](https://developers.binance.com/docs/binance-spot-api-docs/faqs/api_key_types), [Spot REST](https://developers.binance.com/en/docs/products/spot/rest-api), [API anahtarı oluşturma](https://www.binance.com/en/support/faq/detail/360002502072), [testnet değişiklikleri](https://developers.binance.com/en/docs/products/spot/testnet/CHANGELOG), [ücretler](https://www.binance.com/en/fee/trading)
- Vercel: [Static IPs](https://vercel.com/docs/networking/static-ips), [Daemon sınırları](https://vercel.com/docs/daemons/limits), [bölgeler](https://vercel.com/docs/regions), [Schedules](https://vercel.com/docs/schedules)
