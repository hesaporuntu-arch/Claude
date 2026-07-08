# 05 — Teknoloji Seçimleri

Somut araçlar. Her satırda **öneri + neden + alternatif** var. Kesin karar birlikte verilecek; bu doküman zemini kuruyor.

> ⚠️ Kritik kısıt: **ekstra ücret istemiyoruz.** Aşağıdaki öneriler bu kısıta göre seçildi (yerel/ücretsiz öncelikli).

## 1. Embedding modeli (parçaları vektöre çeviren)

| Öneri | Neden | Not |
|-------|-------|-----|
| **BGE-m3** veya **multilingual-e5-large** | İçerik **Türkçe** → çok dilli model şart. İngilizce modeller Türkçe'de kötü çalışır. | Kendi makinende ücretsiz çalışır (`sentence-transformers`). |

⚠️ **En sık hata:** İngilizce bir embedding modeli (ör. `all-MiniLM`) seçip Türkçe içerikte düşük isabet almak. Türkçe için mutlaka çok dilli model.

## 2. Vektör veritabanı (indeksin durduğu yer)

| Aşama | Öneri | Neden |
|-------|-------|-------|
| Başlangıç | **Chroma** veya **FAISS** | Yerel, bedava, sunucusuz. Hızlı başlamak için. |
| Büyüme | **Qdrant** (self-hosted) veya **pgvector** | Metadata filtreleme + hybrid search güçlü; ücretsiz kendi sunucunda. |
| İleride | Qdrant Cloud / Milvus | Ölçek büyüyünce. |

**Neden Qdrant öne çıkıyor:** metadata filtreleme + hybrid search + self-host (ücretsiz) üçünü birden iyi yapıyor. Kurumsal hedef için sağlam.

## 3. Reranker (adayları eleyen kıdemli kütüphaneci)

| Öneri | Neden |
|-------|-------|
| **bge-reranker-v2-m3** | Çok dilli, açık, yerel çalışır, ücretsiz. Türkçe destekli. |

## 4. LLM (cevabı yazan)

| Seçenek | Durum |
|---------|-------|
| **Claude CLI (headless)** | Mevcut üyeliğinle, **yerel/kişisel** kullanımda ekstra ücretsiz. En kaliteli. ⭐ Başlangıç için. |
| **Açık model (HF)** | Herkese açık servis gerekirse; ücretsiz katman + açık LLM. |
| Claude API | En akıcı ama ücretli. Belki hiç gerekmez. |

**Kural:** LLM "fişli" olacak → bugün Claude CLI, yarın yerel/açık model. Kod değişmez. (Bkz. [06](06-model-bagimsizligi-ve-finetune.md))

## 5. Framework (çatı)

| Seçenek | Artı | Eksi |
|---------|------|------|
| **İnce özel katman** ⭐ | Her adımı görürsün, tam kontrol, öğrenirsin, bağımlılık az | Biraz daha çok kod |
| LlamaIndex | Hazır RAG bileşenleri, hızlı başlangıç | Sihri gizler, "içini" öğrenemezsin |
| LangChain | Çok bileşen, geniş ekosistem | Ağır, sık değişen API |

**Öneri:** Başta **ince özel katman** — çünkü mimariyi gerçekten anlamak ve "her şeye bağlanacak sağlam temel" istiyorsun. LlamaIndex'ten bileşenleri (ör. bir parser) tek tek ödünç alabiliriz, ama omurga bizim olsun.

## 6. Parsing / OCR (dosya → metin)

| İhtiyaç | Araç |
|---------|------|
| Temiz PDF/Word | `pypdf`, `python-docx`, `unstructured` |
| Taranmış belge (OCR) | `tesseract`, ileride `docling` / layout-farkında araçlar |

## 7. Sürekli akış / otomasyon

| İhtiyaç | Araç |
|---------|------|
| Olay tetikleme | **n8n** (zaten kullanıyorsun) → webhook ile ingestion tetikle |
| Zamanlanmış işler | cron / n8n schedule |

## 🧱 Önerilen başlangıç yığını (hepsi ücretsiz/yerel)

```
Embedding:  BGE-m3 (sentence-transformers)
Vektör DB:  Chroma (başta) → Qdrant self-host (büyüyünce)
Reranker:   bge-reranker-v2-m3
LLM:        Claude CLI (headless, üyelikle)
Framework:  ince özel Python katmanı
Parsing:    unstructured + tesseract
Akış:       n8n webhook → ingestion
Dil:        Python
```

Bu yığın: **sıfır ekstra ücret**, Türkçe uyumlu, tamamen fişli, kurumsala büyümeye açık.

---

**Önceki:** [04 — En İyi Teknikler](04-en-iyi-teknikler-sota.md) · **Sonraki:** [06 — Model Bağımsızlığı](06-model-bagimsizligi-ve-finetune.md)
