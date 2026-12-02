# 9.0 Beta’dan kararlı sürüme

Bunlar önerilen geliştirme ve kabul aşamalarıdır. RC1 ve RC2 çalışmaları aynı aday dalda yürüyebilir; her düzeltme için ayrı kurucu yayımlanması gerekmez. P0 dağıtımı veya güvenilirliği engeller, P1 temel kullanıcı deneyimini etkiler, P2 ölçümle önceliklendirilir.

## 9.0 RC1 · Aynı kaynaktan güvenilir kurucu ve veri sürekliliği

**Durum (2 Aralık):** İlk iki satır 84e79cd adayında [kanıtlandı](https://github.com/kozahan0-coder/LinguaTR/actions/runs/46797241716). İlerleme ve girdi sınırları 293ac6f adayında doğrulandı (46798115889). Yeni yerinde beta→aday kurucu yükseltmesi, normal Qt profil açılışı ve kaldırma sonrası veri kabulü bekleniyor. Anonim kayıtlar eski Student koduyla hazırlanır; UI tıklamasıyla üretilmiş değildir.

**Amaç ve öncelik.** P0. Bir Git commit’i, iki bağımsız kurucu, bir tam kaynak arşivi ve tekrarlanabilir kabul kaydı elde et. Adayı kullanıcıya ulaştırmadan önce eski öğrencinin ilerlemesini koruduğunu göster.

| İş | Dosyalar ve uygulama | Test ve kabul |
|---|---|---|
| İlk görev: aday üretimi | Yeni `.github/workflows/build-candidate.yml`; mevcut `tools/build_desktop.py`, `build_deb.py`, `build_windows_embedded.py`, `packaging/windows.nsi`. Elle başlatılan işte tek Git SHA checkout et. Ubuntu 24.04 üzerinde DEB; doğrulanmış Windows embed/wheel önbelleği ve NSIS ile EXE üret. `source_snapshot.py --full` çıktısını repo dışına yaz. | İki paketi, kaynak ZIP’ini, SHA256SUMS’u ve kaynak SHA’sını aynı çalışmanın aday varlıkları olarak sakla. Her çıktının varlığı, özetleri ve kaynak commit’i eşleşsin. Başarısız iş otomatik yayın yapmasın. |
| Adayı kurarak test | `.github/workflows/kurucular.yml` içindeki kurulum adımlarını etiketli dağıtım ve CI adayı için ortak kullan; akış hem Releases hem aynı-run artifact destekler. `desktop.yml` hızlı kaynak testini sürdürsün. | Kurucu işine bağımlı Ubuntu/Windows işleri aynı çalışma çıktısını indirsin; DEB/EXE kur, Qt gezinmesi yap, kısayol/giriş ve kaldırmayı doğrula. Yüklü geliştirici Python’una başvurmadan paket içinden çalıştır. |
| İlerleme ve girdi sınırları | `linguatr/engine.py`, `migration.py`, `backup.py`, ilgili tests. RC7 için boyutu bellek tahsisinden önce sınırla; eski snapshot ve bugünkü DB için küçük anonim fixture kullan. Şema kontrolü ve geri alma yedeğini koru. | Eski sürümde ders, tekrar ve taslak oluştur → yeni paketle aynı profile aç → değerleri karşılaştır → yedekle ve geri yükle. Hatalı/aşırı büyük dosyada mevcut öğrenci verisi değişmesin. |

**Bağımlılıklar ve riskler.** GitHub Actions, Linux Qt sistem kitaplıkları, dpkg-deb, NSIS, resmi dört Windows girdisi. Runner disk alanı, PyInstaller’ın Qt eklenti seçimi, paket adlarının CI ile uyuşması ve Windows geçici dosya kilitleri. Build cache’i giriş hash’leriyle doğrula. Var olan beta etiketini test adayı olarak yeniden kullanma.

**Çıkış.** Aynı aday için iki kurulum işi ve kaynak testleri yeşil; eski ilerlemenin korunduğu kayıt var; her atlama gerekçeli. Tam kaynak ZIP’i temiz bir klasörde açılıp preflight ve smoke geçirir.

## 9.0 RC2 · Öğretmen, ses, donanım ve pedagojik kabul

**Paralel hazırlık:** rc2-motor-acceptance dalında kurulu motor kabul matrisi kodlandı. RC1 main yükseltme koşusu bitmeden birleştirme yapılmaz. Gerçek RC2 sonuçları bekliyor.

**Amaç ve öncelik.** P1. RC1’den gelen kurulu uygulama üzerinde model ediniminden eğitim sonucuna bütün yolu kapat. Bulutta yapılamayan fiziksel gözlemleri ayrı bir saha kaydı olarak tut.

| İş | Dosyalar ve uygulama | Test ve kabul |
|---|---|---|
| Yerel motor zinciri | `downloads.py`, `speech.py`, `recording.py`, `controller.py`, `tools/test_desktop_flow.py`. Windows’ta kurulu motorların DLL yollarını ve Türkçe/boşluklu kullanıcı yollarını kontrol et. Hata varsa gerçek komutun stderr ve dönüş kodunu kişisel veri içermeden kaydet. | Temiz profil → model merkezi → doğrulanmış Whisper/Piper/Qwen → gerçek öğretmen cevabı ve Piper→Whisper cümlesi → ağsız ikinci açılış. İptal, düşük disk, yanlış hash ve yeniden denemede bozuk model etkinleşmemeli. |
| AMD, ses aygıtı, gecikme | `hardware.py`, `controller.py`, `qml/Main.qml`. Windows GPU envanterini platforma uygun yöntemle ekle; aynı model ve istemde CPU ve Vulkan profillerini kıyasla. | Ubuntu/Radeon cihaz ve sürücü adı, VRAM, ilk yanıt süresi ve başarısız GPU sonrası tek CPU denemesi kaydedilsin. Mikrofon izni reddi, aygıt yok/var, kullanıcı sesi ve yeniden dinleme sonuçları ayrı yazılsın. Fiziksel cihaz yoksa ilgili kabul açık kalsın. |
| Müfredat ve değerlendirme | `content/level_guides.json`, `learning.py`, `practice.py`, `ai_assessment.py`, `tutor.py`, `docs/EGITIM.md`. Önce mevcut altı form/düzey için örneklem çıkar. Öğretmen, Türkçe açıklamayı, İngilizce örneği, doğru cevabın tekliğini ve üretim görevini bağımsız incelesin. Hata varsa kimlikleri koruyan veri değişikliği ve regresyon testi ekle. | Beş düzeyin her birinde okuma/dinleme/yazma/konuşma ve en az bir sınırda geçiş ile kalış örneği; eksik kanıt/tekrar/değişen transkript eski kuralları korur. Eğitimci uyuşmazlıkları ve AI dil hataları kaydedilip kritik yanlışlar giderilir. |

**Bağımlılıklar ve riskler.** RC1 paketleri, sabit modeller, disk/ağ bütçesi, gönüllü insan sesi, eğitimci ve Radeon donanımına erişim. Sentezlenmiş ses, CPU ölçümü veya cevap anahtarı saha kabulünün yerini tutmaz. Gerçek öğrenci sesi ve kimliği depoya konulmaz.

**Çıkış.** İki platformda gerçek motor zinciri için tekrar edilebilir sonuç, her düzey için pedagojik inceleme, cihaz matrisi ve açık istisnalar raporlanır. Kabul görmeyen donanım veya pedagojik vaat final tanıtımından çıkarılır ya da giderilir.

## 9.0 Final · Temiz kurulum, yayımlama ve geri dönüş

**Amaç ve öncelik.** P0 sürüm geçidi. Kabul edilmiş tek SHA’yı yayımla. RC2’den sonra değişiklik yapıldıysa aday paketleri güncel SHA’dan tekrar üret.

- **Dosyalar ve uygulama.** `requirements*.txt`, `linguatr/__init__.py`, paket meta verileri, `packaging/windows.nsi`, `docs/third-party/`, README_TR ve test belgeleri. Sürüm etiketi, uygulamada görünen sürüm ve kurucu sürümünü eşleştir. Bileşen/lisans listesi ve taramanın tarihini kaydet. İmzalama imkânı varsa anahtarı depoya koymadan imzala; durumunu açıkça yayımla.
- **Bağımlılıklar.** RC1 ve RC2 kabul kanıtları, temiz Ubuntu 24.04 ve Windows masaüstü ortamı, test edilmiş yükseltme/geri alma yolu, dağıtım yetkisi.
- **Riskler.** Son paketle test edilen adayın farklı olması, kaldırmada profil kaybı, bağımlılığın değişmesi veya eski sürümün üzerine yazılması.
- **Test senaryoları.** Temiz kurulum ve ilk A0 dersi, eski öğrenci ile yükseltme, çevrimdışı yeniden açılış, kurulu uygulamadan örnek sınav ve motor, kaldırma ve yedekten geri yükleme. Dokümante edilen indirilebilir dosyaları testte gerçekten kullan.
- **Kabul.** Açık P0 yok; P1 için düzeltilmiş sonuç veya kullanıcıyla kararlaştırılmış kapsam var. Manifestteki DEB, EXE, kaynak ZIP’i ve özetler release varlıklarıyla eşleşiyor. TEST_REPORT, KNOWN_ISSUES, CHANGELOG güncel; önceki beta geri dönüş için erişilebilir.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1

## RC2 son donanım kabulü, motor dayanıklılığı ve eğitim denetimi

592befacc run 46802319561: Ubuntu 114/114, Windows 112 geçti / 2 atlandı. Aday run 46802319594: build, iki temiz kurulum, iki gerçek beta yükseltmesi ve Ubuntu canlı/ağsız motor zinciri geçti (Qwen 3.90/4.00s). Windows modeli ve hash'leri yükledi, llama üretim zamanları var ancak uygulama sonucu reddetti; önceki Unicode adayının iki motor işi 46801411100 başarılıydı. Son başarısızlığın kesin nedeni (boş stdout veya süreç çıkışı) önceki logda ayırt edilemiyor. Yeni kod çıkış kodu, normal exit, timeout, çıktı karakter sayısı, girişim geçmişi ve sınırlı tek CPU yeniden denemesi ekler. Normal nonzero hata, iptal, zaman aşımı veya zaten GPU→CPU tekrarında ek tekrar yapılmaz; hatalı/boş yanıt başarı veya sınav kanıtı sayılmaz. Türkçe açıklamadan ayrı İngilizce konuşma cevabı istenir. Tüm A0–B2 müfredatı için salt okunur yapısal audit, 30 sınav formunun tamamı ve seviyelere yayılmış örnekler, normalize seçenek/cevap kusuru raporu, beş seviyede sınav sınırı/ilk giriş regresyonu eklendi. Audit bulguları ve bağımsız eğitimci değerlendirmesi henüz bekliyor; otomatik yapısal denetim semantik kalite kanıtı değil. 37.160 kayıt ve kimlikleri değiştirilmedi. Fiziksel Radeon/mikrofon açık. Bir sonraki görev yeni motor sonucu ve eğitim audit artifact'ini inceleyip doğrulanmış içerik kusurlarını kimlikleri koruyarak düzeltmek.
