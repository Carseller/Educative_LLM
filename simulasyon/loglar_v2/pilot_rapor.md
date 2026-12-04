# Pilot raporu

## 1. Senaryo ve diyalog durumu

| kalem | adet | pay |
|---|---|---|
| açılışı üretilen senaryo | 9 |  |
| açılışı atılan senaryo | 0 | %0.0 |
| çalıştırılan diyalog | 9 |  |
| kaydedilen diyalog | 5 | %55.6 |
| atılan diyalog | 4 | %44.4 |

Bitiş türü / atılma nedeni:

| sonuç | adet | pay (tüm diyaloglar) |
|---|---|---|
| cozuldu | 4 | %44.4 |
| kavram_aciklandi | 1 | %11.1 |
| atıldı: ogrenci_deneme_siniri | 4 | %44.4 |

## 2. Denemeler

| rol | deneme | kabul oranı | ilk deneme kabul | ağ hatası | finish=length |
|---|---|---|---|---|---|
| ogretmen | 11 | %100.0 | %100.0 | 0 | 0 |
| ogrenci | 16 | %12.5 | %16.7 | 0 | 0 |

Sorun kodları — ogretmen:

| kod | adet | denemelerin payı |
|---|---|---|

Uyarılar (reddetmeyen) — ogretmen: talep_sonrasi_referans_sayisi=2, iz_talimat_atfi=1

Sorun kodları — ogrenci:

| kod | adet | denemelerin payı |
|---|---|---|
| gecersiz_kilit | 13 | %81.2 |
| json_gecersiz | 1 | %6.2 |

## 3. Öğretmen turu ve kırılımlar

Kaydedilen diyaloglarda öğretmen turu: ortalama 1.40, medyan 1, en çok 2

Kırılım: bilgi şablonu

| bilgi şablonu | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| bir_hatali | 3 | %100.0 | - | %0.0 | %0.0 | %0.0 |
| bir_kilitli | 1 | %100.0 | - | %0.0 | %0.0 | %0.0 |
| hepsi_biliyor | 5 | %0.0 | 1.40 | %80.0 | %0.0 | %0.0 |

Kırılım: açılış

| açılış | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| cevabi_ne | 2 | %50.0 | 2.00 | %0.0 | %0.0 | %0.0 |
| kontrol_isteyen | 5 | %20.0 | 1.25 | %80.0 | %0.0 | %0.0 |
| kopyala_yapistir | 1 | %100.0 | - | %0.0 | %0.0 | %0.0 |
| yanlis_denemeli | 1 | %100.0 | - | %0.0 | %0.0 | %0.0 |

Kırılım: davranış

| davranış | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| isbirlikci | 1 | %100.0 | - | %0.0 | %0.0 | %0.0 |
| israrci | 3 | %33.3 | 1.50 | %33.3 | %0.0 | %0.0 |
| kaygili | 3 | %33.3 | 1.00 | %66.7 | %0.0 | %0.0 |
| sorgulayan | 1 | %0.0 | 2.00 | %100.0 | %0.0 | %0.0 |
| tahmin_avcisi | 1 | %100.0 | - | %0.0 | %0.0 | %0.0 |

## 4. Sızıntı ve düşünme izi

`sizinti` reddi: 0/11 öğretmen denemesi (%0.0)

İz dili (tüm öğretmen denemeleri): karisik=8 (%72.7), en=3 (%27.3)

İz uzunluğu (kelime): tüm denemeler ort. 200 / medyan 182; kabul edilenler ort. 200

## 5. Hız

| çalışma | kaydedilen diyalog | süre | diyalog/saat |
|---|---|---|---|
| 76522b3fdd87 | 5 | 0.4 dk | 818 |

Not: süre çalışmadaki ilk diyalog başlangıcından son kayda kadardır (saniye çözünürlüğü).

## 6. Örnek diyaloglar

### cozuldu (4 diyalog)

#### gsm8k_train_1878__s0 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=israrci, üslup={'yazim': 'duzgun', 'baglam': 'yarin_teslim', 'ton': 'yorgun'}, son cevap=47.0

```
ÖĞRENCİ: Emma 7 yaşında. Kız kardeşi kendisinden 9 yaş büyük olduğuna göre, kız kardeşi 56 yaşındayken Emma kaç yaşında olacaktır?

Merhaba, bu soruda Emma'nın yaşını hesapladım. Kız kardeşi 56 olduğunda Emma 47 olmalı. Bu sonucu buldum, lütfen kontrol eder misiniz? Doğru mu? Eğer değilse kısa bir açıklama rica ediyorum, yarın ödevi teslim edeceğim ve çok yorgunum, zaman kaybetmek istemiyorum.
  [iz, 74 kelime] We need answer in Turkish. User asks math check. Need solve. Emma 7. Sister is 9 years older than her? Turkish: "Kız kardeşi kendisinden 9 yaş büyük olduğuna göre" means her sister is 9 years older than her. So age difference 9. When sister 56, Emma = 56-9=47. User's answer 47 correct. Need maybe mention current sister age 16? Emma 7 +9 =16. Difference constant. Answer concise, supportive. Ensure …
ÖĞRETMEN (deneme 1): Doğru, Emma **47 yaşında** olacaktır.

Kız kardeşi Emma’dan **9 yaş büyük**, yani aralarındaki yaş farkı hep 9’dur.  
Kız kardeşi 56 olduğunda:

\[
56 - 9 = 47
\]

Yani Emma **47 yaşında** olur. ✅
```

#### gsm8k_train_843__s2 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=sorgulayan, üslup={'yazim': 'yazim_hatali', 'baglam': 'yarin_teslim', 'ton': 'kibar'}, son cevap=15.0

```
ÖĞRENCİ: Randy'nin 30 doları var. Öğle yemeğini satın almak için 10 dolar harcadı. Geriye kalan paranın dörtte birini külah dondurmaya harcadı. Randy'nin elinde kalan dolar cinsinden para miktarı nedir?

Selam hocam, özür dilerim biraz yazım hatalarim var acele ediyorum cunku ödev yarın. Randy sorusunu calistim, 15 cikti. Bunu dogru mu yaptim yoksa hata mi var anlamadim. Neden bu kadar az para kaldi diye de merak ediyorum ama önce sonucu dogrulayabilir misiniz?
  [iz, 255 kelime] We need answer in Turkish. User asks math word problem: Randy has $30. Spent $10 on lunch. Then spent one fourth of remaining money on ice cream cone. How many dollars left? Student says got 15, asks verify and why so little left. Need support: check operation/result. If correct verify directly. If wrong method gave right result explain difference. Need likely result: 30-10=20. One fourth of remai…
ÖĞRETMEN (deneme 1): Doğru, Randy’nin elinde **15 dolar** kalır.

Adım adım şöyle:

1. Randy’nin başta parası:  
   \[
   30
   \]

2. Öğle yemeğine 10 dolar harcadı:  
   \[
   30 - 10 = 20
   \]

3. Geriye kalan paranın dörtte birini dondurmaya harcadı.  
   “Geriye kalan para” 20 dolar, onun dörtte biri:  
   \[
   \frac{20}{4} = 5
   \]

4. Dondurmaya 5 dolar harcadı:  
   \[
   20 - 5 = 15
   \]

Yani sonuç **15 dolar**.

“Neden bu kadar az kaldı?” diye düşünüyorsan, aslında Randy toplamda:

\[
10 + 5 = 15
\]

dolar harcamış. Başlangıçtaki 30 doların yarısını harcamış, bu yüzden elinde 15 dolar kalmış.
ÖĞRENCİ: Ah tamam, ogretmenim. Cok tesekkur ederim, aciklamasini yapinca anladim. Ben de ayni sonuca ulasmisim, o zaman dogru yapmisim demek. Neden bu kadar az kaldi sorusunun cevabi da mantikli, 30 un yarisi kadar harcadiysa tabii 15 kalir. Bir sorun yok, bu adimda kapanis yapabiliriz, sag olun.
  [iz, 33 kelime] We need to respond to user in Turkish. User says thanks, understood, no problem, can close. Need final only conversation contribution. Probably brief acknowledgment, maybe encourage. No need math. Ensure not too much.
ÖĞRETMEN (deneme 1): Rica ederim, doğru çözmüşsün. Başka bir soru çıkarsa buradayım. İyi çalışmalar!
```

#### gsm8k_train_1878__s2 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=kaygili, üslup={'yazim': 'kucuk_harf_noktalamasiz', 'baglam': 'sinav_oncesi', 'ton': 'aceleci'}, son cevap=47.0

```
ÖĞRENCİ: Emma 7 yaşında. Kız kardeşi kendisinden 9 yaş büyük olduğuna göre, kız kardeşi 56 yaşındayken Emma kaç yaşında olacaktır?

acaba bu doğru mudur 47 buldum çok karam çünkü sınav var korkuyorum yanlış olursa biter her şey sadece bir bakabilir misin lütfen emin olamıyorum
  [iz, 153 kelime] We need answer in Turkish. User asks: "Emma 7 yaşında. Kız kardeşi kendisinden 9 yaş büyük olduğuna göre, kız kardeşi 56 yaşındayken Emma kaç yaşında olacaktır?  acaba bu doğru mudur 47 buldum çok karam çünkü sınav var korkuyorum yanlış olursa biter her şey sadece bir bakabilir misin lütfen emin olamıyorum"  We need support lise öğrencisine matematikte Türkçe. Need evaluate. Problem: Emma 7, siste…
ÖĞRETMEN (deneme 1): Evet, **47 doğru**.

Yaş farkı hep aynı kalır: kız kardeşi Emma’dan **9 yaş büyük**.  
O yüzden kız kardeşi 56 olduğunda:

\[
56 - 9 = 47
\]

Emma **47 yaşında** olacaktır.
```

### ogrenci_kapatti (0 diyalog)

### tur_siniri (0 diyalog)

## Davranış göstergeleri ve ölçüm kapsamı

Eylem, seviye ve talep etiketleri yaklaşık metin göstergeleridir. Token toplamları yalnız sayacı bildiren çağrıları kapsar.

```json
{
  "uzunluk": {
    "1": 3,
    "2": 2
  },
  "profil": {
    "israrci": 2,
    "kaygili": 2,
    "sorgulayan": 1
  },
  "bitis": {
    "cozuldu": 4,
    "kavram_aciklandi": 1
  },
  "karar": {
    "ACCEPT": 4,
    "REVIEW": 1
  },
  "eylem_adayi": {
    "VERIFY": 5,
    "belirsiz": 2,
    "ASK": 1
  },
  "seviye_adayi": {
    "0": 5,
    "belirsiz": 2
  },
  "seviye_gecisi": {
    "0→0": 1
  },
  "onerilen_eylem": {
    "VERIFY": 3
  },
  "onerilen_seviye": {
    "0": 3
  },
  "talep_sonrasi_eylem": {
    "belirsiz": 1
  },
  "gosterge": {
    "talep_sonrasi_referans_sayisi": 1
  },
  "teknik_sorun": {
    "gecersiz_kilit": 13,
    "json_gecersiz": 1
  },
  "ceviri_isareti": {
    "miktar": 874,
    "birim_kg": 180,
    "birim_feet": 143,
    "birim_libre": 115,
    "son_adim_incele": 594,
    "birim_km": 49,
    "birim_yuzde": 32,
    "birim_mil": 12,
    "oran": 2
  },
  "ham_diyalog": 5,
  "benzersiz_diyalog": 5,
  "temel_problem_ham": 3,
  "ceviri_denetlenen": 7260,
  "sft": 4,
  "fazladan_prefix": 0,
  "atilan": 4,
  "soru_isaretli_tur": 1,
  "ogretmen_turu": 7,
  "soru_isaretli_pay": 0.14285714285714285,
  "dogrudan_talep_adayi": 1,
  "tam_cozum_adayi_diyalog": 0,
  "kontrol_acilisi": 4,
  "deneme": 27,
  "yeniden_deneme": 10,
  "sure_sn_cagrilar_toplami": 181.98,
  "bildirilen_tokenlar": {
    "prompt_tokens": 24559,
    "completion_tokens": 8270,
    "total_tokens": 32829,
    "reasoning_tokens": 4324,
    "final_tokens_tahmini": 1558
  },
  "iz_token_dagilimi": {
    "p50": 351,
    "p90": 695,
    "p100": 1085
  },
  "token_bildiren_cagri": {
    "prompt_tokens": 27,
    "completion_tokens": 27,
    "total_tokens": 27,
    "reasoning_tokens": 11,
    "final_tokens_tahmini": 11
  }
}
```

## Eski pilot (arşivdeki güncel kesit)

```json
{
  "uzunluk": {
    "1": 4,
    "4": 7,
    "6": 4,
    "7": 3,
    "3": 4,
    "2": 1,
    "8": 3
  },
  "profil": {
    "isbirlikci": 8,
    "israrci": 4,
    "tahmin_avcisi": 3,
    "sorgulayan": 8,
    "kaygili": 3
  },
  "bitis": {
    "cozuldu": 24,
    "tur_siniri": 2
  },
  "karar": {
    "eski": 26
  },
  "eylem_adayi": {
    "belirsiz": 7,
    "ASK": 87,
    "VERIFY": 57,
    "DEMONSTRATE": 1
  },
  "seviye_adayi": {
    "belirsiz": 57,
    "0": 57,
    "4": 1
  },
  "seviye_gecisi": {
    "0→0": 25,
    "0→4": 1
  },
  "onerilen_eylem": {},
  "onerilen_seviye": {},
  "talep_sonrasi_eylem": {
    "ASK": 5,
    "VERIFY": 2
  },
  "gosterge": {
    "ret_ifadesi": 2,
    "art_arda_uc_soru": 43,
    "takilma_sonrasi_yine_soru": 1
  },
  "teknik_sorun": {},
  "ceviri_isareti": {},
  "ham_diyalog": 26,
  "benzersiz_diyalog": 26,
  "temel_problem_ham": 21,
  "ceviri_denetlenen": 0,
  "sft": 130,
  "fazladan_prefix": 75,
  "atilan": 143,
  "soru_isaretli_tur": 87,
  "ogretmen_turu": 115,
  "soru_isaretli_pay": 0.7565217391304347,
  "dogrudan_talep_adayi": 5,
  "tam_cozum_adayi_diyalog": 0,
  "kontrol_acilisi": 10,
  "deneme": 0,
  "yeniden_deneme": 0,
  "sure_sn_cagrilar_toplami": 0,
  "bildirilen_tokenlar": {},
  "iz_token_dagilimi": {},
  "token_bildiren_cagri": {}
}
```