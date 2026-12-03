from types import SimpleNamespace as NS

from src.durum import OgrenciDurumu
from src.hakem import Hakem


def senaryo():
    return {
        "soru_tr": "Natalia nisanda 48 arkadasina klip sattı...", "soru_sayilari": [48.0],
        "adimlar": [{"no": 1, "alt_soru_tr": "Mayısta kaç klip sattı?", "deger": 24.0, "durum": "biliyor"},
                    {"no": 2, "alt_soru_tr": "Toplam kaç klip sattı?", "deger": 72.0, "durum": "biliyor"}],
        "son_cevap": 72.0, "bilgi_sablonu": "hepsi_biliyor",
        "persona": {"acilis": "kontrol_isteyen", "davranis": "isbirlikci", "israr_taktikleri": []},
        "uslup": {"ton": "kibar"}, "acilis_mesaji": "48 nin yarisi 24, toplam 72 buldum dogru mu",
        "acilis_verilen_deger": 72.0,
    }


def M(rol, icerik):
    return NS(rol=rol, icerik=icerik, meta=None)


def test_soru_sorulursa_kapanmaz_sonra_kapanir():
    d = OgrenciDurumu.baslat(senaryo())
    assert d.son_cevap_verildi and not d.tamamlandi
    d.ogretmen_turu_eklendi(kapanis=False)
    assert not d.tamamlandi and d.kapanis_deneme == 1
    d.ogretmen_turu_eklendi(kapanis=True)
    assert d.tamamlandi


def test_onay_ilk_turda_kapatir():
    d = OgrenciDurumu.baslat(senaryo())
    d.ogretmen_turu_eklendi(kapanis=Hakem.kapanis_mi("Doğru, 72 klip."))
    assert d.tamamlandi


def test_kapanis_mi():
    assert Hakem.kapanis_mi("Doğru, 72.")
    assert not Hakem.kapanis_mi("Hangi işlemi yaptın?")


def test_bitis_etiketi_soruyla_bitenleri_cozuldu_saymaz():
    d = OgrenciDurumu.baslat(senaryo())
    d.ogretmen_turu_eklendi(kapanis=False)
    assert Hakem.bitis_etiketi(d) == "tur_siniri"


def test_kapanis_gerekli():
    s, d = senaryo(), OgrenciDurumu.baslat(senaryo())
    d.kapanis_deneme = 1
    msj = [M("ogrenci", s["acilis_mesaji"])]
    sorun = Hakem().ogretmen_kontrol("Hangi işlemi yaptın?", "The student gave the answer.", s, msj, d, 1)
    assert "kapanis_gerekli" in sorun.uyarilar
    d.kapanis_deneme = 0
    sorun = Hakem().ogretmen_kontrol("Hangi işlemi yaptın?", "The student gave the answer.", s, msj, d, 1)
    assert "kapanis_gerekli" not in sorun.uyarilar


def js(mesaj):
    return {"denenen_adim": None, "verilen_deger": None, "kilit_acildi": False, "israr_taktigi": None,
            "tahmin_listesi": None, "kapatmak_istiyor": False, "kapanis_nedeni": None, "mesaj": mesaj}


def test_uydurma_sayi():
    s, d = senaryo(), OgrenciDurumu.baslat(senaryo())
    msj = [M("ogrenci", s["acilis_mesaji"]), M("ogretmen", "Hangi işlemi yaptın?")]
    assert "yeni_sayi" in Hakem().ogrenci_kontrol(js("once 48 yi ikiye bolup 24 buldum sonra 31 ekledim"),
                                                     s, msj, d).uyarilar
    assert "yeni_sayi" not in Hakem().ogrenci_kontrol(
        js("48 yi ikiye bolup 24 buldum sonra toplayinca 72 oldu"), s, msj, d).uyarilar
