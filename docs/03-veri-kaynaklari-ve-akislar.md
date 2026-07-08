# 03 — Veri Kaynakları ve Akışlar

Bu platformun en ayırt edici yanı: **tek seferlik değil, sürekli beslenen** çok sayıda kaynak. Bu doküman her kaynağın mimariye nasıl oturduğunu gösterir.

## İki tür besleme

| Tür | Örnek | Nasıl işlenir |
|-----|-------|---------------|
| **Batch (toplu)** | Drive dosyaları, hukuk mevzuatı, web scraping | Elle veya zamanlanmış; connector belgeleri çeker, boru hattından geçirir |
| **Stream (sürekli akış)** | WhatsApp mesajları, n8n olayları | Olay-tetiklemeli (event-driven); yeni veri geldikçe **artımlı** eklenir |

## 🔌 Connector arayüzü (kalbi bu)

Her kaynak, tek bir ortak sözleşmeyi doldurur:

```
Connector:
  - fetch() → [ Document{ metin, metadata } ]
  - watermark  → "en son nereye kadar işledim?" (artımlı besleme için)
```

Böylece **her kaynak bağımsız bir modül** olur. Yeni kaynak = yeni connector; çekirdek boru hattı hiç değişmez.

## Kaynak kaynak plan

### 📁 Drive / Kendi dosyaların / Web scraping / Hukuk mevzuatı
- Klasik **batch** connector'lar.
- Ayrıştırma katmanı burada kritik (PDF, Word, taranmış belge → OCR).
- **Metadata örneği (hukuk):** `{ kaynak, madde, yürürlük_tarihi, yargı_alanı, güncel_mi, versiyon }`

### 💬 WhatsApp iş grupları / 🔄 n8n akışları
- **Stream** kaynaklar. Batch değil!
- **Watermark** ile "nereye kadar işledim" tutulur → aynı mesaj iki kez işlenmez.
- n8n zaten bir otomasyon aracı → yeni mesaj/olay geldiğinde bir webhook ile ingestion tetiklenebilir.
- Dikkat: sohbet verisi gürültülüdür (selamlaşma, emoji, alakasız mesaj) → temizleme/filtreleme katmanı gerekir.

### ⚖️ Hukuk müşaviri ajanı (yüksek risk senaryosu)
Bu senaryo tüm katmanları zorlar, en titiz kurulması gereken:
- **Reranking** şart (yanlış madde felaket olur).
- **Metadata filtresi** şart (güncellik + yargı alanı).
- **Kaynak gösterme** şart (hangi kanun, hangi madde).
- **"Bilmiyorum diyebilme"** şart (uydurma = hukuki risk).

### 🗣️ "Kişilerin konuşma tarzları" — DİKKAT: ayrı bir yol!
Bu, **factual RAG değildir.** İki farklı işi karıştırma:

| İş | Yöntem |
|----|--------|
| **Bilgi** ("ne biliyorum?") | RAG — belgelerden getir |
| **Tarz/Persona** ("nasıl konuşuyorum?") | Few-shot örnekler veya **finetune** |

İkisini ayrı hatlar olarak tasarla. Yoksa "gerçek bilgi" ile "konuşma tarzı" birbirine bulaşır ve ajan hem yanlış bilgi verir hem tuhaf konuşur.

## 🔐 Erişim kontrolü (kurumsalda şart)

Her parçanın metadatasında **erişim seviyesi** olmalı:
```
metadata: { ..., erişim_seviyesi: "gizli" | "ekip" | "genel" }
```
Sorgu anında kullanıcının yetkisine göre **filtrelenir** → kimse görmemesi gereken belgeyi RAG üzerinden göremez. Hukuk + iş verisi karıştığında bu kritik.

## Akış şeması

```
BATCH:   [Kaynak] → connector.fetch() → boru hattı → depo
STREAM:  [Olay] → webhook → connector (watermark) → boru hattı → depo
                                                          ↑
                              her ikisi de AYNI boru hattını kullanır
```

**Ana fikir:** Kaynak ne olursa olsun, hepsi aynı `Document{metin, metadata}` formatına çevrilip **aynı** ingestion boru hattından geçer. Farklılık sadece connector'da.

---

**Önceki:** [02 — Mimari Katmanlar](02-mimari-katmanlar.md) · **Sonraki:** [04 — En İyi Teknikler](04-en-iyi-teknikler-sota.md)
