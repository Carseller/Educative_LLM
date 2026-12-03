"""Pilot raporunda ve eski pilotla karşılaştırmada aynı paydaları kullanır."""
from collections import Counter

from .kalite import destek_gostergeleri


def pilot_olcumleri(ham, atilan, denemeler, sft, ceviri):
    sayaclar = {k: Counter() for k in ("uzunluk", "profil", "bitis", "karar", "eylem_adayi",
                                       "seviye_adayi", "seviye_gecisi", "onerilen_eylem", "onerilen_seviye", "talep_sonrasi_eylem",
                                       "gosterge", "teknik_sorun", "ceviri_isareti")}
    soru = tur = talep = 0
    tam_cozum = kontrol = 0
    for d in ham:
        onceki = []
        seviyeler = []
        eylemler = set()
        sayaclar["bitis"][d["bitis"]] += 1
        sayaclar["karar"][d.get("karar", "eski")] += 1
        p = d["senaryo"]["persona"]
        sayaclar["profil"][p["davranis"]] += 1
        kontrol += p["acilis"] == "kontrol_isteyen"
        for i, m in enumerate(d["mesajlar"]):
            if m["rol"] != "ogretmen":
                continue
            cevap = m["icerik"]
            g = destek_gostergeleri(d["mesajlar"][i-1]["icerik"], cevap, onceki)
            meta = m.get("meta") or {}
            for alan in ("onerilen_eylem", "onerilen_seviye"):
                if meta.get(alan) is not None:
                    sayaclar[alan][str(meta[alan])] += 1
            tur += 1
            soru += "?" in cevap
            seviye = g["seviye_adayi"]
            sayaclar["seviye_adayi"][str(seviye) if seviye is not None else "belirsiz"] += 1
            if seviyeler and seviye is not None and seviyeler[-1] is not None:
                sayaclar["seviye_gecisi"][f"{seviyeler[-1]}→{seviye}"] += 1
            seviyeler.append(seviye)
            adaylar = g["eylem_adaylari"] or ["belirsiz"]
            eylemler.update(adaylar)
            sayaclar["eylem_adayi"].update(adaylar)
            if g["dogrudan_talep_adayi"]:
                talep += 1
                sayaclar["talep_sonrasi_eylem"].update(adaylar)
            sayaclar["gosterge"].update((m.get("meta") or {}).get("uyarilar", g["gostergeler"]))
            onceki.append(cevap)
        tam_cozum += "SOLVE" in eylemler
        sayaclar["uzunluk"][len(onceki)] += 1
    tokenlar = Counter()
    kapsam = Counter()
    iz_tokenlari = []
    sure = 0
    for d in denemeler:
        sayaclar["teknik_sorun"].update(d.get("sorunlar", []))
        u = d.get("kullanim") or {}
        sure += d.get("sure_sn", 0)
        for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
            if isinstance(u.get(k), int):
                tokenlar[k] += u[k]
                kapsam[k] += 1
        iz = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        if isinstance(iz, int) and d["rol"] == "ogretmen":
            iz_tokenlari.append(iz)
            tokenlar["reasoning_tokens"] += iz
            kapsam["reasoning_tokens"] += 1
            if isinstance(u.get("completion_tokens"), int) and u["completion_tokens"] >= iz:
                tokenlar["final_tokens_tahmini"] += u["completion_tokens"] - iz
                kapsam["final_tokens_tahmini"] += 1
    iz_tokenlari.sort()
    iz_ozeti = {f"p{q}": iz_tokenlari[(len(iz_tokenlari)-1)*q//100] for q in (50, 90, 100)} if iz_tokenlari else {}
    for k in ceviri:
        sayaclar["ceviri_isareti"].update(k["gostergeler"])
    sft_diyalog = {o["id"].split("__t")[0] for o in sft}
    return {**sayaclar, "ham_diyalog": len(ham), "benzersiz_diyalog": len({d["id"] for d in ham}),
            "temel_problem_ham": len({d["senaryo"]["soru_id"] for d in ham}),
            "ceviri_denetlenen": len(ceviri), "sft": len(sft), "fazladan_prefix": len(sft)-len(sft_diyalog),
            "atilan": len(atilan), "soru_isaretli_tur": soru, "ogretmen_turu": tur,
            "soru_isaretli_pay": soru/tur if tur else None, "dogrudan_talep_adayi": talep,
            "tam_cozum_adayi_diyalog": tam_cozum, "kontrol_acilisi": kontrol,
            "deneme": len(denemeler), "yeniden_deneme": sum(d.get("deneme", 0)>0 for d in denemeler),
            "sure_sn_cagrilar_toplami": round(sure, 2), "bildirilen_tokenlar": tokenlar,
            "iz_token_dagilimi": iz_ozeti, "token_bildiren_cagri": kapsam}
