#!/usr/bin/env python3
"""REVIEW kararlı diyalogları seçimli olarak ACCEPT kararına taşır.

Varsayılan kuru çalıştırmadır; dosyaya yazmak için --uygula verin.
--kapsam guvenli: yalnızca dil/erken_sonuc/son_cevap_var dışındaki uyarıları taşır.
--kapsam hepsi  : bütün REVIEW kayıtlarını taşır.

Örnek:
  python betikler/07_review_kabul.py
  python betikler/07_review_kabul.py --kapsam hepsi
  python betikler/07_review_kabul.py --kapsam guvenli --uygula
  python betikler/05_egitim_formatina_cevir.py
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import yollar  # noqa: E402
from src.ortak import config_yukle, jsonl_oku  # noqa: E402

# İçerik/içerik güvenliği açısından daha riskli görülen uyarılar.
RISKLI = {"dil", "erken_sonuc", "son_cevap_var"}


def uyarilar(kayit: dict) -> set[str]:
    return {u for m in kayit.get("mesajlar", [])
            for u in ((m.get("meta") or {}).get("uyarilar") or [])}


def sec(kayitlar: list[dict], kapsam: str) -> list[dict]:
    secilen = []
    for d in kayitlar:
        if d.get("karar") != "REVIEW":
            continue
        if kapsam == "guvenli" and uyarilar(d) & RISKLI:
            continue
        secilen.append(d)
    return secilen


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default=str(yollar.CONFIG))
    ap.add_argument("--dosya", help="varsayılan: config'teki ham_diyaloglar yolu")
    ap.add_argument("--kapsam", choices=["guvenli", "hepsi"], default="guvenli")
    ap.add_argument("--uygula", action="store_true", help="değişiklikleri dosyaya yaz")
    args = ap.parse_args()

    cfg = config_yukle(args.config)
    yol = Path(args.dosya) if args.dosya else Path(cfg["_yollar"]["ham_diyaloglar"])
    bozuk: list[int] = []
    kayitlar = jsonl_oku(yol, bozuk_satirlar=bozuk)
    if bozuk and args.uygula:
        sys.exit(f"Bozuk JSONL satırları var ({bozuk}); veri kaybını önlemek için yazılmadı.")
    secilen = sec(kayitlar, args.kapsam)

    print(f"Dosya: {yol}")
    print(f"Toplam kayıt: {len(kayitlar)}")
    print(f"REVIEW: {sum(1 for d in kayitlar if d.get('karar') == 'REVIEW')}")
    print(f"Seçilen ({args.kapsam}): {len(secilen)}")
    if args.kapsam == "guvenli":
        print(f"Riskli uyarı nedeniyle bırakılan: "
              f"{sum(1 for d in kayitlar if d.get('karar') == 'REVIEW' and uyarilar(d) & RISKLI)}")
    for d in secilen[:10]:
        print(f"  {d.get('id')}  {sorted(uyarilar(d))}")

    if not args.uygula:
        print("\nKuru çalıştırma. Yazmak için --uygula ekleyin.")
        return

    yedek = yol.with_name(yol.name + ".bak")
    shutil.copy2(yol, yedek)
    for d in secilen:
        d["onceki_karar"] = "REVIEW"
        d["kabul_kaynagi"] = f"review_{args.kapsam}"
        d["karar"] = "ACCEPT"
    gecici = yol.with_name(yol.name + ".tmp")
    with gecici.open("w", encoding="utf-8") as f:
        for d in kayitlar:
            print(json.dumps(d, ensure_ascii=False), file=f)
    gecici.replace(yol)
    print(f"\nYazıldı: {yol}  (yedek: {yedek})")
    print("Şimdi: python betikler/05_egitim_formatina_cevir.py")


if __name__ == "__main__":
    main()
