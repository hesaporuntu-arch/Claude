# 07 — Yol Haritası

Baştan her şeyi kurmaya çalışmak = tökezlemek. Doğru prensiplerle **küçük başla, katman katman büyüt.** Mimari doğruysa her yeni parça sorunsuz takılır.

## Aşama 0 — Mimari (ŞU AN buradayız) ✅
- [x] Referans mimari dokümanları
- [ ] Teknoloji yığını kararı (bkz. [05](05-teknoloji-secimleri.md))

## Aşama 1 — Çekirdek (minik ama gerçek)
Amaç: uçtan uca çalışan en küçük RAG. ~20-30 sayfa örnek metinle.
- [ ] `Document{metin, metadata}` veri modeli
- [ ] Connector arayüzü + 1 basit connector (yerel dosya)
- [ ] Parçalama + embedding + Chroma'ya kaydetme
- [ ] Basit retrieval (soru → ilgili parçalar)
- [ ] Claude CLI ile cevap üretme + kaynak gösterme
- [ ] **Ham metin + metadata kalıcı saklama** (altın kural)

**Çıktı:** "Belgeye soru sor, kaynaklı cevap al" — yerelde, bedava.

## Aşama 2 — Kalite katmanı
- [ ] Hybrid search (dense + BM25)
- [ ] Reranking (bge-reranker)
- [ ] Zengin metadata çıkarımı + filtreleme
- [ ] Contextual Retrieval (parçalara bağlam ekleme)
- [ ] Çok-temsilli indeksleme (metin + Q&A + özet)

**Çıktı:** Ciddi doğrulukta, filtrelenebilir RAG.

## Aşama 3 — Çoklu kaynak + akışlar
- [ ] Drive connector
- [ ] Web scraping connector
- [ ] Hukuk mevzuatı connector (+ hukuka özel metadata)
- [ ] WhatsApp connector (stream + watermark)
- [ ] n8n webhook → artımlı ingestion
- [ ] Erişim kontrolü (metadata + sorgu filtreleme)

**Çıktı:** Çok kaynaklı "kurumsal beyin"in ilk hali.

## Aşama 4 — Akıllı katman
- [ ] Query routing (hangi kaynağa gitsin)
- [ ] Agentic RAG (çok adımlı araştırma)
- [ ] GraphRAG (ilişkisel sorular için)
- [ ] Hukuk müşaviri ajanı (titiz: rerank + filtre + kaynak + "bilmiyorum")

## Aşama 5 — Ölçüm + Olgunluk
- [ ] Evaluation (RAGAS): faithfulness, context precision/recall
- [ ] İzleme / loglama
- [ ] Performans + maliyet optimizasyonu

## Aşama 6 — İleri hedefler
- [ ] Konuşma tarzı / persona hattı (ayrı)
- [ ] Verilerle yerel model finetune
- [ ] Model/DB değiştirme tatbikatı (altın kuralı test et)

---

## Önerilen ilerleme sırası (özet)

```
Aşama 0 (mimari) → Teknoloji kararı → Aşama 1 (çekirdek) → gör/dene
   → Aşama 2 (kalite) → Aşama 3 (kaynaklar) → Aşama 4 (akıllı)
   → Aşama 5 (ölçüm) → Aşama 6 (ileri)
```

**Altın kural her aşamada geçerli:** ham metin + metadata kalıcı, her parça fişli. Böylece hiçbir aşamada geri dönüp baştan yazmazsın.

---

**Önceki:** [06 — Model Bağımsızlığı](06-model-bagimsizligi-ve-finetune.md) · **Başa dön:** [README](../README.md)
