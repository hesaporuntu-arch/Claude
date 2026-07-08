# 01 — Genel Bakış ve Metafor

## RAG nedir? (En sade hali)

**RAG = Retrieval-Augmented Generation** → "Getirmeyle Güçlendirilmiş Üretim".

Yani: yapay zekâ cevabı **kafasından uydurmaz**, önce **senin belgelerinden ilgili kısımları bulur**, sonra o kısımlara **dayanarak** cevap yazar. Böylece:

- Cevaplar **senin verine** dayanır (genel internet bilgisine değil).
- **Kaynak gösterebilir** ("bu bilgi İş Kanunu md.120'den").
- Bilmediğinde **"bilmiyorum" diyebilir** (uydurmaz).

## 🏛️ Metafor: Kütüphane + Kütüphaneci

Tüm karmaşık terimler bu tek metafora oturur. Aklında bunu tut:

| RAG terimi | Kütüphane karşılığı |
|---|---|
| Belgeler | Kitaplar |
| Chunking (parçalama) | Kitabı okunabilir fişlere/kartlara bölmek |
| **Metadata** | Her kartın **künyesi** (yazar, konu, raf no, tarih) |
| Embedding | Kartları **anlamına göre** sihirli rafta dizmek (benzer anlamlılar yan yana durur) |
| Keyword / BM25 | Klasik alfabetik dizin |
| Retrieval (getirme) | Kütüphanecinin ilgili kartları çekmesi |
| **Reranker** | **Kıdemli kütüphaneci**: "bunlar gerçekten alakalı mı?" diye eleyip sıralar |
| LLM (üretici) | Kartları okuyup, **kaynak göstererek** cevap yazan uzman |
| Router | Ön masadaki görevli: "bu soru hukuk bölümüne mi, WhatsApp arşivine mi gider?" |
| Erişim kontrolü | Üyelik seviyen (neyi görmeye yetkilisin) |

Bundan sonraki her şey bu kartların üstüne kuruluyor.

## 🧠 En sık karıştırılan nokta: "Bu işi LLM mi yapıyor, embedding mi?"

**İkisi de — ama farklı işler yapar.** RAG'ın kalbi budur:

### ① Embedding modeli = "BULAN" kısım (LLM değil!)
- Metni **sayı dizisine** (vektör) çevirir. "Anlamı koordinata çevirmek" gibi.
- Sorunu da vektöre çevirir, sonra **matematiksel benzerlikle** en yakın parçaları bulur.
- **Cevap YAZMAZ.** Sadece "hangi parçalar ilgili?" sorusunu cevaplar.
- Küçük, hızlı, **kendi makinende bedava** çalışabilir.

### ② LLM = "YAZAN" kısım
- Embedding'in bulduğu parçaları + soruyu alır.
- "Şu paragraflara dayanarak bu soruyu cevapla" der, **insan gibi cevap yazar.**
- Maliyet genelde **burada** çıkar.

```
Soru → [Embedding] bulur → ilgili parçalar → [LLM] okur & yazar → Cevap
        (bedava, yerel)                        (maliyet burada)
```

**Özet:** Embedding **aramayı** yapar, LLM **cevabı** yazar. İkisi bir takım.

## 🎯 Bu projede neden "basit RAG" yetmiyor?

Çünkü hedef bir kitap değil, **çok kaynaklı bir kurumsal beyin**:

- 📁 Drive dosyaları + kendi belgelerin
- ⚖️ Hukuk mevzuatı (hukuk müşaviri ajanı için)
- 💬 WhatsApp iş grupları (sürekli akış)
- 🔄 n8n otomasyon akışları (sürekli akış)
- 🌐 Web'den çekilen içerik
- 📋 İş takip sistemi
- 🗣️ İleride: kişilerin konuşma tarzları, yerel model eğitimi (finetune)

Bu ölçek, baştan **doğru mimari** ister. Sonraki dokümanlar bunu kuruyor.

---

**Sonraki:** [02 — Mimari Katmanlar](02-mimari-katmanlar.md)
