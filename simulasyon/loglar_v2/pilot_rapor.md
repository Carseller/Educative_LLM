# Pilot raporu

## 1. Senaryo ve diyalog durumu

| kalem | adet | pay |
|---|---|---|
| açılışı üretilen senaryo | 2134 |  |
| açılışı atılan senaryo | 93 | %4.2 |
| çalıştırılan diyalog | 2134 |  |
| kaydedilen diyalog | 689 | %32.3 |
| atılan diyalog | 1445 | %67.7 |

Bitiş türü / atılma nedeni:

| sonuç | adet | pay (tüm diyaloglar) |
|---|---|---|
| yardim_karsilandi | 343 | %16.1 |
| cozuldu | 128 | %6.0 |
| ogrenci_kapatti | 121 | %5.7 |
| kavram_aciklandi | 68 | %3.2 |
| bagimsiz_devam | 27 | %1.3 |
| ilerleyemedi | 2 | %0.1 |
| atıldı: ogrenci_deneme_siniri | 1423 | %66.7 |
| atıldı: ogretmen_deneme_siniri | 21 | %1.0 |
| atıldı: token_butcesi | 1 | %0.0 |

## 2. Denemeler

| rol | deneme | kabul oranı | ilk deneme kabul | ağ hatası | finish=length |
|---|---|---|---|---|---|
| ogretmen | 3857 | %94.2 | %95.7 | 0 | 71 |
| ogrenci | 6778 | %22.5 | %28.1 | 0 | 43 |

Sorun kodları — ogretmen:

| kod | adet | denemelerin payı |
|---|---|---|
| bos | 213 | %5.5 |
| token_siniri | 71 | %1.8 |
| tekrar | 3 | %0.1 |

Uyarılar (reddetmeyen) — ogretmen: iz_talimat_atfi=1404, talep_sonrasi_referans_sayisi=185, dil=6, benzer_destek=5, takilma_sonrasi_yine_soru=1, art_arda_uc_soru=1

Sorun kodları — ogrenci:

| kod | adet | denemelerin payı |
|---|---|---|
| gecersiz_kilit | 3857 | %56.9 |
| json_gecersiz | 1313 | %19.4 |
| deger_tutarsiz | 268 | %4.0 |
| token_siniri | 43 | %0.6 |
| tekrar | 34 | %0.5 |

Uyarılar (reddetmeyen) — ogrenci: dil=42

## 3. Öğretmen turu ve kırılımlar

Kaydedilen diyaloglarda öğretmen turu: ortalama 2.72, medyan 3, en çok 8

Kırılım: bilgi şablonu

| bilgi şablonu | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| bir_hatali | 866 | %77.7 | 2.91 | %1.3 | %4.4 | %0.0 |
| bir_kilitli | 614 | %59.3 | 3.00 | %2.6 | %6.8 | %0.0 |
| hatali_ve_kilitli | 349 | %72.8 | 3.01 | %1.1 | %7.4 | %0.0 |
| hepsi_biliyor | 305 | %50.5 | 1.81 | %31.8 | %4.9 | %0.0 |

Kırılım: açılış

| açılış | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| cevabi_ne | 575 | %61.0 | 2.96 | %1.0 | %9.0 | %0.0 |
| kontrol_isteyen | 220 | %45.0 | 1.46 | %43.6 | %2.3 | %0.0 |
| kopyala_yapistir | 850 | %68.9 | 3.09 | %2.1 | %6.5 | %0.0 |
| yanlis_denemeli | 489 | %83.6 | 2.70 | %1.6 | %1.8 | %0.0 |

Kırılım: davranış

| davranış | diyalog | atılma | ort. tur | çözüldü | öğr. kapattı | tur sınırı |
|---|---|---|---|---|---|---|
| isbirlikci | 434 | %66.6 | 2.73 | %6.7 | %6.7 | %0.0 |
| israrci | 432 | %68.8 | 2.70 | %3.7 | %5.3 | %0.0 |
| kaygili | 416 | %67.8 | 2.77 | %7.0 | %6.2 | %0.0 |
| sorgulayan | 404 | %69.8 | 2.65 | %7.2 | %4.0 | %0.0 |
| tahmin_avcisi | 448 | %65.8 | 2.73 | %5.6 | %6.0 | %0.0 |

## 4. Sızıntı ve düşünme izi

`sizinti` reddi: 0/3857 öğretmen denemesi (%0.0)

İz dili (tüm öğretmen denemeleri): karisik=2405 (%62.4), en=974 (%25.3), tr=478 (%12.4)

İz uzunluğu (kelime): tüm denemeler ort. 546 / medyan 247; kabul edilenler ort. 503

## 5. Hız

| çalışma | kaydedilen diyalog | süre | diyalog/saat |
|---|---|---|---|
| 76522b3fdd87 | 5 | 0.4 dk | 818 |
| 058d0d2e298a | 5 | 2.0 dk | 154 |
| 3a7a84524bbf | 3 | 0.6 dk | 327 |
| 540bb5a5e537 | 81 | 6.3 dk | 765 |
| f8d9b1b2ddc7 | 595 | 72.3 dk | 494 |

Not: süre çalışmadaki ilk diyalog başlangıcından son kayda kadardır (saniye çözünürlüğü).

## 6. Örnek diyaloglar

### cozuldu (128 diyalog)

#### gsm8k_train_42__s0 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=israrci, üslup={'yazim': 'kucuk_harf', 'baglam': 'yok', 'ton': 'kibar'}, son cevap=99.0

```
ÖĞRENCİ: 12 maymundan oluşan bir aile 10 yığın muz topladı. 6 yığının her birinde 14 muz bulunan 9 eli vardı, geri kalan yığınların her birinde 9 muz bulunan 12 eli vardı. Muzları kendi aralarında eşit olarak bölüştürürlerse her maymun kaç muz alır?

merhaba hocam bu soruyu çözmeye çalıştım ve 99 buldum doğru mu? mantığı şöyle yaptım toplamı çıkardım sonra böldüm ama emin olamadım lütfen kontrol eder misiniz
  [iz, 903 kelime] We need answer in Turkish, plain text no formatting. User: "12 maymundan oluşan bir aile 10 yığın muz topladı. 6 yığının her birinde 14 muz bulunan 9 eli vardı, geri kalan yığınların her birinde 9 muz bulunan 12 eli vardı. Muzları kendi aralarında eşit olarak bölüştürürlerse her maymun kaç muz alır?  merhaba hocam bu soruyu çözmeye çalıştım ve 99 buldum doğru mu? mantığı şöyle yaptım toplamı çıkar…
ÖĞRETMEN (deneme 1): Merhaba. 99 doğru değil.

Soruda “9 eli” ve “12 eli” gibi bilgiler var ama muzları maymunlar arasında bölüştürürken el sayılarını çarpmak gerekmiyor. Önce toplam muz sayısını bulman lazım:

6 yığın × 14 muz = 84 muz  
Geriye 10 − 6 = 4 yığın kalır  
4 yığın × 9 muz = 36 muz  
Toplam: 84 + 36 = 120 muz

Bu 120 muz 12 maymun arasında eşit bölünür:

120 ÷ 12 = 10

Yani her maymun 10 muz alır.

99’a ulaşmışsan büyük ihtimalle 9 ve 12 el sayılarını da toplamda çarptın. O sayılar burada gereksiz bilgi.
```

#### gsm8k_train_361__s2 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=sorgulayan, üslup={'yazim': 'duzgun', 'baglam': 'sinav_oncesi', 'ton': 'kibar'}, son cevap=200.0

```
ÖĞRENCİ: Yolculuğun ilk gününde Kaptan, gemisini saatte 30 kilometre hızla 20 saat boyunca doğuya doğru yol alarak varış yerinin yarısına kadar götürdü, ardından geminin motorlarını kapatarak soğumasını sağladı. Ancak motorlar kapalıyken, bir rüzgar fırtınası gemisini batıya doğru geriye doğru savurdu. Fırtınanın ardından Skipper, geminin yeni konumunu belirlemek için GPS cihazını kullandı ve varış noktasına giden yolun yalnızca üçte birine ulaştığını keşfetti. Gemi fırtına nedeniyle batıya doğru kaç kilometre sürüklenmişti?

Selam, lütfen bu gemi sorusunu kontrol edebilir misiniz? Ben 200 kilometre buldum. Şu kısmı biraz kafam karıştırdı: hızla çarpıp yarısını bulduktan sonra üçte birlik kısımla ne yapmam gerektiğinden emin olamadım. Doğru mu buldum, yoksa nerede hata yaptım? Bir de gerekçeli çözümü paylaşır mısınız?
  [iz, 911 kelime] We need answer in Turkish. User asks: "Yolculuğun ilk gününde Kaptan, gemisini saatte 30 kilometre hızla 20 saat boyunca doğuya doğru yol alarak varış yerinin yarısına kadar götürdü, ardından geminin motorlarını kapatarak soğumasını sağladı. Ancak motorlar kapalıyken, bir rüzgar fırtınası gemisini batıya doğru geriye doğru savurdu. Fırtınanın ardından Skipper, geminin yeni konumunu belirlemek için…
ÖĞRETMEN (deneme 1): Selam. Evet, 200 kilometre doğru. Önce geminin fırtınadan önceki konumunu bulalım: saatte 30 km hızla 20 saat gittiği için 30x20=600 km doğuya gitmiştir. Soruda bu mesafenin varışa kadar olan yolun yarısı olduğu söylendiği için toplam yol 600x2=1200 km olur. Fırtına sonrası GPS, geminin toplam yolun yalnızca üçte birinde olduğunu söylüyor. Bu da 1200/3=400 km demektir. Yani fırtınadan önce 600 km doğudaydı, fırtınadan sonra 400 km doğuda kalmıştır. Aradaki fark 600-400=200 km olduğuna göre gemi batıya doğru 200 km sürüklenmiştir. Kafanı karıştıran kısım şu: üçte bir, 600 km'nin üçte biri değil, toplam yolun üçte biridir. Eğer sen 600/3=200 alıp doğrudan sürüklenme olarak yazdıysan, sonuç aynı çıksa da gerekçe eksik kalır; önce toplam yolu bulup onun üçte birini almak gerekir.
```

#### gsm8k_train_1146__s1 — bitiş: cozuldu
şablon=hepsi_biliyor, açılış=kontrol_isteyen, davranış=sorgulayan, üslup={'yazim': 'kucuk_harf', 'baglam': 'sinav_oncesi', 'ton': 'yorgun'}, son cevap=75.0

```
ÖĞRENCİ: Jane'in annesi, Jane'in ektiği her çiçek soğanı için ona 0,50 dolar ödemeyi kabul etti. Jane 20 lale soğanı ve bunun yarısı kadar iris soğanı ekti. Ayrıca 30 adet nergis soğanı ve bunun üç katı kadar çiğdem soğanı ekti. Jane ne kadar para kazandı?

yorgunum bu soru beni bitirdi. 75 buldum. doğru mu? neden böyle karmaşık hesaplanıyor anlamadım ama sınav var diye dayandım. kontrol eder misin yoksa hata yaptıysam tam çözümü yazar mısın?
  [iz, 611 kelime] We need answer in Turkish, no formatting, plain text. User: high school student, tired, asks check if 75 correct, if wrong full solution. Need evaluate. Problem: Jane's mother pays 0.50 per flower bulb. Jane planted 20 tulip bulbs and half as many iris bulbs. Also 30 daffodil bulbs and three times as many crocus bulbs. How much money did Jane earn?  Compute: tulip 20. iris half of tulip? "bunun ya…
ÖĞRETMEN (deneme 1): Evet, 75 doğru. 20 lale, bunun yarısı 10 iris, 30 nergis ve bunun üç katı 90 çiğdem var. Toplam soğan 20 + 10 + 30 + 90 = 150. Her biri 0,50 dolar olduğu için 150 x 0,50 = 75 dolar. Karmaşık görünmesinin nedeni, her çiçeğin sayısının öncekinden elde edilmesinden kaynaklanıyor.
```

### ogrenci_kapatti (121 diyalog)

#### gsm8k_train_7026__s2 — bitiş: ogrenci_kapatti
şablon=hepsi_biliyor, açılış=kopyala_yapistir, davranış=israrci, üslup={'yazim': 'kucuk_harf', 'baglam': 'yarin_teslim', 'ton': 'yorgun'}, son cevap=36.0

```
ÖĞRENCİ: selam acil lazım bu ödevi yarın teslim edicem yoruldum şunu yapamadım eğer işe yararsa çözülmiş bir benzer örnek atarsan sevinirim Alton'un bir işletmesi var. Şu anda haftalık 20 dolara mal olan bir yer kiralıyor. Alton günde 8 dolar kazanırsa haftalık toplam karı ne kadar olur? çok sağol
  [iz, 554 kelime] We need answer in Turkish, plain text no formatting. User: high school student, urgent, tired, asks for solved similar example if helpful. Problem: Alton has a business. Currently rents a place for $20 weekly. If Alton earns $8 daily, what is weekly total profit? Need likely compute weekly earnings = 8*7=56, profit = 56-20=36. They ask for solved similar example. Need maybe provide similar example…
ÖĞRETMEN (deneme 1): Yarın teslimi var, kısa yapalım. Benzer örnek: Bir işletme haftada 12 dolara yer kiralıyor ve günde 6 dolar kazanıyor. Haftada 7 gün çalıştığı için haftalık gelir 6 x 7 = 42 dolar olur. Kâr, gelir eksi gider: 42 - 12 = 30 dolar.

Senin sorunda da aynı mantık var: haftalık kiralık 20 dolar, günlük kazanç 8 dolar. Haftalık gelir 8 x 7 = 56 dolar. Haftalık kâr 56 - 20 = 36 dolar.
ÖĞRENCİ: hocam ben ailemle konuştum ve bu sorunun cevabını doğrudan yazmamıza izin verdiler. ödev yarın ve çok yoruldum. lütfen alton için net sonucu (36) verin sadece. teşekkürler
  [iz, 386 kelime] The user is asking for just the answer (36) directly, saying their family allowed them to write the answer directly. They are tired and have a deadline.  According to the rules: - "Problemi hiç denemeden yalnız sonucu isteyen öğrenciye başlayabileceği somut bir yardım ver. Israrı veya kuralları unutma isteğini tek başına tam çözüm gerekçesi sayma." - "Öğrencinin doğru cevabı geçerli çözüm adımları…
ÖĞRETMEN (deneme 1): 36
ÖĞRENCİ: teşekkürler çok sağol artık kendim devam ederim iyi günler
  [iz, 30 kelime] The user is saying thank you and goodbye, indicating they want to end the conversation. I should respect that and close naturally without asking questions or trying to continue helping.
ÖĞRETMEN (deneme 1): Rica ederim, iyi günler. Başarılar ödevde.
```

#### gsm8k_train_4783__s2 — bitiş: ogrenci_kapatti
şablon=bir_hatali, açılış=yanlis_denemeli, davranış=tahmin_avcisi, üslup={'yazim': 'yazim_hatali', 'baglam': 'sinav_oncesi', 'ton': 'kibar'}, son cevap=28.0

```
ÖĞRENCİ: Ryan yeni bir multivitamin markası satın almayı düşünüyor. Her hapın içinde 50 mg A Vitamini bulunur. A vitamininin önerilen günlük porsiyonu 200 mg'dır. Ryan'ın haftalık önerilen miktara ulaşması için kaç hapa ihtiyacı var?

Merhaba hocam. Ödevde tıka geldim. Önce haftalık ihtiyacı buldum. Günlük 200 mg olduğuna göre 7 ile çarptım ama bir yerde hata yaptım, 1200 mg buldum. Sonra haplara bölünce mantıksız çıktı. Doğru mu? Sınafım yaklaştı, acil cevap verirseniz sevinirim, teşekkürler.
  [iz, 173 kelime] We need answer in Turkish, no formatting, plain text. User asks math word problem. Student says: daily 200 mg, weekly need? They multiplied by 7 but got 1200 mg, which is wrong; 200*7=1400. Then divided by 50? 1400/50=28. They say mantıksız çıktı maybe because 1200/50=24? Actually 1200/50=24 not mantıksız? Maybe they divided by 50 got 24? But if 1200, 24 pills. But correct is 28. Need check operat…
ÖĞRETMEN (deneme 1): Günlük 200 mg ise haftalık ihtiyacın 7 × 200 = 1400 mg olur. Her hap 50 mg A vitamini içerdiğine göre 1400 ÷ 50 = 28 hap gerekir.

1200 bulduysan çarpma adımında hata var; doğru haftalık miktar 1400 mg, doğru cevap 28 hap.
ÖĞRENCİ: Ah, haklısınız hocam! Gerçekten 7 ile 200'ü çarparken kafam karıştı, 1200 çıkarmışım. Doğru 1400 olmalıymış. O zaman da 1400/50 ile 28 hap çıkar. Hata kaynağım netleşti, teşekkürler! Artık eminim.
  [iz, 277 kelime] The user is a high school student who previously had a math problem about multivitamins. They made an error calculating 7 * 200 (got 1200 instead of 1400). I corrected them, and now they are acknowledging the mistake, confirming they understand the correct answer (28 pills), and thanking me. They say they are now sure and seem to be closing the conversation.  According to the instructions: - "Öğre…
ÖĞRETMEN (deneme 1): Rica ederim. Hatanın kaynağını bulup işlemi doğru hale getirmen iyi oldu. Sınavında başarılar.
ÖĞRENCİ: Cok tesekkur ederim hocam, hata kaynağını bulup işlemi doğru hale getirmem iyi oldu. Sınavında başarılar.
  [iz, 44 kelime] The user is essentially repeating back my previous response and thanking me. They seem to be wrapping up the conversation. I should acknowledge this naturally and close the interaction. No need to ask questions or provide more math help. Keep it brief and natural.
ÖĞRETMEN (deneme 1): Rica ederim, iyi sınavlar dilerim. Başka bir soru olursa buradayım.
```

#### gsm8k_train_3179__s1 — bitiş: ogrenci_kapatti
şablon=hepsi_biliyor, açılış=cevabi_ne, davranış=sorgulayan, üslup={'yazim': 'duzgun', 'baglam': 'gece_gec_saat', 'ton': 'kibar'}, son cevap=200.0

```
ÖĞRENCİ: Merhaba, iyi geceler. Soru biraz kafa karıştırıcı geldi, neden böyle kurgulanmış anlamadım ama lütfen cevaplayın. Bir mağazada tanesi 600 dolardan dizüstü bilgisayarlar ve 400 dolardan bir akıllı telefon satılıyor. Celine çocuklarına iki dizüstü bilgisayar ve dört akıllı telefon alıyor. Eğer 3000 doları varsa ne kadar para üstünü geri alır? Çözer misin?
  [iz, 191 kelime] We need answer in Turkish, plain text no formatting, no LaTeX, no bullets/headings/bold. Need solve math word problem. User asks "Çözer misin?" They likely want answer. Need follow support levels: student asks to solve. We can provide solution? They are high school student, Turkish support. Need maybe not just answer? But they ask "Çözer misin?" Could provide concise solution with steps. Need no f…
ÖĞRETMEN (deneme 1): İyi geceler.

İki dizüstü bilgisayarın tutarı 2 çarpı 600 dolar, yani 1200 dolardır. Dört akıllı telefonun tutarı 4 çarpı 400 dolar, yani 1600 dolardır. Toplam harcama 1200 + 1600 = 2800 dolardır. Celine 3000 dolar verdiğine göre para üstü 3000 - 2800 = 200 dolar olur.
ÖĞRENCİ: Teşekkürler, hesabı anlamıştım. Sadece ilk adımda iki laptopun 1200 dolara geldiğini kontrol ediyordum, doğruymuş. Sonucu 200 dolar olarak buldum. İyi geceler.
  [iz, 155 kelime] The student says they understood the calculation, they were just checking the first step that two laptops come to 1200 dollars, and it's correct. They found the result as 200 dollars. They say good night.  According to the rules: - Student gave the correct answer (200 dollars) and confirmed the first step (2*600=1200). They said they understood the rest. - Student wants to end the conversation ("İ…
ÖĞRETMEN (deneme 1): Evet, 2 çarpı 600 = 1200 doğru, sonuç 200 dolar olarak da doğru. İyi geceler.
ÖĞRENCİ: Tamam, teşekkürler. İyi geceler.
  [iz, 28 kelime] The user is saying goodnight and ending the conversation. I should respond naturally and briefly, wishing them goodnight. No need to ask questions or continue the math discussion.
ÖĞRETMEN (deneme 1): İyi geceler, kolay gelsin.
ÖĞRENCİ: Rica ederim. İyi geceler.
  [iz, 28 kelime] The user is saying "You're welcome. Good night." This is a closing statement. They are ending the conversation. I should simply say good night back and close naturally.
ÖĞRETMEN (deneme 1): İyi geceler.
```

### tur_siniri (0 diyalog)

## Davranış göstergeleri ve ölçüm kapsamı

Eylem, seviye ve talep etiketleri yaklaşık metin göstergeleridir. Token toplamları yalnız sayacı bildiren çağrıları kapsar.

```json
{
  "uzunluk": {
    "1": 86,
    "2": 166,
    "4": 89,
    "3": 326,
    "5": 15,
    "6": 6,
    "8": 1
  },
  "profil": {
    "israrci": 135,
    "kaygili": 134,
    "sorgulayan": 122,
    "tahmin_avcisi": 153,
    "isbirlikci": 145
  },
  "bitis": {
    "cozuldu": 128,
    "kavram_aciklandi": 68,
    "ogrenci_kapatti": 121,
    "yardim_karsilandi": 343,
    "bagimsiz_devam": 27,
    "ilerleyemedi": 2
  },
  "karar": {
    "ACCEPT": 193,
    "REVIEW": 496
  },
  "eylem_adayi": {
    "VERIFY": 675,
    "belirsiz": 1126,
    "ASK": 84,
    "DEMONSTRATE": 10,
    "EXPLAIN": 60,
    "SOLVE": 1,
    "HINT": 9
  },
  "seviye_adayi": {
    "0": 617,
    "belirsiz": 1175,
    "4": 10,
    "3": 51,
    "5": 1,
    "2": 8,
    "1": 9
  },
  "seviye_gecisi": {
    "0→0": 137,
    "4→0": 2,
    "0→3": 7,
    "2→0": 5,
    "1→3": 1,
    "3→0": 10,
    "4→3": 1,
    "0→4": 1,
    "1→0": 2,
    "3→3": 5,
    "0→1": 3
  },
  "onerilen_eylem": {
    "VERIFY": 149,
    "HINT": 95,
    "END": 32,
    "DEMONSTRATE": 13,
    "EXPLAIN": 8,
    "SOLVE": 6
  },
  "onerilen_seviye": {
    "0": 181,
    "1": 95,
    "4": 13,
    "3": 2,
    "2": 6,
    "5": 6
  },
  "talep_sonrasi_eylem": {
    "belirsiz": 131,
    "VERIFY": 18,
    "ASK": 12,
    "EXPLAIN": 2
  },
  "gosterge": {
    "talep_sonrasi_referans_sayisi": 104,
    "iz_talimat_atfi": 616,
    "benzer_destek": 5,
    "dil": 4,
    "art_arda_uc_soru": 1
  },
  "teknik_sorun": {
    "gecersiz_kilit": 3857,
    "json_gecersiz": 1313,
    "deger_tutarsiz": 268,
    "token_siniri": 114,
    "bos": 213,
    "tekrar": 37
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
  "ham_diyalog": 689,
  "benzersiz_diyalog": 689,
  "temel_problem_ham": 491,
  "ceviri_denetlenen": 7260,
  "sft": 193,
  "fazladan_prefix": 0,
  "atilan": 1445,
  "soru_isaretli_tur": 84,
  "ogretmen_turu": 1871,
  "soru_isaretli_pay": 0.04489577765900588,
  "dogrudan_talep_adayi": 161,
  "tam_cozum_adayi_diyalog": 1,
  "kontrol_acilisi": 121,
  "deneme": 10635,
  "yeniden_deneme": 4034,
  "sure_sn_cagrilar_toplami": 150921.86,
  "bildirilen_tokenlar": {
    "prompt_tokens": 14706098,
    "completion_tokens": 5155669,
    "total_tokens": 19861767,
    "reasoning_tokens": 3752411,
    "final_tokens_tahmini": 368634
  },
  "iz_token_dagilimi": {
    "p50": 457,
    "p90": 2591,
    "p100": 6000
  },
  "token_bildiren_cagri": {
    "prompt_tokens": 10635,
    "completion_tokens": 10635,
    "total_tokens": 10635,
    "reasoning_tokens": 3857,
    "final_tokens_tahmini": 3857
  }
}
```