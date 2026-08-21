# 08 — Test Kapsamı Analizi ve İyileştirme Önerileri

> Durum tespiti: depoda **hiç test yok** (0 test dosyası, test bağımlılığı yok,
> CI'da test adımı yok — `.github/workflows/pages.yml` sadece site deploy ediyor).
> Tek çalıştırılabilir kod `whatsapp-rag/` altındaki ~660 satırlık Python paketi.

## 1. Mevcut Durum

| Modül | Satır | Test | Ağ/dış bağımlılık | Test edilebilirlik |
|---|---|---|---|---|
| `connectors/whatsapp.py` | 89 | ❌ | yok (stdlib) | ✅ çok kolay (saf fonksiyonlar) |
| `pipeline.py` (temizle/maskele/böl) | 133 | ❌ | yok (stdlib) | ✅ çok kolay |
| `models.py` | 49 | ❌ | yok | ✅ trivial |
| `store.py` (kaydet/yükle/temsiller) | 74 | ❌ | numpy, sentence-transformers (lazy) | ✅ `build_representations` + save/load tmpdir ile |
| `llm.py` (Claude CLI sarmalayıcı) | 60 | ❌ | `claude` komutu (subprocess) | ⚠️ `ask_json` ayrıştırıcısı saf → kolay; `ask` mock ister |
| `retrieve.py` (hybrid arama, RRF) | 92 | ❌ | numpy, bm25, ST (lazy) | ⚠️ `_rrf`/`_tok`/dedup saf → kolay; `search` fikstür ister |
| `enrich.py` | 55 | ❌ | llm üzerinden CLI | ⚠️ `llm.ask_json` mock'lanarak kolay |
| `ingest.py` / `ask.py` (CLI) | 112 | ❌ | dosya sistemi | ⚠️ smoke test (`--raw-only`) ile kolay |

Kod tabanı test için aslında **çok elverişli**: ayrıştırma/temizleme/bölme
katmanları bilinçli olarak sadece standart kütüphane ile yazılmış (docstring'ler
"ağsız ortamda test edilebilsin" diyor) — ama bu sözü tutan test henüz yazılmamış.

## 2. Testlerin Yakalayacağı, Doğrulanmış Gerçek Hatalar

Analiz sırasında kod çalıştırılarak doğrulandı; her biri ilk yazılacak
testlerin hedefi olmalı:

1. **Telefon maskesi tarih ve numaraları yutuyor** (`pipeline.py:39`).
   `_PHONE` deseni 8+ haneli her sayı dizisini eşliyor:
   `"Toplantı 08.07.2026, saat 14:30"` → `"Toplantı [TELEFON]"`,
   `"Fatura no 1234567890"` → `"Fatura no [TELEFON]"`.
   KVKK maskesi derken aranabilir içerik (tarihler, fatura/sipariş numaraları)
   siliniyor — RAG'ın tam da getirmesi gereken bilgiler.

2. **Türkçe ÖÖ/ÖS saat biçimi çözülmüyor** (`connectors/whatsapp.py:34-38`).
   `"2:32 ÖS"` hiçbir formata uymuyor → ham string dönüyor →
   `pipeline._try_dt` None veriyor → **zaman boşluğuna göre bölme sessizce
   devre dışı kalıyor** ve tüm sohbet tek pencere mantığıyla akıyor.
   Türkçe telefonların export'unda bu biçim yaygın.

3. **`_classify` içindeki `or True` sistem ipuçlarını ölü koda çeviriyor**
   (`connectors/whatsapp.py:61`): `": "` içermeyen her başlık satırı koşulsuz
   sistem mesajı sayılıyor. Niyet bu olabilir ama o zaman `_SYSTEM_HINTS`
   listesinin ve `any(...)` çağrısının anlamı yok; niyet bu değilse
   iki nokta içermeyen gerçek mesajlar sessizce siliniyor (`clean` sistem
   mesajlarını atıyor). Test yazmak bu belirsizliği kararlaştırmaya zorlar.

4. **Medya bayrağı çok satırlı mesajlarda ilk satıra göre donuyor**
   (`connectors/whatsapp.py:75-83`): devam satırları `is_media`'yı
   güncellemiyor; ayrıca boş satırlar medya mesajlarının bile metnine `"\n"`
   ekliyor.

Bunlar dışında test edilmeden riskli kalan davranışlar: `llm.ask_json`'un
elle yazılmış JSON ayıklayıcısı (iç içe yapı, string içinde `}` kaçışları),
`chunk`'ta `max_messages` taşmasından sonra `prev_dt = None` sıfırlaması,
`retrieve.search`'te embedding yok + `rank_bm25` kurulu değilken sessizce boş
sonuç dönmesi ("kayıt yok" cevabı, aslında indeks dolu).

## 3. Önerilen İyileştirme Alanları (öncelik sırasıyla)

### Öncelik 1 — WhatsApp ayrıştırıcı (`connectors/whatsapp.py`)
Sistemin giriş kapısı; burada kaybolan mesaj zincirin sonuna kadar kayıp.
Golden-file testleri yazın: her desteklenen biçim için küçük bir export örneği
(`tests/fixtures/`) + beklenen `Message` listesi.

Kapsanacak vakalar:
- Android tire ve iOS köşeli parantez biçimleri; 2 ve 4 haneli yıl; `.` ve `/` ayraçları
- 12 saat AM/PM (İngilizce) **ve ÖÖ/ÖS (Türkçe — bugün kırık)**
- Çok satırlı mesajlar, boş satırlar, görünmez yön karakterleri (U+200E vb.)
- Sistem mesajları (şifreleme bildirimi, "grubu oluşturdu", katılma/ayrılma)
- Medya mesajları (Türkçe + İngilizce ipuçları), `": "` içeren sistem satırları
- Çözülemeyen tarih → ham string döndüğünün ve downstream etkisinin belgelenmesi

### Öncelik 2 — Maskeleme / KVKK (`pipeline.mask`)
Gizlilik garantisi veren kod, testsiz bırakılamaz.
- Gerçek telefon biçimleri maskeleniyor mu: `+90 532 123 45 67`, `0532-123-4567`, `(212) 555 12 34`
- **Maskelenmemesi gerekenler**: tarihler, saat aralıkları, fatura/IBAN dışı sayılar (bugün kırık)
- `mask_names=True`: aynı gönderen → aynı `Kişi_N`; `__system__` maskelenmez;
  isim haritası doğru ve deterministik
- Bilinen boşluk: gönderen adı maskelenirken **mesaj metninde geçen isimler
  maskelenmiyor** — test bunu belgeleyip bilinçli karar haline getirmeli

### Öncelik 3 — Bölme ve temizleme (`pipeline.chunk`, `pipeline.clean`)
- Zaman boşluğu > `gap_minutes` → yeni blok; `max_messages` sınırı; ikisinin etkileşimi
  (taşma sonrası `prev_dt=None` sıfırlamasının davranışı)
- Metadata sözleşmesi: `katilimcilar` sıralı/tekil, `tarih_baslangic/bitis`,
  `icerik_hash` deterministik, `id` slug'ı Türkçe karakterlerle (`_slug("İş Grubu") == "is-grubu"`)
- `datetime.now()` kullanımı enjekte edilebilir yapılmalı (test için `ingest_date` parametresi)
- `clean`: gürültü listesi tam eşleşme (büyük/küçük harf), medya/sistem/boş metin düşürme

### Öncelik 4 — `llm.ask_json` ayrıştırıcısı (saf, kolay, riskli)
Elle yazılmış durum makinesi; property-test'e çok uygun:
- Önünde/arkasında düz metin olan JSON, iç içe obje/dizi, string içinde `{`/`}` ve `\"`
- JSON hiç yoksa / kapanmıyorsa doğru hata
- `json.loads(çıktı)` her geçerli JSON için round-trip (hypothesis ile)

### Öncelik 5 — Depolama round-trip + hybrid arama (`store`, `retrieve`)
- `build_representations`: text/summary/soru temsilleri, `chunk_id` işaretleri, kararlı id'ler
- `save` → `load` round-trip (tmp dizin): Türkçe karakterler, embeddings'siz durum
- `_rrf`: bilinen sıralamalarla deterministik füzyon (iki listede de üstte olan kazanır)
- `search`: küçük sahte embedding matrisi (numpy) ile uçtan uca — temsil→chunk
  indirgeme, tekilleştirme, `top_chunks` sınırı; embedding yokken sadece BM25;
  **ikisi de yokken sessiz boş dönüş** davranışının belgelenmesi
- `enrich_chunk`: `llm.ask_json` monkeypatch'lenerek başarı + hata yolları
  (`enrich_hata` metadata'sı, eksik alanlı QA'ların elenmesi)

### Öncelik 6 — CLI smoke testleri + CI
- `python -m src.ingest data/sample_chat.txt --raw-only --out <tmp>` çıkış kodu 0,
  `chunks.jsonl`/`reps.jsonl`/`meta.json` oluşuyor (ağ gerekmez — README'nin
  "hızlı test" vaadi zaten bu)
- GitHub Actions'a `pytest` işi: stdlib-only testler her push'ta koşar;
  numpy/bm25 isteyenler `pip install numpy rank-bm25` ile aynı işte, ST/embedding
  isteyenler işaretlenip (marker) CI'da atlanır

## 4. Önerilen Altyapı

```
whatsapp-rag/
  tests/
    fixtures/           # küçük, anonim export örnekleri (golden files)
    test_whatsapp_parser.py
    test_pipeline_mask.py
    test_pipeline_chunk.py
    test_llm_json.py
    test_store_roundtrip.py
    test_retrieve.py
    test_ingest_smoke.py
  pyproject.toml        # [tool.pytest.ini_options], coverage ayarı
```

- **pytest + pytest-cov**; hedef: stdlib katmanlarında (parser, pipeline, llm.ask_json)
  ~%90 satır kapsamı — bu üç modül toplam kodun yarısı ve hiçbir ek bağımlılık istemiyor.
- **hypothesis** (opsiyonel): `ask_json` ve telefon regex'i için property testleri.
- LLM (`llm.ask`) ve embedding (`embed_texts`) çağrıları testlerde daima mock —
  ağ/CLI'ya dokunan tek şey, işaretli entegrasyon testleri olmalı.
- İleride (roadmap'teki "değerlendirme katmanı"): küçük bir soru→beklenen-chunk
  altın seti ile retrieval kalitesi regresyon testi (recall@k).

## 5. Özet

Kod tabanı küçük ve test edilebilirlik gözetilerek yazılmış; buna rağmen kapsam
%0 ve analiz sırasında üç doğrulanmış hata bulundu (maske aşırı-eşleşmesi,
ÖÖ/ÖS saatleri, `or True`). En yüksek getiri, sıfır ek bağımlılıkla yazılabilen
parser + maskeleme + bölme testlerinde; bunlar tek başına kodun yarısını güvence
altına alır ve KVKK/veri-kaybı risklerini kapatır.
