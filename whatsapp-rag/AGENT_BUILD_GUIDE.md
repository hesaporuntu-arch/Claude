# AJAN YAPIM KILAVUZU — WhatsApp RAG

> **Bu dosya, kullanıcının bilgisayarındaki Claude Code ajanına yazılmıştır.**
> Kullanıcı sana "şu repoya bak ve yap" dedi. Aşağıdaki adımları sırayla,
> kullanıcıya gereksiz soru sormadan uygula. Kod hazır ve çalışır durumda;
> senin işin: kurmak, kullanıcının gerçek sohbetini işlemek ve sorgulanabilir hale getirmek.

## 0. Bu proje nedir?

Kullanıcının **WhatsApp iş grubu** sohbetini (dışa aktarılmış `.txt`) yerel, ücretsiz,
gizli bir RAG sistemine dönüştürür. Mimarinin tamamı ana repodaki `docs/` ve canlı
sitede anlatılıyor; bu proje onun **ilk gerçek connector'ı**.

**İlkeler (bozma):**
- Ham metin + metadata = gerçeğin kaynağı, asla atılmaz (`index/chunks.jsonl`).
- Vektörler atılabilir yansıma; modelden bağımsız.
- KVKK: gerçek sohbet ve indeks **repoya girmez** (`.gitignore` ayarlı). Yerelde kalır.
- Cevap üretimi Claude CLI ile (kullanıcının üyeliği, ekstra ücret yok).

## 1. Ön koşulları doğrula

```bash
python3 --version          # 3.10+ olmalı
claude --version           # Claude CLI kurulu ve giriş yapılmış olmalı
```
- `claude` yoksa: kullanıcıyı https://docs.claude.com/claude-code adresine yönlendir,
  kurup `claude` ile giriş yapmasını iste. (Getirme claude'suz da çalışır, ama cevap üretimi çalışmaz.)
- Sanal ortam öner:
```bash
cd whatsapp-rag
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Önce ÖRNEK ile sağlaması (kullanıcı verisi olmadan)

Kodun çalıştığını kanıtla:
```bash
# a) Sadece ayrıştır+böl (ağ/model gerekmez):
python -m src.ingest data/sample_chat.txt --grup "Test" --raw-only --out /tmp/ornek
#   Beklenen: ~19 mesaj → 5 konuşma bloğu, index dosyaları oluşur.

# b) Tam işle (embedding modeli ilk seferde inilir) + sor:
python -m src.ingest data/sample_chat.txt --grup "Test" --enrich
python -m src.ask "kamyon neden arızalandı, teslimat ne oldu?"
#   Beklenen: kaynak göstererek, sadece sohbete dayalı Türkçe cevap.
```
Bu çalışıyorsa sistem sağlam demektir.

## 3. Kullanıcının GERÇEK sohbetini işle

1. Kullanıcıdan WhatsApp export `.txt` dosyasını iste; `data/` içine koy
   (ör. `data/is_grubu.txt`). **Bu dosya git'e girmez** (`.gitignore` hallediyor).
2. İşle — KVKK için maskeleme açık, zenginleştirme açık:
```bash
python -m src.ingest data/is_grubu.txt --grup "İş Grubu" --mask-names --enrich
```
   - `--mask-names`: isimleri Kişi_N yapar (harita `index/isim_haritasi.json`, yerelde kalır).
   - `--enrich`: her bloğa Claude CLI ile özet + konu + Q&A ekler (offline, bir kez).
   - Telefon maskeleme varsayılan açık.
3. Sor:
```bash
python -m src.ask                      # etkileşimli
python -m src.ask "geçen ay X müşterisiyle ne konuşuldu?"
```

## 4. Format uymazsa (parser)

WhatsApp export formatı platforma göre değişir. `src/connectors/whatsapp.py`
iki yaygın biçimi (Android tire, iOS köşeli parantez) ve çok satırlı mesajları destekler.
Kullanıcının dosyası ayrıştırılamıyorsa (0 mesaj / yanlış bölme):
- Dosyanın ilk 10 satırına bak, tarih/saat biçimini tespit et.
- `_RE_DASH` / `_RE_BRACKET` regex'lerini veya `_DATE_FORMATS` listesini genişlet.
- `--raw-only` ile hızlıca tekrar dene.

## 5. "HARİKA" kabul kriterleri (bunları sağla)

- [ ] Her cevap **kaynak gösteriyor** (grup · tarih · blok id).
- [ ] Cevap **yoksa "bilmiyorum" diyor**, uydurmuyor.
- [ ] Konuşma blokları mantıklı (tek mesaj değil, konu bütünlüğü var).
- [ ] Metadata dolu: katılımcılar, tarih aralığı, mesaj sayısı, hash, dil, erişim.
- [ ] `--enrich` sonrası her blokta `konu_etiketi` + Q&A var, Q&A'ların `dayanak_cumle`'si gerçek.
- [ ] Telefon/isim maskeleme çalışıyor; `index/` ve gerçek `.txt` **commit edilmemiş**.
- [ ] `chunks.jsonl` embedding'den bağımsız duruyor (modeli değiştirince yeniden embed edilebilir).

## 6. Sonraki adımlar (kullanıcı isterse)

Bunlar mimaride var, sırası gelince eklenir (ana repodaki `docs/04` ve `docs/07`):
- **Reranker** (`bge-reranker-v2-m3`) → `src/retrieve.py` içine cross-encoder ekle.
- **Kalıcı vektör DB** (Chroma/Qdrant) → şu an numpy+jsonl; `src/store.py` soyut.
- **Yeni connector'lar** (Drive, e-posta) → `src/connectors/` altına aynı arayüzle ekle.
- **Artımlı besleme** (watermark) → yeni export'ları eskiyle birleştirme.

## 7. Mimari bağlam

Bu proje büyük resmin bir parçası. Tam mimari:
- Dokümanlar: ana repo `docs/01..07`
- Canlı harita: `https://hesaporuntu-arch.github.io/Claude/`

Takıldığın yerde kullanıcıya sor; ama önce bu kılavuzu ve `README.md`'yi uygula.
