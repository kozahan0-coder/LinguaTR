# Özellik matrisi · 2 Aralık 2026

Durum satırdaki kapsam içindir. Ayrıntılı ortam ve kanıtlar [TEST_REPORT.md](TEST_REPORT.md), açık işlerin etkisi [KNOWN_ISSUES.md](KNOWN_ISSUES.md) içindedir.

| Özellik / kapsam | Durum | Kanıt veya eksik halka |
|---|---|---|
| Kaynaktan gerçek Qt masaüstü, giriş ve gezinme | Tamamlandı ve doğrulandı | Ubuntu ve Windows CI, QML bağlama ve ders tamamlama kontrolleri. |
| A0–B2 müfredatı ve özgün ders sesleri | Tamamlandı ve doğrulandı | 37.160 kayıt, 939 ders, 931/931 SHA-256. Beş seviyede altışar sınav formu. |
| Yerleştirme, günlük plan, aralıklı tekrar, taslak ve hata defteri | Tamamlandı ve doğrulandı | Veri ve akış testleri; kullanıcı öğrenme kazanımı ayrıca ölçülmedi. |
| Beceri bazlı seviye sonu ve eksik kanıtta geçişi önleme | Tamamlandı ve doğrulandı | İlk denemeye dayalı kural testleri; her seviyede bir form Qt üzerinden. |
| Rol çalışması ve soru üretimi | Tamamlandı ve doğrulandı | 151 rol diyaloğu için iki taraf; cevap anahtarlı veri testi. |
| RC7 ilerleme aktarımı, SQLite yedeği ve geri yükleme | Tamamlandı ve doğrulandı | Test verisiyle aktarım, yinelenme, geri alma, hatalı şema ve puan. |
| Tek örnek kilidi ve geri yükleme onay penceresinin kullanıcı etkileşimi | Tamamlandı ancak doğrulanmadı | QLockFile ve QML akışı var. İki gerçek uygulama örneği ve geri yükleme diyaloğu için uçtan uca kabul kaydı yok. |
| Linux yerel AI, Whisper, Piper ve katalog | Tamamlandı ve doğrulandı | 1.5B Qt cevabı, 3B CPU örneği, gerçek Piper → Whisper, canlı ses modelleri indirimi. |
| Windows’ta paketlenmiş motorlarla uçtan uca çıkarım ve ağdan model edinimi | Tamamlandı ancak doğrulanmadı | Motorlar ve ortak çağrı kodu mevcut. Kurucunun Qt testi çıkarımı başlatmaz. |
| Kişisel kayıt, dönüştürme ve transkript | Kısmen tamamlandı | PCM ve sentezlenmiş örnek geçti. Fiziksel mikrofon, sürücü izinleri, insan sesi doğruluğu açık. |
| AI yazma/konuşma önerisi ve pedagojik kalite | Kısmen tamamlandı | Alıntı ve dört ölçüt ayrıştırılıyor. Küçük model örneğinde dil ve gerekçe hataları var. Dış değerlendirici kalibrasyonu eksik. |
| Ubuntu AMD profili ve CPU geri dönüşü | Kısmen tamamlandı | Profil eşikleri yazılım testinde. Fiziksel Radeon’da hızlanma ve sürücü uyumu ölçülmedi. |
| Windows GPU envanteri | Uygulandı; yeni kabul bekliyor | DXGI 1.1, dedicated VRAM, software/remote filtre. |
| Kesilmiş model indirmesini kaldığı bayttan sürdürme | Henüz geliştirilmedi | Yeniden deneme mevcut dosyayı doğrular veya baştan indirir. |
| Büyük eski JSON/SQLite dosyasında okuma öncesi boyut koruması | Tamamlandı ve doğrulandı | 13 yeni test iki OS üzerinde geçti; JSON sınırlı okuma, SQLite uzunluk ve mantıksal sayfa sınırı, tek işlemde aktarım. |
| Yayımlanan bağımsız DEB ve EXE | Tamamlandı ve doğrulandı | Hash, kurulum, kurulu Qt ve kaldırma gerçek hedef işletim sistemlerinde geçti. Windows testi Server 2022. |
| Güncel kaynaktan iki kurucuyu birlikte üreten CI | Önceki iki adayda doğrulandı | 46797241716 ve 46798115889; kurulu Qt, profil ve kaldırma geçti. |
| Final kabulü | Kısmen tamamlandı | Windows kullanıcı masaüstü, saha donanımı, öğretim kalitesi ve güncel commit’ten kurucu üretimi açık. |

293ac6f adayında eski kaynak profili kurulu uygulamada başarıyla sınandı. Yeni gerçek kurucu yükseltme matrisi kabul bekliyor; kayıtlar beta Student koduyla hazırlanıyor, UI etkileşimiyle üretilmiyor.

RC2 ayrı dal: kurulu Qt/Controller ile canlı üç model edinimi ve yerel CPU/ses zinciri, ağsız ikinci açılış ve indirme iptalinin aktivasyon yarışına karşı koruma eklendi. Gerçek koşu bekliyor; RC1 main yükseltme kabulü bağımsız olarak açık.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1

## RC2 son donanım kabulü, motor dayanıklılığı ve eğitim denetimi

592befacc run 46802319561: Ubuntu 114/114, Windows 112 geçti / 2 atlandı. Aday run 46802319594: build, iki temiz kurulum, iki gerçek beta yükseltmesi ve Ubuntu canlı/ağsız motor zinciri geçti (Qwen 3.90/4.00s). Windows modeli ve hash'leri yükledi, llama üretim zamanları var ancak uygulama sonucu reddetti; önceki Unicode adayının iki motor işi 46801411100 başarılıydı. Son başarısızlığın kesin nedeni (boş stdout veya süreç çıkışı) önceki logda ayırt edilemiyor. Yeni kod çıkış kodu, normal exit, timeout, çıktı karakter sayısı, girişim geçmişi ve sınırlı tek CPU yeniden denemesi ekler. Normal nonzero hata, iptal, zaman aşımı veya zaten GPU→CPU tekrarında ek tekrar yapılmaz; hatalı/boş yanıt başarı veya sınav kanıtı sayılmaz. Türkçe açıklamadan ayrı İngilizce konuşma cevabı istenir. Tüm A0–B2 müfredatı için salt okunur yapısal audit, 30 sınav formunun tamamı ve seviyelere yayılmış örnekler, normalize seçenek/cevap kusuru raporu, beş seviyede sınav sınırı/ilk giriş regresyonu eklendi. Audit bulguları ve bağımsız eğitimci değerlendirmesi henüz bekliyor; otomatik yapısal denetim semantik kalite kanıtı değil. 37.160 kayıt ve kimlikleri değiştirilmedi. Fiziksel Radeon/mikrofon açık. Bir sonraki görev yeni motor sonucu ve eğitim audit artifact'ini inceleyip doğrulanmış içerik kusurlarını kimlikleri koruyarak düzeltmek.
