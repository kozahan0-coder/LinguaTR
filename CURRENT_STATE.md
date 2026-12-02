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
| Windows GPU envanteri | Henüz geliştirilmedi | GPU sorgusu Linux DRM dizinine dayanıyor. Windows RAM sorgusu ayrı uygulanmış. |
| Kesilmiş model indirmesini kaldığı bayttan sürdürme | Henüz geliştirilmedi | Yeniden deneme mevcut dosyayı doğrular veya baştan indirir. |
| Büyük eski JSON/SQLite dosyasında okuma öncesi boyut koruması | Tamamlandı ve doğrulandı | 13 yeni test iki OS üzerinde geçti; JSON sınırlı okuma, SQLite uzunluk ve mantıksal sayfa sınırı, tek işlemde aktarım. |
| Yayımlanan bağımsız DEB ve EXE | Tamamlandı ve doğrulandı | Hash, kurulum, kurulu Qt ve kaldırma gerçek hedef işletim sistemlerinde geçti. Windows testi Server 2022. |
| Güncel kaynaktan iki kurucuyu birlikte üreten CI | Önceki iki adayda doğrulandı | 46797241716 ve 46798115889; kurulu Qt, profil ve kaldırma geçti. |
| Final kabulü | Kısmen tamamlandı | Windows kullanıcı masaüstü, saha donanımı, öğretim kalitesi ve güncel commit’ten kurucu üretimi açık. |

293ac6f adayında eski kaynak profili kurulu uygulamada başarıyla sınandı. Yeni gerçek kurucu yükseltme matrisi kabul bekliyor; kayıtlar beta Student koduyla hazırlanıyor, UI etkileşimiyle üretilmiyor.

RC2 ayrı dal: kurulu Qt/Controller ile canlı üç model edinimi ve yerel CPU/ses zinciri, ağsız ikinci açılış ve indirme iptalinin aktivasyon yarışına karşı koruma eklendi. Gerçek koşu bekliyor; RC1 main yükseltme kabulü bağımsız olarak açık.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.
