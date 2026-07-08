# 06 — Model Bağımsızlığı ve Finetune

> "Yarın full model bile değiştirsem sorun yaşamadan hallederim, belki ileride bu verilerle yerel bir model eğitirim."

Bu dokümandaki tek bir ilke, o cümlenin tamamını garanti eder.

## 🔑 Altın Kural

> **Gerçeğin kaynağı = ham metin + zengin metadata (kalıcı depoda). Vektör indeksi, tek tuşla yeniden üretilebilen "atılabilir" bir yansımadır.**

Yani: sisteminin **kalbi vektörler değil**, sakladığın **ham metin + metadata**. Vektörler ne zaman istersen yeniden üretilir.

## Bunun sonuçları (tam istediğin esneklik)

### Embedding modelini değiştirmek?
```
Yeni model seç → ham metinden yeniden embedle → indeksi yenile
```
Veri kaybı **yok**. Çünkü ham metin duruyor. Bugün BGE-m3, yarın daha iyi bir model çıkarsa → sadece yeniden embedle.

### LLM'i değiştirmek? (Claude → yerel model)
```
Sadece "üretici fişini" değiştir. Retrieval katmanı aynı kalır.
```
Cevap yazan modeli değiştirmek, arama katmanını hiç etkilemez.

### Vektör DB'yi değiştirmek? (Chroma → Qdrant)
```
Ham metin + metadatadan yeni DB'ye yeniden yükle.
```
Yine kaynak duruyor, taşımak kolay.

## 🧬 İleride finetune (yerel model eğitmek)

Doğru mimariyle, topladığın **her şey zaten eğitim verisi**:

| Topladığın veri | Finetune'da işe yarar |
|-----------------|------------------------|
| Ham parçalar + metadata | Alan bilgisi (domain knowledge) |
| Üretilmiş Q&A çiftleri | Talimat/soru-cevap eğitimi (instruction tuning) |
| Gerçek soru-cevap kayıtları | Kullanıcı davranışına uyum |
| Kişilerin konuşma tarzları | Persona/stil (ayrı hat — bkz. [03](03-veri-kaynaklari-ve-akislar.md)) |

**Tek şart:** depoyu **dışa aktarılabilir** tasarla. Her kayıt temiz, etiketli, kaynağı belli olsun. O zaman bir gün "bu veriyle yerel model eğit" demek, bir dışa aktarma komutu kadar kolay olur.

## 🏗️ Bunu sağlayan tasarım: Katmanlı soyutlama

Her "değiştirilebilir parça" bir **arayüzün** arkasında durur:

```
┌─ EmbeddingProvider (arayüz) ─┐   → BGE-m3 | e5 | OpenAI | ...
├─ VectorStore (arayüz) ───────┤   → Chroma | Qdrant | pgvector | ...
├─ Reranker (arayüz) ──────────┤   → bge-reranker | Cohere | ...
├─ Generator (arayüz) ─────────┤   → Claude CLI | yerel LLM | API | ...
└─ Connector (arayüz) ─────────┘   → Drive | WhatsApp | n8n | web | ...
```

Uygulaman bu arayüzlerle konuşur, **somut araçla değil**. Aracı değiştirmek = arayüzün yeni bir uygulamasını yazmak. Gerisi hiç değişmez.

## ✅ Pratik kontrol listesi

- [ ] Ham metin **her zaman** saklanıyor (sadece vektör değil).
- [ ] Her parçanın zengin, tutarlı metadatası var.
- [ ] Embedding / LLM / vektör DB / connector hepsi arayüz arkasında.
- [ ] Veri **dışa aktarılabilir** formatta (JSON/parquet).
- [ ] Her kaydın kaynağı izlenebilir (belge + sayfa/madde).
- [ ] Yeniden indeksleme (re-embed) tek komutla yapılabiliyor.

Bu liste tamamsa: modelini, DB'ni, hatta tüm yığını değiştirsen bile sistemin ayakta kalır.

---

**Önceki:** [05 — Teknoloji Seçimleri](05-teknoloji-secimleri.md) · **Sonraki:** [07 — Yol Haritası](07-yol-haritasi.md)
