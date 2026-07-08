"""Getirme + cevap.

Hybrid arama: anlamsal (embedding) + kelime (BM25), RRF ile birleştirilir.
İsteğe bağlı reranker. Sonra Claude CLI kaynağa dayalı cevap yazar, atıf verir,
bulamazsa 'bilmiyorum' der.
"""
from __future__ import annotations
import re

from . import store, llm

_TOKEN = re.compile(r"\w+", re.UNICODE)


def _tok(s: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(s)]


def _cosine_topk(query_vec, embeddings, k):
    import numpy as np
    sims = embeddings @ query_vec  # normalize edilmiş → iç çarpım = kosinüs
    idx = np.argsort(-sims)[:k]
    return [(int(i), float(sims[i])) for i in idx]


def _bm25_topk(query, rep_texts, k):
    try:
        from rank_bm25 import BM25Okapi
    except ImportError:
        return []
    bm = BM25Okapi([_tok(t) for t in rep_texts])
    scores = bm.get_scores(_tok(query))
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
    return [(i, float(scores[i])) for i in order]


def _rrf(*rankings, k=60):
    """Reciprocal Rank Fusion — farklı aramaları adilce birleştirir."""
    score: dict[int, float] = {}
    for ranking in rankings:
        for rank, (idx, _) in enumerate(ranking):
            score[idx] = score.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(score, key=lambda i: -score[i])


def search(out_dir: str, query: str, top_chunks: int = 4, pool: int = 20):
    chunks, reps, embeddings, meta = store.load(out_dir)
    rep_texts = [r["text"] for r in reps]

    dense = []
    if embeddings is not None:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(meta["embedding_model"])
        qv = model.encode(query, normalize_embeddings=True)
        dense = _cosine_topk(qv, embeddings, pool)
    sparse = _bm25_topk(query, rep_texts, pool)

    fused = _rrf(dense, sparse) if (dense or sparse) else []
    # temsil → chunk'a indir, tekilleştir, sırayı koru
    seen, ordered_chunk_ids = set(), []
    for rep_idx in fused:
        cid = reps[rep_idx]["chunk_id"]
        if cid not in seen:
            seen.add(cid)
            ordered_chunk_ids.append(cid)
        if len(ordered_chunk_ids) >= top_chunks:
            break
    return [chunks[cid] for cid in ordered_chunk_ids]


def _context(hits: list[dict]) -> str:
    blocks = []
    for h in hits:
        m = h["metadata"]
        kaynak = f"{m['source']} · {m.get('tarih_baslangic','')[:10]} · {m['id']}"
        blocks.append(f"[KAYNAK: {kaynak}]\n{h['text']}")
    return "\n\n".join(blocks)


_SYSTEM = (
    "Sen bir WhatsApp iş grubu asistanısın. SADECE sana verilen konuşma bloklarına "
    "dayanarak Türkçe cevap ver. Cevabın sonunda hangi [KAYNAK]'ları kullandığını yaz. "
    "Bloklarda cevap yoksa 'Bu konuda kayıtlarda bilgi bulamadım' de — ASLA uydurma."
)


def answer(out_dir: str, query: str, top_chunks: int = 4) -> str:
    hits = search(out_dir, query, top_chunks=top_chunks)
    if not hits:
        return "Kayıtlarda ilgili bir konuşma bulunamadı."
    prompt = f"Soru: {query}\n\nİlgili konuşma blokları:\n\n{_context(hits)}\n\nCevap:"
    return llm.ask(prompt, system=_SYSTEM)
