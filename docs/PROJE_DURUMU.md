# LinguaTR 9.0 Beta · Proje durumu

1 Aralık 2026. Temel sürüm LinguaTR 9.0 Beta Preview 6. Teslim edilen DEB ve EXE, uygulamanın çalıştırılabilir dağıtımlarıdır. İki pakette de Python, PySide6/Qt, 931 ders kaydı ve üç yerel motor bulunur. Model ağırlıkları isteğe bağlıdır.

## GitHub doğrulaması · 2 Aralık 2026

Geliştirme ve testler özel `kozahan0-coder/LinguaTR` deposunun `main` dalında sürüyor. Tam kaynak aktarımında Git ağaç özeti, dosya içerikleri ve yürütülebilir dosya izinleriyle birlikte buluttaki kaynakla eşleşti. Önceki paketlerin SHA-256 değerleri aşağıdaki tabloda yer alıyor. [Beta dağıtımı ve özgün kaynak arşivi](https://github.com/kozahan0-coder/LinguaTR/releases/tag/v9.0-beta).

| Kaynak testi | Sonuç |
|---|---|
| Ubuntu 24.04 x64 | 76/76 birim ve veri testi geçti. 931/931 MP3 doğrulandı. Gerçek Qt/QML uygulaması yazılımsal çizimle açıldı ve gezinme testi geçti. |
| Windows Server 2022 x64 | 74/76 test geçti. POSIX başlatıcısı ve ayrı eSpeak yürütülebiliri için iki test atlandı. 931/931 MP3 doğrulandı. Kurulum paketinden bağımsız olarak kaynak kodundan Qt/QML açılış ve gezinme testi geçti. |
| Ayrı Linux bulut oturumu | Gerçek Qt Quick penceresi 1150 × 780 çizildi. Fareyle ilk ders açıldı. A0, A1, A2, B1 ve B2 için birer sınavda okuma, MP3 çözme, dinleme ve üretim ekranları çalıştı. Konuşma yanıtı verilmediğinde hiçbir seviye yeterli sayılmadı. |

İlk Windows koşusunda kısa ve uzun geçici dosya yollarını karşılaştıran testler ve kapanmamış test veritabanları hata verdi. Motor arşivinde dosya adı doğrulamasını platformun ayraç dönüşümünden önce yapacak şekilde düzelttik. Geçici SQLite bağlantıları test sonunda kapanıyor ve yol testleri aynı dosyanın çözülmüş yolunu kullanıyor. Bu değişiklikler `main` dalında. `v9.0-beta` etiketindeki kurucular 1 Aralık teslimindeki dosyaları koruyor. [İki platformun kaynak testleri](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46792675529).

### Yayımlanan kuruculardan yapılan testler

GitHub Releases üzerinden indirilen DEB ve EXE dosyalarının SHA-256 değerleri 1 Aralık teslimindeki değerlerle eşleşti. Her iki kurucu da kendi işletim sisteminde sınandı.

| Paket | Doğrulanan işlem |
|---|---|
| Ubuntu 24.04 amd64 DEB | APT kurdu. Masaüstü giriş dosyası bulundu. Kurulu uygulama Xvfb üzerinde X11/xcb ile Qt/QML gezinme testini tamamladı. APT kaldırdıktan sonra uygulama çalıştırılabilir dosyasının silindiği doğrulandı. |
| Windows x64 EXE | Windows Server 2022 üzerinde NSIS sessiz kurulumu tamamlandı. Başlat kısayolunun hedefi ve argümanı denetlendi. Paketin içindeki Python ve Qt, Windows pencere arka ucuyla uygulamanın gezinme testini tamamladı. Kaldırıcı çalıştı. Program, kısayol ve kaldırma kaydının silindiği doğrulandı. |

Kurulum sihirbazı elle tıklanmadı. Windows 10/11 kullanıcı masaüstü, fiziksel mikrofon ve Radeon donanım performansı ayrıca sınanmayı bekliyor. Bu paketler önceki teslimin açılış mesajında her platformda “offscreen” yazar. Kurulum iş akışı platformu açıkça seçer. Güncel kaynak, kullanılan Qt platformunun adını sonuçta gösterir. [İndirilen kurucuların kurulum ve kaldırma kayıtları](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46792978915/attempts/2).

## 1 Aralık teslim ve test durumu

| Alan | Test ve gözlem |
|---|---|
| Ubuntu amd64 | Ubuntu 24.04.5 LTS kullanıcı alanında DEB ile kurulum tamamlandı. Paket, Python geliştirme aracı kurmadan çalıştı. Gerçek Qt arayüzü yazılımsal çizimle hem offscreen hem sanal X11/xcb üzerinden açıldı. Deneme ortamı bulut çekirdeğini paylaşıyordu. |
| Öğrenme arayüzü | 1150 × 780 Qt Quick penceresinde fare olayıyla ilk ders açıldı. Ders tamamlama, dokuz kategori, öğretmene ders taşıma ve ana sayfalar sınandı. Her seviyeden bir formda okuma, MP3 sonuna kadar çözme, dinleme, yazma/konuşma ekranı ve SQLite sonuç kaydı yürütüldü. Test cevap anahtarı kullandı. Eksik konuşma kanıtına geçiş verilmedi. |
| Müfredat | SQLite dosyası giriş ZIP’indekiyle bayt düzeyinde aynı. 37.160 içerik kaydı, 939 ders, 6.000 kelime kartı, 3.000 kullanım modeli, 7.000 eski ve 7.085 pedagojik soru kaydı mevcut. Kategoriler aynı materyalden türetilen alıştırmalar içerebilir. 931 benzersiz MP3’ün SHA-256 değeri doğrulandı. |
| Birim ve veri testleri | 76 test keşfedildi. 75 geçti. Sistemde ayrı eSpeak yürütülebiliri bulunmadığı için onun gerçek ses üretim testi atlandı. Piper ve Whisper ayrıca gerçek motorlarla sınandı. |
| Model yönetimi | Whisper tiny.en ve Piper Lessac dosyaları uygulama içinden ağdan indirildi, özetleri doğrulandı ve otomatik seçildi. Piper modelinin ve JSON yapılandırmasının birlikte kurulması, hata ve tekrar deneme kontrol edildi. Qwen 1.5B model merkezinde doğrulanıp seçildi. Qwen 3B katalog indiricisiyle alındı ve CPU üzerinde çalıştırıldı. Windows ağ indirmesi çalıştırılmadı. |
| Yerel AI | Qt üzerinden Qwen 1.5B gerçek yanıt üretti. Qwen 3B ile ders anlatımı çalıştırıldı. Denemede küçük modeller yanlış gerekçe veya istenmeyen dil üretebildi. İlgili dersin özgün Türkçe kuralı ve örneği öğretmen ekranında ayrıca gösteriliyor. Bir gerçek yazma yanıtı için dört alıntılı ölçüt ayrıştırıldı. Modelin eğitsel doğruluğu bağımsız değerlendiriciyle ölçülmedi. |
| Konuşma ve ses | Gerçek Piper İngilizce WAV üretti. Gerçek Whisper “I will meet you at the train station at 9.” transkriptini verdi. Ubuntu kurulumundan her üç motor da çalıştırıldı. Girdi sentezlenmiş konuşmaydı. Fiziksel mikrofon, hoparlör ve insan telaffuzu denenmedi. |
| Windows x64 | NSIS EXE üretildi. Arşiv açıldı, çıkarılan 3.376 dosyanın her biri hazırlanan Windows dağıtımıyla bayt düzeyinde eşleşti. 64 bit CPython, Qt, motorlar, SQLite ve 931 MP3 doğrulandı. Windows işletim sisteminde kurulum, Başlat kısayolu, açılış ve kaldırma denenmedi. Kurucu imzasızdır. |
| AMD | Linux DRM üzerinden AMD ve VRAM algılama, bellek miktarına göre ayarlanabilen Vulkan profili ve GPU işlemi başarısız olunca bir defalık CPU tekrarı eklendi. Profil seçimi yazılım testinden geçti. Fiziksel Radeon üzerinde hız, VRAM tüketimi ve sürücü uyumu ölçülmedi. |

## Kapatılan kusurlar

- Qt ilk açılışında PipeWire yapılandırması bulunmayan Linux ortamındaki çökme için PulseAudio seçimi eklendi. Kullanıcının ses arka ucu tercihi önceliklidir.
- Geri yükleme penceresindeki QML boyutlandırma döngüsü ve rol çalışmasındaki tanımsız mantıksal değerler düzeltildi.
- Günlük plan her ders ve kart için ayrı SQLite sorgusu yürütmek yerine sonuçları toplu alıyor. Tekrar tarihi gelmeyen kartlar ayrılıyor. Tüm dersleri tamamlanan seviyede yeni sınav formu öneriliyor.
- Beş seviyenin her biri için ayrı hazırlık örneği, üretim görevi ve öz kontrol eklendi. Son ders tamamlandığında yeterlilik formları açılıyor. Her formun sonucunda okuma ve dinleme puanları ile yazma ve konuşma kanıtı ayrı görünüyor.
- Yerel motor yolu, harici bir kurulum gerektirmeden dağıtım içinden bulunuyor. Uygulama ilk model indirmesinden sonra ağ bağlantısı gerektirmeden çıkarım yapıyor. Model yanıtında UTF-8 karakterlerin parça sınırında bozulması ve CLI bitiş işaretinin yapılandırılmış yanıtı geçersiz kılması düzeltildi.
- Ubuntu kurulumunda gerçek motor denemesiyle bulunan libcurl4t64 bağımlılığı DEB paketine eklendi.

## Paket kimlikleri

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| LinguaTR_9.0_Ubuntu_amd64.deb | 272235820 | 257f14e89cd07f697ce78102b1f15d3836a7abfd7e41b7294e2b2baf2321982e |
| LinguaTR_9.0_Windows_Setup.exe | 262583734 | 30e809642a55ebbc5e77a5d703239a6a7d08751dbc91c74ff5644ac43e452e7e |
| content/curriculum.sqlite3 | — | b56bbf4e0d9f276e4a788f0fdd5f7be30120d872a4cef208949b81e7d09ba5f9 |

docs/test-logs altında test çıktıları, docs/DERLEME.md içinde yeniden üretim adımları yer alır. Ubuntu testinde gerçek ses aygıtı ve donanım video hızlandırması bulunmadığı için Qt bu bileşenler hakkında uyarı verdi. İlk iki kaynak kontrol noktası eğitim/Qt ve yerel motor çalışmalarını kaydeder. Tam kaynak ZIP’i güncel kodu, iki platformun motorlarını, sesleri ve proje belgelerini birlikte içerir.
