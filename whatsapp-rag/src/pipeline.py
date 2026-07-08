"""İşleme hattı: temizle → maskele (KVKK) → konuşma pencerelerine böl → metadata.

Bu modül sadece standart kütüphane kullanır (ağsız test edilebilir).
Zenginleştirme (LLM ile özet + Q&A) ayrı modülde, opsiyonel.
"""
from __future__ import annotations
import hashlib
import re
from datetime import datetime, timedelta

from .models import Message, Chunk

# --- Temizleme ------------------------------------------------------------

# Tek başına anlamsız / gürültü mesajlar (tam eşleşme, küçük harf)
_NOISE = {"tamam", "ok", "okey", "peki", "👍", "👌", "+1", "eyvallah", "sağol",
          "teşekkürler", "tşk", "eline sağlık", "🙏", "😄", "😂", "..."}


def clean(messages: list[Message], drop_media: bool = True,
          drop_system: bool = True, drop_noise: bool = True) -> list[Message]:
    out: list[Message] = []
    for m in messages:
        if drop_system and m.is_system:
            continue
        if drop_media and m.is_media:
            continue
        t = m.text.strip()
        if not t:
            continue
        if drop_noise and t.lower() in _NOISE:
            continue
        out.append(m)
    return out


# --- Maskeleme (KVKK) -----------------------------------------------------

_PHONE = re.compile(r"(?:\+?\d[\d\s().\-]{7,}\d)")


def mask(messages: list[Message], mask_phones: bool = True,
         mask_names: bool = False) -> tuple[list[Message], dict[str, str]]:
    """Telefonları [TELEFON] ile, istenirse gönderen adlarını Kişi_N ile değiştirir.

    Dönüş: (maskeli mesajlar, isim_haritası). Harita yerelde saklanır (geri çözüm için).
    """
    name_map: dict[str, str] = {}
    counter = 0
    out: list[Message] = []
    for m in messages:
        text = _PHONE.sub("[TELEFON]", m.text) if mask_phones else m.text
        sender = m.sender
        if mask_names and sender != "__system__":
            if sender not in name_map:
                counter += 1
                name_map[sender] = f"Kişi_{counter}"
            sender = name_map[sender]
        out.append(Message(ts=m.ts, sender=sender, text=text,
                           is_system=m.is_system, is_media=m.is_media))
    return out, name_map


# --- Konuşma penceresine bölme -------------------------------------------

def _try_dt(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(ts)
    except (ValueError, TypeError):
        return None


def chunk(messages: list[Message], group_name: str,
          gap_minutes: int = 45, max_messages: int = 40,
          access_level: str = "ekip", lang: str = "tr") -> list[Chunk]:
    """Mesajları konuşma bloklarına böler.

    Yeni blok: zaman boşluğu > gap_minutes VEYA blok mesaj sayısı >= max_messages.
    """
    chunks: list[Chunk] = []
    buf: list[Message] = []
    ingest_date = datetime.now().date().isoformat()

    def flush():
        if not buf:
            return
        idx = len(chunks)
        text = "\n".join(f"{m.sender}: {m.text}" for m in buf)
        participants = sorted({m.sender for m in buf if m.sender != "__system__"})
        ts_first = buf[0].ts
        ts_last = buf[-1].ts
        cid = f"{_slug(group_name)}_{idx:04d}"
        meta = {
            "id": cid,
            "source": group_name,
            "source_type": "whatsapp",
            "katilimcilar": participants,
            "tarih_baslangic": ts_first,
            "tarih_bitis": ts_last,
            "mesaj_sayisi": len(buf),
            "dil": lang,
            "erisim_seviyesi": access_level,
            "guncel_mi": True,
            "ingest_tarihi": ingest_date,
            "icerik_hash": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
            "token_sayisi_yaklasik": max(1, len(text) // 4),
            # konu_etiketi zenginleştirme aşamasında doldurulur (LLM)
        }
        chunks.append(Chunk(id=cid, text=text, metadata=meta))
        buf.clear()

    prev_dt: datetime | None = None
    for m in messages:
        cur = _try_dt(m.ts)
        if buf and prev_dt and cur and (cur - prev_dt) > timedelta(minutes=gap_minutes):
            flush()
        buf.append(m)
        if len(buf) >= max_messages:
            flush()
            prev_dt = None
            continue
        prev_dt = cur or prev_dt
    flush()
    return chunks


_TR = str.maketrans("çğıiİöşüÇĞIİÖŞÜ", "cgiiiosucgiiosu")


def _slug(s: str) -> str:
    s = s.translate(_TR).lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "grup"
