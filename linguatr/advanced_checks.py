"""Reviewed, question-specific overrides; keyed by original lesson ID and check number.

Source tuple binds the decision to the exact original SQLite example.
No global synonym or fuzzy matching. Only lesson checks use these decisions.
"""
CHECKS = {
  "c7-B1-01-1:1": {
    "source": [
      "Had he ",
      "finished",
      " the report before the meeting?",
      "Toplantıdan önce raporu bitirmiş miydi?"
    ],
    "alternatives": [
      "completed"
    ],
    "instruction": "Past perfect yapısını ve bitirme anlamını koru.",
    "explanation": "Finished ve completed burada raporu tamamlamayı anlatır. Had sonrası fiilin üçüncü biçimi gerekir.",
    "reject": "finish"
  },
  "c7-B1-01-1:2": {
    "source": [
      "The bus had ",
      "gone",
      " by the time I reached the stop.",
      "Durağa ulaştığımda otobüs gitmişti."
    ],
    "alternatives": [
      "left"
    ],
    "instruction": "Past perfect ile otobüsün daha önce ayrıldığını ifade et.",
    "explanation": "Gone ve left ayrılmayı anlatır; arrived ise otobüsün geldiğini söyler.",
    "reject": "arrived"
  },
  "c7-B1-63-1:1": {
    "source": [
      "He denied ",
      "being",
      " late on purpose.",
      "Kasıtlı olarak geç kaldığını inkâr etti."
    ],
    "alternatives": [
      "having been"
    ],
    "instruction": "Deny sonrasında -ing yapısıyla inkâr edilen durumu ifade et.",
    "explanation": "Being ve having been geç kalma durumunu anlatabilir; having been geçmişteki durumu daha açık vurgular. Deny sonrası to be kullanılmaz.",
    "reject": "to be"
  },
  "c7-B1-63-1:2": {
    "source": [
      "We avoid ",
      "wasting",
      " food.",
      "Yiyecek israf etmekten kaçınırız."
    ],
    "alternatives": [],
    "instruction": "Bu kontrolde waste fiilini avoid sonrasında uygun biçime getir.",
    "explanation": "Avoid sonrasında -ing gerekir. Throwing away gibi başka ifadeler mümkün olsa da bu soruda waste fiilinin biçimi ölçülüyor.",
    "reject": "to waste"
  },
  "c7-B1-lex-049:2": {
    "source": [
      "Strong unique passwords are a basic pillar of personal ",
      "cybersecurity",
      ".",
      "Güçlü ve benzersiz şifreler kişisel siber güvenliğin temel bir dayanağıdır."
    ],
    "alternatives": [
      "cyber security",
      "cyber-security"
    ],
    "instruction": "Siber güvenlik terimini yaz.",
    "explanation": "Cybersecurity, cyber security ve cyber-security yazım varyantları aynı kavrama işaret eder; algorithm algoritma demektir.",
    "reject": "algorithm"
  },
  "c7-B1-lex-112:1": {
    "source": [
      "",
      "Honestly",
      ", writing three short sentences every evening helped me most.",
      "Dürüst olmak gerekirse her akşam üç kısa cümle yazmak bana en çok yardım eden şey oldu."
    ],
    "alternatives": [
      "To be honest",
      "In all honesty"
    ],
    "instruction": "Dürüstçe görüş belirtme anlamını koru.",
    "explanation": "Honestly, to be honest ve in all honesty burada konuşanın samimi görüşünü belirtir. Fortunately ise şanslı bir durumu anlatır.",
    "reject": "Fortunately"
  },
  "c7-B1-lex-112:2": {
    "source": [
      "Spaced repetition ",
      "basically",
      " shows you hard words more often than easy ones.",
      "Aralıklı tekrar temelde sana zor kelimeleri kolay olanlardan daha sık gösterir."
    ],
    "alternatives": [
      "essentially",
      "in essence",
      "fundamentally"
    ],
    "instruction": "Temel işleyişi özetleyen bir ifade kullan.",
    "explanation": "Basically ve essentially gibi ifadeler özeti vurgular; clearly ise açıklığı vurgular, aynı anlam değildir.",
    "reject": "clearly"
  },
  "c7-B2-01-1:1": {
    "source": [
      "If the equipment had been maintained, it ",
      "might not have failed",
      " during yesterday's test.",
      "Ekipmanın bakımı yapılmış olsaydı dünkü test sırasında arızalanmayabilirdi."
    ],
    "alternatives": [
      "mightn't have failed"
    ],
    "instruction": "Geçmişteki varsayımsal sonucu kesinlik değil olasılıkla ifade et.",
    "explanation": "Might not have failed ve mightn't have failed aynı geçmiş olasılığı verir. Would not have failed daha kesin bir varsayımsal sonucu anlatır.",
    "reject": "would not have failed"
  },
  "c7-B2-01-1:2": {
    "source": [
      "If he were more organised, he ",
      "would not have missed",
      " yesterday's deadline.",
      "Daha düzenli biri olsaydı dünkü teslim tarihini kaçırmazdı."
    ],
    "alternatives": [
      "wouldn't have missed",
      "would have met"
    ],
    "instruction": "Karma koşulda geçmişteki varsayımsal sonucu ifade et.",
    "explanation": "Would not have missed ve would have met burada teslim tarihine yetişmeyi anlatır; will not miss geleceğe gider.",
    "reject": "will not miss"
  },
  "c7-B2-69-1:1": {
    "source": [
      "The projection does not ",
      "guarantee",
      " growth.",
      "Öngörü büyümeyi garanti etmiyor."
    ],
    "alternatives": [
      "ensure"
    ],
    "instruction": "Büyümenin kesin olmadığını ifade et.",
    "explanation": "Guarantee ve ensure bu bağlamda kesinliği ifade eder; predict tahmin etmek demektir ve garantiyle aynı değildir.",
    "reject": "predict"
  },
  "c7-B2-69-1:2": {
    "source": [
      "Actual outcomes may ",
      "differ",
      " from the forecast.",
      "Gerçek sonuçlar tahminden farklı olabilir."
    ],
    "alternatives": [
      "vary",
      "deviate"
    ],
    "instruction": "Tahminden sapma olasılığını ifade et.",
    "explanation": "Differ, vary ve deviate from tahmin ile sonuç arasında fark olabileceğini anlatır. Agree with yakınlık anlatır; agree from bu bağlamda uygun değildir.",
    "reject": "differed"
  },
  "c7492-B2-43:1": {
    "source": [
      "The figures may well ",
      "reflect",
      " changes in demand.",
      "Rakamlar talep değişimini yansıtıyor olabilir."
    ],
    "alternatives": [
      "show",
      "indicate"
    ],
    "instruction": "Rakamların neyi gösteriyor olabileceğini ifade et.",
    "explanation": "Reflect, show ve indicate burada rakamların talep değişimini gösterebileceğini anlatır; cause değişimin sebebi olmayı ifade eder.",
    "reject": "cause"
  },
  "c7-B2-lex-063:1": {
    "source": [
      "We may have to ",
      "schedule the diagnostic tests",
      ".",
      "Tanı testlerini planlamak zorunda kalabiliriz."
    ],
    "alternatives": [
      "arrange the diagnostic tests",
      "plan the diagnostic tests"
    ],
    "instruction": "Tanı testlerinin düzenlenmesi veya planlanması anlamını koru.",
    "explanation": "Schedule zamanlama, arrange düzenleme, plan planlama vurgusu taşır; bu Türkçe ipucu bu üçünü ayırt etmiyor. Conduct ise testleri gerçekleştirmek demektir.",
    "reject": "conduct the diagnostic tests"
  },
  "c7-B2-lex-063:2": {
    "source": [
      "It may be necessary to ",
      "conduct the routine examinations",
      ".",
      "Rutin muayeneleri yürütmek gerekebilir."
    ],
    "alternatives": [
      "carry out the routine examinations",
      "perform the routine examinations"
    ],
    "instruction": "Rutin muayenelerin gerçekleştirilmesini ifade et.",
    "explanation": "Conduct, carry out ve perform muayeneleri yapmayı anlatır; schedule yalnızca planlamaktır.",
    "reject": "schedule the routine examinations"
  },
  "c7-B2-lex-132:1": {
    "source": [
      "It may be necessary to ",
      "apply the tax rules",
      ".",
      "Vergi kurallarını uygulamak gerekebilir."
    ],
    "alternatives": [
      "apply tax rules",
      "apply the tax regulations"
    ],
    "instruction": "Vergi kurallarının uygulanmasını ifade et.",
    "explanation": "Apply the tax rules ve apply tax rules aynı eylemi anlatır; regulations bu bağlamda düzenleyici kurallar anlamına gelir. Review ise gözden geçirmektir.",
    "reject": "review the tax rules"
  },
  "c7-B2-lex-132:2": {
    "source": [
      "It may be necessary to ",
      "clarify the legal requirements",
      ".",
      "Yasal gereklilikleri açıklığa kavuşturmak gerekebilir."
    ],
    "alternatives": [
      "make the legal requirements clear"
    ],
    "instruction": "Yasal gerekliliklerin daha anlaşılır hâle getirilmesini ifade et.",
    "explanation": "Clarify ve make clear açıklığa kavuşturma anlamındadır; comply with gerekliliklere uymaktır.",
    "reject": "comply with the legal requirements"
  }
}
