"""Veri modelleri — sistemin 'gerçeğin kaynağı' olan ham metin + metadata burada tanımlı.

Altın kural: ham metin ve metadata her zaman saklanır; vektörler bunlardan
yeniden üretilebilen atılabilir bir yansımadır.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Message:
    """WhatsApp'tan ayrıştırılmış tek bir mesaj."""
    ts: str            # ISO 8601, ör. "2026-07-08T14:32:00"
    sender: str        # gönderen (maskelenmiş olabilir)
    text: str          # mesaj metni
    is_system: bool = False   # "grup oluşturuldu", şifreleme bildirimi vb.
    is_media: bool = False    # "<Medya dahil edilmedi>"


@dataclass
class Chunk:
    """Bir konuşma penceresi = RAG'ın temel birimi.

    Tek mesaj değil, bir konuşma bloğu saklanır — çünkü sohbette bağlam akıştadır.
    """
    id: str
    text: str                              # bloğun tam metni (satır satır mesajlar)
    metadata: dict[str, Any] = field(default_factory=dict)

    # Zenginleştirme sonrası doldurulur (opsiyonel, LLM ile):
    summary: str | None = None
    qa_pairs: list[dict[str, str]] = field(default_factory=list)  # {soru, cevap, dayanak_cumle}

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Representation:
    """İndekslenecek tek bir 'temsil'. Çok-temsilli indeksleme için.

    Aynı chunk birden çok temsille indekslenir (ham metin, her Q&A sorusu, özet);
    hepsi aynı chunk_id'ye işaret eder.
    """
    id: str            # temsil kimliği, ör. "chunk123::q2"
    chunk_id: str      # ait olduğu chunk
    kind: str          # "text" | "question" | "summary"
    text: str          # embedlenen metin
