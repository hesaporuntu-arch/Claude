# 04 — En İyi Teknikler (SOTA)

"Dünyanın bugüne kadar çalışan en iyi RAG sistemleri" hangi teknikleri kullanıyor? İşte gerçek isimler — 3 seviyede. Araştırırken bu terimleri aratabilirsin.

## 🟢 Seviye 1 — Temel (bunlar olmadan "ciddi RAG" denmez)

### Hybrid Search (dense + sparse)
- **Dense:** embedding ile anlamsal benzerlik.
- **Sparse:** BM25 ile tam kelime eşleşmesi.
- İkisini birleştir → biri anlamı, öbürü tam terimi ("madde 120", bir ürün kodu) yakalar.

### Reranking (yeniden sıralama)
- Getirilen 30-50 adayı bir **cross-encoder** ile yeniden puanla, en iyi 5-8'e in.
- Modeller: `bge-reranker`, `Cohere Rerank`, `jina-reranker`.
- ⭐ **Tek başına en büyük kalite artışını verir.**

### Zengin Metadata + Filtreleme
- Tarih, tür, yargı alanı, güncellik, erişim seviyesi.
- "Sadece 2023 sonrası + güncel + kanun türü" diye **filtreleyerek** ara.

### Contextual Retrieval (Anthropic, 2024)
- Her parçaya, belgenin tamamından çıkan **bağlam cümlesi** ekleyip öyle embedle.
- Parçanın "bütünün neresinde durduğunu" bilmesini sağlar.
- Retrieval hatalarını ciddi oranda düşürdüğü ölçülmüş.

## 🟡 Seviye 2 — İleri (kalitede sıçrama)

### Multi-Representation Indexing (çok-temsilli)
- Aynı parçayı: ham metin + üretilmiş sorular + özet olarak indeksle.
- Hepsi aynı kaynağa işaret eder. (Senin Q&A fikrinin doğru kullanımı.)

### Query Transformation
- **Rewriting:** dağınık soruyu netleştir.
- **HyDE:** sorudan "varsayımsal bir cevap" üret, onu ara (bazen daha iyi eşleşir).
- **Multi-query:** soruyu birkaç farklı şekilde sorup sonuçları birleştir.

### Semantic / Structural Chunking
- Sabit boyut yerine anlam/yapı sınırlarında böl (başlık, madde, konu değişimi).

## 🔴 Seviye 3 — Uzman (senin vizyonun tam burası)

### GraphRAG (Microsoft)
- Belgelerden bir **bilgi grafiği** (kimler/neler birbirine nasıl bağlı) kurar.
- **"Noktaları birleştiren" sorularda** düz RAG çuvallar, GraphRAG parlar.
- Örnek: *"X davası ile Y mevzuatı ve Z kararı nasıl ilişkili?"*
- Senin **hukuk + çok kaynak** senaryona çok uygun.

### Agentic RAG
- Ajan, hangi kaynağa bakacağına **kendi karar verir** (routing) ve gerekirse **çok adımda** araştırır.
- "Önce iş takipten baksın, yetmezse mevzuata, yine yetmezse WhatsApp arşivine."
- Senin çok-kaynaklı yapına birebir.

### Late-Interaction Retrieval (ColBERT / ColPali)
- Daha hassas eşleşme; ColPali **belge görüntüsü/layout** üzerinden çalışır (taranmış PDF'lerde güçlü).

### Evaluation Harness (RAGAS vb.)
- Sürekli ölçüm: faithfulness (kaynağa sadakat), context precision/recall, answer relevancy.
- Model/parametre değiştirdiğinde "daha mı iyi oldu?" sorusunu **rakamla** cevaplar.

---

## Hangisi ne zaman?

| İhtiyaç | Teknik |
|---------|--------|
| Temel çalışan RAG | Hybrid search + reranking + metadata |
| Türkçe içerik | Çok dilli embedding (bkz. [05](05-teknoloji-secimleri.md)) |
| İlişkisel/karmaşık sorular | GraphRAG |
| Çok kaynaklı akıllı yönlendirme | Agentic RAG |
| Taranmış hukuk PDF'leri | Layout-farkında parsing / ColPali |
| "Sistemim iyi mi?" | Evaluation (RAGAS) |

**Öneri:** Hepsini birden kurma. Seviye 1 ile başla, ölç, ihtiyaç gördükçe Seviye 2-3 ekle. Mimari doğruysa hepsi sonradan takılır.

---

**Önceki:** [03 — Veri Kaynakları](03-veri-kaynaklari-ve-akislar.md) · **Sonraki:** [05 — Teknoloji Seçimleri](05-teknoloji-secimleri.md)
