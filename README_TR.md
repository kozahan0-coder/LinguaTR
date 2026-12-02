# LinguaTR 9.0 Beta

A0–B2 İngilizce kursu. Python, PySide6, Qt Quick/QML ve SQLite ile çalışan masaüstü uygulaması. Bu dağıtım, Beta Preview 6 üzerine oluşturuldu.

## Kurulum ve ilk ders

**Ubuntu 24.04 LTS, amd64.** LinguaTR_9.0_Ubuntu_amd64.deb dosyasını Ubuntu paket yükleyicisiyle aç. Terminal kullanıyorsan dosyanın olduğu klasörde `sudo apt install ./LinguaTR_9.0_Ubuntu_amd64.deb` komutu aynı işlemi yapar. Uygulamalar menüsünden **LinguaTR 9**’u aç.

**Windows x64.** LinguaTR_9.0_Windows_Setup.exe dosyasını aç ve kurulumu tamamla. Başlat menüsünde **LinguaTR 9 → LinguaTR** kısayolu oluşur. Kurucu kullanıcı hesabına yükler. Windows kurulum ve açılış doğrulamasının güncel durumu docs/PROJE_DURUMU.md dosyasındadır.

İki kurucu da Python, Qt, SQLite eğitim içeriği, yerel motorlar ve 931 ders sesini içerir. Çalıştırmak için ayrıca Python, pip, GitHub hesabı veya derleyici gerekmez. Ubuntu, eksik sistem kitaplıklarını kendi paket deposundan alabilir.

**Bugün → Hiç İngilizce bilmiyorum** ile A0 derslerine başla. Çalışma seviyeni biliyorsan seçebilir veya başlangıç taramasına girebilirsin. Her seviyenin son dersinden sonra ayrı yeterlilik bölümüne geçilir. **Kurs → Seviye sonu değerlendirmesi** üzerinden aynı bölüm elle açılır.

## Yerel öğretmen ve ses

**Profil → Model merkezi** bölümünde istediğin özelliğin modelini seç. İlk indirme internet kullanır, dosyalar doğrulandıktan sonra uygulama çevrimdışı çalıştırır. Ders arşivindeki sesler ilk açılıştan itibaren kullanılabilir.

| Seçim | İndirme | İşlev |
|---|---:|---|
| Qwen 1.5B Q4 | 1,12 GB | Daha küçük yerel öğretmen |
| Qwen 3B Q4 | 2,10 GB | Daha büyük yerel öğretmen |
| Whisper tiny.en | 78 MB | İngilizce ses kaydını metne dönüştürme |
| Piper Lessac | 63 MB | İngilizce örnek ve diyalog seslendirme |

Bir ders açıkken **Bu dersi öğretmene sor** düğmesi o dersin anlatımını ve örneğini taşır. Öğretmen ekranında kurs notu ile model yanıtı ayrı gösterilir. Model çıktıları özellikle dilbilgisi açıklaması ve serbest üretim puanlamasında hata içerebilir.

AMD ekran kartı ve VRAM bilgisi algılanırsa **Model merkezi → Gelişmiş motor ve performans ayarları → AMD Vulkan profilini uygula** seçeneği açılır. Varsayılan çalışma CPU’dur. Seçilen profilde motor hata döndürürse aynı talep bir kez CPU ile yeniden çalıştırılır. Fiziksel AMD kartında ölçülmüş hız verisi henüz yoktur.

## Veri ve proje belgeleri

İlerleme, ders taslakları, tekrarlar ve sınav kayıtları kullanıcıya ait SQLite veritabanında tutulur. Önceki Alpha/Beta uygulama kimliği korunur. **Profil** üzerinden yedek alınabilir. Ders sesleri için önceki bir özel konum ayarlandıysa ve klasör taşındıysa Profil üzerinden güncellenebilir.

- docs/PROJE_DURUMU.md geliştirme ve test sonuçlarını içerir.
- docs/EGITIM.md sınav ölçütlerini açıklar.
- docs/DERLEME.md bulut derlemesini yeniden üretmek isteyen geliştiriciler içindir.
- docs/third-party ve docs/history bileşen bildirimlerini ve Preview 6 geçmişini içerir.
