# LinguaTR · Geliştirmeyi buradan devral

**Kesin bırakılan nokta.** 2 Aralık 2026’da özel depodaki `main` ve `v9.0-beta` doğrulandı. Uygulama tabanı `dcee81512f673ef6fc641974d39483dc01c20d4a`. Bu tabanda iki işletim sisteminde kaynak testleri geçti. Yayımlanan beta kurucuları da kuruldu ve kaldırıldı. Ancak bu kurucular daha eski etiketin baytlarıdır. Devir commit’inin yaptığı iş dokümantasyondur. Sonraki somut iş tam kaynak commit’inden **yeni aday** kurucularını otomatik üretmek ve aynı dosyaları test etmektir.

## İlk on dakika

1. Bu dosya ile [AGENTS.md](AGENTS.md) ve [ROADMAP.md içindeki RC1](ROADMAP.md) bölümünü oku. Depoya erişebiliyorsan `main` başını ve bu devirden sonraki commit’leri kontrol et. ZIP’le çalışıyorsan arşivin geldiği commit’i kaydet.
2. [CURRENT_STATE.md](CURRENT_STATE.md) matrisinde üstlendiğin satırı bul. [TEST_REPORT.md](TEST_REPORT.md) içinde o satırın hangi işletim sisteminde, kaynakta mı kurulu pakette mi ve hangi girdiyle sınandığını kontrol et.
3. İlk görev için `.github/workflows/desktop.yml`, `.github/workflows/kurucular.yml`, `tools/build_desktop.py`, `tools/build_deb.py`, `tools/build_windows_embedded.py`, `packaging/windows.nsi` ve `docs/DERLEME.md` oku. Beklenen iş: üretim ve kabulü tek kaynak SHA’sına bağlayan bir RC adayı. Mevcut kurucu testleri yayımlanmış varlık bekliyor.
4. Erişimin olan bulut ortamında dalı veya arşivi aç. `python tools/preflight.py` ile doğru müfredatı doğrula; gerekli bağımlılıklar [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) içinde. RC1 değişikliğini yap, çıktıları dene ve run/commit/özetleri yaz. Sohbet ortamı çalıştırma veya yazma sunmuyorsa dosya bazlı uygulanabilir değişikliği hazırla ve hangi testlerin beklediğini belirt.

## Soruya göre tek dosya seç

| Gereksinim | Önce oku |
|---|---|
| Sürümler, donanım, kurulum veya paketleme komutları | [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) |
| Veri/Qt/AI sınırı veya değişikliğin komşu modülleri | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Sorun, performans, güvenlik, doğrulama açığı | [KNOWN_ISSUES.md](KNOWN_ISSUES.md) |
| Önceki tercihin gerekçesi ve eski başarısızlık | [CHANGELOG.md](CHANGELOG.md) |
| Sınav geçiş eşikleri ve üretim kanıtları | [Eğitim sözleşmesi](docs/EGITIM.md) |
| Yeni sohbet için kopyalanabilir başlangıç | [RESUME_PROMPT.md](RESUME_PROMPT.md) |

931 sesi, yerel motorları, RC7 içeriğini veya depoya aktarımı tekrar üretme. Sadece değiştirdiğin alanda regresyon varsa ilgili geçmiş kaydı aç. Eski Preview raporunun “Qt denenmedi” ifadesi o döneme aittir. Yeni test sonucuna daha eski paket kanıtını ekleme.

**Teslim bütünlüğü.** Bu belgelerle birlikte aynı Git ağacında Python/QML, testler, SQLite, 931 MP3, iki platformun motorları ve derleyiciler bulunur. Özel depoya erişemeyen sohbete devir commit’inin tam ZIP’ini ekle; release sayfasındaki eski kaynak ZIP’i bu belgeleri içermez. Model ağırlıkları ilk kullanımda alınır. Geliştirici bilgisayarındaki sanal ortam, kullanıcı DB’si veya erişim anahtarı gerekmez.

## RC1 aday akışı uygulaması — 2 Aralık 2026

`build-candidate.yml` ve ortak kurucu kabul akışı eklendi. Güncel **tek görev**, aday iş akışının aynı SHA için build, kaynak ZIP ve iki kurulum sonucunu incelemek; eksik veya başarısız adım varsa düzeltmek. Yeşil kanıt olmadan RC1 veri sürekliliğine geçme. Actions: https://github.com/kozahan0-coder/LinguaTR/actions/workflows/build-candidate.yml . Eski beta değişmedi. İlk çalışmanın sonucu bu commit içinde henüz yok.

## RC1 veri sürekliliği — 2 Aralık 2026

Önceki aday `84e79cd83d66ed4d7f03ab2b649158173863f4b5` [run 46797241716](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46797241716) başarıyla tamamlandı. Yeni çalışma sınırlı RC7 okuma, tek işlemde aktarım, diskte yedek hazırlama ve eski kaynakla üretilen anonim profilin kurulu adayda kontrolünü ekledi. **Tek sonraki görev:** yeni SHA için kaynak CI ve iki aday kabul işini doğrula; başarıdan sonra gerçek eski kurucu ile aynı profil yükseltme açığını değerlendir, ardından RC2. Eski kaynak fixture gerçek eski GUI etkileşimi değildir. Yeni aday sonuçları henüz yok.

## RC1 gerçek kurucu yükseltmesi — 2 Aralık

293ac6f84158088dcdfda62ee34b701c4fee8ae2 adayının kaynak ve iki kurulu profil kabulü başarılı (46798115889, artifact 15565615171). Yeni akış, sabit digest'li yayımlanmış beta kurucusunu önce kurar, normal Qt penceresi ve gerçek QStandardPaths profili oluşturur, beta Student koduyla anonim gerçek müfredat kimlikli kayıtlar ekler. Adayı eski kurulum üzerine kurar, normal Qt açılışı, kayıt karşılaştırması, yedek/geri yükleme ve kaldırma sonrası veri korunmasını sınar. Eski ders/tekrar/taslak kayıtları UI tıklamasıyla değil eski kodla hazırlanır; gerçek kurucu ve pencere testi ayrı kanıttır. **Tek sonraki görev:** yeni SHA için clean ve upgrade matrislerini doğrula; hata varsa gider, ardından RC2 yerel motor zinciri. Windows 10/11 ve fiziksel cihaz kabulü açık.

## RC2 paralel hazırlık (rc2-motor-acceptance)

RC1 main 6f28a9b0335466e575f564ea199d5ee6a0f6e3ee kabul run 46798959467 henüz sürerken, RC2 motor altyapısı ayrı dalda hazırlanmıştır. Ana dalı ilerletmeden önce RC1 clean/upgrade sonuçlarını doğrula. Ardından bu dalın kurulu motor testleri ve kaynak CI sonuçlarını incele; hata varsa düzelt. Yeni akış gerçek model merkeziyle üç modeli indirir, Qwen CPU yanıtı ve Piper→Whisper sentetik cümleyi Türkçe/boşluklu profil yolunda sınar. İkinci süreç için Linux ağ namespace, Windows outbound firewall kuralları gerekir; yapılamazsa testi başarılı sayma. Model ağırlıkları depoya eklenmez. İptal/aktivasyon yarışına karşı regresyon eklendi. Fiziksel mikrofon, Radeon ve eğitimci kalibrasyonu açık. Dal birleştirilmeden RC1 veya RC2 tamamlandı deme.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1

## RC2 son donanım kabulü, motor dayanıklılığı ve eğitim denetimi

592befacc run 46802319561: Ubuntu 114/114, Windows 112 geçti / 2 atlandı. Aday run 46802319594: build, iki temiz kurulum, iki gerçek beta yükseltmesi ve Ubuntu canlı/ağsız motor zinciri geçti (Qwen 3.90/4.00s). Windows modeli ve hash'leri yükledi, llama üretim zamanları var ancak uygulama sonucu reddetti; önceki Unicode adayının iki motor işi 46801411100 başarılıydı. Son başarısızlığın kesin nedeni (boş stdout veya süreç çıkışı) önceki logda ayırt edilemiyor. Yeni kod çıkış kodu, normal exit, timeout, çıktı karakter sayısı, girişim geçmişi ve sınırlı tek CPU yeniden denemesi ekler. Normal nonzero hata, iptal, zaman aşımı veya zaten GPU→CPU tekrarında ek tekrar yapılmaz; hatalı/boş yanıt başarı veya sınav kanıtı sayılmaz. Türkçe açıklamadan ayrı İngilizce konuşma cevabı istenir. Tüm A0–B2 müfredatı için salt okunur yapısal audit, 30 sınav formunun tamamı ve seviyelere yayılmış örnekler, normalize seçenek/cevap kusuru raporu, beş seviyede sınav sınırı/ilk giriş regresyonu eklendi. Audit bulguları ve bağımsız eğitimci değerlendirmesi henüz bekliyor; otomatik yapısal denetim semantik kalite kanıtı değil. 37.160 kayıt ve kimlikleri değiştirilmedi. Fiziksel Radeon/mikrofon açık. Bir sonraki görev yeni motor sonucu ve eğitim audit artifact'ini inceleyip doğrulanmış içerik kusurlarını kimlikleri koruyarak düzeltmek.

## RC2 eğitim denetimi bulguları ve rehberli çalışma

c1294d27 kaynak run 46804660046: 121 test Ubuntu, 119 Windows + 2 atlama. Aday run 46804660033: build, iki temiz kurulum, iki yükseltme ve Ubuntu motor kabulü başarılı. Windows Qwen normal çıkış 0, 145 karakter, 4.58s; test yazdırma sırasında cp1252 UnicodeEncodeError, Piper/Whisper bu koşuda çalıştırılamadı. Önceki iki motor kabulü 46801411100 başarılı. Yeni kabul stdout/stderr UTF-8 ve JSON ASCII logu; test kapsamı düşürülmedi. Audit artifact 15567814742: 37.160 kayıt, 939 ders, 6000 kelime, 30 sınav; 180 derste contrast/task/criteria alanı eksik, 937 no_packaged_audio eski yanlış sınıflandırma adayı. Yeni study_support yalnız eksik alanlara açıkça rehberli, puansız uygulama ve öz kontrol ekler; özgün öğretim örneklerini ve son iki sınav sorusunu değiştirmez, içerik uzmanı yazımı yerine geçmez. Ses audit'i context/dinleme TTS ile dictation sourceId referansını ayırır, fiziksel dosya kontrolü yapar. Windows Piper yoksa Model Merkezi yönlendirmesi, Linux yerel eSpeak mevcutsa fallback. Beş regresyon eklendi. Gerçek yeni rapor ve kurulu test bekleniyor. A0/A1'e özgü konu bazlı karşılaştırmaları bağımsız eğitimciyle inceleme açık; genel rehberli görevleri özgün karşılaştırma olarak sayma. Sonraki görev: yeni audit sonuçları ve Windows motor sonucu, gerçek eksik kaynak varsa gider; RC2 kabulünü değerlendir. Main RC1 korunuyor.
