# Geliştirme geçmişi ve karar kaydı

| Dönem | Devir için önemli değişiklik / gerekçe |
|---|---|
| 7.x eğitim serisi | 7.2–7.4 eğitim içeriği ve immersion; 7.8 deneyim, 7.9 seviye sonu değerlendirme yönü. Bunlar ürün geçmişidir; bu depoda her eski ara sürümün kaynak commit’i yok. |
| 8.0 RC serisi → RC7 | Eğitim kalitesi, bağımsız öğrenme ve bütünsel denetim. RC7, 9.x’e aktarılan veri tabanı içeriği ve eski ilerleme biçimi için başlangıç noktasıdır. |
| 9.0 Alpha / Beta önizlemeleri | Qt Quick masaüstüne ve SQLite’a geçiş. RC7 aktarım raporu 37.160 özgün kayıt, 1.231 ses eşlemesi ve 931 ayrı MP3 kaydeder. Eski ilerleme eşleşen kimlikle taşındı; önceki etkinlikten yeni sınav puanı üretilmedi. |
| Preview 4–6 | ZIP’ten motor kurma ve ses klasörü seçimi; başlangıç/alıştırma akışları; model merkezi, hata defteri, konuşma, AI kanıtları, yedek geri yükleme ve tek örnek kilidi. İlk kaynak DEB açılışta venv/pip kullanıyordu. O ortamda PySide6 yüklenemediği için gerçek Qt doğrulaması açık bırakılmıştı. |
| 1 Aralık, tam beta | İlk çalıştırmada kullanıcıya geliştirme aracı gerektiren yol bağımsız paketlerle değiştirildi. Linux PyInstaller + DEB, Windows gömülü CPython + Qt + NSIS. Motorlar/sesler birlikte, büyük modeller isteğe bağlı. Gerçek Qt’de PipeWire yapılandırması eksikliğine karşı PulseAudio varsayılanı, QML bağlama hataları giderildi. Ubuntu motor testiyle libcurl4t64 eklendi. |
| Eğitim ve motor kabulü | Beş seviye için ayrı görev ve sonuçlar; eksik konuşma kanıtı geçiş vermez. Günlük plan sorguları toplulaştırıldı. Model sürecinde UTF-8 parça sınırı ve CLI bitiş işareti düzeltildi. Küçük model hataları nedeniyle müfredattaki özgün ders açıklaması ayrıca sunuluyor. |
| 2 Aralık, GitHub | Başlangıç README’si korundu. `ba56c0e` kaynak, dersler ve motor aktarımı; `f1f56f4` iki işletim sistemi CI ve beta etiket hedefi. `3e573d2` Windows test/yol ve ZIP doğrulaması, kurucu test akışı. `dcee815` kurulu paket kabul sonuçları ve etkin Qt platformunun çıktıya yazılması. |
| Bu devir | Çalışan uygulama temelinin üzerine on kök devir belgesi eklendi. Yeni ürün sürümü çıkarılmadı. |

Eski doğrulama sınırlarını güncel durumla karıştırmamak için [Preview 6 kaydı](docs/history/PREVIEW6.md), [RC7 aktarım ölçümleri](MIGRATION_REPORT.json), [tarihli proje raporu](docs/PROJE_DURUMU.md) ve [Git geçmişi](https://github.com/kozahan0-coder/LinguaTR/commits/main/) birlikte kullanılabilir. Geçmiş ZIP’ten yeniden geliştirmeye başlamak son Windows düzeltmelerini kaybettirir.

## RC1 aday altyapısı (2 Aralık)

Aynı kaynak SHA’sı için aday üretimi, tam ZIP bütünlüğü, manifest doğrulama ve ortak kurucu testleri eklendi. Yayımlanmış beta dosyaları ve uygulama kodu değiştirilmedi. CI sonucu beklemede.

## RC1 veri sürekliliği

Önceki aday iki platformda kabul edildi. RC7 JSON/SQLite sınırlı okuma ve tek işlemde aktarım, disk tabanlı geri yükleme, WAL boyutu ve aynı dosya koruması eklendi. Kurulu adayın eski kaynak fixture ile profil uyumu sınanacak. Yeni sürüm yayımlanmadı.

## RC1 yükseltme kabulü

293ac6f adayının iki platformda kaynak ve paket profili testleri başarılı. Beta kurucu digest sabitlemesi, gerçek normal Qt pencere/profil açılışı, yerinde kurucu yükseltmesi, paket içi geri yükleme ve kaldırma sonrası profil karşılaştırması için iki ek kabul işi eklendi. Yeni ürün sürümü yayımlanmadı.

## RC2 paralel hazırlık

RC1 main kabulü korunurken ayrı dalda gerçek paketli motor zinciri testi ve geç iptal sonrası model/engine aktivasyonunu önleyen regresyon düzeltmesi eklendi. Yeni release yok.
