"""Audit the actual 30 bundled examination MP3s using a pinned offline model.

This is an ASR comparison, not a human listening-quality certification.
Never modify original audio, source scripts, question keys or learner data.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from difflib import SequenceMatcher
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr.engine import Content
from linguatr.downloads import install_model, verify
from linguatr.speech import whisper_command,read_transcript
from linguatr.exam_guidance import FORM_GUIDE
from linguatr.practice import practice_questions

def words(text):
    # Ignore punctuation/case, but preserve numerals and negatives.
    return re.findall(r"[a-z0-9]+",text.casefold())

def compare(expected,heard):
    a,b=words(expected),words(heard)
    matcher=SequenceMatcher(None,a,b,autojunk=False)
    return round(matcher.ratio(),4),[
        {'expected':' '.join(a[i:j]),'heard':' '.join(b[k:l]),'operation':op}
        for op,i,j,k,l in matcher.get_opcodes() if op!='equal'
    ]

# Audit-only model: never added to the student's download menu or installer.
SMALL_URL = 'https://huggingface.co/ggerganov/whisper.cpp/resolve/c521a4b02f422512d734391fdf08bb08c0862f68/ggml-small.en.bin'
SMALL_SHA256 = 'c6138d6d58ecc8322097e0f987c32f1be8bb0a18532a3f88f734d1bbf9c41e5d'
SMALL_MAX = 500_000_000

def install_small(root):
    root.mkdir(parents=True,exist_ok=True)
    target=root/'ggml-small.en.bin'
    subprocess.run(['curl','--fail','--location','--silent','--show-error',
                    '--proto','=https','--proto-redir','=https','--retry','2',
                    '--max-time','240','--max-filesize',str(SMALL_MAX),
                    '--output',str(target),SMALL_URL],check=True,timeout=780)
    verify(target,SMALL_SHA256,SMALL_MAX,gguf=False)
    return target

# Equivalence for review evidence only; not used for student answer scoring.
NUMBERS = dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(),map(str,range(20))))
NUMBERS.update({'twenty':'20','thirty':'30','forty':'40','fifty':'50','sixty':'60','seventy':'70','eighty':'80','ninety':'90'})

def evidence_tokens(text):
    # Join neither negations nor homophones; only replace number word tokens.
    return [NUMBERS.get(w,w) for w in words(text)]

def evidence_present(span,transcript):
    needle=evidence_tokens(span)
    hay=evidence_tokens(transcript)
    return bool(needle) and any(hay[i:i+len(needle)]==needle for i in range(len(hay)-len(needle)+1))

def review_status(tiny,small):
    if tiny and small:return 'both_literal'
    if small:return 'small_only'
    if tiny:return 'tiny_only'
    return 'neither_literal'

def transcribe(model,wav,output):
    exe,argv=whisper_command('',str(model),wav,output)
    subprocess.run([exe,*argv,'-t','4'],check=True,timeout=240,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    return read_transcript(Path(str(output)+'.txt'))

def blind_item(r):
    # Source transcript, evidence spans and keys deliberately excluded.
    return {'id':r['id'],'level':r['level'],'audio':r['id']+'.mp3',
            'questions':[{'number':i+1,'prompt':q['prompt'],'options':q['options']}
                         for i,q in enumerate(practice_questions('exam',r,'listening'))],
            'review':{'answers':['','',''],'heard_phrases':['','',''],
                      'unclear_words_or_timestamps':'','pace':'','pronunciation':'','notes':''}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--blind-output',type=Path)
    p.add_argument('--compare-small',action='store_true')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    if args.blind_output:
        args.blind_output.mkdir(parents=True,exist_ok=True)
    c=Content(ROOT/'content/curriculum.sqlite3')
    results=[];blind=[]
    try:
        with tempfile.TemporaryDirectory(prefix='exam-audio-') as tmp:
            tmp=Path(tmp)
            model=install_model('whisper',tmp/'model')
            small=install_small(tmp/'model') if args.compare_small else None
            for row in c.db.execute("SELECT id,payload FROM records WHERE category='exam' ORDER BY level,seq"):
                rid,raw=row
                r=json.loads(raw)
                audio=c.audio_file('exam',rid,ROOT/'audio')
                if audio is None:raise ValueError(f'{rid}: no audio')
                digest=hashlib.sha256(audio.read_bytes()).hexdigest()
                if digest!=audio.stem:raise ValueError(f'{rid}: hash mismatch')
                wav=tmp/(rid+'.wav')
                subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(audio),'-ac','1','-ar','16000','-c:a','pcm_s16le',str(wav)],check=True,timeout=60)
                with wave.open(str(wav),'rb') as w:
                    duration=w.getnframes()/w.getframerate()
                transcript=transcribe(model,wav,tmp/(rid+'-tiny'))
                score,diff=compare(r['listening'],transcript)
                item={'id':rid,'mp3':audio.name,'sha256':digest,'seconds':round(duration,2),
                      'script':r['listening'],'asr':transcript,'token_similarity':score,'differences':diff,
                      'reviewer_evidence':FORM_GUIDE[rid]['listening_evidence'],
                      'human_listening_review':'pending'}
                if small:
                    stronger=transcribe(small,wav,tmp/(rid+'-small'))
                    small_score,small_diff=compare(r['listening'],stronger)
                    item['small_en']={'asr':stronger,'token_similarity':small_score,'differences':small_diff}
                    item['question_evidence']=[
                        {'number':i+1,'expected_span':span,
                         'status':review_status(evidence_present(span,transcript),evidence_present(span,stronger))}
                        for i,span in enumerate(item['reviewer_evidence'])]
                results.append(item)
                if args.blind_output:
                    shutil.copyfile(audio,args.blind_output/(rid+'.mp3'))
                    blind.append(blind_item(r))
                print(json.dumps(item,ensure_ascii=True),flush=True)
            assert len(results)==30 and len({x['id'] for x in results})==30
    finally:c.close()
    (args.output/'exam-audio-review.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'decoded':len(results),'below_0_85': [r['id'] for r in results if r['token_similarity']<.85],
             'human_review':'pending; ASR is not proof of intelligibility or exact semantic match'}
    if args.compare_small:
        from collections import Counter
        summary.update({'small_model_sha256':SMALL_SHA256,
                        'small_below_0_85':[r['id'] for r in results if r['small_en']['token_similarity']<.85],
                        'evidence_status_counts':dict(Counter(q['status'] for r in results for q in r['question_evidence'])),
                        'neither_literal':[f"{r['id']}/{q['number']}" for r in results for q in r['question_evidence'] if q['status']=='neither_literal'],
                        'small_only':[f"{r['id']}/{q['number']}" for r in results for q in r['question_evidence'] if q['status']=='small_only']})
        assert sum(summary['evidence_status_counts'].values())==90
    (args.output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    if args.blind_output:
        (args.blind_output/'sorular.json').write_text(json.dumps(blind,ensure_ascii=False,indent=2),encoding='utf-8')
        lines=['# Bağımsız dinleme incelemesi','',
               'Her formun kendi MP3 dosyasını dinleyin. Kaynak metin ve cevap anahtarı bu pakette bulunmaz.',
               'İlk dinlemede cevabınızı, duyduğunuz kanıtı ve anlaşılmayan bölümlerin zamanını not edin.',
               'İkinci dinlemede gerekirse doğrulayın; hız, telaffuz, ses kalitesi ve düzeye uygunluğu ayrıca değerlendirin.',
               'İki değerlendirici ayrı doldurmalı; cevap anahtarı ancak bağımsız kayıt tamamlandıktan sonra karşılaştırılmalı.',
               'ASR karşılaştırması insan dinlemesi yerine geçmez.','']
        for form in blind:
            lines += [f"## {form['id']} ({form['audio']})",'']
            for q in form['questions']:
                lines += [f"{q['number']}. {q['prompt']}",
                          'Seçenekler: '+' / '.join(q['options']),
                          'Cevap: __________ | Duyulan ifade/zaman: __________','']
            lines += ['Hız / telaffuz / anlaşılabilirlik / ek not: ____________________','']
        (args.blind_output/'INCELEME.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Exam audio audit: '+json.dumps(summary,ensure_ascii=True))

if __name__=='__main__':main()
