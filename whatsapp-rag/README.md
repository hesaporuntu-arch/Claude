# WhatsApp RAG — İş Grubu Sohbetini Sorgulanabilir Yap

WhatsApp iş grubu sohbetini (dışa aktarılmış `.txt`) **yerel, ücretsiz ve gizli**
bir soru-cevap sistemine dönüştürür. "Geçen ay teslimatı kim üstlenmişti?",
"Bu müşteriyle fiyat konusunda ne konuşulmuştu?" gibi soruları, **kaynak göstererek**
cevaplar.

> 🤖 **Bir Claude Code ajanıysan:** doğrudan [`AGENT_BUILD_GUIDE.md`](AGENT_BUILD_GUIDE.md)'ı uygula.

## Neden bu tasarım?

- 🔒 **Gizli:** Her şey kendi makinende çalışır. Sohbet ve indeks repoya girmez (KVKK).
- 💸 **Ücretsiz:** Embedding yerel (bge-m3); cevaplar Claude CLI ile (mevcut üyeliğin).
- 🧩 **Modelden bağımsız:** Ham metin + metadata kalıcı; vektörler yeniden üretilebilir.
- 📎 **Kaynaklı:** Her cevap hangi konuşmadan geldiğini gösterir; bilmiyorsa "bilmiyorum" der.

## Hızlı başlangıç

```bash
# 1) Kurulum
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# (Cevap üretimi için Claude CLI kurulu + giriş yapılmış olmalı: https://docs.claude.com/claude-code)

# 2) Örnekle dene
python -m src.ingest data/sample_chat.txt --grup "Test" --enrich
python -m src.ask "kamyon arızası sonrası teslimat ne oldu?"

# 3) Kendi sohbetinle (data/ içine .txt koy)
python -m src.ingest data/is_grubu.txt --grup "İş Grubu" --mask-names --enrich
python -m src.ask
```

## Nasıl çalışır? (boru hattı)

```
export.txt
  │  connectors/whatsapp.py   → mesajları ayrıştır (çok satırlı, iOS/Android)
  │  pipeline.clean           → gürültü/medya/sistem mesajı ele
  │  pipeline.mask            → telefon [TELEFON], isim Kişi_N (KVKK)
  │  pipeline.chunk           → konuşma pencerelerine böl (+ metadata)
  │  enrich (Claude CLI)      → özet + konu + Q&A  [opsiyonel]
  │  store.embed              → çok-temsilli embedding (bge-m3)
  ▼
index/  chunks.jsonl (kaynak) · reps.jsonl · embeddings.npy
  │  retrieve.search          → hybrid (anlam + kelime) + birleştirme
  │  retrieve.answer          → Claude CLI kaynağa dayalı cevap yazar
  ▼
Kaynaklı Türkçe cevap
```

## Komutlar

| Komut | Ne yapar |
|-------|----------|
| `python -m src.ingest <dosya> --grup "Ad"` | Sohbeti işle + embedle |
| `... --mask-names` | İsimleri de maskele (telefon zaten maskeli) |
| `... --enrich` | Claude CLI ile özet + Q&A üret |
| `... --raw-only` | Sadece ayrıştır+böl (ağsız hızlı test) |
| `python -m src.ask "soru"` | Soru sor (boşsa etkileşimli) |

## Dosya düzeni

```
src/
  connectors/whatsapp.py   WhatsApp export ayrıştırıcı
  pipeline.py              temizle · maskele · böl
  enrich.py                özet + Q&A (Claude CLI)
  store.py                 çok-temsilli embedding + kayıt
  retrieve.py              hybrid arama + cevap
  ingest.py / ask.py       çalıştırılan komutlar
data/sample_chat.txt       örnek (gerçek veri buraya, git'e girmez)
```

Mimari bütünü: ana repo `docs/` ve `https://hesaporuntu-arch.github.io/Claude/`
