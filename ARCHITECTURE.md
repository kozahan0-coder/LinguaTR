# Mimari ve kaynak haritası

## Bir dersin izlediği yol

`main.py` → QApplication → QStandardPaths + QLockFile → `Content` ve `Student` → `Controller` → QQmlApplicationEngine. QML bağlamında `backend` adıyla açılan denetleyici, Qt slotları ve durum değişim sinyaliyle arayüzü besler. Ders seçimi `nextLesson/open`, yanıtlar `startQuiz/answer/finish` yolundan gider. `Quiz` sonucu ve `Student.attempt` kaydı SQLite’a gider. Yeni özellik eklerken saf karar mantığını ilgili Python modülünde, Qt olayları ve gezinmeyi denetleyicide tut.

| Yol | Görev ve kritik temas noktası |
|---|---|
| `main.py`, `qml/Main.qml` | Uygulama ömrü, tek örnek kilidi, Qt bağlama hatalarını da yakalayan smoke akışı; QML penceresi, ekranlar, medya kontrolleri ve diyaloglar. |
| `linguatr/engine.py` | `Content.list/get/audio_file` sayfalanmış salt okunur sorgular; `Student` ilerleme, tekrar, taslak, yedek; `Quiz` cevap karşılaştırma ve sonuç. |
| `controller.py` (linguatr içinde) | `Controller` ders/sınav durumu, Qt Multimedia oynatma ve kayıt, QProcess, model indirme/iptal, `shutdown`. UI değişikliğinde slot imzaları ve `ui` sözlüğünü QML ile birlikte incele. |
| `learning.py`, `practice.py`, `roleplay.py` | Placement, günlük plan, soru üretme, dinleme önkoşulu, RoleSession, record_exam, assessment_status ve exam_feedback. |
| `ai_assessment.py`, `memory.py` | fingerprint/save_result yanıtı denemeye bağlar; study_ready ayrı çalışma önerisi üretir. ErrorMemory öğrencinin onayladığı hataları ve tekrar zamanını tutar. |
| `tutor.py`, `hardware.py` | course_note müfredattan örnek seçer; command yerel CLI argümanlarını oluşturur. inventory/amd_profile ve apply_cli motor parametrelerini belirler. |
| `models.py`, `downloads.py`, `installers.py` | discover/configure yerel yolları seçer; install_model geçici dosya, hash ve hard link ile yayımlar. install_engine isteğe bağlı ZIP doğrular. audio_inventory varlık sayar, tam hash ayrı araçtadır. |
| `recording.py`, `speech.py` | PCM/WAV yazma ve Whisper için 16 kHz mono dönüşüm. whisper_command, synthesis_command, read_transcript ve bundled_executable yerel dosya/süreç sınırıdır. |
| `migration.py`, `backup.py` | RC7 içe aktarımı ve tekrar aktarımın denetimi; inspect_backup/write_backup/restore_backup eski verinin yerine doğrulanmış içeriği geçirir, önce geri alma yedeği üretir. |
| `content/`, `audio/` | curriculum.sqlite3, level_guides.json, 931 içerik özetli MP3. 1.231 ses eşlemesi bir sesin birden çok kullanımını içerir. |
| `native/{linux-x64,windows-x64}/` | Her hedefte llama, whisper, piper ve bağımlılıkları; Linux çalıştırma izinleri gereklidir. Model ağırlıkları ayrı indirilir. |
| `tests/`, `tools/` | Dokuz unittest modülü. Veri önkontrolü, ses doğrulaması, Qt smoke, masaüstü senaryosu, kaynak anlık görüntüsü, motor hazırlama ve kurucu üretimi. |
| `packaging/`, `.github/workflows/` | windows.nsi yayımlanan EXE, windows.iss alternatif, launch-preview.sh eski önizleme. desktop.yml kaynak CI; kurucular.yml yayımlanan veya aynı çalışmadan indirilen aday varlıkların kurulumu/kaldırılması; build-candidate.yml tek SHA’dan aday üretimi; tools/candidate_manifest.py dosya ve kaynak bütünlüğü. |
| `docs/`, kök | EGITIM, DERLEME, PROJE_DURUMU, MOTOR_DOGRULAMA; history eski kayıtlar, test-logs ham kanıt, third-party lisanslar. README_TR kullanıcı rehberi, requirements*.txt bağımlılıklar, start-* kaynak başlatıcıları, MIGRATION_REPORT.json tarihsel aktarım. |

## Kalıcılık ve eşzamanlılık

- İçerik DB’si `mode=ro` ve `query_only` ile açılır. `records` içinde kategori + id özgün JSON yükünü bulur. `audio.record_id` kategori ve kimliği birleştirir. Öğrenci ilerlemesini buraya yazma.
- Organizasyon `LinguaTR`, uygulama kimliği `LinguaTR9Alpha`. Qt AppLocalDataLocation altındaki `student.sqlite3` taşınmadan kullanılmaya devam eder. WAL ve busy timeout etkindir. `settings`, `attempts`, `reviews`, `legacy_lessons`, `legacy` çekirdektir. Opsiyonel tablolar ve izin verilen şema `backup.REQUIRED/OPTIONAL` içinde. Yeni alan geri yüklemeyi de etkiler.
- Kayıt QAudioSource → geçici WAV → Whisper CLI → öğrencinin onayı → sınav kanıtı. Piper için metin stdin ile gider. Yerel öğretmen stdout üzerinden yanıt verir. Süreç çalışma dizini, kütüphane yolu, süre aşımı, iptal ve kapanış Controller’da yönetilir. Model indirme iş parçacığındaki ilerleme Qt tarafında yoklanır.
- Yedek geri yükleme ile RC7 içe aktarma ayrı işlemlerdir. Yedekte şema, JSON ve puan kontrolü uygulanır. Geri yüklemede açık öğrenci bağlantısını kullanan nesneler yaşamaya devam eder. RC7 verisi yeni resmî sınav kanıtına dönüşmez.

RC1: RC7 snapshot tek kez sınırlı okunur, arşiv ve eşleme aynı SQLite işleminde yazılır. Native geri yükleme geçici disk SQLite dosyasında hazırlanır, boyut/şema doğrulaması ve geri alma yedeği korunur. continuity.py yalnız anonim test fixture kabulünü destekler.

## RC1 kabulü ve RC2 donanım geliştirmesi

RC1 cafbba4e86deb90d4c9cbeb41ac71414b23b4ef7 run 46801279428 build + dört kabul işi başarılı. Windows ve Ubuntu gerçek beta→aday, normal Qt pencere, profil karşılaştırma, yedek/geri yükleme ve kaldırma sonrası profil doğrulandı; artifact 15566227880 digest 153d045b71625fb68e498a6a5c8a46ae77366dfacada6fc5982563a3e55aab72. RC1 bulut kabulü kapandı; fiziksel Windows 10/11 ve kullanıcı etkileşimli saha testi açık. RC2 b0b9b75f kaynak run 46801411121 Ubuntu 106/106, Windows 104 geçti/2 platform atlaması; 6 Unicode regresyonu iki platformda geçti; kurulu motor run 46801411100 henüz devam ediyor. Yeni RC2 DXGI 1.1 envanteri DedicatedVideoMemory SIZE_T ile 4 GiB üzeri, software/remote filtre, DRM tekrar filtreleme, Vulkan loader kontrolü (GPU desteği kanıtı değil), opt-in AMD profil ve başarısız/boş/zaman aşımı GPU isteğine tek CPU tekrar; iptal tekrar başlatmaz. Son istek toplam/ilk stdout süresi ve istenen/son katman gösterilir; gerçek offload ölçümü değildir. 8 yeni regresyon. RC2 adayında temiz/upgrade/motor matrislerinin tümü aynı SHA için çalışır. Bir sonraki görev: önceki ve yeni motor sonuçları, ardından fiziksel AMD CPU/Vulkan kıyası ve eğitim denetimi. Fiziksel Radeon erişimi yok; hız artışı iddiası yok. Kaynak DXGI: https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1
