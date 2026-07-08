"""Sohbeti işle ve indeksle.

Kullanım:
  python -m src.ingest data/sample_chat.txt --grup "İş Grubu"
  python -m src.ingest data/benim_sohbetim.txt --grup "İş Grubu" --mask-names --enrich

Aşamalar: ayrıştır → temizle → maskele → böl → (zenginleştir) → (embedle) → kaydet
`--raw-only` sadece ayrıştır+böl+kaydet yapar (ağ/model gerekmez, hızlı test).
"""
from __future__ import annotations
import argparse
import json
import os

from .connectors import whatsapp
from . import pipeline, store


def main():
    ap = argparse.ArgumentParser(description="WhatsApp sohbetini RAG'a işle")
    ap.add_argument("file", help="WhatsApp export .txt dosyası")
    ap.add_argument("--grup", default="WhatsApp Grubu", help="Grup adı (metadata)")
    ap.add_argument("--out", default="index", help="Çıktı klasörü")
    ap.add_argument("--gap", type=int, default=45, help="Yeni konuşma için dakika boşluğu")
    ap.add_argument("--max-mesaj", type=int, default=40, help="Blok başına maks mesaj")
    ap.add_argument("--mask-names", action="store_true", help="İsimleri Kişi_N ile maskele")
    ap.add_argument("--no-mask-phones", action="store_true", help="Telefon maskelemeyi kapat")
    ap.add_argument("--enrich", action="store_true", help="Claude CLI ile özet+Q&A üret")
    ap.add_argument("--embed", dest="embed", action="store_true", default=True)
    ap.add_argument("--raw-only", action="store_true", help="Sadece ayrıştır+böl+kaydet")
    ap.add_argument("--model", default=store.DEFAULT_MODEL)
    args = ap.parse_args()

    print(f"→ Ayrıştırılıyor: {args.file}")
    msgs = whatsapp.parse_file(args.file)
    print(f"  {len(msgs)} mesaj bulundu")

    msgs = pipeline.clean(msgs)
    print(f"  temizlikten sonra {len(msgs)} mesaj")

    msgs, name_map = pipeline.mask(msgs, mask_phones=not args.no_mask_phones,
                                   mask_names=args.mask_names)

    chunks = pipeline.chunk(msgs, group_name=args.grup, gap_minutes=args.gap,
                            max_messages=args.max_mesaj)
    print(f"  {len(chunks)} konuşma bloğu (chunk) oluşturuldu")

    if args.enrich and not args.raw_only:
        from . import enrich
        print("→ Zenginleştiriliyor (Claude CLI)...")
        enrich.enrich_all(chunks)

    reps = store.build_representations(chunks)
    embeddings = None
    if args.embed and not args.raw_only:
        print(f"→ Embedleniyor ({len(reps)} temsil)...")
        embeddings = store.embed_texts([r.text for r in reps], model_name=args.model)

    store.save(args.out, chunks, reps, model_name=args.model, embeddings=embeddings)
    if name_map:
        with open(os.path.join(args.out, "isim_haritasi.json"), "w", encoding="utf-8") as f:
            json.dump(name_map, f, ensure_ascii=False, indent=2)  # yerelde kalır!

    print(f"\n✓ Bitti. İndeks: {args.out}/")
    print(f"  chunks.jsonl (gerçeğin kaynağı) · reps.jsonl · "
          f"{'embeddings.npy' if embeddings is not None else '(embedding yok)'}")
    if not args.raw_only and embeddings is None:
        print("  Not: embedding atlandı. Sormak için önce --embed ile çalıştırın.")


if __name__ == "__main__":
    main()
