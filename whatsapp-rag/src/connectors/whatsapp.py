"""WhatsApp connector — dışa aktarılmış .txt sohbetini Message listesine çevirir.

WhatsApp export formatı platforma göre değişir; bu parser yaygın biçimleri
(iOS köşeli parantez, Android tire) ve çok satırlı mesajları destekler.
Sadece standart kütüphane kullanır — burada, ağsız ortamda test edilebilsin.
"""
from __future__ import annotations
import re
from datetime import datetime

from ..models import Message

# Görünmez yön işaretleri (WhatsApp export'una sızar)
_INVISIBLE = dict.fromkeys(map(ord, "‎‏‪‫‬⁦⁧⁨⁩"), None)

# Yeni mesaj başlığı: iki yaygın biçim
#   Android/dash : "08.07.2026, 14:32 - Ahmet: mesaj"   (tarih , saat - kalan)
#   iOS/bracket  : "[08.07.2026, 14:32:15] Ahmet: mesaj"
_DATE = r"\d{1,2}[./]\d{1,2}[./]\d{2,4}"
_TIME = r"\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][. ]?[Mm][.]?)?"
_RE_DASH = re.compile(rf"^\s*(?P<date>{_DATE}),?\s+(?P<time>{_TIME})\s+-\s+(?P<rest>.*)$")
_RE_BRACKET = re.compile(rf"^\s*\[(?P<date>{_DATE}),?\s+(?P<time>{_TIME})\]\s*(?P<rest>.*)$")

# Sistem mesajı ipuçları (gönderen yok, ": " ile ayrılmaz)
_SYSTEM_HINTS = (
    "end-to-end encrypted", "uçtan uca şifrele", "grubu oluşturdu", "created group",
    "oluşturdu", "ekledi", "added", "ayrıldı", "left", "çıkardı", "removed",
    "değiştirdi", "changed the subject", "grup açıklamas", "güvenlik kodu",
)
_MEDIA_HINTS = ("<medya dahil edilmedi>", "<media omitted>", "medya dahil edilmedi",
                "görüntü dahil edilmedi", "image omitted", "video omitted", "sticker omitted",
                "ses dahil edilmedi", "audio omitted", "gif dahil edilmedi")

_DATE_FORMATS = [
    "%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M",
    "%d.%m.%y %H:%M:%S", "%d.%m.%y %H:%M", "%d/%m/%y %H:%M:%S", "%d/%m/%y %H:%M",
    "%m/%d/%Y %I:%M %p", "%m/%d/%y %I:%M %p", "%m/%d/%Y %H:%M", "%m/%d/%y %H:%M",
]


def _parse_ts(date: str, time: str) -> str:
    time = time.replace(".", "").replace(" ", " ").strip()
    raw = f"{date} {time}"
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).isoformat()
        except ValueError:
            continue
    return raw  # çözülemezse ham bırak (nadiren)


def _classify(rest: str) -> Message:
    """Başlıktan sonraki 'kalan' → Message (gönderen + metin ayır, tür belirle)."""
    low = rest.lower()
    # "Gönderen: mesaj" mı?
    if ": " in rest:
        sender, text = rest.split(": ", 1)
        is_media = any(h in text.lower() for h in _MEDIA_HINTS)
        return Message(ts="", sender=sender.strip(), text=text.strip(), is_media=is_media)
    # ": " yoksa büyük ihtimalle sistem mesajı
    is_sys = any(h in low for h in _SYSTEM_HINTS) or True  # gönderensiz satır = sistem kabul et
    return Message(ts="", sender="__system__", text=rest.strip(), is_system=is_sys)


def parse(raw_text: str) -> list[Message]:
    """Ham export metnini Message listesine çevirir (çok satırlı mesajları birleştirir)."""
    messages: list[Message] = []
    for line in raw_text.splitlines():
        line = line.translate(_INVISIBLE).rstrip("\n")
        if not line.strip():
            # boş satır: önceki mesajın parçası olabilir
            if messages and not messages[-1].is_system:
                messages[-1].text += "\n"
            continue
        m = _RE_DASH.match(line) or _RE_BRACKET.match(line)
        if m:
            msg = _classify(m.group("rest"))
            msg.ts = _parse_ts(m.group("date"), m.group("time"))
            messages.append(msg)
        else:
            # başlık değil → önceki mesajın devamı (çok satırlı)
            if messages:
                messages[-1].text += "\n" + line.strip()
    return messages


def parse_file(path: str) -> list[Message]:
    with open(path, "r", encoding="utf-8") as f:
        return parse(f.read())
