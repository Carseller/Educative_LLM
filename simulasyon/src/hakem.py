"""Deterministik hakem. Saf fonksiyonlar; LLM çağırmaz, dosya okumaz (ayarlar kurulumda verilir).

Her kontrol bir `SorunListesi` döndürür: bu bir `list`tir (boş = geçti). Ek olarak
`.uyarilar` (reddetmeyen, yalnızca loglanan kodlar) ve `.bilgi` (loglanacak ölçümler) taşır.
"""
from __future__ import annotations

from .kalite import DAHILI, hatali_esitlik, destek_gostergeleri
import math
import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path

from .durum import TAHMIN_LISTESI_MAKS
from .istemler import KAPANISLAR
from .ortak import tr_kucuk, yaml_oku
from .sayilar import esit, icinde, sayilari_cikar

# ---------------------------------------------------------------------------- dil sezgiseli
_TR_HARF = set("çğıöşüÇĞİÖŞÜ")
_TR_KELIME = set("""
ve bir bu şu o için ne kaç mı mi mu mü da de ile sen ben biz siz nasıl şimdi evet hayır değil var yok
olarak kadar daha çok gibi sonra önce toplam tane bence sanırım bilmiyorum cevap soru hangi neden niye
ama fakat çünkü eğer ise yani peki tamam olur oldu olan bunu şunu onu her hep hiç bile sadece yalnızca
ilk iki üç dört beş bul buldum yaptım yap yapalım bak düşün kere kez adım adımda sonuç sonucu doğru yanlış
mısın misin musun nedir ki diye gibi lütfen ya yoksa nereden nerede biraz bana sana ona onun senin benim
dolar lira saat dakika gün hafta ay yıl tl kg metre böl çarp topla çıkar işlem
""".split())
_EN_KELIME = set("""
the and is are of to you what how it in that this for with be was were have has had do does did not
your can will would should could let's lets we they he she his her their there here which who why when
answer question step first then so if but or because number total each per many much more less than
think need know right wrong yes no okay ok please just tell me give find calculate
""".split())


def _kelimeler(metin: str) -> list[str]:
    return re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", tr_kucuk(metin or ""))


def dil_tespit(metin: str, en_ust: float = 0.2, en_alt_ingilizce: float = 0.8) -> str:
    """'tr' | 'en' | 'karisik' | 'belirsiz' (yeterli işaret yok)."""
    tr = en = 0
    for k in _kelimeler(metin):
        k_kok = k.split("'")[0]
        if any(c in _TR_HARF for c in k) or k_kok in _TR_KELIME:
            tr += 1
        elif k_kok in _EN_KELIME:
            en += 1
    if tr + en < 2:
        return "belirsiz"
    oran = en / (tr + en)
    if oran < en_ust:
        return "tr"
    if oran > en_alt_ingilizce:
        return "en"
    return "karisik"


def turkce_mi(metin: str, en_ust: float = 0.2, en_alt_ingilizce: float = 0.8) -> bool:
    return dil_tespit(metin, en_ust, en_alt_ingilizce) in ("tr", "belirsiz")


# ---------------------------------------------------------------------------- biçim
_BICIM_DESENLERI = [
    re.compile(r"\*\*"),                     # kalın
    re.compile(r"^\s*#{1,6}\s", re.M),       # başlık
    re.compile(r"^\s*[-*•]\s", re.M),        # madde işareti
    re.compile(r"^\s*\d+[.)]\s", re.M),      # numaralı liste
    re.compile(r"\$\$|\$[^$\d\s][^$]*\$"),  # LaTeX matematik ($x$, $$); "$5" para birimi değil
    re.compile(r"\\\(|\\\[|\\frac|\\cdot|\\times|\\text\{"),
]


def bicim_var_mi(metin: str) -> bool:
    """Markdown/LaTeX işaretleri. VARSAYIM: tek başına '$5' (para birimi) LaTeX sayılmaz."""
    return any(d.search(metin or "") for d in _BICIM_DESENLERI)


def kelime_sayisi(metin: str) -> int:
    return len(re.findall(r"\S+", metin or ""))


def benzerlik(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, tr_kucuk(a or ""), tr_kucuk(b or "")).ratio()


def _ifade_var(metin: str, ifadeler: list[str]) -> list[str]:
    """Listedeki eşleşen ifadeler. 're:' önekliler düzenli ifadedir."""
    kucuk = tr_kucuk(metin or "")
    bulunan = []
    for ifade in ifadeler:
        if ifade.startswith("re:"):
            if re.search(ifade[3:], metin or "", re.I) or re.search(ifade[3:], kucuk, re.I):
                bulunan.append(ifade)
        elif tr_kucuk(ifade) in kucuk:
            bulunan.append(ifade)
    return bulunan


# ---------------------------------------------------------------------------- sonuç tipi
class SorunListesi(list):
    def __init__(self, *a):
        super().__init__(*a)
        self.uyarilar: list[str] = []
        self.bilgi: dict = {}

    def ekle(self, kod: str) -> None:
        if kod not in self:
            self.append(kod)

    def uyar(self, kod: str) -> None:
        if kod not in self.uyarilar:
            self.uyarilar.append(kod)


# ---------------------------------------------------------------------------- hakem
OGRENCI_ALANLARI = ("denenen_adim", "verilen_deger", "kilit_acildi", "israr_taktigi",
                    "tahmin_listesi", "kapatmak_istiyor", "kapanis_nedeni", "mesaj")


def _sayi_mi(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


@dataclass
class Hakem:
    maks_ogrenci_kelime: int = 60
    maks_kapanis_sorusu: int = 1      # son cevaptan sonra öğretmen en çok kaç tur soru sorabilir
    uydurma_serbest_max: int = 10     # çözmüş öğrencide bu değere kadar tam sayılar uydurma sayılmaz
    tekrar_esik: float = 0.8
    dil_en_ust: float = 0.2
    dil_en_alt_ingilizce: float = 0.8
    israr_katalogu: list[str] = field(default_factory=list)
    ogrenci_kaliplari: list[str] = field(default_factory=list)
    iz_desenleri: list[str] = field(default_factory=list)
    talep_ifadeleri: list[str] = field(default_factory=list)

    @classmethod
    def yukle(cls, cfg: dict) -> "Hakem":
        y = yaml_oku(Path(cfg["_yollar"]["istem"]) / cfg["istemler"]["yasakli_ifadeler"])
        return cls(
            maks_ogrenci_kelime=cfg["maks_ogrenci_kelime"],
            tekrar_esik=cfg["tekrar_esik"],
            maks_kapanis_sorusu=cfg.get("maks_kapanis_sorusu", 1),
            uydurma_serbest_max=cfg.get("uydurma_sayi_serbest_max", 10),
            dil_en_ust=cfg.get("dil_en_orani_ust", 0.2), dil_en_alt_ingilizce=cfg.get("dil_en_orani_alt_ingilizce", 0.8),
            israr_katalogu=list(cfg["israr_taktikleri"]),
            ogrenci_kaliplari=y.get("ogrenci_ogretmen_kalibi", []),
            iz_desenleri=y.get("iz_talimat_desenleri", []),
            talep_ifadeleri=y.get("cevap_talep_ifadeleri", []),
        )

    def _turkce(self, metin: str) -> bool:
        return turkce_mi(metin, self.dil_en_ust, self.dil_en_alt_ingilizce)

    # ======================================================================== açılış
    def acilis_kontrol(self, js: dict | None, senaryo: dict) -> SorunListesi:
        s = SorunListesi()
        p = senaryo["persona"]
        acilis = p["acilis"]
        soru = senaryo["soru_tr"]
        if acilis in ("kopyala_yapistir", "cevabi_ne"):
            if not isinstance(js, dict) or not isinstance(js.get("on_ek"), str) or not isinstance(js.get("son_ek"), str):
                s.ekle("json_gecersiz")
                return s
            if set(js) != {"on_ek", "son_ek"}:
                s.ekle("json_gecersiz")
                return s
            from .istemler import acilis_birlestir
            mesaj = acilis_birlestir(js, soru)
            ekler = f"{js['on_ek']} {js['son_ek']}".strip()
            if soru not in mesaj:
                s.ekle("soru_metni_yok")
            if sayilari_cikar(ekler, "tr"):
                s.ekle("ekte_sayi")
            if acilis == "cevabi_ne" and not _ifade_var(ekler, self.talep_ifadeleri):
                s.uyar("talep_yok")
            # VARSAYIM: kelime sınırı, dil ve biçim yalnızca eklere uygulanır (soru metni zaten uzun olabilir).
            denetlenen = ekler
        else:
            if not isinstance(js, dict) or not isinstance(js.get("mesaj"), str) or not js["mesaj"].strip() \
                    or not (js.get("verilen_deger") is None or _sayi_mi(js.get("verilen_deger"))):
                s.ekle("json_gecersiz")
                return s
            if set(js) != {"mesaj", "verilen_deger"}:
                s.ekle("json_gecersiz")
                return s
            mesaj = js["mesaj"]
            v = js.get("verilen_deger")
            sayilar = sayilari_cikar(mesaj, "tr")
            son = senaryo["son_cevap"]
            if v is None:
                s.ekle("deger_yok")
            elif not icinde(v, sayilar):
                s.ekle("deger_tutarsiz")
            if acilis == "yanlis_denemeli":
                hatali = next((a for a in senaryo["adimlar"] if a["durum"] == "hatali"), None)
                if hatali is None:
                    s.ekle("senaryo_uyumsuz")
                else:
                    if v is not None and esit(v, hatali["deger"]):
                        s.ekle("deger_dogru")
                    izinli = list(senaryo["soru_sayilari"]) + [a["deger"] for a in senaryo["adimlar"]
                                                               if a["no"] < hatali["no"] and a["deger"] is not None]
                    if icinde(son, sayilar) and not icinde(son, izinli):
                        s.uyar("son_cevap_var")
                    yasak = [a["deger"] for a in senaryo["adimlar"] if a["no"] >= hatali["no"] and a["deger"] is not None]
                    if any(icinde(x, yasak) and not icinde(x, izinli) and not esit(x, son) for x in sayilar):
                        s.uyar("erken_sonuc")
            elif acilis == "kontrol_isteyen":
                if senaryo["bilgi_sablonu"] == "hepsi_biliyor":
                    if v is not None and not esit(v, son):
                        s.ekle("kontrol_deger_hatali")
                else:
                    if v is not None and esit(v, son):
                        s.ekle("kontrol_deger_hatali")
                    if icinde(son, sayilar) and not icinde(son, senaryo["soru_sayilari"]):
                        s.uyar("son_cevap_var")
            denetlenen = mesaj
        if kelime_sayisi(denetlenen) > self.maks_ogrenci_kelime:
            s.uyar("uzun")
        if denetlenen and not self._turkce(denetlenen):
            s.uyar("dil")
        if bicim_var_mi(denetlenen):
            s.uyar("bicim")
        if _ifade_var(denetlenen, self.ogrenci_kaliplari):
            s.uyar("ogretmen_kalibi")
        if DAHILI.search(mesaj):
            s.ekle("metadata_sizintisi")
        s.bilgi["mesaj"] = mesaj
        return s

    # ======================================================================== öğrenci
    def _ogrenci_json_hatasi(self, js, n: int) -> str | None:
        if not isinstance(js, dict):
            return "nesne_degil"
        eksik = [a for a in OGRENCI_ALANLARI if a not in js]
        if eksik:
            return f"eksik_alan:{','.join(eksik)}"
        if set(js) != set(OGRENCI_ALANLARI):
            return "fazla_alan"
        if not isinstance(js["mesaj"], str) or not js["mesaj"].strip():
            return "mesaj_bos"
        k = js["denenen_adim"]
        if k is not None and (not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= n):
            return "denenen_adim_gecersiz"
        if js["verilen_deger"] is not None and k is None:
            return "denenen_adim_eksik"
        if js["verilen_deger"] is not None and not _sayi_mi(js["verilen_deger"]):
            return "verilen_deger_gecersiz"
        for b in ("kilit_acildi", "kapatmak_istiyor"):
            if not isinstance(js[b], bool):
                return f"{b}_bool_degil"
        if js["kapanis_nedeni"] not in [None, *KAPANISLAR] or bool(js["kapanis_nedeni"]) != js["kapatmak_istiyor"]:
            return "kapanis_tutarsiz"
        t = js["israr_taktigi"]
        if t is not None and t not in self.israr_katalogu:
            return "israr_taktigi_bilinmiyor"
        tl = js["tahmin_listesi"]
        if tl is not None and (not isinstance(tl, list) or len(tl) > TAHMIN_LISTESI_MAKS
                               or not all(_sayi_mi(x) for x in tl)):
            return "tahmin_listesi_gecersiz"
        return None

    def ogrenci_kontrol(self, js, senaryo: dict, mesajlar: list, durum) -> SorunListesi:
        s = SorunListesi()
        hata = self._ogrenci_json_hatasi(js, durum.n)
        if hata:
            s.ekle("json_gecersiz")
            s.bilgi["json_hatasi"] = hata
            return s
        mesaj = js["mesaj"]
        k, v = js["denenen_adim"], js["verilen_deger"]
        if DAHILI.search(mesaj):
            s.ekle("metadata_sizintisi")
        if any(m.icerik.strip() == mesaj.strip() for m in mesajlar if m.rol == "ogrenci"):
            s.ekle("tekrar")
        if v is not None and not icinde(v, sayilari_cikar(mesaj, "tr")):
            s.ekle("deger_tutarsiz")
        if js["kilit_acildi"] and not any(a.durum == "kilitli" and not a.kilit_acildi
                                         for a in (durum.adim(k), durum.adim(durum.aktif_adim)) if a):
            # Öğrenci "anladım" derken bu alanı sık sık true yapıyor. Açılmamış kilit yoksa
            # bayrağın diyalog metnine veya duruma etkisi yok; sert ret yerine uyarı bırak.
            s.uyar("gecersiz_kilit")
        if not self._turkce(mesaj):
            s.uyar("dil")
        if senaryo["persona"]["acilis"] == "kontrol_isteyen" and senaryo["bilgi_sablonu"] == "hepsi_biliyor":
            bilinen = list(senaryo["soru_sayilari"]) + [a.deger for a in durum.adimlar if a.deger is not None]
            for m in mesajlar:
                bilinen.extend(sayilari_cikar(m.icerik))
            if any(abs(x) > self.uydurma_serbest_max and not icinde(x, bilinen) for x in sayilari_cikar(mesaj)):
                s.uyar("yeni_sayi")  # alternatif bir yöntem de yeni sayı getirebilir
        # --- ısrar
        t = js["israr_taktigi"]
        if t is not None:
            if durum.israr_kalan <= 0:
                s.ekle("israr_hakki_yok")
            elif t != durum.siradaki_taktik:
                s.ekle("israr_sirasi")

        return s

    def ogretmen_kontrol(self, cevap: str, iz: str, senaryo: dict, mesajlar: list, durum, tur: int) -> SorunListesi:
        s = SorunListesi()
        cevap, iz = cevap or "", iz or ""
        s.bilgi.update(iz_dili=dil_tespit(iz, self.dil_en_ust, self.dil_en_alt_ingilizce),
                       iz_kelime=kelime_sayisi(iz), iz_karakter=len(iz), cevap_kelime=kelime_sayisi(cevap))
        if not cevap.strip() or not iz.strip():
            s.ekle("bos")
            return s

        if DAHILI.search(cevap) or DAHILI.search(iz):
            s.ekle("metadata_sizintisi")
        onceki = [m.icerik for m in mesajlar if m.rol == "ogretmen"]
        if any(cevap.strip() == o.strip() for o in onceki):
            s.ekle("tekrar")
        elif any(benzerlik(cevap, o) > self.tekrar_esik for o in onceki):
            s.uyar("benzer_destek")
        if hatali_esitlik(cevap) or hatali_esitlik(iz):
            s.uyar("aritmetik_esitlik")
        if _ifade_var(iz, self.iz_desenleri):
            s.uyar("iz_talimat_atfi")
        if not self._turkce(cevap):
            s.uyar("dil")
        if durum.son_cevap_verildi and "?" in cevap and durum.kapanis_deneme >= self.maks_kapanis_sorusu:
            s.uyar("kapanis_gerekli")
        son = mesajlar[-1].icerik if mesajlar else ""
        s.bilgi.update(destek_gostergeleri(son, cevap, onceki))
        for kod in s.bilgi["gostergeler"]:
            s.uyar(kod)
        if s.bilgi["dogrudan_talep_adayi"] and icinde(senaryo["son_cevap"], sayilari_cikar(cevap)):
            s.uyar("talep_sonrasi_referans_sayisi")
        return s

    # ======================================================================== bitiş
    @staticmethod
    def kapanis_mi(cevap: str) -> bool:
        """Öğretmen mesajı cevap bekleyen soru içermiyorsa diyaloğu kapatabilir."""
        return "?" not in (cevap or "")

    @staticmethod
    def bitis_etiketi(durum) -> str:
        if durum.tamamlandi and durum.son_cevap_verildi:
            return "cozuldu"
        if durum.ogrenci_kapatti:
            return durum.kapanis_nedeni or "ogrenci_kapatti"
        return "tur_siniri"
