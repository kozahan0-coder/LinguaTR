# Derleyici için

Tam kaynak ZIP’i iki platformun native motorlarını, QML, Python, SQLite ve audio klasörlerini içerir. Model ağırlıkları katalogdan edinilir. Uç kullanıcı yalnızca platform kurucusuna ihtiyaç duyar. Geliştirme için bir Git uzak deposu gerekmez.

## Linux

64 bit Linux, Python 3.12, dpkg-deb ve glibc 2.39 ile uyumlu bir derleme ortamı kullanılır. Python 3.12 ile bir sanal ortamda aşağıdaki işlemler yürütülür.

```sh
python -m pip install -r requirements-build.txt
python -m unittest discover -s tests -v
python tools/smoke_qt.py
python tools/test_desktop_flow.py
python tools/verify_audio.py audio
python tools/build_desktop.py
dist/LinguaTR/LinguaTR --smoke-test
python tools/build_deb.py
```

UNIX izinlerini koruyan bir ZIP açıcı kullan. Motorları yeniden üretmek için temiz bir kaynak ağacında native/linux-x64 dizini henüz yokken `python tools/prepare_engines.py linux-x64 CACHE` çalıştırılır. Kaynak paketindeki hazır motorlar kullanılıyorsa bu adım gerekmez. Whisper derlemesi CMake ve C++ derleyicisi ister. Kullanıcıya verilen DEB bu işlemleri kurulum sırasında yapmaz.

## Windows kurucusunu Linux'ta oluşturma

CPython 3.12.10'un python.org tarafından yayımlanan embed-amd64 ZIP’i ile Windows x64 için PySide6_Essentials, PySide6_Addons ve shiboken6 6.12.0 wheel dosyaları alınır. tools/build_windows_embedded.py her girdinin SHA-256 değerini kontrol eder. NSIS 3.11 ile aşağıdaki işlem boş bir çalışma klasöründe kurucuyu üretir.

```sh
python tools/build_windows_embedded.py WINDOWS_ONBELLEK BOS_CALISMA_KLASORU dist/LinguaTR_9.0_Windows_Setup.exe
```

Windows PE dosyaları resmi CPython ve Qt dağıtımlarından gelir. Sihirbaz, kaldırıcı ve Başlat kısayolu packaging/windows.nsi içinde tanımlıdır. Motorları yeniden hazırlamak için temiz ağaçta `python tools/prepare_engines.py windows-x64 CACHE` kullanılır. Eski kaynak-önizleme DEB başlatıcısı ve Inno Setup betiği tarihsel/alternatif yollardır. Teslim edilen Windows EXE, NSIS çıktısıdır.

## Kaynak kaydı ve kabul testi

`python tools/source_snapshot.py --full ../LinguaTR_9.0_Tam_Kaynak.zip` iki platformun motorları ve ses arşiviyle kaynak paketi oluşturur. Varsayılan biçim hafif bir kaynak kontrol noktasıdır. Genişletilmiş masaüstü testi için `python tools/test_desktop_flow.py --models MODEL_KLASORU` kullanılabilir. Bu klasörde katalogdaki 1.5B GGUF, tiny.en BIN, Lessac ONNX ve JSON dosyaları gerekir. `--live-speech-downloads` Whisper ve Piper indirme yolunu da sınar. Testler geçici öğrenci verisi kullanır.

## RC1 aday CI

Actions → **RC adayini uret ve sina** → Run workflow (main). Akış değişikliği main’e push edilince de başlar. İşlem tek SHA’dan DEB, EXE, tam kaynak ZIP, SOURCE_SHA ve SHA256SUMS üretir. Aday `candidate-<SHA>` adlı, 30 gün saklanan Actions artifact’idir; Releases’a yükleme yoktur. Kabul işleri aynı artifact’i indirir, bütün dosyaları ve kaynak SHA’sını doğrular, kurulu Qt smoke ve kaldırmayı çalıştırır. Başarı için build ve iki kabul işi birlikte geçmeli. Mevcut etiketi manuel test etmek için **Kurulum paketlerini sına** akışını kullan.

RC1 aday akışı iki temiz kurulum işine ek olarak iki yerinde yükseltme işi çalıştırır. Önce yayımlanmış beta kurucusunun sabit hash'i doğrulanır; normal pencere ile gerçek anonim profil oluşturulur, beta Student kodu kayıtları ekler. Aday aynı kurulum konumuna kurulur (Linux dpkg ile aynı sürümün yeniden kurulumu), normal pencere ve yedek geri yükleme sınanır; kaldırmadan sonra profil satırları tekrar karşılaştırılır. Testler yalnız disposable Actions runner içindir.

RC2 motor matrisi yalnız disposable Actions runner üzerinde çalışır. Model ağırlıkları canlı ve sabit hash ile edinilir; kaynak/kurucu ZIP'ine eklenmez. Türkçe ve boşluklu profil, iki ayrı uygulama süreci, gerçek CPU Qwen/Piper/Whisper ve işletim sistemi ağ izolasyonu sınanır. Fiziksel aygıt testi değildir.
