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
