# Açık sorunlar ve teknik borç

| Öncelik | Bulgu ve etkisi | Kaynak ve doğrulama yolu |
|---|---|---|
| P0 | İki adayın kurucuları kabul edildi (46797241716, 46798115889); yeni yerinde yükseltme matrisi için kabul bekleniyor. | desktop.yml, kurucular.yml, tools/build_*.py. Aynı aday SHA’dan iki kurucu üret ve indirilen adayları kur. |
| P1 | RC7 JSON/SQLite sınırları ve disk hazırlama iki platformda doğrulandı. Gerçek beta kurucu yükseltme akışı eklendi; yeni kabul bekleniyor. UI tıklamasıyla kayıt oluşturma ayrı açık kapsam. | engine.Student.import_legacy. Boyutu sınırlı okuyup işlem öncesi reddet; geçerli eski aktarım ve yinelenme testlerini koru. Kod gözlemi, ölçülmüş bir saldırı veya veri kaybı yok. |
| P1 | Küçük model bazen istenmeyen dilde veya yanlış gerekçeyle geri bildirim veriyor. Öğrenciye yanlış açıklama gösterebilir. | tutor.py, ai_assessment.py, docs/MOTOR_DOGRULAMA.md. A0–B2 sabit örneklerini bağımsız öğretmenle karşılaştır. |
| P1 | Windows ses/AI zinciri ve gerçek aygıtlar kabul kapsamı dışında. Windows GPU listesi Linux DRM üzerinden dolmaz. | hardware.py, speech.py, controller.py. CPU çıkarımı, izin reddi, tak-çıkar ve gerçek AMD ölçümü ayrı sonuçlar gerektirir. |
| P2 | İndirmenin bayt düzeyinde devamı yok. Uygulamanın zorla kapatılması geçici .part bırakabilir. Bozuk mevcut model otomatik değiştirilmez. | downloads.install_model; iptal, ağ kesintisi, düşük disk ve yeniden başlatma senaryoları. Doğru hash olmadan etkinleştirme yapma. |
| P2 | Model ve yedek yayımlama hard link desteği ister. Desteklemeyen dosya sisteminde başarısız olabilir. | downloads.py, backup.py. NTFS/ext4 ile desteklenmeyen hedefi ayır; önceki sağlam dosyayı ve öğrenci DB’sini koru. |
| P2 | Controller gezinme, süreçler, medya ve indirmeyi birlikte yönetiyor. Kapanış ve iki görev çakışması değişikliklere hassas. | controller.py, qml/Main.qml; ilgili iş için küçük ayrıştırma yap, slot sözleşmesini ve shutdown davranışını test et. |

**Güvenlik kapsamı.** HTTPS ve model özetleri, ZIP üye adı/türü kontrolleri, shell yerine argüman dizisi, yedek şema doğrulaması uygulanmış. Haricen seçilen motoru çalıştırmak kullanıcı güvenine dayanır. Windows beta kurucusu imzasız. Paketli yerel kitaplıklar için güncel CVE taraması veya bağımsız sızma testi sonucu yok. Handoff hazırlığında izlenen dosyalar yaygın anahtar/token biçimleri ve hassas dosya adları için tarandı. libcurl DLL içindeki OpenSSH PEM başlangıç metni boş sonlandırılmış bir ayrıştırıcı sabitiydi. Bu kontrol tam güvenlik denetimi değildir.

**Performans kapsamı.** Günlük plan için sorgular toplulaştırıldı; listeleme sayfalı. Aramada instr kullanılıyor. 37.160 kayıtta soğuk açılış p95, arama gecikmesi, model ilk yanıt süresi, RAM/VRAM ve ısıl davranış için tekrarlanabilir ölçüm yok. Sayısal hedefi donanım ve veri setiyle birlikte belirle.

RC2 ayrı dalda Windows ve Linux gerçek motor kabulü hazırlanıyor; Türkçe yollar ve ağ izolasyonu runner testinde başarısız olabilir. İptal sonrası doğrulanmış dosya diskte kalabilir ama otomatik seçilmez. Gerçek koşu sonuçlanmadan sorunların çözüldüğünü varsayma.

## RC2 gerçek motor sonuçları ve Unicode düzeltmesi

bb869073 run 46799524939: Ubuntu 143183499459 gerçek üç model edinimi, Qwen CPU 2.83s ve ağ namespace ile ikinci işlem 2.96s, Piper WAV ve Whisper "I will meet you at the train station at 9." iki turda başarılı. Windows 143183499417 üç model indirme ve hash geçti; llama-cli GGUF yolunda Ö karakterini bozarak çıkarım öncesi başarısız oldu. NativeInvocation, Windows'ta QProcess Unicode çalışma dizini, ASCII göreli motor girdileri, UTF-8 prompt dosyası, aynı diskte hardlink veya disk sınırı kontrollü kopya, Piper phonemizer verisi, çıktı taşıma ve temizleme ekler. Altı regresyon testi eklendi. Çapraz diskte büyük model kopyası gecikme ve disk tüketimi yaratabilir. Gerçek Windows sonucu bekliyor. Fiziksel Radeon/mikrofon ve eğitimci değerlendirmesi açık. RC1 6f28a9b Windows yükseltmesi geçti, Ubuntu eski beta ikinci kapanışında Alt+F4 zaman aşımı; ana dal cafbba4e düzeltmesi EWMH wmctrl ile yeniden test ediliyor. RC2 dalına aynı test yardımcısı alındı; main ile birleştirme henüz yok.
