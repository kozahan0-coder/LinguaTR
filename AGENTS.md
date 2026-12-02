# LinguaTR geliştirme kuralları

LinguaTR, Türkçe konuşan öğrenciler için yerel çalışan A0–B2 İngilizce kursudur. Göreve [HANDOFF.md](HANDOFF.md) ile başla. Kullanıcı geliştirmeyi bulutta, özel GitHub deposunda istiyor. Son kullanıcının bilgisayarına Python, Git, pip veya derleyici kurdurma.

- Python + PySide6 + Qt Quick/QML + SQLite mimarisini ve Ubuntu amd64 / Windows x64 desteğini koru. Ubuntu ve AMD’yi önceliklendir. CPU varsayılanını ve motor hatasında CPU’ya dönüşü koru.
- Müfredat ile öğrenci kayıtlarını ayrı tut. Ders kimlikleri, ses eşlemeleri, ilk sınav denemeleri ve eski öğrenci kayıtları kalıcı sözleşmelerdir. Şema değişiminde eski yedek, geri yükleme ve RC7 aktarımını birlikte kontrol et.
- Beş düzeyin ayrı yeterlilik değerlendirmesi var. Çalışma seviyesi seçimi, dış değerlendirme ve AI çalışma önerisinin anlamlarını koru. Eksik üretim, değiştirilmiş transkript veya tekrarlanan form öğrenciye yeni yeterlilik kazandırmamalı.
- Motorları yerel süreç olarak çalıştır. Model edinimi kullanıcının seçimiyle başlar. Sabit kaynak revizyonu, özet doğrulaması, iptal ve doğrulanmamış verinin etkinleştirilmemesi korunmalı.
- Gerçek öğrenci verisini, kişisel kayıtları, model ağırlıklarını, erişim belirteçlerini, parolaları ve imzalama anahtarlarını commit etme. Geçici öğrenci verisiyle test et. Kurulu uygulamanın öğrenci dizinini temizleme.
- İlişkili değişiklikleri tek hedefte topla. Önemli aşamalar sonunda doğrulanmış commit’i ve tam kaynak paketini kaydet. Dağıtım etiketi, kaynak SHA’sı, paket özetleri ve test kanıtını birbirine bağla. Mevcut beta varlıklarının üzerine farklı baytlar yazma.
- Test kaydında ortam, girdi, gözlem ve atlamaları belirt. Sahte motor, sentez girdisi, sunucu Windows’u veya sanal ekran ile kanıtlanabilen kapsamı açıkça yaz. Çalıştırma erişimi yoksa komut ile beklenen sonucu ver, sonucu açık bırak.
