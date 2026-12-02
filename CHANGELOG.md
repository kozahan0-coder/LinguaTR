# Geliştirme geçmişi ve karar kaydı

| Dönem | Devir için önemli değişiklik / gerekçe |
|---|---|
| 7.x eğitim serisi | 7.2–7.4 eğitim içeriği ve immersion; 7.8 deneyim, 7.9 seviye sonu değerlendirme yönü. Bunlar ürün geçmişidir; bu depoda her eski ara sürümün kaynak commit’i yok. |
| 8.0 RC serisi → RC7 | Eğitim kalitesi, bağımsız öğrenme ve bütünsel denetim. RC7, 9.x’e aktarılan veri tabanı içeriği ve eski ilerleme biçimi için başlangıç noktasıdır. |
| 9.0 Alpha / Beta önizlemeleri | Qt Quick masaüstüne ve SQLite’a geçiş. RC7 aktarım raporu 37.160 özgün kayıt, 1.231 ses eşlemesi ve 931 ayrı MP3 kaydeder. Eski ilerleme eşleşen kimlikle taşındı; önceki etkinlikten yeni sınav puanı üretilmedi. |
| Preview 4–6 | ZIP’ten motor kurma ve ses klasörü seçimi; başlangıç/alıştırma akışları; model merkezi, hata defteri, konuşma, AI kanıtları, yedek geri yükleme ve tek örnek kilidi. İlk kaynak DEB açılışta venv/pip kullanıyordu. O ortamda PySide6 yüklenemediği için gerçek Qt doğrulaması açık bırakılmıştı. |
| 1 Aralık, tam beta | İlk çalıştırmada kullanıcıya geliştirme aracı gerektiren yol bağımsız paketlerle değiştirildi. Linux PyInstaller + DEB, Windows gömülü CPython + Qt + NSIS. Motorlar/sesler birlikte, büyük modeller isteğe bağlı. Gerçek Qt’de PipeWire yapılandırması eksikliğine karşı PulseAudio varsayılanı, QML bağlama hataları giderildi. Ubuntu motor testiyle libcurl4t64 eklendi. |
| Eğitim ve motor kabulü | Beş seviye için ayrı görev ve sonuçlar; eksik konuşma kanıtı geçiş vermez. Günlük plan sorguları toplulaştırıldı. Model sürecinde UTF-8 parça sınırı ve CLI bitiş işareti düzeltildi. Küçük model hataları nedeniyle müfredattaki özgün ders açıklaması ayrıca sunuluyor. |
| 2 Aralık, GitHub | Başlangıç README’si korundu. `ba56c0e` kaynak, dersler ve motor aktarımı; `f1f56f4` iki işletim sistemi CI ve beta etiket hedefi. `3e573d2` Windows test/yol ve ZIP doğrulaması, kurucu test akışı. `dcee815` kurulu paket kabul sonuçları ve etkin Qt platformunun çıktıya yazılması. |
| Bu devir | Çalışan uygulama temelinin üzerine on kök devir belgesi eklendi. Yeni ürün sürümü çıkarılmadı. |

Eski doğrulama sınırlarını güncel durumla karıştırmamak için [Preview 6 kaydı](docs/history/PREVIEW6.md), [RC7 aktarım ölçümleri](MIGRATION_REPORT.json), [tarihli proje raporu](docs/PROJE_DURUMU.md) ve [Git geçmişi](https://github.com/kozahan0-coder/LinguaTR/commits/main/) birlikte kullanılabilir. Geçmiş ZIP’ten yeniden geliştirmeye başlamak son Windows düzeltmelerini kaybettirir.

## RC1 aday altyapısı (2 Aralık)

Aynı kaynak SHA’sı için aday üretimi, tam ZIP bütünlüğü, manifest doğrulama ve ortak kurucu testleri eklendi. Yayımlanmış beta dosyaları ve uygulama kodu değiştirilmedi. CI sonucu beklemede.

## RC1 veri sürekliliği

Önceki aday iki platformda kabul edildi. RC7 JSON/SQLite sınırlı okuma ve tek işlemde aktarım, disk tabanlı geri yükleme, WAL boyutu ve aynı dosya koruması eklendi. Kurulu adayın eski kaynak fixture ile profil uyumu sınanacak. Yeni sürüm yayımlanmadı.

## RC1 yükseltme kabulü

293ac6f adayının iki platformda kaynak ve paket profili testleri başarılı. Beta kurucu digest sabitlemesi, gerçek normal Qt pencere/profil açılışı, yerinde kurucu yükseltmesi, paket içi geri yükleme ve kaldırma sonrası profil karşılaştırması için iki ek kabul işi eklendi. Yeni ürün sürümü yayımlanmadı.

## RC2 paralel hazırlık

RC1 main kabulü korunurken ayrı dalda gerçek paketli motor zinciri testi ve geç iptal sonrası model/engine aktivasyonunu önleyen regresyon düzeltmesi eklendi. Yeni release yok.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1

## RC2 son donanım kabulü, motor dayanıklılığı ve eğitim denetimi

592befacc run 46802319561: Ubuntu 114/114, Windows 112 geçti / 2 atlandı. Aday run 46802319594: build, iki temiz kurulum, iki gerçek beta yükseltmesi ve Ubuntu canlı/ağsız motor zinciri geçti (Qwen 3.90/4.00s). Windows modeli ve hash'leri yükledi, llama üretim zamanları var ancak uygulama sonucu reddetti; önceki Unicode adayının iki motor işi 46801411100 başarılıydı. Son başarısızlığın kesin nedeni (boş stdout veya süreç çıkışı) önceki logda ayırt edilemiyor. Yeni kod çıkış kodu, normal exit, timeout, çıktı karakter sayısı, girişim geçmişi ve sınırlı tek CPU yeniden denemesi ekler. Normal nonzero hata, iptal, zaman aşımı veya zaten GPU→CPU tekrarında ek tekrar yapılmaz; hatalı/boş yanıt başarı veya sınav kanıtı sayılmaz. Türkçe açıklamadan ayrı İngilizce konuşma cevabı istenir. Tüm A0–B2 müfredatı için salt okunur yapısal audit, 30 sınav formunun tamamı ve seviyelere yayılmış örnekler, normalize seçenek/cevap kusuru raporu, beş seviyede sınav sınırı/ilk giriş regresyonu eklendi. Audit bulguları ve bağımsız eğitimci değerlendirmesi henüz bekliyor; otomatik yapısal denetim semantik kalite kanıtı değil. 37.160 kayıt ve kimlikleri değiştirilmedi. Fiziksel Radeon/mikrofon açık. Bir sonraki görev yeni motor sonucu ve eğitim audit artifact'ini inceleyip doğrulanmış içerik kusurlarını kimlikleri koruyarak düzeltmek.

## RC2 eğitim denetimi bulguları ve rehberli çalışma

c1294d27 kaynak run 46804660046: 121 test Ubuntu, 119 Windows + 2 atlama. Aday run 46804660033: build, iki temiz kurulum, iki yükseltme ve Ubuntu motor kabulü başarılı. Windows Qwen normal çıkış 0, 145 karakter, 4.58s; test yazdırma sırasında cp1252 UnicodeEncodeError, Piper/Whisper bu koşuda çalıştırılamadı. Önceki iki motor kabulü 46801411100 başarılı. Yeni kabul stdout/stderr UTF-8 ve JSON ASCII logu; test kapsamı düşürülmedi. Audit artifact 15567814742: 37.160 kayıt, 939 ders, 6000 kelime, 30 sınav; 180 derste contrast/task/criteria alanı eksik, 937 no_packaged_audio eski yanlış sınıflandırma adayı. Yeni study_support yalnız eksik alanlara açıkça rehberli, puansız uygulama ve öz kontrol ekler; özgün öğretim örneklerini ve son iki sınav sorusunu değiştirmez, içerik uzmanı yazımı yerine geçmez. Ses audit'i context/dinleme TTS ile dictation sourceId referansını ayırır, fiziksel dosya kontrolü yapar. Windows Piper yoksa Model Merkezi yönlendirmesi, Linux yerel eSpeak mevcutsa fallback. Beş regresyon eklendi. Gerçek yeni rapor ve kurulu test bekleniyor. A0/A1'e özgü konu bazlı karşılaştırmaları bağımsız eğitimciyle inceleme açık; genel rehberli görevleri özgün karşılaştırma olarak sayma. Sonraki görev: yeni audit sonuçları ve Windows motor sonucu, gerçek eksik kaynak varsa gider; RC2 kabulünü değerlendir. Main RC1 korunuyor.
