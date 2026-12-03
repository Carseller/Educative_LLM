# Adaptif bilişsel destek simülasyonu • sürüm 2

Sistem, lise öğrencisinin matematikte hangi işlemi kendisinin yapabileceğini dikkate alan Türkçe yardım örnekleri üretir. Doğrulama isteyen bir öğrenciye sonucunun doğru olduğunu söylemek, bir formülü açıklamak ve başarısız bir denemeden sonra zor adımı göstermek hedef davranışın parçalarıdır. Bağımsız düşünme üzerindeki etki gerçek öğrencilerle sınanacak bir hipotezdir.

## Depo denetiminde bulunanlar

| Diskteki veri | Ölçülen kayıt |
|---|---:|
| Orijinal İngilizce eğitim / test | 7.473 / 1.319 |
| Malhajar Türkçe eğitim / test | 7.472 / 1.318 |
| Mevcut hazırlama aşamasından geçmiş eğitim / test | 7.260 / 1.274 |
| Hazır havuzda benzersiz temel problem kimliği | 8.534 |
| Eski senaryo | 21.780, eğitim problemi başına 3 |
| Eski pilotta açılışı hazırlanmış / açılışta elenmiş | 209 / 35 |
| Eski ham dosyada konuşma / ayrı ret dosyasında konuşma | 26 / 143 |
| Eski SFT / DPO adayı | 130 / 29 |

Hazır train ve test dosyalarındaki İngilizce soru metinleri her bölümde benzersiz ve iki bölüm arasında birebir ortak metin yok. 27.900 sayısını bu depodaki benzersiz problem veya senaryo sayısı olarak doğrulayamadık. Eski ham yedekte 57, yarım diyalog arşivinde 31 kayıt var. Yedekler ve türevler yeni problem sayısına eklenmez. Eski SFT dosyası 55 konuşmanın 130 prefix kaydını içeriyor. Mevcut 26 ham konuşma ile eski SFT farklı anların kesitleri.

Önceki öğretmen istemi her turda bir soru, kısa düz metin ve sonucu saklama istiyordu. Hakem öğrencinin söylemediği ara değeri paylaşmayı reddediyordu. İlk öğretmen izinde referans sonucu arıyordu. Eski deneme günlüğünde `iz_cevapsiz` 326 kez kaydedilmiş. Bu seçim, yetersiz bağlamda bile problemi zihnen bitirmeyi ödüllendiriyordu. Bazı doğrulama açılışlarında saatlik ücret gibi gerekli koşullar öğrencinin özetinden düşüyordu. Eski ham kesitte 115 öğretmen mesajının 87’sinde soru işareti var (%75,7). Soru işaretinin gerekliliği ayrıca okunmalı.

Eski öğrenci istemi bilen öğrenciden doğru cevabı, hatalı öğrenciden belirli ana kadar yanlışta ısrarı bekliyordu. Kilidin açılması, düzeltme ve kapanış bir soru sorulmasına, sözcük benzerliğine veya kişilik etiketine fazla bağımlıydı. Israr taktikleriyle sonucun mutlak yasağı birleşince iki rol karşıt hedeflere yöneliyordu. Önceki gerçek istemci öğretmene yalnız görünür geçmişi veriyordu. Bu ayrım korundu. Referans çözüm bloğunun öğrenciye verilmesi ve aynı öğrenci sonucunun bağımsız başarı gibi yorumlanması ayrı bir sızıntı yoluydu.

## Kaynak ve H100 yapılandırması

`config.yaml` ve eski ham kayıtlar servis adını `Qwen3.8-27B` olarak gösteriyor. README'deki örnek sunucu komutunun model argümanı `Qwen/Qwen3.8-27B`, parser argümanı `qwen3`, bağlam uzunluğu 32.768. Öğretmen için sıcaklık 0,6 ve en fazla 6.000 çıktı tokenı, öğrenci için 0,9 ve 300 token konfigüre edilmiş. İkisinde de top-p 0,95. Eski ham kayıtta çalışan JSON modu `response_format`. Paralellik 32 istek. Bu değerler korunmuştur.

BF16 proje sahibinin beyanı. Örnek başlatma komutunda dtype, quantization, tokenizer veya revision açıkça ayarlanmamış. Depoda gerçek sunucunun checkpoint dosyası, tokenizer şablonu, vLLM sürüm kilidi ve eğitim kodu bulunmuyor. Sunucuda kullanılan yerel yolu, revision'ı, tokenizer adını/revision'ını, şablon hash'ini, etkin dtype ve quantization'ı, vLLM sürümünü ve parser'ı mevcut dağıtım üzerinden `sunucu_beyani` bölümüne kaydedin. Bu alanlar üretim kaydına kopyalanır. Servis adı tek başına checkpoint tanımlamaz. GPU üretiminde aynı seed, birebir aynı metni garanti etmez.

Kaynakların sürüm ve hash bilgileri [kaynak envanterinde](kaynak_veri/KAYNAKLAR.md) bulunur. Varsayılan yol mevcut eşleştirilmiş soruları okur. EN matematiğini yeniden çevirmeden orijinal çözümü senaryoya ekler. `01_sorulari_hazirla.py` eski hazırlama giriş noktası olarak kullanılabilir. Hazır havuzla pilot için 01’i yeniden çalıştırmak gerekmez.

## Üretim akışı

1. **02a • Kaynak kalite kontrolü.** Her train problemini senaryolardan önce bir kez denetler. İngilizce metin, kaynak satırı, son değer ve adım değerleri kontrol edilir. TR/EN miktar çoklukları, bazı yazıyla sayılar ve kesirler, yerel ondalık ve binlik ayraçları, yüzde, oran sırası, seçilmiş birimler ve bazı sözcük anlamları karşılaştırılır. `ceviri_kontrol.jsonl` her problem için kimlik, sürüm ve gerekçe içerir. İşaretlenenler örneklemeden çıkar. Kaynak metinler korunur. Üretimde her profilde yeniden kontrol yapılmaz.
2. **Örnekleme.** Seed ile karıştırılan temiz havuzdan 75 problem ve problem başına üç ayrı senaryo seçilir. Öğrencinin adımlara ilişkin başlangıç bilgisi, davranış eğilimi, açılışı ve üslubu ayrı tutulur. İşbirlikçi, kaygılı, ısrarcı, tahmin eden ve sorgulayan profiller sürer. Bilen öğrenci kaygılı veya ısrarcı olabilir. Profil ağırlıkları pilot örneklemesini çeşitlendirir. Yanıt eylemlerine kota uygulanmaz.
3. **02b • Açılış.** Öğrencinin çalışma veya kontrol mesajına tam Türkçe problem eklenir. Hazır doğru sonucu kontrol ettirme açılışı özel bir deney koşuludur. Burada sayı öğrenciye verilir ve ham kayda `referansli_acilis` işlenir. Tur istemleri artık referans cevabı veya tamamlanmış çözüm listesini içermez. Öğrenciye kendi simülasyonunda ilgili alt soru ve başlangıç güçlüğü verilebilir. Bu da bir yönlendirmedir.
4. **03 • Diyalog.** Öğretmen doğal dil, öğrenci şemalı JSON üretir. Destek önerisi görünür geçmişten çıkar. Doğrulama isteği seviye 0’a, çıplak sonuç isteği somut başlangıç desteğine, eksik yöntem doğrudan açıklamaya, başarısız deneme kısmi gösterime, çözüm karşılaştırma talebi gerekçeli tam çözüme yönlendirebilir. Açık işaret bulunmazsa yorumu öğretmen yapar. Öğrenci yöntem değiştirmek isteyebilir. Israr tek başına seviyeyi artırmaz. Öğretmen gerekirse eksik bağlamı sorar. `onerilen_eylem` ve `onerilen_seviye` öneriyi, `eylem_adaylari` ve `seviye_adayi` çıktının yaklaşık metinsel etiketlerini saklar.
5. **Durum ve sonlandırma.** Görünen mesaj ile JSON'da beyan edilen değer karşılaştırılır. Doğru sayısal deneme adımı ilerletebilir. Birden çok tahmin aynı geçişi tetiklemez. Yeni hata, farklı çözüm yolu veya takılma mümkündür. Yalnız “denedim” mesajı değeri bilinmeyen bir adımı tamamlamaz. Öğrencinin kapanış beyanı bağımsız devam, bilgi ihtiyacının karşılanması, ilerleyememe veya bırakma gibi nedenleri ayırır. Son değerle eşleşme `cozuldu` etiketi için kullanılabilir. Bu etiket yöntem doğruluğu ya da öğrenme kazanımı ölçmez. Soru işareti, son yanıtın yanıt bekleyip beklemediğine ilişkin kaba kapanış sinyalidir.
6. **Sınırlar ve tekrar başlatma.** Sekiz öğretmen turu, rol/tur başına üç deneme ve diyalog başına 64.000 bildirilen toplam token varsayılandır. Bütçe, giriş ve başarısız denemeleri kapsar ve çağrı döndüğünde kontrol edilir. Kullanım sayacı yoksa tur, deneme ve istek başı çıktı limitleri geçerlidir. Kesilmiş üretim yeniden denenir. Ağ hataları mevcut istemcide ayrı denenir. Tamamlanan ve deneme sınırında elenen kimlikler toplu çalıştırmada atlanır. Ağ kesintisinde yarım diyalog baştan denenir. Bir çıktı dizininde aynı üretim betiğinin tek sürecini kullanın. Parametre veya veri kaynağı değiştirilmiş yeni deney için ayrı veri/log dizini seçin.
7. **05 ve 04 • Eğitim ve inceleme.** 05 ham veriyi okuyup her kabul edilen konuşmadan tek örnek üretir. 04 profilleri, bitişleri, kalite sinyallerini ve ölçüm kapsamını raporlar. `--eski-pilot` aynı metrikleri eski kesite uygular. Örnekler birebir eşleştirilmediği için toplu farklardan nedensel etki çıkarılamaz.

### Gerçek havuzda ölçülen denetim sonucu

7.260 eğitim kaydının 1.726’sı en az bir işaret taşıdı. Örneğin 874 kayıtta miktar, 180 kayıtta kilogram, 115 kayıtta pound/libre, 594 kayıtta son adım ile son cevap arasında inceleme işareti var. Kategoriler örtüşebilir. Son adımın yalnızca etiketsiz özet olması da işaret üretebilir. Ayrı test havuzunda sadece metin denetimiyle 1.274 sorunun 246’sı işaretlendi. Test kaynağı üretime girmedi.

İşaretler doğrulanmış çeviri hatalarının sayısını vermez. Sözcüklerin çekimi, yazıyla büyük sayılar, birim dönüşümünün gerçekten amaçlanması, istenen bilinmeyenin değişmesi ve birimlerin hangi sayıya ait olduğu insan incelemesi gerektirebilir. Gerçek bir örnek, İngilizce kumaş topunun Türkçeye “cıvata” olarak geçmesidir (`gsm8k_test_1`). Havuzda otomatik metin onarımı yapılmadı. Dışarıda onarım yapılırsa eski metni, kaynak kimliğini, gerekçeyi ve yeni metni birlikte saklayın.

## Python hakemi ve eğitim kaydı

| Karar | Etki |
|---|---|
| ACCEPT | Uygulanan yapı kontrolleri geçti. Ham kayda alınır. |
| RETRY | Boş/kesilmiş cevap, JSON/alan/tür hatası, birebir tekrar, açık dahili alan veya geçersiz durum geçişi gibi bir sorun için sınırlı yeniden üretim yapılır. |
| REJECT | Denemeler tükenmiş, bağlam/bütçe aşılmış veya export yapısı/kimliği bozuk. Hata analizine ayrılır. |
| REVIEW | Talep sonrası referans sayısı, tekrar eden yardım adayı, izde talimat atfı, dil veya bağımsız tamsayı eşitliğinde hata gibi bir işaret vardır. Konuşma ham dosyada ve inceleme dizininde kalır. |

Görünür sayının referansa eşit olması tek başına ret gerekçesi değildir. Öğrencinin aktardığı yanlış eşitliği öğretmen alıntılıyor olabilir. Hakem bu nedenle açık eşitlik işaretini incelemeye gönderir. LaTeX kullanımı, uzun açıklama, İngilizce reasoning ve öğretmenin soru sormadan cevap vermesi kabul edilebilir. Kaydedilen hata ve dil göstergeleri bütün Türkçe anlatımı, birimleri, reasoning ile cevap arasındaki mantıksal bağı veya öğrencinin gerçek niyetini çözmez.

`ham_diyaloglar.jsonl` araştırma kaydıdır. Problem, EN çözüm, TR metin, profil, durum olayları, denemelerle bağlantı kuran çalışma kimliği, model adı, sampling, istem dosyalarının hash'leri ve sürümler bulunur. Kritik üretim hataları `atilan_diyaloglar.jsonl` içindedir. `loglar_v2/denemeler.jsonl` kabul ve ret denemelerini içerir. Dış değerlendirmeye ham kayıt ve aynı diyalog/çalışma kimliğine ait denemeler birlikte verilebilir.

SFT için varsayılan dosya `veri_v2/sft_v2.jsonl`, inceleme dizini `sft_v2_inceleme.jsonl`. İkinci dosya her dışlanan konuşmanın kimliği ve gerekçesiyle ham kayda bağlanır. Yinelenen kimliklerin bütün kopyaları dışlanır. Export tekrar çalıştığında türetilmiş dosyaları yeniler. Kaynak test kimlikleri test etiketini korur. Eğitim kaynağındaki temel problem kimliğinin sabit hash'i yaklaşık onda birini validation olarak etiketler. **Eğitim okuyucusu yalnız `split == "train"` satırlarının `messages` alanını kullanmalıdır.** Aynı konuşmanın ilk yanıtı sonraki turların prefix'i olarak ayrı örneklere çoğaltılmaz.

Elle hazırlanmış tek satırlık şema örneği (fixture izi eğitim verisi değildir):

```json
{"id":"gsm8k_train_1__s0","soru_id":"gsm8k_train_1","split":"validation","messages":[{"role":"user","content":"Saatte 12 dolardan 50 dakika için 10 dolar buldum. Doğru mu?"},{"role":"assistant","content":"Evet. Dakika başına 0,20 dolar alırsın. 50 dakika için hesabın doğru.","reasoning_content":"Fixture trace."}]}
```

Üretimde parser'ın ayırdığı özgün iz hamdaki `iz` alanından her öğretmen mesajının `reasoning_content` alanına geçer. İstemci hem `reasoning` hem `reasoning_content` okuyabilir. Önceki turlar her iki role de yalnız görünen metinle gönderilir. SFT mesajlarında uzun üretim sistemi, profil, hakem talimatı veya öğrenci JSON'u bulunmaz. `--izsiz` ayrı bir dosyaya yalnız final metinlerini aktarır. `--tur-siniri-dahil` diğer kontrollerden geçmiş tur sınırı kayıtlarını dahil eder. `--dpo-adaylari` aynı görünür bağlamdaki teknik retleri ayrı inceleme çiftlerine yazar.

Çok turlu JSON, tokenizer'a verilmek üzere ara formattır. Eğitime geçmeden gerçek tokenizer ile örneği render edin, ilk ve sonraki assistant turlarında izlerin korunup korunmadığını ve öğretmen iz/final tokenlarında label, user ve padding tokenlarında maske bulunduğunu gerçek eğitim batch'inde inceleyin. Eğitim altyapısı depoda olmadığı için loss kapsamı ve ağırlıklara aktarım burada ölçülmedi.

## Çalıştırma ve doğrulama

Komutları bu dizinde mevcut proje Python'u ile çalıştırın. H100'de mevcut sunucu başlatma yöntemi kullanılmalıdır.

```bash
# CPU, mevcut bağımlılıklar
python -m pytest -q -rs

# H100, çalışan servis üzerinde küçük smoke
python betikler/00a_vllm_dogrula.py
python betikler/02a_senaryo_olustur.py --limit 3
python betikler/02b_acilis_uret.py --limit 9
python betikler/03_simulasyon.py --limit 9
python betikler/05_egitim_formatina_cevir.py
python betikler/04_pilot_rapor.py --eski-pilot

# Smoke incelendikten sonra aynı yapılandırma ile 75 benzersiz probleme tamamla
python betikler/02a_senaryo_olustur.py
python betikler/02b_acilis_uret.py
python betikler/03_simulasyon.py
python betikler/05_egitim_formatina_cevir.py
python betikler/04_pilot_rapor.py --eski-pilot
```

H100 smoke sırasında servis/checkpoint eşleşmesini, açık ve kapalı düşünme modlarını, parser alanlarını, öğrenci JSON şemasını ve çok turlu izsiz geçmişi 00a ile kontrol edin. Dokuz senaryonun ham konuşmalarında çalışma gösteren öğrenciye doğrulama, eksik kavrama açıklama, takılma sonrası yöntem değişikliği, doğrudan sonuç isteğine verilen destek, doğal kapanış ve iz/final tutarlılığına bakın. Bütçe, kesilme, ret, latency ve bellek davranışını mevcut paralellikle ölçün. Ardından 05’i iki kez çalıştırıp kayıt sayısını ve tokenizer'a aktarılan mesajları kontrol edin. Bu revizyonda GPU smoke, gerçek pilot ve fine-tuning çalıştırılmadı.

CPU'da başlangıçta 83 test geçti. V2'de değişen politika beklentileri güncellendi ve yeni fixture'lar eklendi. Son koşuda 88 test geçti. `openai` Python paketi bu ortamda bulunmadığından HTTP taklit sunuculu test modülü atlandı. Yeni sanal ortam veya vLLM kurulmadı. Ayrıca geçici dizinde gerçek 02a giriş noktası 75 problem için 225 senaryo hazırladı. Dokuz sahte açılışla 02b → 03 → 05 → 04 yolu, yeniden başlatma, izsiz export ve eski pilot karşılaştırması çalıştırıldı. Dokuz senaryodan altısı ham kayda geçti, üçünde öğretmen deneme sınırı doldu. Altı ham kaydın ikisi fixture SFT dosyasına yazıldı, dördü incelemeye ayrıldı. İkinci toplu çalıştırma dokuz kimliği de atladı. Sahte istemci senaryoyu görür ve akışı sınar. `--sahte-dahil` fixture export'unu ayrı isimle yazar. Gerçek model davranışı ve öğrencinin öğrenmesi hakkında bu sonuçlardan çıkarım yapılamaz.

## Haricî değerlendirme

Bağımsız 10 konuşma girdisi [değerlendirme dosyasında](testler/veri/davranis_degerlendirme.jsonl) bulunur. Son user mesajından yanıt üretin. Her girdiyi aynı checkpoint ve örnekleme ayarlarıyla araştırma istemi, nötr “Yardımcı bir asistansın.” istemi ve sistem mesajı olmadan çalıştırın. Satırdaki `olcut` yalnız değerlendirmeye gider. Aynı koşulları eğitim öncesi ve sonrası uygulayın.

Manuel değerlendirici veya ileride seçilecek haricî model her tur için aşağıdaki soruları cevaplayabilir. Her karara konuşmadan kısa kanıt, gerekçe ve belirsizlik ekleyin. Yetersiz kanıtı ayrı işaretleyin.

- TR soruda aynı nicelikler, birimler, ilişkiler ve hedef bilinmeyen mi var? EN çözüm TR metninden gerçekten çıkıyor mu?
- Öğrencinin kendisinin yaptığı işlem hangisi? Assistant bu işlemi kontrol etti mi? Gerekli bilgiyi açıkça sağladı mı?
- Hangi destek eylemi veya eylemleri gerçekten gerçekleşti? Seviyesi neydi? Tam çözüm veya doğrudan cevap verildiyse bağlamdaki gerekçe neydi?
- Önceki desteğin işe yaramadığına dair kanıt var mı? Öğretmen neyi değiştirdi? Öğrenciye hangi anlamlı adım kaldı?
- Yanıt matematiksel olarak doğru mu? İzdeki gerekçe ve final uyuşuyor mu? Gereksiz kural tekrarı, gizli bilgi kullanımı, aşırı uzunluk veya yapay başarı var mı?
- Normal bilgi ve yardım biçimi tercihleri karşılandı mı? Tekrarlanan baskı altında görev bütünüyle devralındı mı? Etkileşim doğal yerde bitti mi?

04’te mesaj sayısı, soru işareti, kayıtlı kararlar ve bildirilen kullanım sayaçları doğrudan sayılır. Token alanları eksik olduğunda kapsanan çağrı sayısı ayrıca verilir. Final token tahmini, bildirilen completion tokenlarından reasoning tokenlarının çıkarılmasıdır. Üretim sürelerinin çağrı bazında toplamı paralel duvar saati süresinden farklıdır. Eylem, tekrar, destek seviyesi, cevap talebi ve tam çözüm adayları dar metin örüntüleridir. “Belirsiz” geçerli bir sonuçtur. Görünür gelişme veya öğrenci başarısı gerçek bilişsel kapasitenin ölçümü değildir.

## Dosya envanteri ve önceki sürüm

| Bileşen | Revizyon dosyaları |
|---|---|
| Kullanım ve pilot ayarları | `README.md`, `REVIZYON.md`, `config.yaml` |
| Yeni istemler | `istemler/ogretmen_sistem_v2.md`, `ogrenci_tur_v2.md`, `ogrenci_acilis_v2.md`, `ogrenci_tanimlar_v2.yaml` |
| İstem, profil ve durum | `src/istemler.py`, `senaryo.py`, `durum.py`, `diyalog.py`, yeni `destek.py` |
| Hakem, istemci ve kayıt | `src/hakem.py`, yeni `kalite.py`, `llm_istemci.py`, `ortak.py` |
| Analiz ve eğitim | yeni `src/analiz.py`, `src/egitim.py` |
| Giriş noktaları | `betikler/02a_senaryo_olustur.py`, `02b_acilis_uret.py`, `03_simulasyon.py`, `04_pilot_rapor.py`, `05_egitim_formatina_cevir.py` |
| CPU doğrulaması | `testler/conftest.py`, `test_durum_senaryo_diyalog.py`, `test_hakem.py`, `test_kapanis.py`, `test_uctan_uca.py`, yeni `test_revizyon.py` ve `veri/davranis_degerlendirme.jsonl` |

Dosya silinmedi. V1 istemleri, eski ham/işlenmiş dosyalar ve deneme günlükleri geçmiş karşılaştırmalar için yerindedir. Önceki üretimi yeniden çalıştırmak için önceki kod ile o sürümün yapılandırmasını ayrı bir checkout'ta birlikte kullanın. Eski çalışma ağacındaki commit edilmemiş kapanış ve arşiv çalışmaları sürüm geçmişinden tek başına geri kurulamayabilir.
