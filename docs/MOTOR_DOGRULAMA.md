# Yerel motor aşaması

Bulut Linux x86-64 çalışmasında Qt denetleyicisinden Qwen 1.5B ile kısa bir İngilizce öğretmen yanıtı üretildi. Piper Lessac İngilizce WAV üretti. Whisper tiny.en aynı sesi “I will meet you at the train station at 9.” olarak yazıya çevirdi. Ses girişi sentezlenmiş örnekti.

Whisper ve Piper modelleri Model merkezi üzerinden ağdan indirildi, SHA-256 denetlendi ve seçildi. Qwen 1.5B ağırlığı önce ağdan alındı, uygulama içi katalog doğrulaması ve etkinleştirme mevcut dosya üzerinde yürütüldü. CLI yanıtının sonuna eklediği bitiş işareti kaldırıldı. Örnek bir yazma değerlendirmesi dört alıntılı ölçüte ayrıştırıldı. Küçük model örnekte Türkçe istenirken İngilizce geri bildirim verdi ve bazı gerekçeler zayıftı. Puanlar bağımsız eğitimci doğrulaması taşımaz.
