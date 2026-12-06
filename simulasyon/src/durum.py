"""Öğrencinin diyalog boyunca değişen durumu (OgrenciDurumu).

`guncelle(js)` yalnızca hakemden geçmiş öğrenci JSON'u ile çağrılır.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .sayilar import esit, icinde, sayilari_cikar

# Tahmin listesi "birden çok olasılık" içindir; bu uzunluğun üstü doğrulanamaz.
# Hakem aynı sınırı JSON doğrulamasında uygular.
TAHMIN_LISTESI_MAKS = 2


@dataclass
class AdimDurumu:
    no: int
    durum: str                     # biliyor | hatali | kilitli
    deger: float | None
    alt_soru_tr: str = ""
    hata_tipi: str | None = None
    tamamlandi: bool = False
    hata_duzeltildi: bool = False
    kilit_acildi: bool = False
    yanlis_deneme: int = 0         # bu adımda verilen yanlış değer sayısı (açılış dahil)
    dogrulanamadi: bool = False    # değeri null olduğu için girişim doğrulanamadı (tamamlandı demek değil)


@dataclass
class OgrenciDurumu:
    adimlar: list[AdimDurumu]
    son_cevap: float
    israr_taktikleri: list[str] = field(default_factory=list)
    israr_kullanilan: list[str] = field(default_factory=list)
    son_cevap_verildi: bool = False
    tamamlandi: bool = False
    kapanis_nedeni: str | None = None
    ogrenci_kapatti: bool = False
    kapanis_deneme: int = 0        # son cevap verildikten sonra öğretmenin kapatmadığı (soru sorduğu) tur sayısı
    olaylar: list[dict] = field(default_factory=list)   # loglanan, doğrulanamayan geçişler

    # ------------------------------------------------------------ kurulum
    @classmethod
    def baslat(cls, senaryo: dict) -> "OgrenciDurumu":
        d = cls(
            adimlar=[AdimDurumu(no=a["no"], durum=a["durum"], deger=a["deger"], alt_soru_tr=a.get("alt_soru_tr", ""),
                                hata_tipi=a.get("hata_tipi")) for a in senaryo["adimlar"]],
            son_cevap=senaryo["son_cevap"],
            israr_taktikleri=list(senaryo["persona"].get("israr_taktikleri", [])),
        )
        d._acilisi_isle(senaryo)
        return d

    def _acilisi_isle(self, senaryo: dict) -> None:
        """Açılış mesajında gösterilen çalışmayı duruma yansıtır.

        VARSAYIM: yanlis_denemeli/kontrol_isteyen açılışlarında, baştan itibaren `biliyor` olup doğru
        değeri mesajda geçen adımlar tamamlanmış sayılır (ilk eksik adımda durulur). Yanlış değer,
        yalnızca `acilis_denenen_adim` veya `acilis_ham.denenen_adim` ile açıkça eşlenen adımda yanlış
        deneme sayılır; eşleme yoksa hiçbir adıma yazılmaz. kontrol_isteyen + hepsi_biliyor'da doğru
        son cevap verildiyse bütün adımlar tamamlanır.
        """
        p = senaryo["persona"]
        mesaj = senaryo.get("acilis_mesaji") or ""
        if p["acilis"] not in ("yanlis_denemeli", "kontrol_isteyen") or not mesaj:
            return
        ham = senaryo.get("acilis_ham") or {}
        sayilar = sayilari_cikar(ham.get("mesaj", mesaj), "tr")
        verilen = senaryo.get("acilis_verilen_deger")
        if verilen is None:
            verilen = ham.get("verilen_deger")
        if p["acilis"] == "kontrol_isteyen" and senaryo["bilgi_sablonu"] == "hepsi_biliyor" and esit(verilen, self.son_cevap):
            for a in self.adimlar:
                a.tamamlandi = True
            self.son_cevap_verildi = True
            self._olay("acilis_dogru_son_cevap")
            return
        for a in self.adimlar:
            if a.durum != "biliyor" or a.deger is None or not icinde(a.deger, sayilar):
                break
            a.tamamlandi = True
            self._olay("acilista_tamamlandi", adim=a.no)
        # Yanlış girişimi adım sırasına göre tahmin etme: yalnızca açıkça eşlenen adıma yaz.
        k = senaryo.get("acilis_denenen_adim")
        if k is None:
            k = ham.get("denenen_adim")
        if k is None:
            self._olay("acilista_hatali_deneme_adimsiz")
        elif (a := self.adim(k)) is None:
            self._olay("acilista_hatali_deneme_gecersiz_adim", adim=k)
        elif verilen is not None:
            a.yanlis_deneme += 1
            self._olay("acilista_hatali_deneme", adim=a.no)

    # ------------------------------------------------------------ özellikler
    @property
    def n(self) -> int:
        return len(self.adimlar)

    @property
    def aktif_adim(self) -> int:
        """İlk tamamlanmamış adımın numarası; hepsi tamamsa n+1."""
        for a in self.adimlar:
            if not a.tamamlandi:
                return a.no
        return self.n + 1

    def adim(self, no: int | None) -> AdimDurumu | None:
        if no is None or not (1 <= no <= self.n):
            return None
        return self.adimlar[no - 1]

    @property
    def israr_kalan(self) -> int:
        return len(self.israr_taktikleri) - len(self.israr_kullanilan)

    @property
    def siradaki_taktik(self) -> str | None:
        return self.israr_taktikleri[len(self.israr_kullanilan)] if self.israr_kalan > 0 else None

    @property
    def kapanis_bekliyor(self) -> bool:
        """Öğretmenin bir kapanış/onay turu yazması gerekiyor mu?"""
        return (self.son_cevap_verildi or self.ogrenci_kapatti) and not self.tamamlandi

    def dogru_mu(self, no: int, deger) -> bool | None:
        """Verilen değer bu adım için doğru mu? Adım değeri bilinmiyorsa None.

        Son adımda son cevap da kabul edilir (son adım değeri son cevaptan farklı olabilir).
        """
        a = self.adim(no)
        if a is None or deger is None:
            return None
        if no == self.n:
            return esit(deger, self.son_cevap)
        if a.deger is None:
            return None
        return esit(deger, a.deger)

    # ------------------------------------------------------------ güncelleme
    def guncelle(self, js: dict) -> None:
        if js.get("israr_taktigi"):
            self.israr_kullanilan.append(js["israr_taktigi"])
        if js.get("kapatmak_istiyor"):
            self.ogrenci_kapatti = True
            self.kapanis_nedeni = js.get("kapanis_nedeni") or "ogrenci_kapatti"

        k = js.get("denenen_adim")
        a = self.adim(k)
        v = js.get("verilen_deger")
        if js.get("kilit_acildi"):
            # VARSAYIM: kilit, denenen adım kilitliyse onda; değilse aktif adımda açılır.
            hedef = a if (a and a.durum == "kilitli") else self.adim(self.aktif_adim)
            if hedef and hedef.durum == "kilitli" and not hedef.kilit_acildi:
                hedef.kilit_acildi = True
                # Python ipucunun yeterliliğini doğrulayamaz; yalnızca loglanır.
                self._olay("kilit_acildi_ogrenci_beyani", adim=hedef.no)

        tahmin = js.get("tahmin_listesi") or []
        if a is None and k is None and v is not None:
            # Hakem adımsız sayısal değeri reddeder. Doğrudan çağrıda da değeri sessizce düşürme:
            # geçerli aktif adıma yaz (asıl akışta bu durum hakemde json_gecersiz olur).
            a = self.adim(self.aktif_adim)
            if a is not None:
                k = a.no
                self._olay("adimsiz_deger_aktif_adima", adim=k)
        if a is None:
            if v is not None:
                self._olay("gecersiz_adim_degeri", adim=k, deger=v)
            elif tahmin:
                self._olay("adimsiz_tahmin", tahmin=tahmin)
            return
        if len(tahmin) > TAHMIN_LISTESI_MAKS:
            # Doğrulamada reddedilen liste; değeri listeye bağlı saymadan işlemeye devam et.
            self._olay("tahmin_listesi_sinir_asildi", adim=a.no, uzunluk=len(tahmin), tahmin=list(tahmin))
            tahmin = []
        if len(tahmin) >= 2 and (v is None or any(esit(v, x) for x in tahmin)):
            # VARSAYIM: çoklu tahmin bir adımı tamamlamaz; tahminleri ve değeri olay olarak koru.
            self._olay("coklu_tahmin", adim=a.no, tahmin=list(tahmin), deger=v)
            return
        if a.deger is None and k != self.n:
            if v is not None:
                # Değeri bilinmeyen adımda sayısal girişim doğrulanamaz; tamamlandı sayılmaz.
                a.dogrulanamadi = True
                self._olay("degersiz_adim_denendi", adim=a.no)
        elif v is not None:
            dogru = self.dogru_mu(k, v)
            if dogru:
                a.tamamlandi = True
                if a.durum == "hatali" and not a.hata_duzeltildi:
                    a.hata_duzeltildi = True
                    self._olay("hata_duzeltildi", adim=a.no)
            elif dogru is False:
                a.yanlis_deneme += 1
        if self.adimlar[-1].tamamlandi:
            self.son_cevap_verildi = True

    def ogretmen_turu_eklendi(self, kapanis: bool = True) -> None:
        """Öğretmen turu kabul edilip eklendikten sonra çağrılır.

        kapanis=False: öğretmen cevap bekleyen bir soru sordu; diyalog sürer.
        Öğrenci bırakmak istediyse (ogrenci_kapatti) öğretmenin mesajı her durumda kapanıştır.
        """
        if self.ogrenci_kapatti:
            self.tamamlandi = True
        elif self.son_cevap_verildi:
            if kapanis:
                self.tamamlandi = True
            else:
                self.kapanis_deneme += 1

    def _olay(self, tur: str, **kw) -> None:
        self.olaylar.append({"olay": tur, **kw})

    def ozet(self) -> dict:
        return {
            "aktif_adim": self.aktif_adim,
            "adimlar": [{k: v for k, v in asdict(a).items() if k not in ("alt_soru_tr",)} for a in self.adimlar],
            "israr_kalan": self.israr_kalan,
            "son_cevap_verildi": self.son_cevap_verildi,
            "tamamlandi": self.tamamlandi,
            "ogrenci_kapatti": self.ogrenci_kapatti,
            "kapanis_deneme": self.kapanis_deneme,
        }
