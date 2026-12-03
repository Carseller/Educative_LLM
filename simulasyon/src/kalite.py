"""İnceleme göstergeleri. Semantik eşdeğerlik ve pedagojik kaliteyi ispatlamaz."""
import operator
import re
from collections import Counter
from fractions import Fraction

from .sayilar import tokenlar

BIRIMLER = {
    "libre": (r"\b(?:pounds?|lbs?)\b", r"\b(?:pound|libre|lb)"),
    "kg": (r"\b(?:kilograms?|kg)\b", r"\b(?:kilogram|kilo\b|kg)"),
    "mil": (r"\bmiles?\b", r"\bmil(?:e|i|lik|dir)?\b"),
    "km": (r"\b(?:kilometers?|km)\b", r"\b(?:kilometre|km)"),
    "feet": (r"\b(?:foot|feet)\b", r"\b(?:fit\b|feet|ayak)"),
    "yuzde": (r"%|\bpercent", r"%|\byüzde"),
}
SAYI_ADLARI = (
    {"twelve": "12", "eleven": "11", "half": "0.5", "twice": "2", "two": "2", "three": "3", "four": "4",
     "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"},
    {"yarım": "0,5", "yarısı": "0,5", "yarısını": "0,5", "iki": "2", "üç": "3",
     "dört": "4", "beş": "5", "altı": "6", "yedi": "7", "sekiz": "8", "dokuz": "9", "on": "10"},
)


def miktarlar(metin: str, dil: str) -> Counter:
    sozluk = SAYI_ADLARI[0 if dil == "en" else 1]
    if dil == "tr":
        metin = re.sub(r"\bon (bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz)\b",
                       lambda m: str(10 + int(sozluk.get(m[1], "1"))), metin.lower())
    metin = re.sub(r"\b\w+\b", lambda m: sozluk.get(m[0].lower(), m[0]), metin)
    return Counter(t.birincil for t in tokenlar(metin, dil) if t.tur != "kesir_parca")


def ceviri_isaretleri(en: str, tr: str) -> list[str]:
    kodlar = []
    if miktarlar(en, "en") != miktarlar(tr, "tr"):
        kodlar.append("miktar")
    oran = r"(?<!\d)(\d+)\s*:\s*(\d+)(?!\d)"
    if Counter(re.findall(oran, en)) != Counter(re.findall(oran, tr)):
        kodlar.append("oran")
    for ad, (en_re, tr_re) in BIRIMLER.items():
        if bool(re.search(en_re, en, re.I)) != bool(re.search(tr_re, tr, re.I)):
            kodlar.append("birim_" + ad)
    if re.search(r"\bbolts?\b", en, re.I) and "cıvata" in tr.lower() and "fiber" in en.lower():
        kodlar.append("kumas_topu")
    if "less than" in en.lower() and "fazla" in tr.lower() and "az" not in tr.lower():
        kodlar.append("karsilastirma")
    return kodlar


DAHILI = re.compile(
    r"\b(?:bilgi_sablonu|kilit_acildi|israr_taktigi|israr_taktikleri|israr_kalan|denenen_adim|"
    r"hepsi_biliyor|bir_hatali|bir_kilitli|hatali_ve_kilitli|reasoning_content|verilen_deger|"
    r"kapatmak_istiyor|kapanis_nedeni|tahmin_listesi|aktif_adim|ogrenci_durumu|hata_tipi|"
    r"son_cevap|soru_id|calisma_id|referans_cozum_en|onerilen_seviye|onerilen_eylem)\b|</?think>",
    re.I,
)
# Yalnızca bağımsız, tam bir tamsayı eşitliği. Alıntılanmış öğrenci hatası da olabilir.
ESITLIK = re.compile(r"^\s*(-?\d{1,12})\s*([+*×/÷−-])\s*(-?\d{1,12})\s*=\s*(-?\d{1,12})[.!]?\s*$", re.M)
ISLEMLER = {"+": operator.add, "-": operator.sub, "−": operator.sub, "*": operator.mul,
            "×": operator.mul, "/": operator.truediv, "÷": operator.truediv}


def hatali_esitlik(metin: str) -> bool:
    for a, islem, b, sonuc in ESITLIK.findall(metin):
        try:
            if ISLEMLER[islem](Fraction(a), Fraction(b)) != Fraction(sonuc):
                return True
        except ZeroDivisionError:
            return True
    return False


def destek_gostergeleri(ogrenci: str, cevap: str, onceki: list[str]) -> dict:
    """Görünen metinden dar kapsamlı yaklaşık etiketler. Belirsiz kapsam boş kalır."""
    ogrenci = ogrenci.lower()
    eylemler = []
    seviye = None
    for desen, eylem, kapsam in [
        (r"doğru|yanlış", "VERIFY", 0), (r"ipucu|dikkat et", "HINT", 1),
        (r"formül|anlamına gelir", "EXPLAIN", 2), (r"yöntem", "EXPLAIN", 3),
        (r"örneğin|örnek olarak", "DEMONSTRATE", 4), (r"tam çözüm", "SOLVE", 5),
    ]:
        if re.search(desen, cevap.lower()):
            eylemler.append(eylem)
            seviye = kapsam
    if "?" in cevap:
        eylemler.append("ASK")
    dogrudan = bool(re.search(r"sadece (?:sonu[cç]|cevap|cevab)|sonucu söyle|cevabı ver|cevabı ne", ogrenci))
    kodlar = []
    if len(onceki) >= 2 and all("?" in t for t in [*onceki[-2:], cevap]):
        kodlar.append("art_arda_uc_soru")
    if onceki and "?" in onceki[-1] and "?" in cevap and re.search("yapamadım|anlamadım|denedim", ogrenci):
        kodlar.append("takilma_sonrasi_yine_soru")
    if dogrudan and "SOLVE" in eylemler:
        kodlar.append("talep_sonrasi_tam_cozum_adayi")
    if re.search("cevabı veremem|sonucu söyleyemem", cevap.lower()):
        kodlar.append("ret_ifadesi")
    return {"eylem_adaylari": list(dict.fromkeys(eylemler)), "seviye_adayi": seviye,
            "dogrudan_talep_adayi": dogrudan, "gostergeler": kodlar}
