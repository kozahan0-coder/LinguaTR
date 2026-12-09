"""Compile objective practice tasks without Qt or access to student data."""
import random
from .engine import normalize, options_question


def lesson_questions(record):
    questions = []
    from .advanced_checks import CHECKS
    from .advanced_review import review_question
    for number,example in enumerate(record['examples'][-2:],1):
        before = example.get('before', '')
        after = example.get('after', '')
        target = example['answer']
        gap = before + '___' + after
        meaning = example.get('tr', '').strip()
        prompt = f'{meaning}\n{gap}' if meaning else gap
        question={
            'kind': 'gap',
            'prompt': prompt,
            'answers': [target],
            'why': 'Örnek cümle: ' + before + target + after,
        }
        review=CHECKS.get(f"{record.get('id','')}:{number}") if record.get('level') in ('B1','B2') else None
        if not review and record.get('level') in ('B1','B2'):
            review=review_question(record,number,example,normalize)
        if review:
            if [before,target,after,example.get('tr','')]!=review['source']:
                raise ValueError('Ders kontrolü değişti; incelenmiş cevap kararını yeniden doğrulayın.')
            before=review.get('before',before);after=review.get('after',after)
            meaning=review.get('meaning',meaning);gap=before+'___'+after
            question['prompt']=f"{meaning}\n{review['instruction']}\n{gap}"
            question['answers']+=review['alternatives']
            question['why']='Örnek cümle: '+before+target+after+'\n'+review['explanation']
            question['reviewed_parts']=(before,after)
            question['review_mode']=review.get('mode','reviewed')
        question['frame'] = (before, after)
        if record.get('id') == 'c7-A0-03-5':  # Kısaltmalar explicitly teaches the apostrophe.
            question['exact_form'] = True
            question['prompt'] = 'Özne ve fiilin kısaltılmış biçimini yaz.\n' + question['prompt']
        questions.append(question)
    questions.extend(_reinforcement(record['examples'][:-2]))
    return questions


def _reinforcement(teaching):
    """Use teaching examples for meaning and reconstruction, after the original checks."""
    if not teaching:
        return []

    def sentence(row):
        return (row.get('before', '') + row['answer'] + row.get('after', '')).strip()

    questions = []
    example = teaching[0]
    meaning = example.get('tr', '').strip()
    choices = {normalize(meaning): meaning} if meaning else {}
    for row in teaching[1:]:
        other = row.get('tr', '').strip()
        if other and normalize(sentence(row)) != normalize(sentence(example)):
            choices.setdefault(normalize(other), other)
    if meaning and len(choices) >= 2:
        options = list(choices.values())[:3]
        random.shuffle(options)
        questions.append({'kind': 'meaning', 'prompt': 'Cümle hangi anlamı veriyor?\n' + sentence(example),
                          'answers': [meaning], 'options': options, 'why': meaning})

    for row in teaching[1:] or teaching:
        english = sentence(row)
        words = english.split()
        if len(set(words)) < 2:
            continue
        # Group long sentences into at most four pieces to bound typing and memory load.
        size = (len(words) + 3) // 4
        chunks = [' '.join(words[i:i + size]) for i in range(0, len(words), size)]
        mixed = chunks.copy()
        random.shuffle(mixed)
        if mixed == chunks:
            mixed = chunks[1:] + chunks[:1]
        prompt = 'Parçaları dersteki sıraya koy ve İngilizce cümlenin tamamını yaz.'
        questions.append({'kind': 'order', 'prompt': '\n'.join([prompt, row.get('tr', ''), ' / '.join(mixed)]),
                          'answers': [english], 'why': 'Örnek cümle: ' + english})
        break
    return questions

def requires_audio(category, record, phase=''):
    return (category == 'exam' and phase == 'listening' or
            category == 'immersion' and record.get('kind') != 'reading' or
            category == 'context' and record.get('kind') in ('dinleme', 'dictation'))


def practice_questions(category, record, phase=''):
    if category == 'lesson':
        return lesson_questions(record)
    if category == 'immersion':
        return [options_question(q) for q in record['questions']]
    if category == 'exam':
        if phase not in ('reading','listening'):
            raise ValueError('Geçersiz sınav bölümü')
        return [options_question(q) for q in record['r' if phase == 'reading' else 'l']]
    if category == 'placement' or (category == 'context' and record.get('options')):
        return [options_question(record)]
    if category == 'context' and record.get('correct') is not None:
        return [{'prompt':record.get('prompt',''), 'answers':record.get('accept') or [record['correct']], 'why':record.get('why','')}]
    if record.get('answers'):
        prompt=record.get('prompt',''); choices=list(record.get('choices',[])); random.shuffle(choices)
        if record.get('kind')=='order' and not prompt:
            words=record['answers'][0].split(); random.shuffle(words); prompt=' / '.join(words)
        # Keep the task instruction on the answer screen (especially full-sentence tasks).
        prompt='\n'.join(filter(None,[record.get('task',''),prompt]))
        return [{'prompt':prompt, 'answers':record['answers'], 'options':choices,'why':record.get('why','')}]
    raise ValueError('Bu etkinlikte nesnel alıştırma bulunmuyor.')


def audio_route(category,record,rid,phase=''):
    """Resolve the same logical audio source for the audit and UI."""
    if not requires_audio(category,record,phase):return ('none',None)
    if category=='context':
        if record.get('kind')=='dinleme':
            text=record.get('context','')
            return ('tts',None) if isinstance(text,str) and text.strip() and len(text)<=6000 else ('invalid_tts',None)
        if record.get('kind')=='dictation':
            source=record.get('sourceId')
            return ('packaged','immersion:'+source) if isinstance(source,str) and source else ('invalid_reference',None)
    return ('packaged',category+':'+rid)
