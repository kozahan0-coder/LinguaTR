"""Guided practice for legacy lessons without rewriting the source curriculum.

Use only teaching examples, never the two scored lesson-check examples.
Supplementary tasks are not scored and do not claim to be authored contrasts.
"""
from .engine import LEVELS
from .unit_practice import UNIT_PRACTICE

GUIDANCE={
    'A0':('1 kısa İngilizce cümle yaz. Örnekteki yapıyı koru; yalnızca anlamını bildiğin bir kelimeyi değiştir.',
          'Cümleyi sesli oku. Özne ve fiili kontrol et; Türkçe anlamını söyle.'),
    'A1':('Günlük hayatından 2 kısa İngilizce cümle yaz. Örnekteki yapıyı kendi durumuna uyarla.',
          'Özne, fiil biçimi ve kelime sırasını kontrol et. Cümlelerin Türkçe anlamını söyle.'),
    'A2':('Kendi hayatından 3 bağlantılı cümle yaz. Örnekteki yapıyı yeni bir durumda kullan.',
          'Zaman, özne-fiil uyumu ve cümleler arasındaki anlam bağlantısını kontrol et.'),
    'B1':('Konuya uygun kısa bir paragraf yaz. Örnekteki yapıyı en az iki farklı cümlede kullan.',
          'Yapının anlamı, bağlamı ve cümleler arasındaki bağlantıyı kontrol et.'),
    'B2':('Yapıyı iki farklı bağlamda kullanarak kısa bir paragraf yaz; seçimlerinin anlam farkını açıkla.',
          'Dilbilgisi, bağlam, üslup ve anlam doğruluğunu kontrol et.'),
}


def filled(value):
    return isinstance(value,str) and bool(value.strip())


def study_support(record):
    """Return labelled, optional scaffolding; preserve all authored fields."""
    level=record['level']
    if level not in LEVELS:raise ValueError('Geçersiz ders seviyesi')
    unit = UNIT_PRACTICE.get(record.get('group'))
    if unit:
        contrast, task, check = unit
        supplements = (
            ('contrast', 'Ünitede anlam farkı', contrast),
            ('task', 'Rehberli üretim · ünite uygulaması (isteğe bağlı)', task),
            ('criteria', 'Öz kontrol (puanlanmaz)', check),
        )
        return [f'{label}: {text}' for field, label, text in supplements
                if not filled(record.get(field))]
    teaching=record['examples'][:-2]
    rendered=[''.join(str(x.get(k,'')) for k in ('before','answer','after')) for x in teaching[:2]]
    task,check=GUIDANCE[level]
    blocks=[]
    if not filled(record.get('contrast')):
        text='Örnekleri incele: '
        if len(rendered)>1:
            text+='İlk iki öğretim örneğinin ortak yapısını ve değişen kelimelerini bul.'
        else:
            text+='Öğretim örneğinde özneyi, fiili ve konunun hedef yapısını bul.'
        blocks.append(text+' Kural ile örnek arasındaki bağlantıyı açıkla.')
    if not filled(record.get('task')):
        blocks.append('Rehberli üretim (isteğe bağlı): '+task)
    if not filled(record.get('criteria')):
        blocks.append('Öz kontrol (puanlanmaz): '+check+' Emin olmadığın noktayı öğretmene sor.')
    return blocks
