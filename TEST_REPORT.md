# Test kanıtları ve yeniden çalıştırma

## Aşama 2 · Ders içi ölçme, 9 Aralık 2026

Bulut Debian 13, Python 3.12.16, PySide6/Qt 6.12.0. Kaynak Aşama 1 `c9e5a509` üzerine kuruldu. Geçici öğrenci profilleri kullanıldı.

| Denetim | Gözlem |
|---|---|
| Birim ve regresyon | 142 testten 141’i geçti. Yerel eSpeak yürütücüsü bulunmadığı için bir test atlandı. İncelenmiş 1.054 B1–B2 boşluğunun kabul listeleri ve karşı örnekleri için regresyonlar çalıştı. |
| Müfredat | 37.160 kayıt, 939 ders, 3.756 nesnel ders sorusu. A0/A1/A2/B1/B2 için sırasıyla 320/400/928/1.008/1.100 soru. Üç eksik ders alanı sayacı 0, 30 ayrı sınav formu, yapısal bulgu 0. Müfredat dosyası Aşama 1 ile bayt düzeyinde aynı. |
| Ses arşivi | 931/931 dosyanın özeti eşleşti. |
| Gerçek Qt/QML, sanal ekran | Alıştırma, tam puandan sonra erteleme ve geri dönme, boş teslim düğmesinin devre dışı kalması, QML düğmesiyle öz kontrol ve yazılı üretim, yanlış cevaplarla geçişin reddi sınandı. Bu akış ses aygıtı gerektirmiyor. |
| Veri sürekliliği | Aşama 1 Student koduyla oluşturulan anonim dosya açıldı. Eski 2/2 kayıt, taslak ve kelime tekrarı satırları aynı kaldı. Yeni bekleyen ders ancak teslimden sonra ilerlemeye girdi. Yedek kopyadan öz kontrolü tamamlama ve yinelenen teslimi reddetme regresyonları geçti. |

Tekrarı için proje kökünde:

```sh
python -m unittest discover -s tests -v
python tools/audit_curriculum.py --output ../asama2-denetim
python tools/verify_audio.py audio
python tools/smoke_qt.py
```

İlk Linux Qt denemesi ses sunucusu bağlantısında 120 saniyede zaman aşımına uğradı. Ses kullanmayan sanal ekran testinde Pulse otomatik başlatması kapatıldı. Aynı komut ek ortam ayarı gerektirmeden geçti. Bu aşamada insan öğrencilerle öğrenme kazanımı ölçülmedi ve kurucu üretilmedi.

İlk GitHub koşusunda Ubuntu 142/142 geçti. Windows’ta iki veri sürekliliği testi, SQLite dosyası açıkken geçici dizini temizlemeye çalıştı ve WinError 32 aldı. Testler artık geçici dizinden çıkmadan önce bütün bağlantıları kapatıyor. [İlk platform koşusu](https://github.com/kozahan0-coder/LinguaTR/actions/runs/48201050375)

## Önceki sürüm kanıtları

| Kaynak / ortam | Gerçekte çalıştırılan | Sonuç |
|---|---|---|
| Uygulama commit’i `dcee815`, GitHub Ubuntu 24.04 | tests keşfi, tüm MP3 hash’leri, gerçek Qt/QML offscreen | 76 geçti, 0 atlandı. 931/931. [Kaynak CI](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46793669476) |
| Aynı commit, Windows Server 2022 | Aynı üç adım | 74 geçti; POSIX başlatıcı ve ayrı eSpeak yürütücüsü gerektiren iki test atlandı. 931/931. Aynı CI kaydı. |
| Devir hazırlığında ayrı Linux bulut oturumu, Python 3.12.16 | unittest, smoke_qt, verify_audio, preflight | 75 geçti, eSpeak atlandı; gerçek Qt offscreen açıldı, PulseAudio aygıtı yoktu. 931/931; SQLite quick_check ok, 37.160 kayıt. |
| Etiketli DEB, Ubuntu 24.04 | SHA-256, APT kurulum, desktop girişi, Xvfb/xcb ile kurulu ikili, APT kaldırma | Geçti. [Kurucu çalışması, ikinci deneme](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46792978915/attempts/2) |
| Etiketli EXE, Server 2022 x64 | SHA-256, NSIS sessiz kurulum, Başlat kısayol hedefi/argümanı, paket içi python.exe ile Qt smoke, kayıt/kısayol/uygulama kaldırma | Geçti. Aynı kurucu çalışması. Kısayola kullanıcı gibi tıklanmadı. |
| Linux masaüstü ve motor kabulü, önceki beta | 1150×780 pencere, fareyle ilk ders; beş düzeyde birer sınavda MP3 çözme ve eksik konuşmada geçişin reddi. Qwen 1.5B gerçek cevap, Piper WAV → Whisper metin; 3B CPU örneği ayrıca kaydedildi | [Ham Qt ve ses çıktısı](docs/test-logs/qt-motorlar.txt), [motor raporu](docs/MOTOR_DOGRULAMA.md), [X11 çıktısı](docs/test-logs/x11-akis.txt). Sentez sesi ve cevap anahtarı kullanıldı. |

**Başarısız koşuların akıbeti.** İlk GitHub Windows testinde altı başarısızlık, beş hata, iki atlama vardı. Aynı dosyanın kısa/uzun yolları, Windows’ta açık kalan test bağlantıları ve ZIP girdi adının normalleşmesi ayrıştırıldı. Düzeltmeden sonraki iki platform çalışması geçti. İlk kurucu aktarımında bir Windows parçası henüz erişilebilir olmadığı için 404 alındı; iki kurucunun hash’leri tamamlandıktan sonra çalışma tekrarlandı. [İlk Windows koşusu](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46792331233) · [Düzeltme sonrası](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46792675529)

**Açık doğrulamalar.** Windows 10/11 masaüstünde elle kurulum, yükseltme ve öğrenci verisi sürekliliği; fiziksel Radeon, mikrofon/hoparlör; Windows gerçek model indirme ve çıkarım; bağımsız eğitimci puanlaması; uzun süreli yük, güvenlik/bağımlılık denetimi. Bu turda kurucular yeniden derlenmedi. Eski raporların tarihlerini koru.

## Bulut geliştirici ortamında yeniden çalıştır

Önce [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) ile ortamı hazırla. Depo kökünde:

```sh
python tools/preflight.py
python -m unittest discover -s tests -v
python tools/verify_audio.py audio
python tools/smoke_qt.py
python tools/test_desktop_flow.py
```

Qt etkileşim testi için Linux’ta Xvfb/xauth ile `QT_QPA_PLATFORM=xcb QT_QUICK_BACKEND=software xvfb-run -a python tools/test_desktop_flow.py`. Model testi için yazılabilir, yalnız test girdileri içeren dizinde katalogdaki Qwen 1.5B GGUF, tiny.en BIN ve Lessac ONNX + JSON bulundur. `python tools/test_desktop_flow.py --models MODEL_DIZINI`. Canlı Whisper/Piper indirmesini ayrıca sınamak için `--live-speech-downloads` ekle. Fiziksel aygıt sonucu ayrıca kaydedilir.

GitHub Actions → **Masaüstü testleri** ile kaynakları, **Kurulum paketlerini sına** ile `v9.0-beta` etiketinin yayımlanmış varlıklarını çalıştır. Kurucu iş akışı SHA256SUMS ve sabit iki dosya adını bekler. Bir adımın sonucu için işletim sistemi, commit veya etiket, run/attempt ve atlamaları kaydet.

## RC1 aday üretimi — yeni kabul, henüz kanıtlanmadı

Aday workflow checkout SHA’sını sabitler; ZIP içindeki izlenen dosyaların baytlarını ve çalıştırma izinlerini kontrol eder. Ayrı temiz klasörde preflight, 37.160 kayıt, unittest, 931 ses özeti ve Qt smoke çalışır. Ubuntu 24.04 build, doğrulanan Windows embed/Qt girdileri ve NSIS; aynı çalışma artifact’inden Ubuntu 24.04 ve Windows Server 2022 kurulum, Qt gezinmesi, kısayol kontrolü ve kaldırma. `SOURCE_SHA` ve dört SHA-256 girdisi her kabul işinde kontrol edilir. Gerçek run/attempt ve sonuçlar henüz kaydedilmedi; eski testler adayın kanıtı değildir. Sürüm yayımlanmaz. Windows 10/11 etkileşimli masaüstü ve fiziksel donanım kapsam dışı.

## RC1 önceki aday kabulü — doğrulandı

SHA 84e79cd83d66ed4d7f03ab2b649158173863f4b5, run 46797241716: build başarılı; 1803 izlenen dosya, temiz ZIP 84 test ve 931/931 ses, Qt offscreen; Ubuntu kurulu Qt xcb, Windows Server 2022 kurulu Qt windows, kısayol ve kaldırma başarılı. Her iki iş aynı artifact digest c8dc894f09bc92f270b0a38ea09d121257fdad33472cb51b9d4bf43dccb3d9ba ve SOURCE_SHA doğruladı. Artifact 15564464266. Kaynak run 46797241752: Ubuntu 84/84, Windows 82 geçti/2 atlandı (POSIX shell, eSpeak).

## RC1 veri sürekliliği — yeni kabul bekleniyor

13 yeni regresyon testi: JSON sınırı, SQLite TEXT/BLOB, yanlış hash, geçersiz veri, işlem geri alma, diskte hazırlama, WAL mantıksal boyutu ve hardlink. Kurulu adayda önceki SHA'nın gerçek Student koduyla oluşturulan anonim profil, ders/tekrar/taslak/ayar karşılaştırması, yedek/geri yükleme ve geri alma dosyası. Bu senaryo eski kurucu ile UI yükseltmesi değil. Yeni SHA için run ve sonuçlar henüz yok.

## RC1 veri sürekliliği kabulü — doğrulandı

293ac6f84158088dcdfda62ee34b701c4fee8ae2: kaynak run 46798115965 Ubuntu 97/97, Windows 95 geçti/2 platform atlaması; 13 yeni test iki platformda geçti. Aday run 46798115889 build ve iki kurulu kabul başarılı. Qt xcb/windows, anonim eski-source profil sürekliliği ve kaldırma geçti. Artifact 15565615171, digest e824ff0d9873fde01aa0456511894a96aa31e4a4a9f65fb1cb21cffc11839a95. Yeni yükseltme akışında eski beta sabit SHA-256 ile indirilir; eski normal Qt penceresi gerçek profili oluşturur, eski Student kodu anonim kayıtları ekler; aynı konuma aday kurulur ve normal pencere, kayıtlar, paket içi geri yükleme, kaldırma sonrası profil doğrulanır. Yeni dört kabul işi henüz doğrulanmadı. Fiziksel Windows masaüstü ve UI üzerinden ders/tekrar/taslak oluşturma kapsam dışı.

## RC2 ayrı dal kabulü — bekliyor

RC1 main run 46798959467 sürüyor. Yeni RC2 motor işleri aynı SHA'dan aday kurar, temiz anonim Türkçe/boşluklu profil ile canlı Qwen/Whisper/Piper model indirmesini ve sabit özetleri, CPU öğretmeni, Piper→Whisper sentetik girdiyi, yeniden açılışı ve ağ izolasyonunu sınar. Linux ağ namespace, Windows etkin firewall ve program kuralları gereklidir; eksik izolasyon geçmez. Fiziksel ses/GPU yoktur. Üç iptal/aktivasyon regresyonu eklendi. Henüz gerçek test sonucu kaydedilmedi.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1

## RC2 son donanım kabulü, motor dayanıklılığı ve eğitim denetimi

592befacc run 46802319561: Ubuntu 114/114, Windows 112 geçti / 2 atlandı. Aday run 46802319594: build, iki temiz kurulum, iki gerçek beta yükseltmesi ve Ubuntu canlı/ağsız motor zinciri geçti (Qwen 3.90/4.00s). Windows modeli ve hash'leri yükledi, llama üretim zamanları var ancak uygulama sonucu reddetti; önceki Unicode adayının iki motor işi 46801411100 başarılıydı. Son başarısızlığın kesin nedeni (boş stdout veya süreç çıkışı) önceki logda ayırt edilemiyor. Yeni kod çıkış kodu, normal exit, timeout, çıktı karakter sayısı, girişim geçmişi ve sınırlı tek CPU yeniden denemesi ekler. Normal nonzero hata, iptal, zaman aşımı veya zaten GPU→CPU tekrarında ek tekrar yapılmaz; hatalı/boş yanıt başarı veya sınav kanıtı sayılmaz. Türkçe açıklamadan ayrı İngilizce konuşma cevabı istenir. Tüm A0–B2 müfredatı için salt okunur yapısal audit, 30 sınav formunun tamamı ve seviyelere yayılmış örnekler, normalize seçenek/cevap kusuru raporu, beş seviyede sınav sınırı/ilk giriş regresyonu eklendi. Audit bulguları ve bağımsız eğitimci değerlendirmesi henüz bekliyor; otomatik yapısal denetim semantik kalite kanıtı değil. 37.160 kayıt ve kimlikleri değiştirilmedi. Fiziksel Radeon/mikrofon açık. Bir sonraki görev yeni motor sonucu ve eğitim audit artifact'ini inceleyip doğrulanmış içerik kusurlarını kimlikleri koruyarak düzeltmek.

## RC2 eğitim denetimi bulguları ve rehberli çalışma

c1294d27 kaynak run 46804660046: 121 test Ubuntu, 119 Windows + 2 atlama. Aday run 46804660033: build, iki temiz kurulum, iki yükseltme ve Ubuntu motor kabulü başarılı. Windows Qwen normal çıkış 0, 145 karakter, 4.58s; test yazdırma sırasında cp1252 UnicodeEncodeError, Piper/Whisper bu koşuda çalıştırılamadı. Önceki iki motor kabulü 46801411100 başarılı. Yeni kabul stdout/stderr UTF-8 ve JSON ASCII logu; test kapsamı düşürülmedi. Audit artifact 15567814742: 37.160 kayıt, 939 ders, 6000 kelime, 30 sınav; 180 derste contrast/task/criteria alanı eksik, 937 no_packaged_audio eski yanlış sınıflandırma adayı. Yeni study_support yalnız eksik alanlara açıkça rehberli, puansız uygulama ve öz kontrol ekler; özgün öğretim örneklerini ve son iki sınav sorusunu değiştirmez, içerik uzmanı yazımı yerine geçmez. Ses audit'i context/dinleme TTS ile dictation sourceId referansını ayırır, fiziksel dosya kontrolü yapar. Windows Piper yoksa Model Merkezi yönlendirmesi, Linux yerel eSpeak mevcutsa fallback. Beş regresyon eklendi. Gerçek yeni rapor ve kurulu test bekleniyor. A0/A1'e özgü konu bazlı karşılaştırmaları bağımsız eğitimciyle inceleme açık; genel rehberli görevleri özgün karşılaştırma olarak sayma. Sonraki görev: yeni audit sonuçları ve Windows motor sonucu, gerçek eksik kaynak varsa gider; RC2 kabulünü değerlendir. Main RC1 korunuyor.

## RC2 otomatik kabulü ve 9.0 final adayına geçiş — 2 Aralık 2026

0278ea9eb76c26a594c2fa0d72947acfdea09d85: source 46808440434 Ubuntu 126/126, Windows 124+2 platform atlaması; candidate 46808440441 yedi iş başarılı (build, iki temiz, iki yükseltme, iki gerçek motor). Artifact 15570211012 SHA256 7ab1bbe81c8107f0971257da99012caff81f178fbaafce1b4c1aaa25e337d5f4. İki motor phase download/reopen geçti; Windows Qwen 4.97/5.72s, Linux 5.87/4.88s; Piper/Whisper doğru cümle. Qwen 1.5B bazı istemleri tekrar etti, Türkçe/ilgisiz cevap verdi; işlevsel kabul, pedagojik kalite kabulü değildir. Audit 15569567853: 931 ayrı ses, 0 eksik dosya/referans, 105 yerel TTS, A0 80/A1 100 rehberli ders; özgün contrast/task/criteria alanları 180 derste hâlâ eksik, genel scaffold ikame değil. Bağımsız eğitimci, fiziksel Radeon/mikrofon ve Windows 10/11 saha kabulü açık. RC1 main cafbba4e değişikliklerinin test yardımcısı ve shared workflow'daki wmctrl düzeltmesi RC2 ağacında mevcut; main üzerindeki yedi değişik dosyanın ilgili değişiklikleri RC2'de taşınmıştır. RC2 kabul edilmiş ağacı temel alan final adayı main'e tek commit ile alınır; eski beta etiketi ve öğrenci/kurucu kimliği korunur. Sürüm 9.0.0, UI 9.0, DEB 9.0.0, NSIS version metadata; aynı yeni SHA'nın tüm testleri bekleniyor. Final taslak workflow yalnız manuel, tam main SHA ve başarılı yedi iş, artifact SHA256SUMS doğrular; mevcut sürümü değiştirmez, sadece taslak yaratır, otomatik yayın yok. İmzasız EXE ve saha kapsamı README/notlarda belirtilir. Bir sonraki tek görev: yeni main kaynak ve aday koşularının sonucunu doğrula; varsa hatayı düzelt; ardından aynı SHA'dan taslak yayımlama geçidini kullan. Eğitimsel kalite ve fiziksel kabul yapılmadığı açıkça bildirilmeden kararlı sürüm iddiası yok.
