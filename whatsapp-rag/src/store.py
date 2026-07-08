"""Depolama + indeksleme.

- chunks.jsonl  : ham metin + metadata + Q&A  ← GERÇEĞİN KAYNAĞI (asla atılmaz)
- reps.jsonl    : indekslenen temsiller (çok-temsilli: metin + sorular + özet)
- embeddings.npy: reps ile hizalı vektörler   ← atılabilir, yeniden üretilebilir
- meta.json     : embedding modeli vb.

Embedding için sentence-transformers gerekir (yerel, ücretsiz). Ağ sadece
modeli İLK indirmede lazım; sonra çevrimdışı çalışır.
"""
from __future__ import annotations
import json
import os

from .models import Chunk, Representation

DEFAULT_MODEL = "BAAI/bge-m3"   # çok dilli, Türkçe destekli, ücretsiz


def build_representations(chunks: list[Chunk]) -> list[Representation]:
    reps: list[Representation] = []
    for c in chunks:
        reps.append(Representation(id=f"{c.id}::text", chunk_id=c.id, kind="text", text=c.text))
        if c.summary:
            reps.append(Representation(id=f"{c.id}::sum", chunk_id=c.id, kind="summary", text=c.summary))
        for j, qa in enumerate(c.qa_pairs):
            reps.append(Representation(id=f"{c.id}::q{j}", chunk_id=c.id,
                                       kind="question", text=qa["soru"]))
    return reps


def save(out_dir: str, chunks: list[Chunk], reps: list[Representation],
         model_name: str, embeddings=None) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "chunks.jsonl"), "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c.to_json(), ensure_ascii=False) + "\n")
    with open(os.path.join(out_dir, "reps.jsonl"), "w", encoding="utf-8") as f:
        for r in reps:
            f.write(json.dumps(r.__dict__, ensure_ascii=False) + "\n")
    meta = {"embedding_model": model_name, "chunk_sayisi": len(chunks),
            "temsil_sayisi": len(reps)}
    with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    if embeddings is not None:
        import numpy as np
        np.save(os.path.join(out_dir, "embeddings.npy"), embeddings)


def embed_texts(texts: list[str], model_name: str = DEFAULT_MODEL, log=print):
    """sentence-transformers ile embedle (lazy import)."""
    from sentence_transformers import SentenceTransformer
    log(f"  embedding modeli yükleniyor: {model_name} (ilk sefer indirilir)")
    model = SentenceTransformer(model_name)
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=True)


def load(out_dir: str):
    """Kaydedilmiş indeksi geri yükler → (chunks_by_id, reps, embeddings, meta)."""
    import numpy as np
    chunks: dict[str, dict] = {}
    with open(os.path.join(out_dir, "chunks.jsonl"), encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            chunks[c["id"]] = c
    reps: list[dict] = []
    with open(os.path.join(out_dir, "reps.jsonl"), encoding="utf-8") as f:
        for line in f:
            reps.append(json.loads(line))
    with open(os.path.join(out_dir, "meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    emb_path = os.path.join(out_dir, "embeddings.npy")
    embeddings = np.load(emb_path) if os.path.exists(emb_path) else None
    return chunks, reps, embeddings, meta
