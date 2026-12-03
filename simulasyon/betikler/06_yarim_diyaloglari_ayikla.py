#!/usr/bin/env python3
"""Soruyla biten 'cozuldu' diyaloglarını ham veriden ayıklar (arşive taşır).

  python betikler/06_yarim_diyaloglari_ayikla.py            # kuru çalıştırma, yalnızca sayar
  python betikler/06_yarim_diyaloglari_ayikla.py --uygula   # arşivle ve ham veriden çıkar
  --genis: kontrol_isteyen dışındaki senaryolarda da son mesajı '?' ile biten 'cozuldu' diyalogları dahil et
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


def etkilenmis(d: dict, genis: bool) -> bool:
    son = d["mesajlar"][-1]
    if d["bitis"] != "cozuldu" or son["rol"] != "ogretmen" or "?" not in son["icerik"]:
        return False
    if genis:
        return True
    s = d["senaryo"]
    return s["persona"]["acilis"] == "kontrol_isteyen" and s["bilgi_sablonu"] == "hepsi_biliyor"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(yollar.CONFIG))
    ap.add_argument("--uygula", action="store_true")
    ap.add_argument("--genis", action="store_true")
    args = ap.parse_args()
    y = config_yukle(args.config)["_yollar"]

    ham = Path(y["ham_diyaloglar"])
    kayitlar = list(jsonl_oku(ham))
    atilacak = [d for d in kayitlar if etkilenmis(d, args.genis)]
    ids = {d["id"] for d in atilacak}
    print(f"Toplam diyalog: {len(kayitlar)}, etkilenen: {len(ids)}")
    for d in atilacak[:5]:
        print(f"  {d['id']}: ...{d['mesajlar'][-1]['icerik'][:80]}")
    if not args.uygula:
        print("Kuru çalıştırma; dosyalar değişmedi. --uygula ile ayıkla.")
        return

    arsiv = ham.parent / "arsiv" / "yarim_diyaloglar.jsonl"   # mevcut_idler bu dosyayı okumaz
    arsiv.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(ham, ham.with_name(ham.name + ".bak"))
    with arsiv.open("a", encoding="utf-8") as f:
        for d in atilacak:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    tmp = ham.with_name(ham.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for d in kayitlar:
            if d["id"] not in ids:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
    tmp.replace(ham)

    # VARSAYIM: denemeler.jsonl kayıtlarında diyalog kimliği bu anahtarlardan birinde.
    den = Path(y["denemeler"])
    if den.exists():
        kalan = silinen = 0
        tmp = den.with_name(den.name + ".tmp")
        shutil.copy(den, den.with_name(den.name + ".bak"))
        with den.open(encoding="utf-8") as fi, tmp.open("w", encoding="utf-8") as fo:
            for satir in fi:
                k = json.loads(satir)
                kimlik = k.get("diyalog_id") or k.get("senaryo_id") or k.get("id")
                if kimlik in ids:
                    silinen += 1
                else:
                    fo.write(satir)
                    kalan += 1
        tmp.replace(den)
        print(f"denemeler.jsonl: {silinen} kayıt silindi, {kalan} kaldı")
    print(f"{len(ids)} diyalog ayıklandı. Yeniden üretmek için `03_simulasyon.py` çalıştır.")


if __name__ == "__main__":
    main()
