"""İndekse soru sor.

Kullanım:
  python -m src.ask "geçen hafta teslimat gecikmesi konuşuldu mu?"
  python -m src.ask            # etkileşimli mod
"""
from __future__ import annotations
import argparse

from . import retrieve, llm


def main():
    ap = argparse.ArgumentParser(description="WhatsApp RAG'a soru sor")
    ap.add_argument("soru", nargs="?", help="Sorunuz (boşsa etkileşimli mod)")
    ap.add_argument("--out", default="index", help="İndeks klasörü")
    ap.add_argument("--k", type=int, default=4, help="Kaç konuşma bloğu getirilsin")
    args = ap.parse_args()

    if not llm.available():
        print("⚠ `claude` komutu bulunamadı. Cevap üretimi için Claude CLI kurulu "
              "ve giriş yapılmış olmalı. (Getirme yine de çalışır.)")

    if args.soru:
        print(retrieve.answer(args.out, args.soru, top_chunks=args.k))
        return

    print("Etkileşimli mod — çıkmak için boş bırakıp Enter.")
    while True:
        try:
            q = input("\nSoru> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            break
        print("\n" + retrieve.answer(args.out, q, top_chunks=args.k))


if __name__ == "__main__":
    main()
