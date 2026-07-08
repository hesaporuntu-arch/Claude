"""Zenginleştirme — her konuşma bloğu için özet + konu etiketi + Q&A üretir.

'Üreten' iş burada, offline (indeks kurulurken bir kez) yapılır → sorgu anında bedava.
Claude CLI kullanır; ağ/model indirmesi gerekmez.
"""
from __future__ import annotations

from .models import Chunk
from . import llm

_SYSTEM = (
    "Sen bir RAG veri hazırlama asistanısın. Sana bir WhatsApp konuşma bloğu verilir. "
    "SADECE bu bloğa dayanarak, dışarıdan bilgi katmadan çıktı üret. "
    "Uydurma yok. Türkçe yaz."
)

_PROMPT = """Aşağıdaki WhatsApp konuşma bloğunu analiz et.

--- KONUŞMA ---
{text}
--- SON ---

Şu JSON'u üret (başka hiçbir şey yazma):
{{
  "konu_etiketi": "2-4 kelimelik kısa konu",
  "ozet": "1-2 cümle özet",
  "qa": [
    {{"soru": "...", "cevap": "...", "dayanak_cumle": "bloktan birebir alıntı"}}
  ]
}}

Kurallar: Blokta gerçekten cevaplanabilen 2-5 soru üret. Her cevabın 'dayanak_cumle'si
blokta geçen gerçek bir cümle/mesaj olmalı. Cevap blokta yoksa o soruyu üretme."""


def enrich_chunk(chunk: Chunk) -> Chunk:
    try:
        data = llm.ask_json(_PROMPT.format(text=chunk.text[:6000]), system=_SYSTEM)
    except Exception as e:  # zenginleştirme başarısızsa blok yine de saklanır
        chunk.metadata["enrich_hata"] = str(e)[:200]
        return chunk
    chunk.summary = data.get("ozet")
    chunk.metadata["konu_etiketi"] = data.get("konu_etiketi")
    qa = data.get("qa", []) or []
    chunk.qa_pairs = [q for q in qa if q.get("soru") and q.get("cevap")]
    chunk.metadata["qa_sayisi"] = len(chunk.qa_pairs)
    chunk.metadata["uretici"] = "claude-cli"
    return chunk


def enrich_all(chunks: list[Chunk], log=print) -> list[Chunk]:
    for i, c in enumerate(chunks, 1):
        enrich_chunk(c)
        log(f"  zenginleştirildi {i}/{len(chunks)}  (konu: {c.metadata.get('konu_etiketi')})")
    return chunks
