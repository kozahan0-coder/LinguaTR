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
  },
  "c7-B2-01-2:1": {
    "source": [
      "They needn't have ",
      "printed",
      " the report; digital copies were accepted.",
      "Raporu basmalarına gerek yokmuş; dijital kopyalar kabul ediliyordu."
    ],
    "alternatives": [
      "printed out"
    ],
    "instruction": "Geçmişte gereksiz yere yapılmış eylemi üçüncü biçimle tamamla.",
    "explanation": "Printed ve printed out basılı kopya çıkarmayı anlatır; needn't have sonrası üçüncü biçim gerekir.",
    "reject": "print"
  },
  "c7-B2-01-2:2": {
    "source": [
      "He could have ",
      "asked",
      " for an extension instead of missing the deadline.",
      "Teslim tarihini kaçırmak yerine ek süre isteyebilirdi."
    ],
    "alternatives": [
      "applied"
    ],
    "instruction": "Geçmişte mümkün olan ek süre talebini ifade et.",
    "explanation": "Ask for istemek, apply for daha resmî biçimde başvurmak demektir. Bu bağlamda ikisi de ek süre talebidir.",
    "reject": "ask"
  },
  "c7-B2-02-1:1": {
    "source": [
      "While the proposal has merits, it ",
      "fails to address",
      " the underlying problem.",
      "Teklifin iyi yönleri olsa da temel sorunu ele almıyor."
    ],
    "alternatives": [
      "does not address",
      "doesn't address"
    ],
    "instruction": "Önerinin olumlu yönüne rağmen temel sorunun ele alınmadığını belirt.",
    "explanation": "Fails to address başarısızlığı vurgular; does not address aynı eksikliği daha nötr belirtir. Fails addressing bu kalıpta uygun değildir.",
    "reject": "addresses"
  },
  "c7-B2-02-1:2": {
    "source": [
      "The policy may benefit commuters; ",
      "however",
      ", it could disadvantage rural residents.",
      "Politika işe gidip gelenlere fayda sağlayabilir; ancak kırsal bölge sakinlerini dezavantajlı duruma düşürebilir."
    ],
    "alternatives": [
      "nevertheless",
      "nonetheless",
      "on the other hand",
      "by contrast",
      "in contrast"
    ],
    "instruction": "İki farklı etki arasında karşıtlık kuran bağlayıcı kullan.",
    "explanation": "However ve on the other hand gibi bağlayıcılar karşıtlık kurar; therefore sonuç ilişkisi kurar.",
    "reject": "therefore"
  },
  "c7-B2-02-2:1": {
    "source": [
      "The study does not necessarily ",
      "prove",
      " a causal relationship.",
      "Çalışma mutlaka bir nedensellik ilişkisini kanıtlamıyor."
    ],
    "alternatives": [
      "establish",
      "demonstrate"
    ],
    "instruction": "Nedensellik için kesin kanıt sunma anlamını koru.",
    "explanation": "Prove, establish ve demonstrate kanıtla ortaya koymayı anlatır; suggest yalnızca bir olasılığa işaret eder.",
    "reject": "suggest"
  },
  "c7-B2-02-2:2": {
    "source": [
      "Smaller firms tend ",
      "to face",
      " greater funding difficulties.",
      "Küçük firmalar daha büyük finansman güçlükleriyle karşılaşma eğiliminde."
    ],
    "alternatives": [
      "to encounter",
      "to experience"
    ],
    "instruction": "Tend sonrası mastarla karşılaşılan güçlüğü ifade et.",
    "explanation": "Face, encounter ve experience bu bağlamda güçlükle karşılaşmayı anlatır; tend sonrası to + fiil gelir.",
    "reject": "facing"
  },
  "c7-B2-03-1:2": {
    "source": [
      "The documents are thought to have ",
      "been destroyed",
      " during the fire.",
      "Belgelerin yangın sırasında yok olduğu düşünülüyor."
    ],
    "alternatives": [
      "been burned up",
      "been burnt up"
    ],
    "instruction": "Geçmişte yok olmayı edilgen yapıyla aktar.",
    "explanation": "Been destroyed ve been burned/burnt up belgelerin yok edildiğini anlatır. To have sonrası been + üçüncü biçim gerekir.",
    "reject": "be destroyed"
  },
  "c7-B2-03-2:1": {
    "source": [
      "The residents ",
      "living",
      " closest to the road raised concerns.",
      "Yola en yakın yerde yaşayan sakinler endişelerini dile getirdi."
    ],
    "alternatives": [],
    "instruction": "İlgi cümlesini kısalt: live fiilinin -ing biçimini kullan.",
    "explanation": "Living kısaltılmış etkin ilgi yapısıdır. Who live da anlamca geçerlidir ancak bu alıştırma kısaltılmış yapıyı ölçüyor.",
    "reject": "lived"
  },
  "c7-B2-03-2:2": {
    "source": [
      "",
      "Faced",
      " with rising costs, the team revised its budget.",
      "Artan maliyetlerle karşı karşıya kalan ekip bütçesini gözden geçirdi."
    ],
    "alternatives": [
      "Confronted"
    ],
    "instruction": "With ile edilgen participle yapısını kur.",
    "explanation": "Faced with ve confronted with karşı karşıya kalmayı anlatır; facing tek başına kullanılır, ardından with gelmez.",
    "reject": "Facing"
  },
  "c7-B2-04-1:1": {
    "source": [
      "Under no circumstances ",
      "should you disclose",
      " the password.",
      "Hiçbir koşulda şifreyi açıklamamalısın."
    ],
    "alternatives": [
      "should you reveal"
    ],
    "instruction": "Olumsuz sınırlayıcı ifadeden sonra should ile devrik yapı kur.",
    "explanation": "Should you disclose/reveal burada aynı yasağa yakın tavsiyeyi anlatır. You should disclose normal sıra, bu yapıda devriklik gerekir.",
    "reject": "you should disclose"
  },
  "c7-B2-04-1:2": {
    "source": [
      "Little ",
      "did they know",
      " how much the decision would cost.",
      "Kararın ne kadara mal olacağını pek bilmiyorlardı."
    ],
    "alternatives": [
      "did they realise",
      "did they realize"
    ],
    "instruction": "Little ile geçmiş zamanda devrik yapı kullan.",
    "explanation": "Did they know ve did they realise/realize burada farkında olmamayı anlatır. They knew devrik değildir.",
    "reject": "they knew"
  },
  "c7-B2-04-2:1": {
    "source": [
      "We need to get the wiring ",
      "checked",
      " by an electrician.",
      "Kabloları bir elektrikçiye kontrol ettirmemiz gerekiyor."
    ],
    "alternatives": [
      "inspected",
      "examined"
    ],
    "instruction": "Bir işi başkasına yaptırmak için get + nesne + üçüncü biçim kullan.",
    "explanation": "Checked, inspected ve examined kontrol etmeyi anlatır; check yalın biçim, ettirgen edilgende üçüncü biçim gerekir.",
    "reject": "check"
  },
  "c7-B2-04-2:2": {
    "source": [
      "The manager had the team ",
      "review",
      " the figures again.",
      "Yönetici ekibe rakamları yeniden inceletti."
    ],
    "alternatives": [
      "re-examine",
      "reexamine",
      "check",
      "examine"
    ],
    "instruction": "Have + kişi + yalın fiille yeniden inceleme eylemini kur.",
    "explanation": "Review, check ve examine rakamları incelemeyi ifade eder; have + kişi ardından to kullanılmaz.",
    "reject": "to review"
  },
  "c7-B2-05-2:1": {
    "source": [
      "The evidence is inconclusive. ",
      "Consequently",
      ", further research is needed.",
      "Kanıt kesin bir sonuç vermiyor. Dolayısıyla ek araştırma gerekli."
    ],
    "alternatives": [
      "Therefore",
      "Thus",
      "Hence",
      "Accordingly",
      "As a result"
    ],
    "instruction": "Önceki kanıttan çıkan sonucu bağlayan ifade kullan.",
    "explanation": "Consequently ve therefore sonuç bildirir; despite ödünleme bildirir ve burada tek başına kullanılamaz.",
    "reject": "Despite"
  },
  "c7-B2-05-2:2": {
    "source": [
      "The proposal is practical ",
      "provided that",
      " adequate funding is available.",
      "Yeterli finansman mevcut olması koşuluyla teklif uygulanabilir."
    ],
    "alternatives": [
      "provided",
      "providing that",
      "as long as",
      "so long as",
      "on condition that",
      "if"
    ],
    "instruction": "Finansmanın varlığı koşulunu belirt.",
    "explanation": "Provided that ve as long as koşulu belirtir; in spite of koşul değil, rağmen anlamındadır.",
    "reject": "in spite of"
  },
  "c7-B2-11-1:1": {
    "source": [
      "By then I won't have ",
      "completed",
      " the course.",
      "O zamana kadar kursu tamamlamış olmayacağım."
    ],
    "alternatives": [
      "finished"
    ],
    "instruction": "Gelecekteki referans noktasına göre tamamlanmayı ifade et.",
    "explanation": "Completed ve finished kursu bitirmeyi anlatır; won't have sonrası üçüncü biçim gerekir.",
    "reject": "complete"
  },
  "c7-B2-11-1:2": {
    "source": [
      "By next month we will have ",
      "used",
      " all the funds.",
      "Gelecek aya kadar tüm fonları kullanmış olacağız."
    ],
    "alternatives": [
      "spent",
      "used up"
    ],
    "instruction": "Gelecek ay öncesinde fonların tamamının kullanılmış olacağını ifade et.",
    "explanation": "Used ve spent burada fonların kullanılmasını anlatır; used up tümünü tüketme vurgusu taşır.",
    "reject": "use"
  },
  "c7-B2-12-1:1": {
    "source": [
      "I wish this room ",
      "were",
      " quieter.",
      "Keşke bu oda daha sessiz olsa."
    ],
    "alternatives": [
      "was"
    ],
    "instruction": "Şimdiki gerçek dışı isteği geçmiş biçimle ifade et.",
    "explanation": "Were daha resmî varsayım biçimidir; was gündelik İngilizcede bu wish yapısında da kullanılır. Will be gerçek gelecek biçimidir.",
    "reject": "will be"
  },
  "c7-B2-13-1:1": {
    "source": [
      "It is ",
      "possible",
      " that the survey missed some groups; we cannot verify this yet.",
      "Anket bazı grupları gözden kaçırmış olabilir; henüz doğrulayamıyoruz."
    ],
    "alternatives": [
      "conceivable",
      "plausible"
    ],
    "instruction": "Doğrulanmamış olasılığı kesin iddiaya dönüştürme.",
    "explanation": "Possible olasılığı, plausible makul olasılığı anlatır; guaranteed doğrulanmamış iddiaya kesinlik yükler.",
    "reject": "guaranteed"
  },
  "c7-B2-13-1:2": {
    "source": [
      "The figures are ",
      "consistent with",
      " our explanation, but alternatives remain plausible.",
      "Rakamlar açıklamamızla uyumlu ancak başka açıklamalar da mümkün."
    ],
    "alternatives": [
      "compatible with",
      "in line with"
    ],
    "instruction": "Rakamların açıklamayla uyumunu belirt; kanıtladıklarını söyleme.",
    "explanation": "Consistent with, compatible with ve in line with uyumu anlatır; proof of kesin kanıt iddiasını güçlendirir.",
    "reject": "proof of"
  },
  "c7-B2-14-1:1": {
    "source": [
      "",
      "Written",
      " in plain language, the guide is easy to follow.",
      "Sade dille yazıldığı için rehberi takip etmek kolay."
    ],
    "alternatives": [
      "Worded"
    ],
    "instruction": "Rehberin nasıl yazıldığını edilgen participle ile ifade et.",
    "explanation": "Written/worded in plain language sade dille yazılmış olmayı anlatır. Writing rehberin yazan özne olduğunu ima eder.",
    "reject": "Writing"
  },
  "c7-B2-14-1:2": {
    "source": [
      "",
      "Not knowing",
      " the full story, I avoided making a judgment.",
      "Hikâyenin tamamını bilmediğim için yargıda bulunmadım."
    ],
    "alternatives": [
      "Being unaware of"
    ],
    "instruction": "Yargıda bulunmama nedenini aynı özneye bağlı participle ile ifade et.",
    "explanation": "Not knowing ve being unaware of bilgiden yoksun olmayı anlatır. Not known bu özneyle edilgen ve anlamca uygunsuzdur.",
    "reject": "Not known"
  },
  "c7-B2-16-1:2": {
    "source": [
      "The building is expected ",
      "to open",
      " in June.",
      "Binanın haziranda açılması bekleniyor."
    ],
    "alternatives": [
      "to be opened"
    ],
    "instruction": "Beklenen açılışı to + fiil yapısıyla ifade et.",
    "explanation": "To open binanın açılışını, to be opened birileri tarafından açılmasını vurgular; ikisi de Türkçe ipucuna uyar.",
    "reject": "opening"
  },
  "c7-B2-17-1:1": {
    "source": [
      "",
      "Despite",
      " these concerns, a small trial could be useful.",
      "Bu kaygılara rağmen küçük bir deneme yararlı olabilir."
    ],
    "alternatives": [
      "In spite of"
    ],
    "instruction": "İsim öbeğinden önce rağmen anlamı veren ifade kullan.",
    "explanation": "Despite ve in spite of isim öbeği alır. Although ardından normalde özne ve fiil gerekir.",
    "reject": "Although"
  },
  "c7-B2-17-1:2": {
    "source": [
      "The data are incomplete. ",
      "Nonetheless",
      ", a provisional decision may be necessary.",
      "Veriler eksik. Yine de geçici bir karar gerekebilir."
    ],
    "alternatives": [
      "Nevertheless",
      "Even so",
      "Still",
      "However"
    ],
    "instruction": "Eksikliğe rağmen kararın gerekebileceğini bağla.",
    "explanation": "Nonetheless ve nevertheless olumsuzluğa rağmen sonucu bağlar; in other words önceki fikri yeniden ifade eder.",
    "reject": "In other words"
  },
  "c7-B2-18-1:1": {
    "source": [
      "The two options are repair and replacement. The ",
      "former",
      " keeps the original device.",
      "İki seçenek tamir ve değiştirme. İlki özgün cihazı korur."
    ],
    "alternatives": [
      "first",
      "first option"
    ],
    "instruction": "Önceki iki seçenekten ilkine, yani tamire gönderme yap.",
    "explanation": "Former ve first ilk seçeneği gösterir; latter ikinci seçenektir.",
    "reject": "latter"
  },
  "c7-B2-18-1:2": {
    "source": [
      "The report identifies a risk. ",
      "This risk",
      " should be assessed before launch.",
      "Rapor bir risk belirliyor. Bu risk lansmandan önce değerlendirilmeli."
    ],
    "alternatives": [
      "It",
      "That risk"
    ],
    "instruction": "Bir önceki cümledeki riske açıkça gönderme yap.",
    "explanation": "This risk, that risk ve it aynı tekil riske gönderme yapabilir. These risk tekil/çoğul uyumsuzdur.",
    "reject": "These risk"
  },
  "c7-B2-19-1:1": {
    "source": [
      "",
      "Several",
      " factors may explain the result.",
      "Sonucu birkaç etken açıklayabilir."
    ],
    "alternatives": [
      "A few",
      "A number of"
    ],
    "instruction": "Sınırlı sayıda çoğul etkenden söz et.",
    "explanation": "Several ve a few birkaç etkeni belirtir; a number of belirsiz sayıda etkeni anlatır. Much sayılamayan isimlerle kullanılır.",
    "reject": "Much"
  },
  "c7-B2-19-1:2": {
    "source": [
      "A significant ",
      "proportion",
      " of the respondents disagreed.",
      "Yanıtlayanların önemli bir bölümü karşı çıktı."
    ],
    "alternatives": [
      "percentage",
      "share"
    ],
    "instruction": "Yanıtlayanların içindeki önemli bir payı ifade et.",
    "explanation": "Proportion, percentage ve share grubun bir bölümünü anlatır. Amount sayılabilir kişilerle bu bağlamda uygun değildir.",
    "reject": "amount"
  },
  "c7-B2-20-1:1": {
    "source": [
      "Other factors may have ",
      "contributed to",
      " the difference.",
      "Başka etkenler farka katkıda bulunmuş olabilir."
    ],
    "alternatives": [
      "played a part in",
      "played a role in"
    ],
    "instruction": "Etkenlerin olası katkısını kesin nedensellikten ayır.",
    "explanation": "Contributed to ve played a part/role in katkıyı anlatır; caused daha güçlü nedensellik iddiasıdır.",
    "reject": "caused"
  },
  "c7-B2-20-1:2": {
    "source": [
      "The sample is too small to draw ",
      "firm",
      " conclusions.",
      "Örneklem kesin sonuçlar çıkarmak için çok küçük."
    ],
    "alternatives": [
      "definitive",
      "conclusive",
      "certain"
    ],
    "instruction": "Sonuçların kesinliğini niteleyen sıfat kullan.",
    "explanation": "Firm, definitive ve conclusive sağlam/kesin sonuçları anlatır; certainly zarftır ve conclusions ismini burada niteleyemez.",
    "reject": "certainly"
  },
  "c7-B2-21-1:1": {
    "source": [
      "The team ",
      "reviewed",
      " the evidence last week.",
      "Ekip geçen hafta kanıtları gözden geçirdi."
    ],
    "alternatives": [
      "examined",
      "looked over"
    ],
    "instruction": "Geçen hafta yapılan incelemeyi geçmiş zaman fiiliyle ifade et.",
    "explanation": "Reviewed ve examined incelemeyi anlatır; looked over daha gündelik bir ifadedir. Review of isim öbeğidir, çekimli fiil değildir.",
    "reject": "review of"
  },
  "c7-B2-21-1:2": {
    "source": [
      "The ",
      "decision",
      " to extend the trial was controversial.",
      "Denemeyi uzatma kararı tartışmalıydı."
    ],
    "alternatives": [
      "choice"
    ],
    "instruction": "Denemeyi uzatmaya yönelik kararı isimle ifade et.",
    "explanation": "Decision ve choice karar/seçim anlamına gelir; decide fiildir.",
    "reject": "decide"
  },
  "c7-B2-22-1:1": {
    "source": [
      "The measures ",
      "designed",
      " to reduce waste were costly.",
      "Atığı azaltmak için tasarlanan önlemler maliyetliydi."
    ],
    "alternatives": [
      "intended"
    ],
    "instruction": "Önlemlerin amacını edilgen participle ile belirt.",
    "explanation": "Designed ve intended önlemlerin hedefini anlatır; designing önlemleri tasarlayan özne yapar.",
    "reject": "designing"
  },
  "c7-B2-23-1:1": {
    "source": [
      "The agreement is valid ",
      "as long as",
      " both parties comply.",
      "Her iki taraf uyduğu sürece anlaşma geçerlidir."
    ],
    "alternatives": [
      "so long as",
      "provided that",
      "provided",
      "on condition that"
    ],
    "instruction": "Anlaşmanın geçerliliğini iki tarafın uyma koşuluna bağla.",
    "explanation": "As long as süreklilik, provided that koşul vurgusu taşır; despite rağmen anlamındadır.",
    "reject": "despite"
  },
  "c7-B2-23-1:2": {
    "source": [
      "",
      "Subject to",
      " availability, we can provide extra staff.",
      "Müsaitlik durumuna bağlı olarak ek personel sağlayabiliriz."
    ],
    "alternatives": [
      "Depending on"
    ],
    "instruction": "Ek personel sağlanmasının müsaitliğe bağlı olduğunu belirt.",
    "explanation": "Subject to daha resmî koşul, depending on daha nötr bağlılık ifadesidir.",
    "reject": "Although to"
  },
  "c7-B2-24-1:2": {
    "source": [
      "I'd rather ",
      "wait",
      " until we have more information.",
      "Daha fazla bilgi edinene kadar beklemeyi tercih ederim."
    ],
    "alternatives": [
      "hold off"
    ],
    "instruction": "Rather sonrası yalın fiille beklemeyi tercih ettiğini anlat.",
    "explanation": "Wait ve hold off bekleme/ertelemeyi ifade eder; would rather sonrası to kullanılmaz.",
    "reject": "to wait"
  },
  "c7-B2-25-1:1": {
    "source": [
      "They were about ",
      "to leave",
      " when the alarm rang.",
      "Alarm çaldığında ayrılmak üzereydiler."
    ],
    "alternatives": [
      "to go",
      "to depart"
    ],
    "instruction": "About to yapısıyla çok yakın geçmiş niyeti ifade et.",
    "explanation": "To leave, to go ve to depart ayrılmak üzere olmayı ifade eder; about to ardından yalın fiil gelir.",
    "reject": "leaving"
  },
  "c7-B2-25-1:2": {
    "source": [
      "I had hoped ",
      "to see",
      " her before she moved.",
      "Taşınmadan önce onu görmeyi ummuştum."
    ],
    "alternatives": [
      "to meet"
    ],
    "instruction": "Taşınmadan önce görüşme umudunu mastarla ifade et.",
    "explanation": "To see ve to meet burada görüşme umudunu anlatabilir; meet bir buluşmayı daha belirgin kılar. Hoped sonrası bu anlamda to + fiil kullanılır.",
    "reject": "seeing"
  },
  "c7-B2-26-1:1": {
    "source": [
      "She ",
      "warns",
      " that the policy could have unintended effects.",
      "Politikanın istenmeyen etkileri olabileceği konusunda uyarıyor."
    ],
    "alternatives": [
      "cautions"
    ],
    "instruction": "Olası olumsuz etkiye yönelik uyarıyı aktar.",
    "explanation": "Warns ve cautions uyarı bildirir; agrees bir görüşü kabul etmeyi anlatır.",
    "reject": "agrees"
  },
  "c7-B2-26-1:2": {
    "source": [
      "The study ",
      "demonstrates",
      " how the device works under pressure.",
      "Çalışma cihazın basınç altında nasıl çalıştığını gösteriyor."
    ],
    "alternatives": [
      "shows",
      "illustrates"
    ],
    "instruction": "Çalışmanın cihazın işleyişini gösterdiğini belirt.",
    "explanation": "Demonstrates güçlü gösterme, shows nötr gösterme, illustrates örnekle açıklama anlamındadır; wonders soru/merak bildirir.",
    "reject": "wonders"
  },
  "c7-B2-27-1:1": {
    "source": [
      "",
      "Even though",
      " costs increased, demand remained stable.",
      "Maliyetler artsa da talep sabit kaldı."
    ],
    "alternatives": [
      "Although",
      "Though",
      "While"
    ],
    "instruction": "Maliyet artışına rağmen talebin sabitliğini bağla.",
    "explanation": "Even though, although ve though ödünleme kurar; while bu karşıt bağlamda kullanılabilir. Because of neden bildirir.",
    "reject": "Because of"
  },
  "c7-B2-27-1:2": {
    "source": [
      "The first option saves time; ",
      "by contrast",
      ", the second saves money.",
      "İlk seçenek zaman kazandırır; buna karşılık ikincisi para kazandırır."
    ],
    "alternatives": [
      "in contrast",
      "on the other hand",
      "however"
    ],
    "instruction": "İki seçeneğin farklı faydalarını karşılaştır.",
    "explanation": "By contrast, in contrast ve on the other hand farklılık gösterir; as a result sonuç ilişkisi kurar.",
    "reject": "as a result"
  },
  "c7-B2-28-1:1": {
    "source": [
      "The priority should be ",
      "to reduce",
      " unnecessary delays.",
      "Öncelik gereksiz gecikmeleri azaltmak olmalı."
    ],
    "alternatives": [
      "reducing",
      "to cut",
      "cutting"
    ],
    "instruction": "Önceliği bir eylem olarak ifade et.",
    "explanation": "To reduce ve reducing burada önceliği belirtir; cut azaltma anlamında da kullanılabilir. Reduce tek başına be sonrasında uygun değildir.",
    "reject": "reduce"
  },
  "c7-B2-28-1:2": {
    "source": [
      "We propose ",
      "conducting",
      " a small-scale trial.",
      "Küçük ölçekli bir deneme yapmayı öneriyoruz."
    ],
    "alternatives": [
      "carrying out",
      "running",
      "to conduct",
      "to carry out",
      "to run"
    ],
    "instruction": "Küçük bir deneme yapma önerisini ifade et.",
    "explanation": "Propose conducting bir öneri sunar; propose to conduct kendi niyet/planını da vurgulayabilir. Carry out/run denemeyi gerçekleştirmektir.",
    "reject": "to conducting"
  }
}
