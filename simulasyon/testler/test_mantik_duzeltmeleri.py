"""durum.py / hakem.py mantık düzeltmelerinin sınır ve hata vakaları."""
from conftest import baslangic, ogr_js, senaryo_ile

from src.durum import TAHMIN_LISTESI_MAKS, OgrenciDurumu


def _olay_var_mi(durum, ad):
    return any(o["olay"] == ad for o in durum.olaylar)


# =============================================================== 1. adımsız değer
def test_adimsiz_sayisal_deger_hakemde_reddedilir(hakem):
    s = senaryo_ile()
    mesajlar, durum = baslangic(s)
    js = ogr_js(denenen_adim=None, verilen_deger=24, mesaj="24 buldum")
    sorunlar = hakem.ogrenci_kontrol(js, s, mesajlar, durum)
    assert sorunlar == ["json_gecersiz"]
    assert sorunlar.bilgi["json_hatasi"] == "denenen_adim_eksik"


def test_adimsiz_sayisal_deger_guncellemede_kaybolmaz():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=None, verilen_deger=24, mesaj="24 buldum"))
    assert d.adimlar[0].tamamlandi
    assert _olay_var_mi(d, "adimsiz_deger_aktif_adima")


def test_adimsiz_sayisal_deger_gecersiz_adimda_olaylanir():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=99, verilen_deger=24, mesaj="24 buldum"))
    assert not d.adimlar[0].tamamlandi
    assert any(o["olay"] == "gecersiz_adim_degeri" and o["deger"] == 24 for o in d.olaylar)


# =============================================================== 2. tahmin listesi
def test_tahmin_listesi_iki_eleman_tamamlamaz_ama_deger_olayda_kalir():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, tahmin_listesi=[24, 30], mesaj="24 mü 30 mu"))
    assert not d.adimlar[0].tamamlandi
    assert any(o["olay"] == "coklu_tahmin" and o["deger"] == 24 for o in d.olaylar)


def test_tahmin_listesi_sinir_ustu_hakemde_reddedilir(hakem):
    s = senaryo_ile()
    mesajlar, durum = baslangic(s)
    js = ogr_js(denenen_adim=1, verilen_deger=24, tahmin_listesi=[24, 30, 36], mesaj="24, 30, 36")
    sorunlar = hakem.ogrenci_kontrol(js, s, mesajlar, durum)
    assert sorunlar == ["json_gecersiz"]
    assert sorunlar.bilgi["json_hatasi"] == "tahmin_listesi_gecersiz"


def test_tahmin_listesi_sinir_ustu_guncellemede_diger_alanlari_dusurmez():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, tahmin_listesi=[24, 30, 36], mesaj="24, 30, 36"))
    assert d.adimlar[0].tamamlandi
    assert _olay_var_mi(d, "tahmin_listesi_sinir_asildi")


def test_tahmin_listesi_tek_eleman_normal_deger_gibi_islenir():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, tahmin_listesi=[24], mesaj="24"))
    assert d.adimlar[0].tamamlandi


def test_tahmin_listesi_limiti_durum_ve_hakemde_ayni():
    assert TAHMIN_LISTESI_MAKS == 2


# =============================================================== 3. değersiz adım
def test_referanssiz_adima_sayisal_girisim_tamamlamaz():
    d = OgrenciDurumu.baslat(senaryo_ile(adim1={"deger": None}))
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, mesaj="24 buldum"))
    assert not d.adimlar[0].tamamlandi
    assert d.adimlar[0].dogrulanamadi
    assert d.aktif_adim == 1
    assert _olay_var_mi(d, "degersiz_adim_denendi")
    assert not _olay_var_mi(d, "degersiz_adim_tamamlandi")


def test_referanssiz_adimdan_sonra_normal_adim_ilerler():
    d = OgrenciDurumu.baslat(senaryo_ile(adim1={"deger": None}))
    d.guncelle(ogr_js(denenen_adim=2, verilen_deger=72, mesaj="72 buldum"))
    assert not d.adimlar[0].tamamlandi
    assert d.adimlar[1].tamamlandi and d.son_cevap_verildi


# =============================================================== 4. özet kapatma
def test_ara_adim_son_cevaba_esitse_sonraki_adimlar_kapanmaz():
    s = senaryo_ile(adim1={"deger": 72.0})
    s["adimlar"].append({"no": 3, "alt_soru_tr": "Ek adım", "deger": None, "durum": "biliyor"})
    d = OgrenciDurumu.baslat(s)
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=72, mesaj="72"))
    assert d.adimlar[0].tamamlandi
    assert not d.adimlar[1].tamamlandi
    assert not d.adimlar[2].tamamlandi
    assert not d.son_cevap_verildi
    assert not _olay_var_mi(d, "ozet_adim_tamamlandi")


def test_degersiz_son_adim_tek_basina_ozet_sayilmaz():
    s = senaryo_ile(adim2={"deger": None})
    d = OgrenciDurumu.baslat(s)
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, mesaj="24"))
    assert not d.adimlar[1].tamamlandi
    assert not d.son_cevap_verildi


# =============================================================== 5. açılış eşlemesi
def _yanlis_acilis_senaryosu(**ek):
    return senaryo_ile(persona={"acilis": "yanlis_denemeli"}, bilgi_sablonu="bir_hatali",
                       adim2={"durum": "hatali", "hata_tipi": "islem_hatasi"},
                       acilis_mesaji="mayısta 24 buldum toplamı 70 buldum", acilis_verilen_deger=70,
                       **ek)


def test_acilista_adimsiz_yanlis_girisim_ilk_hatali_adima_yazilmaz():
    d = OgrenciDurumu.baslat(_yanlis_acilis_senaryosu())
    assert d.adimlar[1].yanlis_deneme == 0
    assert _olay_var_mi(d, "acilista_hatali_deneme_adimsiz")
    assert not _olay_var_mi(d, "acilista_hatali_deneme")


def test_acilista_adim_eslemesi_varsa_dogru_adima_yazilir():
    d = OgrenciDurumu.baslat(_yanlis_acilis_senaryosu(acilis_ham={"denenen_adim": 2, "verilen_deger": 70}))
    assert d.adimlar[1].yanlis_deneme == 1
    assert not _olay_var_mi(d, "acilista_hatali_deneme_adimsiz")


def test_acilista_ust_duzey_adim_eslemesi_de_calisir():
    d = OgrenciDurumu.baslat(_yanlis_acilis_senaryosu(acilis_denenen_adim=2))
    assert d.adimlar[1].yanlis_deneme == 1


def test_acilista_gecersiz_adim_eslemesi_ilk_hataliya_yazilmaz():
    d = OgrenciDurumu.baslat(_yanlis_acilis_senaryosu(acilis_denenen_adim=99))
    assert d.adimlar[1].yanlis_deneme == 0
    assert any(o["olay"] == "acilista_hatali_deneme_gecersiz_adim" for o in d.olaylar)


# =============================================================== 6. regresyon
def test_normal_akis_regresyonu():
    d = OgrenciDurumu.baslat(senaryo_ile())
    d.guncelle(ogr_js(denenen_adim=1, verilen_deger=24, mesaj="24"))
    assert d.adimlar[0].tamamlandi and d.aktif_adim == 2 and not d.son_cevap_verildi
    d.guncelle(ogr_js(denenen_adim=2, verilen_deger=72, mesaj="72"))
    assert d.son_cevap_verildi
    d.ogretmen_turu_eklendi()
    assert d.tamamlandi


def test_acilis_kilitli_adim_calisir():
    s = senaryo_ile(persona={"acilis": "yanlis_denemeli"}, bilgi_sablonu="bir_hatali",
                    adim1={"durum": "kilitli"}, adim2={"durum": "hatali", "hata_tipi": "islem_hatasi"},
                    acilis_mesaji="70 buldum", acilis_verilen_deger=70)
    d = OgrenciDurumu.baslat(s)
    d.guncelle(ogr_js(denenen_adim=None, kilit_acildi=True, mesaj="anladım"))
    assert d.adimlar[0].kilit_acildi
