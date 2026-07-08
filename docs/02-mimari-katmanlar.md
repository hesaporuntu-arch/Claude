# 02 — Mimari Katmanlar

Ciddi bir RAG platformu 9 katmandan oluşur. Her katman = bir iş. Dünyanın en iyi sistemleri bu katmanları eksiksiz kurar.

## Uçtan uca akış (kuşbakışı)

```
KAYNAKLAR                    İNDEKSLEME (offline, bir kez)
┌──────────────┐            ┌─────────────────────────────┐
│ 📁 Drive      │            │ 2. Ayrıştırma (parsing)     │
│ ⚖️ Mevzuat    │──┐         │ 3. Parçalama (chunking)     │
│ 💬 WhatsApp   │  │  1.     │ 4. Zenginleştirme + metadata│
│ 🔄 n8n        │──┼─Connect→│ 5. İndeksleme (dense+sparse)│
│ 🌐 Web        │  │         └──────────────┬──────────────┘
└──────────────┘  │                        ▼
                  │              ┌──────────────────────┐
                  │              │  KALICI DEPO          │
                  │              │  ham metin + metadata │ ← gerçeğin kaynağı
                  │              │  + vektör indeksi     │ ← yeniden üretilebilir
                  │              └──────────┬───────────┘
SORGU (canlı)                              │
┌──────────────┐   7. sorgu dönüşümü       │
│ Kullanıcı     │──→ + routing ──→ 6. getirme + rerank
│ sorusu        │                          │
└──────────────┘                           ▼
                        8. Üretim (LLM) + kaynak gösterme → Cevap
                        9. Değerlendirme + izleme (her adımı ölçer)
```

---

## Katman katman

### 1. Kaynaklar / Connector'lar
Her veri kaynağı ayrı bir "fiş". Hepsi ortak bir formata çevrilir:
```
Document { metin, metadata: { kaynak, tarih, yazar, tür, erişim, ... } }
```
**Kural:** Yeni kaynak eklemek = yeni fiş takmak. Çekirdek hiç değişmez.

### 2. Ayrıştırma (Parsing)
Ham dosya (PDF/Word/tablo/tarama) → temiz metin.
- Kurumsalda zor kısım burası: taranmış belgeler **OCR** ister, tablolar bozulur.
- İyi sistemler **layout-farkında** ayrıştırıcı kullanır (başlık, tablo, sütun yapısını korur).

### 3. Parçalama (Chunking)
Belgeyi aranabilir parçalara böl.
- Sabit "her 10 sayfa" değil → **yapıya göre**: bölüm/başlık/madde sınırlarında.
- Parçalar arası **hafif örtüşme** (konu ortadan kesilmesin).
- Hukukta "madde" doğal bir parçadır.

### 4. Zenginleştirme (Enrichment) + Metadata
Her parçaya değer kat:
- **Metadata çıkar:** tarih, varlık isimleri, konu etiketi, yargı alanı, güncellik.
- **Çok-temsilli indeksleme** (bkz. aşağıda): aynı parçayı metin + üretilmiş sorular + özet olarak indeksle.
- **Contextual Retrieval:** her parçaya belgenin genel özetinden bağlam ekle (Anthropic tekniği).

### 5. İndeksleme (2 tür arama birden)
- **Dense (anlamsal):** embedding → anlamca benzer parçalar.
- **Sparse (kelime):** BM25 → tam kelime/terim eşleşmesi ("madde 120" gibi).
- **İkisi birden = Hybrid search.** En iyi sistemlerin standardı: biri anlamı, öbürü tam terimi yakalar.

### 6. Getirme + Yeniden Sıralama (Retrieval + Rerank)
- Önce **geniş çek** (30-50 aday).
- Sonra bir **reranker** ile en alakalı 5-8'e in.
- ⭐ **Kalitede en büyük sıçrama buradadır.** Çoğu kişi atlar; sen atlama.

### 7. Sorgu Dönüşümü + Routing
- **Rewriting:** dağınık soruyu netleştir.
- **Decomposition:** çok parçalı soruyu alt-sorulara böl (multi-hop).
- **Routing:** "bu soru hangi kaynağa gitmeli?" (hukuk mu, WhatsApp mı, iş takip mi).

### 8. Üretim + Kaynak Gösterme
- LLM, getirilen parçalara **dayanarak** cevap yazar.
- **Kaynağı belirtir** (hangi belge/madde/sayfa).
- Bulamazsa **"bilmiyorum" der** — özellikle hukukta uydurma yasak.

### 9. Değerlendirme + İzleme (Evaluation)
- "Cevap kaynağa sadık mı?" (faithfulness/groundedness) diye ölçer.
- Kurumsalda **olmazsa olmaz** — yoksa sistemin ne zaman yanlış yaptığını göremezsin.
- Araçlar: RAGAS gibi.

---

## 🧩 Çok-temsilli indeksleme (senin Q&A fikrinin doğru yeri)

Aynı kaynak parçayı **birkaç şekilde** indeksle — kullanıcı nasıl sorarsa sorsun bir yerden yakalansın:

```
   Kaynak parça (İş Kanunu md.120, s.340, metadata dolu)
        │  ← BUNU asla atma, gerçeğin kaynağı bu
        ├─→ temsil 1: bağlamlı ham metin   (embed)
        ├─→ temsil 2: üretilmiş 5-10 soru  (embed)  ← Q&A fikri
        └─→ temsil 3: kısa özet            (embed)
   Hepsi aynı kaynağa + aynı metadataya işaret eder.
```

**Neden Q&A tek başına yetmez?** Çünkü:
1. Yanlış üretilmiş bir cevap indekse **kalıcı** gömülür → kaynak referansı şart.
2. Sadece önceden üretilmiş soruları iyi cevaplar → esnek değil.
3. Metadata olmadan filtreleme (tarih/güncellik/yetki) yapamazsın.

Doğrusu: Q&A **bir zenginleştirme katmanı**, tek başına sistem değil.

---

**Önceki:** [01 — Genel Bakış](01-genel-bakis-ve-metafor.md) · **Sonraki:** [03 — Veri Kaynakları](03-veri-kaynaklari-ve-akislar.md)
