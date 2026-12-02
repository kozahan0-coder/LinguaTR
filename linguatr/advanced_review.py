"""Complete B1/B2 review of the original curriculum question snapshot.

Ordinals are a compact authoring format only. At runtime lookup is by immutable
lesson id + question number, then checked against the source fingerprint.
This module never changes generic correct(), exam keys, or learner records.
"""
import base64
import hashlib
import json
import re
from . import advanced_grammar_review as grammar
from . import advanced_lexical_review as lexical

SOURCE_SHA256 = 'da11d3a139490386f70007ecb270da50066cc6f4e1d64b332a29ea5d60c97870'
_FINGERPRINTS = base64.b64decode('''
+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
Bu3zXVHZdt7v+MEKw8NGlw==
''')

def _ids():
    for level,units,words in (('B1',45,112),('B2',48,132)):
        lessons=[f'c7-{level}-{n:02d}-{k}' for n in range(1,6) for k in (1,2)]
        lessons += [f'c7-{level}-{n:02d}-1' for n in range(11,96)]
        lessons += [f'c7492-{level}-{n:02d}' for n in range(1,units+1)]
        lessons += [f'c7-{level}-lex-{n:03d}' for n in range(1,words+1)]
        for rid in lessons:
            for n in (1,2):yield (rid,n)

KEYS=tuple(_ids())
ORDINAL={key:i for i,key in enumerate(KEYS,1)}
PREVIOUS=frozenset(range(505,565)) | frozenset((1,2,125,126,251,252,377,378,503,504,641,642,779,780,915,916,1053,1054))
assert len(KEYS)==1054 and len(ORDINAL)==1054 and len(PREVIOUS)==78
assert len(_FINGERPRINTS)==4*len(KEYS)

def _parse(lines):
    result={}
    for line in lines.splitlines():
        if not line.strip():continue
        i,value=line.split('|',1); i=int(i)
        if i in result:raise ValueError(f'Duplicate question ordinal {i}')
        result[i]=value
    return result

ALTS={i:s.split(';') for i,s in _parse(grammar.ALTERNATIVES+'\n'+lexical.ALTERNATIVES).items()}
ALTS[326].append('estimate')
ALTS.pop(739) # transparent is not merely clear
FORMS=_parse(grammar.FORM)
DISTINCTIONS=_parse(grammar.DISTINCTIONS)
DISTINCTIONS.update({
    326:'Measure, assess ve gauge ölçme/değerlendirmeyi; estimate yaklaşık tahmini anlatır. Deneme testi her iki amaçla kullanılabilir.',
    333:'Update bilgiyi günceller, replace eski bilgiyi yenisiyle değiştirir. Bu bağlamda ikisi de iletişim numarasını güncel tutar.',
    334:'Upgrade iyileştirme anlamı taşır; replace yalnızca değiştirme demektir ve daha iyi bir cihazı garanti etmez.',
    739:'Transparent ölçütlerin nasıl belirlendiğinin görünür olmasını, clear anlaşılabilir olmasını anlatır; bu soruda şeffaflık hedeflenir.',
    466:'Entirely/completely/wholly/totally bütünüyle anlamını verir. Türkçe ipucu İngilizce köprü cümlesiyle eşleştirildi.',
    488:'Otherwise ve or else önceki uyarıya uyulmazsa doğacak sonucu bağlar. Türkçe ipucu vapur bağlamına düzeltildi.',
    874:'Explain/clarify/describe yaklaşımları açıklamayı ifade eder. Illustrate özellikle örnekle açıklama vurgusu taşır; burada örnek zorunlu değil.',
    900:'Public accessibility ve public access kamunun erişim olanağını ifade eder. Product reliability ürün güvenilirliğidir.',
    937:'Initial ilk sıradaki, preliminary henüz kesinleşmemiş sonucu belirtir; Türkçe ipucu ilk sonucu hedefliyor.',
    1019:'Tentative sonuç geçici/çekinceli bir sonuçtur; kesin sonuç anlamına gelmez.',
})
ALTS[488]=['or else']
FORMS[739]='Seçim ölçütlerinin nasıl belirlendiğinin görünür olmasını ifade eden sıfatı kullan; yalnızca anlaşılır olmak yetmez.'
# Avoid revealing the missing word itself in an instruction. The full form
# remains in the post-answer explanation; specific prompts clarify ambiguity.
FORMS.update({
    33:'Tanımama koşulunda kapıyı açmama anlamını veren olumsuz koşul bağlacını kullan.',
    63:'İki seçenekten birini bağlayan ikinci bağlacı yaz.',
    64:'İki özelliği birlikte ifade eden ikinci bağlacı yaz.',
    80:'Olası bir duruma karşı önlem almayı bildiren iki sözcüklü bağlacı kullan; basit koşuldan farklıdır.',
    91:'Koşulları anlamama durumunda imzalamamayı bildiren olumsuz koşul bağlacını kullan.',
    104:'Tekil sayılabilir ismi tekrar etmeyen ikame sözcüğünü yaz.',
    117:'Birinci koşulda öngörülen sonucu gelecek zaman yardımcı fiiliyle kur; may yalnızca ihtimal bildirir.',
    135:'Olası iade gereksinimine karşı önlem bildiren iki sözcüklü bağlacı kullan.',
    136:'Olumsuz koşulu tek bir bağlaçla kur.',
    139:'Derece sözcüğü ve tekil sayılabilir isme uygun belirsiz artikel kullan.',
    140:'Much miktar sözcüğünden önce uygun derece zarfını yaz.',
    155:'Both ile iyelik grubunu bir edatla bağla; edatsız biçim de İngilizcede geçerlidir, bu kontrolde boşluk dolduruluyor.',
    157:'Olumlu deneyimde yeri bilinmeyen konumu belirten yer zarfını yaz.',
    180:'Be + sıfat + for ile sorumluluğu ifade et.',
    254:'Şartları olduğu gibi kabul etmek için uygun edatı kullan; birlikte şartları kararlaştırmak farklıdır.',
    272:'Önceden hazırlanma anlamındaki kalıbı tamamla; time sözcüğü zaten verilmiş.',
    585:'Güçlü geçmiş çıkarımını modal + have + üçüncü biçimle anlat; zayıf olasılık değil.',
    612:'Only after öne geldiğinde geçmiş zaman yardımcı fiiliyle devrik sıra kur.',
    622:'Should ile koşul devrikliğinde yalın fiil kullan.',
    626:'Regardless of ile iki olasılığı bağlayan sözcüğü kullan.',
    629:'İlk karşılaştırma öbeğine paralel ikinci karşılaştırma öbeğini yaz.',
    695:'Zayıflatmak değil, argümanı geçersiz kılmak anlamındaki hedef fiili yaz.',
    713:'Uzun vadede sürdürülebilme anlamındaki sıfatı yaz; kısa vadeli uygulanabilirlik değil.',
    726:'Faydalardan daha ağır basma anlamındaki hedef fiili kullan.',
    731:'Konuşmayı ölçmeye uygunluk ölçütünü anlat; tutarlı sonuç verme (güvenilirlik) başka bir ölçüttür.',
    755:'İlke düzeyindeki kabulü bildiren iki kelimeli kalıbı kullan; uygulama durumunu değil.',
    771:'Kanıtlamak ile göstermek arasında “yerine” karşıtlığını veren bağlayıcıyı kullan.',
})
DROP=set(map(int,lexical.DROP_ARTICLE.split()))-{868}
INDEFINITE=set(map(int,lexical.INDEFINITE.split()))
SPELL={i:tuple(s.split(':',1)) for i,s in _parse(lexical.SPELLING).items()}
CORRECTED={
    356: {'tr':'Trafikten kaçınmak için sabah saat altıda yola çıktık.'},
    361: {'before':'Even twenty minutes a day is a worthwhile amount of time to ',
          'tr':'Günde yirmi dakika bile yatırım yapmaya değer bir süredir.'},
    461: {'before':'Take the short lesson ',
          'tr':'Dilbilgisi notlarını okuduktan hemen sonra kısa ders testini çöz.'},
    466: {'tr':'Eski taş köprü 1924 yılında yerel zanaatkârlar tarafından bütünüyle yeniden inşa edildi.'},
    488: {'tr':'On dakika erken çık; aksi takdirde son akşam vapurunu kaçırabilirsin.'},
}
REJECTS={240:'realised',326:'memorise',333:'delete'}
LEXICAL=frozenset(i for i,(rid,_) in enumerate(KEYS,1) if '-lex-' in rid)
NEW=frozenset(range(1,len(KEYS)+1))-PREVIOUS
CHANGED=(set(ALTS)|set(FORMS)|set(CORRECTED)|set(DROP)|set(INDEFINITE)|set(SPELL)|set(DISTINCTIONS)|LEXICAL)&NEW
UNCHANGED=NEW-CHANGED
assert (set(ALTS)|set(FORMS)|set(CORRECTED)|set(DROP)|set(INDEFINITE)|set(SPELL)|set(DISTINCTIONS))<=NEW
assert len(NEW)==976

def canonical(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':')).encode('utf-8')

def source_row(record,number,example):
    return [record['id'],number,example.get('before',''),example['answer'],
            example.get('after',''),example.get('tr',''),example.get('wrong','')]

def validate_source(record,number,example):
    n=ORDINAL.get((record.get('id'),number))
    if n is None:return None
    if hashlib.sha256(canonical(source_row(record,number,example))).digest()[:4] != _FINGERPRINTS[(n-1)*4:n*4]:
        raise ValueError('Ders kontrolü değişti; incelenmiş cevap kararını yeniden doğrulayın.')
    return n

def _terms(record):
    rule=record.get('rule','')
    if 'altı ifadeyi bağlamıyla öğren. ' not in rule:return {}
    text=rule.split('altı ifadeyi bağlamıyla öğren. ',1)[1].split(' Her ifadenin',1)[0].rstrip('.')
    terms={}
    last=None
    for part in text.split('; '):
        if ' = ' in part:
            key,gloss=part.split(' = ',1)
            if key in terms:raise ValueError('Tekrarlanan ders hedefi.')
            terms[key]=gloss;last=key
        elif last is not None:
            # Some Turkish glosses contain semicolon-separated senses.
            terms[last]+='; '+part
        else:raise ValueError('Geçersiz ders hedefi.')
    if len(terms)!=6:raise ValueError('Altı ders hedefi bekleniyor.')
    return terms

def _variants(n,target,normalize):
    answers=[target]+ALTS.get(n,[])
    # Specific article/spelling decisions for this item only.
    if n in DROP:
        answers += [s.replace(' the ',' ',1) for s in answers.copy() if ' the ' in s]
    if n in INDEFINITE:
        for s in answers.copy():
            if ' the ' in s:
                tail=s.split(' the ',1)[1]
                article='an' if tail[0].lower() in 'aeiou' else 'a'
                answers.append(s.replace(' the ',f' {article} ',1))
    if n in SPELL:
        old,new=SPELL[n]
        answers += [s.replace(old,new) for s in answers.copy() if old in s]
    seen={normalize(target)}
    result=[]
    for s in answers[1:]:
        k=normalize(s)
        if k and k not in seen:
            result.append(s);seen.add(k)
    return result

def review_question(record,number,example,normalize):
    """Return only reviewed changes; unchanged questions keep their original key."""
    n=validate_source(record,number,example)
    if n is None or n not in CHANGED:return None
    target=example['answer']
    source=[example.get('before',''),target,example.get('after',''),example.get('tr','')]
    fix=CORRECTED.get(n,{})
    before=fix.get('before',source[0]);after=fix.get('after',source[2]);meaning=fix.get('tr',source[3])
    alternatives=_variants(n,target,normalize)
    terms=_terms(record) if n in LEXICAL else {}
    if n in LEXICAL and normalize(target) not in {normalize(k) for k in terms}:
        raise ValueError('Hedef kelime dersin altı ifadesinde bulunamadı.')
    form=FORMS.get(n)
    if form:
        # Exact key must not appear as an answer cue. Keep the detailed form
        # explanation after the answer when the missing word would be exposed.
        instruction=form
        if re.search(r'(?<!\w)'+re.escape(normalize(target))+r'(?!\w)',normalize(form)):
            instruction='Bu kontrolde ders başlığındaki hedef yapıyı boşluğa uygun biçimde tamamla.'
        mode='form'
    elif n in LEXICAL:
        if alternatives:
            instruction='Derste öğrenilen hedef ifadeyi veya bu cümlede aynı anlamı veren kabul edilen doğal biçimini yaz.'
            mode='lexical-meaning'
        else:
            instruction='Bu bir hedef kelime kontrolü: derste öğretilen altı ifadeden bağlama uyanı yaz.'
            mode='lexical-target'
    else:
        instruction='Türkçe anlamı koruyarak cümleyi dilbilgisine uygun tamamla.'
        mode='meaning'
    why=DISTINCTIONS.get(n)
    if not why:
        if form:why=form
        elif alternatives:
            why='Bu cümlede '+ ' / '.join([target]+alternatives[:4])+' hedef anlamı karşılar: '+meaning
        else:
            why='Bu kontrolün hedef ifadesi '+target+'; Türkçe bağlamı: '+meaning
    if n in DROP or n in INDEFINITE:
        why+=' Türkçe belirli bir nesne/grup zorunlu kılmadığından bu soruda uygun artikel varyantları da kabul edilir.'
    if n in SPELL:why+=' Britanya ve Amerikan yazım biçimleri kabul edilir.'
    if terms:
        gloss=next((v for k,v in terms.items() if normalize(k)==normalize(target)),None)
        if gloss:why+=' Ders hedefi: '+target+' = '+gloss+'.'
    reject=REJECTS.get(n,example.get('wrong',''))
    if not reject or normalize(reject) in {normalize(s) for s in [target]+alternatives}:
        raise ValueError(f'İncelenmiş karşı örnek geçersiz: {record["id"]}/{number}')
    if terms:
        other=next((v for k,v in terms.items() if normalize(k)==normalize(reject)),None)
        if other:why+=' Karşı örnekte '+reject+' = '+other+'; bu, hedef anlamdan farklıdır.'
    return {'source':source,'alternatives':alternatives,'instruction':instruction,'explanation':why,
            'reject':reject,'before':before,'after':after,'meaning':meaning,'mode':mode,'ordinal':n}

def review_rows(content):
    """Full, reproducible audit export with actual original and compiled items."""
    from .engine import normalize
    from .advanced_checks import CHECKS
    from .practice import practice_questions
    rows=[];sources=[]
    for rid,raw in content.db.execute("SELECT id,payload FROM records WHERE category='lesson' AND level IN ('B1','B2') ORDER BY level,seq"):
        record=json.loads(raw)
        questions=practice_questions('lesson',record)
        for number,(e,q) in enumerate(zip(record['examples'][-2:],questions),1):
            n=validate_source(record,number,e)
            assert n==len(rows)+1
            sources.append(source_row(record,number,e))
            prior=CHECKS.get(f'{rid}:{number}')
            current=review_question(record,number,e,normalize)
            review=prior or current
            rows.append({'ordinal':n,'id':rid,'check':number,'level':record['level'],
                         'title':record['title'],'original_hint':e.get('tr',''),
                         'original_gap':e.get('before','')+'___'+e.get('after',''),
                         'original_key':e['answer'],'original_counterexample':e.get('wrong',''),
                         'decision':'changed' if review else 'retained',
                         'review_round':'previous' if n in PREVIOUS else 'remaining-976',
                         'objective':(review.get('mode','previous-item-review') if review else 'original structure/term retained'),
                         'student_solution':q['answers'][1] if len(q['answers'])>1 else q['answers'][0],
                         'accepted':q['answers'],'prompt_after':q['prompt'],
                         'reason':(review['explanation'] if review else 'Hedef anlam, cümle ve anahtar bu kontrolde uyumlu; mevcut cevap anahtarı korunur.'),
                         'reject':review['reject'] if review else e.get('wrong','')})
    assert len(rows)==1054
    assert hashlib.sha256(canonical(sources)).hexdigest()==SOURCE_SHA256
    return rows
