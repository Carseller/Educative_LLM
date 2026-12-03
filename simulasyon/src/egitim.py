"""SFT sınırında yalnız görünür roller ve öğretmenin ayrılmış izi kullanılır."""
import hashlib
import re

from .kalite import DAHILI, hatali_esitlik


def bolum(soru_id):
    if soru_id.startswith("gsm8k_test_"):
        return "test"
    deger = int.from_bytes(hashlib.sha256(soru_id.encode()).digest()[:4], "big")
    return "validation" if deger % 10 == 0 else "train"


def egitim_kaydi(d):
    """(karar, gerekçe, örnek). Eski ham kayıtlar ayrıca gözden geçirilebilir."""
    if not isinstance(d, dict):
        return "REJECT", "nesne", None
    senaryo = d.get("senaryo")
    if not isinstance(senaryo, dict):
        return "REJECT", "senaryo", None
    sid = senaryo.get("soru_id")
    if not isinstance(sid, str) or not re.fullmatch(r"gsm8k_(train|test)_\d+", sid):
        return "REJECT", "soru_id", None
    if d.get("id") != senaryo.get("id") or not re.fullmatch(sid + r"__s\d+", str(d.get("id"))):
        return "REJECT", "kimlik", None
    if not isinstance(d.get("bitis"), str) or d["bitis"] not in {"cozuldu", "yardim_karsilandi", "bagimsiz_devam", "kavram_aciklandi",
                              "ilerleyemedi", "ogrenci_kapatti", "tur_siniri"}:
        return "REJECT", "bitis", None
    if senaryo.get("kaynak_split", sid.split("_")[1]) != sid.split("_")[1]:
        return "REJECT", "kaynak_split", None
    ham = d.get("mesajlar")
    if not isinstance(ham, list) or not ham or len(ham) % 2:
        return "REJECT", "yarim_konusma", None
    mesajlar = []
    gorulen = set()
    incele = []
    for i, m in enumerate(ham):
        ogrenci = i % 2 == 0
        if not isinstance(m, dict) or m.get("rol") != ("ogrenci" if ogrenci else "ogretmen"):
            return "REJECT", "rol", None
        metin = m.get("icerik")
        if not isinstance(metin, str) or not metin.strip() or DAHILI.search(metin):
            return "REJECT", "icerik", None
        anahtar = (ogrenci, metin.strip())
        if anahtar in gorulen:
            return "REJECT", "tekrar", None
        gorulen.add(anahtar)
        mesaj = {"role": "user" if ogrenci else "assistant", "content": metin}
        if not ogrenci:
            iz = m.get("iz")
            if not isinstance(iz, str) or not iz.strip() or DAHILI.search(iz):
                return "REJECT", "iz", None
            mesaj["reasoning_content"] = iz
            if hatali_esitlik(iz) or hatali_esitlik(metin):
                incele.append("aritmetik_esitlik")
        mesajlar.append(mesaj)
    ceviri = senaryo.get("ceviri")
    if not isinstance(ceviri, dict) or ceviri.get("surum") != 2 or ceviri.get("gostergeler") != []:
        return "REVIEW", "ceviri", None
    if not isinstance(d.get("model"), str) or not d["model"]:
        return "REJECT", "model", None
    if d.get("karar") == "REJECT":
        return "REJECT", "ham_kayit_reddi", None
    if d.get("surum") != 2 or d.get("karar") != "ACCEPT" or incele:
        return "REVIEW", ",".join(incele) or "ham_kayit_inceleme", None
    return "ACCEPT", None, {"id": d["id"], "soru_id": sid, "split": bolum(sid), "messages": mesajlar}
