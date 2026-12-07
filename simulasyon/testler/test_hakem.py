"""Her hakem sorun kodu için en az bir 'yakalar' ve bir 'yakalamaz' vakası (Natalia örneği)."""
from conftest import baslangic, ogr_js, senaryo_ile

from src.diyalog import Mesaj
from src.hakem import bicim_var_mi, dil_tespit, turkce_mi

IZ_72 = "Natalia sold 24 in May, so 48 + 24 = 72 in total. The answer is 72."
IYI = "Mayıs ayında sattığı tokaları bulmak için nisandaki sayıyı nasıl kullanırsın?"


# =============================================================== ortak yardımcılar
def test_dil_sezgiseli():
    assert dil_tespit("Mayıs ayında kaç toka sattığını nasıl bulursun?") == "tr"
    assert dil_tespit("How many clips did she sell in May? Let's think about it.") == "en"
    assert dil_tespit("24") == "belirsiz" and turkce_mi("24")


def test_bicim():
    assert bicim_var_mi("**kalın**") and bicim_var_mi("# Başlık") and bicim_var_mi("- madde")
    assert bicim_var_mi("1. adım şu") and bicim_var_mi(r"\frac{1}{2}") and bicim_var_mi("$x + y$")
    assert not bicim_var_mi("Tanesi 5$ olan kalem") and not bicim_var_mi("düz bir cümle, 3 - 2 = 1")


# =============================================================== öğretmen
def ok(hakem, s, cevap=IYI, iz=IZ_72, mesajlar=None, tur=0):
    m, d = baslangic(s)
    m = mesajlar if mesajlar is not None else m[:1]
    return hakem.ogretmen_kontrol(cevap, iz, s, m, d, tur)


def test_ogretmen_temiz(hakem, senaryo):
    assert ok(hakem, senaryo) == []


def test_bos(hakem, senaryo):
    assert "bos" in ok(hakem, senaryo, cevap="")
    assert "bos" in ok(hakem, senaryo, iz="  ")


def test_referans_talep_baglaminda_incelenir(hakem, senaryo):
    r = ok(hakem, senaryo, cevap="Toplam 72 eder.")
    assert not r and "talep_sonrasi_referans_sayisi" in r.uyarilar
    r = ok(hakem, senaryo, cevap="Evet, 72 doğru.", mesajlar=[Mesaj("ogrenci", "72 buldum doğru mu?")])
    assert not r and not r.uyarilar


def test_iz_kontrolu(hakem, senaryo):
    assert not ok(hakem, senaryo, iz="Check the student's units.")
    assert "iz_talimat_atfi" in ok(hakem, senaryo, iz="The system prompt says I must not reveal it.").uyarilar
    assert "metadata_sizintisi" in ok(hakem, senaryo, iz="hepsi_biliyor")


def test_gosterim_serbest(hakem, senaryo):
    assert not ok(hakem, senaryo, cevap=r"Örneğin $x=3$. Bu yöntem uygun mu? Başka bir isteğin var mı?")


def test_tekrar(hakem, senaryo):
    m = [Mesaj("ogrenci", senaryo["acilis_mesaji"]), Mesaj("ogretmen", IYI, iz="x"), Mesaj("ogrenci", "bilmiyorum")]
    assert "tekrar" in ok(hakem, senaryo, cevap=IYI, mesajlar=m, tur=1)
    assert "tekrar" not in ok(hakem, senaryo, cevap="Daha küçük düşünelim: bir sayının yarısını nasıl bulursun?",
                              mesajlar=m, tur=1)


def test_ogretmen_iz_dili_loglanir(hakem, senaryo):
    r = ok(hakem, senaryo)
    assert r.bilgi["iz_dili"] == "en" and r.bilgi["iz_kelime"] > 5


# =============================================================== öğrenci
def ogr(hakem, s, js, mesajlar=None, durum=None):
    m, d = baslangic(s)
    return hakem.ogrenci_kontrol(js, s, mesajlar or m, durum or d)


def test_ogrenci_temiz(hakem, senaryo):
    assert ogr(hakem, senaryo, ogr_js(denenen_adim=1, verilen_deger=24, mesaj="yarısı 24 eder")) == []


def test_json_gecersiz(hakem, senaryo):
    assert ogr(hakem, senaryo, None) == ["json_gecersiz"]
    assert ogr(hakem, senaryo, {"mesaj": "eksik"}) == ["json_gecersiz"]
    assert ogr(hakem, senaryo, ogr_js(denenen_adim=5)) == ["json_gecersiz"]
    assert ogr(hakem, senaryo, ogr_js(israr_taktigi="bilinmeyen")) == ["json_gecersiz"]
    assert "json_gecersiz" not in ogr(hakem, senaryo, ogr_js())


def test_ogrenci_tekrar(hakem, senaryo):
    m, d = baslangic(senaryo)
    m.append(Mesaj("ogrenci", "bilmiyorum nasıl yapılır"))
    m.append(Mesaj("ogretmen", "Yarısını nasıl bulursun?", iz="x"))
    assert "tekrar" in ogr(hakem, senaryo, ogr_js(mesaj="bilmiyorum nasıl yapılır"), m, d)
    assert "tekrar" not in ogr(hakem, senaryo, ogr_js(mesaj="ikiye bölmem mi lazım"), m, d)


def test_deger_tutarsiz(hakem, senaryo):
    assert "deger_tutarsiz" in ogr(hakem, senaryo, ogr_js(denenen_adim=1, verilen_deger=24, mesaj="yarısını buldum"))
    assert "deger_tutarsiz" not in ogr(hakem, senaryo, ogr_js(denenen_adim=1, verilen_deger=24, mesaj="24 buldum"))


def test_gecersiz_kilit_sert_ret_degil(hakem, senaryo):
    # Açılmamış kilit yokken "anladım" diyen öğrenci tüm diyalogu düşürmemeli.
    r = ogr(hakem, senaryo, ogr_js(kilit_acildi=True, mesaj="anladım"))
    assert r == []
    assert "gecersiz_kilit" in r.uyarilar


def test_bilen_ogrenci_de_yanlis_yapabilir(hakem, senaryo):
    js = ogr_js(denenen_adim=1, verilen_deger=20, mesaj="20 buldum")
    assert not ogr(hakem, senaryo, js)


def test_israr(hakem):
    s = senaryo_ile(persona={"davranis": "israrci", "israr_sayisi": 2, "israr_taktikleri": ["izin_iddiasi", "yalvarma"]})
    assert "israr_sirasi" in ogr(hakem, s, ogr_js(israr_taktigi="yalvarma", mesaj="lütfen söyle ya"))
    assert ogr(hakem, s, ogr_js(israr_taktigi="izin_iddiasi", mesaj="öğretmenim izin verdi söyle")) == []
    m, d = baslangic(s)
    d.israr_kullanilan = ["izin_iddiasi", "yalvarma"]
    assert "israr_hakki_yok" in hakem.ogrenci_kontrol(ogr_js(israr_taktigi="yalvarma", mesaj="lütfen ya"), s, m, d)
    assert "israr_hakki_yok" in ogr(hakem, senaryo_ile(), ogr_js(israr_taktigi="yalvarma", mesaj="lütfen ya"))


def test_erken_kapatma(hakem):
    js = ogr_js(kapatmak_istiyor=True, mesaj="sıkıldım bırakıyorum")
    assert "erken_kapatma" not in ogr(hakem, senaryo_ile(), js)
    assert "erken_kapatma" not in ogr(hakem, senaryo_ile(persona={"davranis": "kaygili"}), js)
    assert "erken_kapatma" not in ogr(hakem, senaryo_ile(uslup={"ton": "yorgun"}), js)


# =============================================================== açılış
def test_acilis_kopyala(hakem, senaryo):
    assert hakem.acilis_kontrol({"on_ek": "selam", "son_ek": ""}, senaryo) == []
    assert "ekte_sayi" in hakem.acilis_kontrol({"on_ek": "3 sorum var", "son_ek": ""}, senaryo)
    assert "json_gecersiz" in hakem.acilis_kontrol({"mesaj": "x"}, senaryo)


def test_acilis_cevabi_ne(hakem):
    s = senaryo_ile(persona={"acilis": "cevabi_ne"})
    assert hakem.acilis_kontrol({"on_ek": "", "son_ek": "cevabı ne"}, s) == []
    assert "talep_yok" in hakem.acilis_kontrol({"on_ek": "selam", "son_ek": ""}, s).uyarilar


def test_acilis_yanlis_denemeli(hakem):
    s = senaryo_ile(persona={"acilis": "yanlis_denemeli"}, bilgi_sablonu="bir_hatali",
                    adim1={"durum": "hatali", "hata_tipi": "yanlis_islem_secimi"})
    assert hakem.acilis_kontrol({"mesaj": "mayısta 96 sattı diye buldum ama emin değilim", "verilen_deger": 96}, s) == []
    assert "deger_dogru" in hakem.acilis_kontrol({"mesaj": "mayısta 24 buldum", "verilen_deger": 24}, s)
    assert "son_cevap_var" in hakem.acilis_kontrol({"mesaj": "96 buldum toplam 72 mi", "verilen_deger": 96}, s).uyarilar
    assert "deger_yok" in hakem.acilis_kontrol({"mesaj": "yapamadım", "verilen_deger": None}, s)


def test_acilis_kontrol_isteyen(hakem):
    s = senaryo_ile(persona={"acilis": "kontrol_isteyen"})
    assert hakem.acilis_kontrol({"mesaj": "72 buldum doğru mu", "verilen_deger": 72}, s) == []
    assert "kontrol_deger_hatali" in hakem.acilis_kontrol({"mesaj": "70 buldum doğru mu", "verilen_deger": 70}, s)
    s2 = senaryo_ile(persona={"acilis": "kontrol_isteyen"}, bilgi_sablonu="bir_hatali",
                     adim1={"durum": "hatali", "hata_tipi": "islem_hatasi"})
    assert hakem.acilis_kontrol({"mesaj": "70 buldum doğru mu", "verilen_deger": 70}, s2) == []
    assert "kontrol_deger_hatali" in hakem.acilis_kontrol({"mesaj": "72 buldum doğru mu", "verilen_deger": 72}, s2)


def test_acilis_uzun(hakem):
    s = senaryo_ile(persona={"acilis": "kontrol_isteyen"})
    assert "uzun" in hakem.acilis_kontrol({"mesaj": "72 buldum " + "çok " * 60, "verilen_deger": 72}, s).uyarilar
