# Proje kimliği ve dağıtım

| Başlık | Geliştiricinin kullanacağı bilgi |
|---|---|
| Ürün | LinguaTR 9.0 Beta. Paket içi Python sürüm kimliği `9.0.0b6.post1`. DEB sürümü `9.0~beta6.1`. Önceki çalışma Beta Preview 6 ve 8.0 RC7 içeriklerine dayanır. |
| Depo | Özel `kozahan0-coder/LinguaTR`, geliştirme dalı `main`. Devir öncesi son **uygulama** commit’i `dcee81512f673ef6fc641974d39483dc01c20d4a`, “Record native installer acceptance results and report the active Qt platform”. Devir commit’i bu kaynak ağacına belgeleri ekler. Yeni oturumda güncel dal başını oku. |
| Dağıtım | `v9.0-beta` etiketi `f1f56f4e78f7861e0b7a56753f4e3da14fb1a781`. Bu etiketteki DEB, EXE, tam kaynak ZIP’i ve SHA256SUMS 1 Aralık teslimine aittir. Etiket sonrası düzeltmeler ve bu belgeler güncel dal arşivinde bulunur. |
| Kullanıcı deneyimi | Kur, aç, seviyeni seç, ilk derse gir. Ders ve ses arşivi çevrimdışı. Kullanıcı öğretmen, tanıma ve sentez modellerini gerektiğinde indirir. Son kullanıcı için bağımsız DEB ve EXE esastır. |
| Çalışma ortamı | Ubuntu 24.04 LTS amd64 (glibc ≥ 2.39 paket bağımlılığı), Windows x64. Windows Server 2022 otomasyonu mevcut. Windows 10/11 etkileşimli masaüstü kabulü açık. ARM için paket yok. |
| Sürümler | Bulut geliştirici ortamı Python 3.12. PySide6 Essentials/Addons ve Shiboken 6.12.0, Qt Quick ve Qt Multimedia, Python ile gelen SQLite. PyInstaller 6.22.3. Linux yayımlanan pakette CPython 3.12.14, Windows'ta gömülü CPython 3.12.10 ve NSIS 3.11. |
| Motorlar | llama.cpp b6500 (CPU/Vulkan), whisper.cpp v1.8.2, Piper 2023.11.14-2. Model ve motor farklı dosyalardır. Katalog revizyonları ve özetler `linguatr/downloads.py` ile `tools/prepare_engines.py` içindedir. |

## Donanım ve disk

CPU ile başla. Model önerisi mevcut RAM ≥ 8 GiB ise Qwen 3B, altında 1.5B. Bunlar ölçülmüş asgari sistem gereksinimi değildir. AMD profilinde VRAM ≥ 6 GiB için 36, ≥ 3 GiB için 12, altında 0 GPU katmanı seçilir. Kullanılabilir RAM ≥ 6 GiB ise 4096, altında 2048 bağlam önerilir. Windows RAM kodu ve Linux DRM GPU envanteri ayrı yollardır. Fiziksel GPU hızlanması için ölçüm yok.

Qwen 1.5B yaklaşık 1,12 GB, 3B yaklaşık 2,10 GB; Whisper tiny.en yaklaşık 78 MB, Piper Lessac yaklaşık 63 MB ve yapılandırma gerektirir. İndirici yeni dosya için katalog üst sınırı + 100 MB boş alan arar. DEB 272.235.820, EXE 262.583.734 bayt indirmedir. Kurulu disk tüketimi ve asgari RAM için doğrulanmış bir alt sınır yayımlanmadı.

## Bulutta kaynak ve paket kullanımı

Depo kökünde, Linux bulut geliştirici ortamında:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-build.txt
python main.py
```

Windows kaynak oturumunda `py -3.12 -m venv .venv`, ardından `.venv\Scripts\python.exe -m pip install -r requirements.txt` ve `.venv\Scripts\python.exe main.py`. Hazır paketler bu adımları gerektirmez.

```sh
# Ubuntu 24.04 amd64, etkin Python ortamı ve dpkg-deb
python tools/build_desktop.py
dist/LinguaTR/LinguaTR --smoke-test
python tools/build_deb.py
# Linux derleyicide NSIS ve doğrulanacak dört Windows girdisiyle
python tools/build_windows_embedded.py WINDOWS_ONBELLEK YENI_CALISMA_DIZINI dist/LinguaTR_9.0_Windows_Setup.exe
# Temiz kaynak ağacından, çıktı depo dışında
python tools/source_snapshot.py --full ../LinguaTR_Tam_Kaynak.zip
```

Windows önbelleğine python.org embed-amd64 ZIP’i ile PySide6 Essentials, Addons ve shiboken6 win_amd64 wheel dosyalarını koy. Tam ad ve SHA-256 değerleri derleyicinin `INPUTS` tablosundadır. Hazır `native/` ve `audio/` depodadır. Motorları kaynaktan tekrar hazırlarken boş hedef ve ayrı önbellek kullan. Linux Whisper için CMake ve C++ derleyici gerekir. Tarihsel Inno Setup ve ilk açılışta venv kuran preview DEB, yayımlanan kurucunun yapım yolu değildir. [Derleme ayrıntısı](docs/DERLEME.md) · [Bileşen lisansları](docs/third-party/BILESENLER.md)
