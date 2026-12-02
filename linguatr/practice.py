"""Compile objective practice tasks without Qt or access to student data."""
import random
import re
from .engine import lesson_questions, options_question, normalize


def requires_audio(category, record, phase=''):
    return (category == 'exam' and phase == 'listening' or
            category == 'immersion' and record.get('kind') != 'reading' or
            category == 'context' and record.get('kind') in ('dinleme', 'dictation'))


DICTATION_TITLE='Dikte · Dinle ve yaz'
DICTATION_INSTRUCTION='Kaydın ilk cümlesini dinle ve İngilizce yaz. İlk cümleden sonra duraklatıp yazmaya geçebilirsin. Örnek metin cevaptan sonra açılır.'

def dictation_pause_ready(category,record,*,view,audio_mode,paused,position_ms,has_error):
    """Self-reported first-sentence practice; never a completed listening exam."""
    return (category=='context' and record.get('kind')=='dictation'
            and view=='detail' and audio_mode=='content' and paused
            and position_ms>0 and not has_error)

def dictation_source_relation(expected,source):
    """Check authored source prefix, allowing a dialogue speaker label."""
    if expected and source.startswith(expected):return 'initial_sentence'
    # Only remove an initial speaker marker, not arbitrary interior text.
    spoken=re.sub(r'^[^:\n]{1,30}:\s*','',source,count=1)
    if expected and spoken.startswith(expected) and spoken!=source:return 'initial_sentence_after_label'
    return 'needs_review'

def dictation_prompt(record):
    """Never show the transcription as an exercise prompt."""
    prompt=str(record.get('prompt','')).strip()
    answers=record.get('accept') or [record.get('correct','')]
    key=normalize(prompt)
    if not key or any(normalize(a) and normalize(a) in key for a in answers):
        return DICTATION_INSTRUCTION
    return prompt

def practice_questions(category, record, phase=''):
    if category == 'lesson':
        return lesson_questions(record)
    if category == 'immersion':
        return [options_question(q) for q in record['questions']]
    if category == 'exam':
        if phase not in ('reading','listening'):
            raise ValueError('Geçersiz sınav bölümü')
        from .exam_guidance import objective_prompt
        questions=[options_question(q) for q in record['r' if phase == 'reading' else 'l']]
        for index,q in enumerate(questions):
            q['prompt']=objective_prompt(record,phase,index,q['prompt'])
        return questions
    if category=='context' and record.get('kind')=='dictation':
        if record.get('options'):
            raise ValueError('Dikte serbest metin yanıtı gerektirir.')
        return [{'prompt':dictation_prompt(record),'answers':record.get('accept') or [record['correct']],
                 'why':record.get('why',''),'dictation':True}]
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
