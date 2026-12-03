#!/usr/bin/env python3
"""Her kabul edilmiş konuşmadan tek eğitim kaydı üretir. Türetilmiş dosyaları atomik yeniler."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import yollar
from src.egitim import egitim_kaydi
from src.ortak import config_yukle, jsonl_oku


def dpo_yaz(hedef, kabul_edilen, denemeler):
    """Aynı çalışmada aynı görünür geçmiş için teknik olarak reddedilen adayları eşle."""
    gruplar = defaultdict(list)
    for x in denemeler:
        if x.get("rol") == "ogretmen" and not x["kabul"]:
            gruplar[(x["diyalog_id"], x["calisma_id"], x["baglam_uzunlugu"])].append(x)
    with hedef.with_suffix(".tmp").open("w", encoding="utf-8") as f:
        for d, ornek in kabul_edilen:
            for i in range(1, len(ornek["messages"]), 2):
                for ret in gruplar[(d["id"], d["calisma_id"], i)]:
                    aday = {"id": f"{d['id']}__t{i//2+1}__r{ret['deneme']}", "split": ornek["split"],
                            "prompt": [{"role": m["role"], "content": m["content"]} for m in ornek["messages"][:i]],
                            "chosen": ornek["messages"][i],
                            "rejected": {"role": "assistant", "content": ret["cevap"]},
                            "red_nedeni": ret["sorunlar"]}
                    if "reasoning_content" in aday["chosen"]:
                        aday["rejected"]["reasoning_content"] = ret["iz"]
                    print(json.dumps(aday, ensure_ascii=False), file=f)
    hedef.with_suffix(".tmp").replace(hedef)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default=str(yollar.CONFIG))
    ap.add_argument("--tur-siniri-dahil", action="store_true")
    ap.add_argument("--tam-diyalog", action="store_true", help="Uyumluluk seçeneği. Varsayılan tam diyalog.")
    ap.add_argument("--dpo-adaylari", action="store_true", help="Teknik ret çiftlerini inceleme için yaz")
    ap.add_argument("--izsiz", action="store_true")
    ap.add_argument("--sahte-dahil", action="store_true", help="CPU fixture için ayrı dosya üret")
    args = ap.parse_args()
    y = config_yukle(args.config)["_yollar"]
    bozuk_satirlar = []
    kayitlar = jsonl_oku(y["ham_diyaloglar"], bozuk_satirlar=bozuk_satirlar)
    adet = Counter(d["id"] for d in kayitlar if isinstance(d, dict) and isinstance(d.get("id"), str))
    dosya = "sft_v2" + ("_fixture" if args.sahte_dahil else "") + ("_izsiz" if args.izsiz else "")
    hedef = y["veri"] / (dosya + ".jsonl")
    inceleme = y["veri"] / (dosya + "_inceleme.jsonl")
    sayac = Counter()
    kabul_edilen = []
    with hedef.with_suffix(".tmp").open("w", encoding="utf-8") as out, inceleme.with_suffix(".tmp").open("w", encoding="utf-8") as qc:
        for satir in bozuk_satirlar:
            print(json.dumps({"satir": satir, "karar": "REJECT", "neden": "json_gecersiz"}), file=qc)
            sayac["REJECT"] += 1
        for d in kayitlar:
            karar, neden, ornek = egitim_kaydi(d)
            sid = d.get("id") if isinstance(d, dict) else None
            if isinstance(sid, str) and adet[sid] > 1:
                karar, neden = "REJECT", "yinelenen_id"
            if karar == "ACCEPT" and not args.sahte_dahil and "sahte" in (d["model"], d["senaryo"].get("acilis_model")):
                karar, neden = "REVIEW", "sahte"
            if karar == "ACCEPT" and d["bitis"] == "tur_siniri" and not args.tur_siniri_dahil:
                karar, neden = "REVIEW", "tur_siniri"
            if karar == "ACCEPT":
                if args.izsiz:
                    for m in ornek["messages"]:
                        m.pop("reasoning_content", None)
                if args.dpo_adaylari:
                    kabul_edilen.append((d, ornek))
                print(json.dumps(ornek, ensure_ascii=False), file=out)
            else:
                print(json.dumps({"id": sid, "karar": karar, "neden": neden}, ensure_ascii=False), file=qc)
            sayac[karar] += 1
    hedef.with_suffix(".tmp").replace(hedef)
    inceleme.with_suffix(".tmp").replace(inceleme)
    if args.dpo_adaylari:
        dpo_yaz(hedef.with_name(dosya + "_dpo_adaylari.jsonl"), kabul_edilen, jsonl_oku(y["denemeler"]))
    print(hedef, dict(sayac))


if __name__ == "__main__":
    main()
