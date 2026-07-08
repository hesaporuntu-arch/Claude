# Kurumsal RAG Platformu — Referans Mimari

> Çok kaynaklı, sürekli beslenen, modelden bağımsız bir **kurumsal bilgi & ajan platformu** için mimari başvuru dokümanı.

Bu depo **kod değil, önce doğru mimariyi** kurmak için hazırlandı. Amaç: bir kitabı hafızaya atmaktan çok daha büyük bir sistem — Drive dosyaları, hukuk mevzuatı, WhatsApp iş grupları, n8n akışları, web'den çekilen içerik ve daha fazlasını **tek bir "kurumsal beyinde"** birleştiren, yarın modelini tamamen değiştirsen bile ayakta kalan bir RAG platformu.

## 📚 Dokümanlar

| # | Doküman | Ne anlatır |
|---|---------|------------|
| 01 | [Genel Bakış ve Metafor](docs/01-genel-bakis-ve-metafor.md) | RAG nedir, "kütüphane + kütüphaneci" metaforu, embedding vs LLM |
| 02 | [Mimari Katmanlar](docs/02-mimari-katmanlar.md) | Ciddi bir RAG'ın 9 katmanı, uçtan uca akış |
| 03 | [Veri Kaynakları ve Akışlar](docs/03-veri-kaynaklari-ve-akislar.md) | Connector'lar, sürekli akışlar, artımlı besleme |
| 04 | [En İyi Teknikler (SOTA)](docs/04-en-iyi-teknikler-sota.md) | Hybrid search, reranking, GraphRAG, agentic RAG |
| 05 | [Teknoloji Seçimleri](docs/05-teknoloji-secimleri.md) | Vektör DB, embedding modeli, framework, reranker |
| 06 | [Model Bağımsızlığı ve Finetune](docs/06-model-bagimsizligi-ve-finetune.md) | Modeli değiştirme, veriyi koruma, ileride yerel model eğitme |
| 07 | [Yol Haritası](docs/07-yol-haritasi.md) | Aşama aşama ne kuracağız, öncelik sırası |

## 🎯 Temel İlkeler (özet)

1. **Gerçeğin kaynağı = ham metin + zengin metadata (kalıcı depoda).** Vektör indeksi, tek tuşla yeniden üretilebilen "atılabilir" bir yansımadır.
2. **Her şey fişli (pluggable).** Kaynaklar, embedding modeli, LLM, vektör DB — hepsi değiştirilebilir arayüzler.
3. **Metadata omurgadır.** Filtreleme, güncellik, erişim yetkisi ve kaynak gösterme buna bağlı.
4. **Çok-temsilli indeksleme.** Aynı parça birden çok şekilde (metin + sorular + özet) indekslenir, hepsi aynı kaynağa işaret eder.
5. **Küçük başla, büyüterek git.** Önce doğru prensiplerle minik bir çekirdek, sonra katman katman ekle.

## 🗺️ Durum

- [x] Referans mimari dokümanları
- [ ] Teknoloji yığını kararı
- [ ] Çekirdek iskelet (connector + ingestion + retrieval)
- [ ] Hybrid search + reranking
- [ ] Sürekli akış connector'ları (WhatsApp, n8n)
- [ ] Değerlendirme (evaluation) katmanı

---

*Bu doküman canlıdır; kararlar netleştikçe güncellenir.*
