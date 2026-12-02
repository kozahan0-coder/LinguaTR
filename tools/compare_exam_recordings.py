"""Build two source-preserving listening alternatives for blinded review.

Audit artifact only: never write to content/, audio/, student profiles, or release
assets. Both original and candidate MP3s are decoded and transcribed without
feeding reference text to the ASR engines. No automatic replacement.
"""
import argparse
import hashlib
import html
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr.engine import Content
from linguatr.downloads import install_model, spec
from linguatr.speech import synthesis_command
from linguatr.exam_guidance import FORM_GUIDE
from linguatr.practice import practice_questions
from tools.audit_exam_audio import install_small, transcribe, compare, evidence_present, words, SMALL_SHA256
from tools.listening_review import digest

TARGETS={
    'B1-1': {'original_sha256':'f6c05a7636cbbb41550b98a1263a4232d84d5240e27aca8115ad1a44ab3c9a6d','focus':1},
    'B1-3': {'original_sha256':'26d39b10b1be4e922fd4888937fc5b051c651aebae145ef5ffb34dfb8f49301d','focus':3},
}

def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check_original(r,mp3):
    target=TARGETS[r['id']]
    if file_sha(mp3)!=target['original_sha256'] or Path(mp3).stem!=target['original_sha256']:
        raise ValueError('Original audio identity changed; re-audit first')
    if any(span not in r['listening'] for span in FORM_GUIDE[r['id']]['listening_evidence']):
        raise ValueError('Source evidence changed; re-audit first')
    return target

def run_ffmpeg(src,dst,encode=False):
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',str(src),'-ac','1']
    if encode:cmd+=['-ar','22050','-c:a','libmp3lame','-b:a','96k','-map_metadata','-1']
    else:cmd+=['-ar','16000','-c:a','pcm_s16le']
    subprocess.run(cmd+[str(dst)],check=True,timeout=60)

def make_candidate(record,voice,wav,mp3):
    # Same authored script, no added hints, no changed questions.
    exe,args,data=synthesis_command('',str(voice),record['listening'],wav)
    subprocess.run([exe,*args,'--length_scale','1.12','--sentence_silence','0.40'],
                   cwd=Path(exe).parent,input=data,check=True,timeout=120,
                   stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    run_ffmpeg(wav,mp3,encode=True)

def assess(record,mp3,models,tmp,label):
    pcm=tmp/(label+'.wav')
    run_ffmpeg(mp3,pcm)
    with wave.open(str(pcm),'rb') as w:
        duration=w.getnframes()/w.getframerate()
    if not 0.25<=duration<=95:raise ValueError('Invalid audio duration')
    evidence=FORM_GUIDE[record['id']]['listening_evidence']
    result={'sha256':file_sha(mp3),'seconds':round(duration,2),
            'script_words_per_minute':round(60*len(words(record['listening']))/duration,1)}
    for name,model in models.items():
        heard=transcribe(model,pcm,tmp/(label+'-'+name))
        score,diffs=compare(record['listening'],heard)
        result[name]={'asr':heard,'token_similarity':score,'differences':diffs,
                      'literal_evidence':[evidence_present(span,heard) for span in evidence]}
    return result

def decision(original,candidate,focus):
    old=sum(original[m]['literal_evidence'].count(True) for m in ('tiny','small'))
    new=sum(candidate[m]['literal_evidence'].count(True) for m in ('tiny','small'))
    all_spans=all(all(candidate[m]['literal_evidence']) for m in ('tiny','small'))
    focus_hit=all(candidate[m]['literal_evidence'][focus-1] for m in ('tiny','small'))
    return {'original_matches':old,'candidate_matches':new,
            'focus_both_literal':focus_hit,'all_six_literal':all_spans,
            'eligible_for_human_comparison':all_spans and new>old,
            'replacement_authorized':False}

def blind_form(record):
    qs=practice_questions('exam',record,'listening')
    return {'id':record['id'],'tracks':[record['id']+'-A.mp3',record['id']+'-B.mp3'],
            'questions':[{'number':i+1,'prompt':q['prompt'],'options':sorted(q['options'])}
                         for i,q in enumerate(qs)]}

def export_blind(forms,folder):
    packet={'schema':'linguatr-audio-ab-v1','forms':forms}
    packet['packet_sha256']=digest(packet)
    (folder/'packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8')
    esc=html.escape
    lines=['<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>LinguaTR – B1 dinleme A/B karşılaştırması</title>',
           '<style>body{font:16px/1.6 system-ui,sans-serif;max-width:880px;margin:32px auto;padding:16px}section{border:1px solid #aaa;border-radius:12px;padding:20px;margin:20px 0}audio,textarea{width:100%}textarea{min-height:64px}label{display:block;margin:8px 0}</style>',
           '<h1>B1 dinleme A/B karşılaştırması</h1>',
           '<p>İki formun her birinde aynı içerik için iki farklı kayıt bulunuyor. Kaynak metin ve cevap anahtarı gizli. Önce bir kaydı dinleyip yanıt ve duyduğunuz ifadeyi yazın; ardından diğer kaydı aynı şekilde inceleyin. İkinci dinlemedeki öğrenme etkisini not edin. Hangi sesin daha doğal ve B1 düzeyine uygun olduğunu ayrıca değerlendirin. Bu bir sınav değil, kayıt incelemesidir.</p>',
           '<label>Değerlendirici kodu <input id="reviewer" maxlength="48"></label>']
    for f in forms:
        rid=esc(f['id'])
        lines.append(f'<section><h2>{rid}</h2>')
        for i,track in enumerate(f['tracks']):
            name='AB'[i]
            lines.append(f'<h3>Kayıt {name}</h3><audio controls preload="none" src="{esc(track,quote=True)}"></audio>')
            for q in f['questions']:
                field=f"{rid}-{name}-{q['number']}"
                lines.append(f'<fieldset><legend>{q["number"]}. {esc(q["prompt"])}</legend>')
                lines.append(f'<select id="{field}-answer"><option value="">Seçiniz</option>')
                lines += [f'<option value="{esc(o,quote=True)}">{esc(o)}</option>' for o in q['options']]
                lines.append('<option value="__unclear__">Duyamadım / emin değilim</option></select>')
                lines.append(f'<label>Duyulan ifade veya belirsizlik ve zaman<textarea id="{field}-evidence" maxlength="1000"></textarea></label></fieldset>')
            lines.append(f'<label>Hız, telaffuz, doğallık, anlaşılabilirlik<textarea id="{rid}-{name}-notes" maxlength="2000"></textarea></label>')
        lines.append(f'<label>Tercih ve gerekçesi (A/B/eşit; hangi sırayla dinlediniz?)<textarea id="{rid}-preference" maxlength="2000"></textarea></label></section>')
    # No network or external assets. Export review fields only; no score.
    lines += [f'<button id="save">İnceleme JSON kaydet</button><p>Paket kimliği: {packet["packet_sha256"]}</p>',
              '<script>"use strict";document.getElementById("save").onclick=()=>{const fields=Object.fromEntries([...document.querySelectorAll("input,select,textarea")].map(x=>[x.id,x.value]));const data={schema:"linguatr-audio-ab-v1",packet_sha256:'+json.dumps(packet['packet_sha256'])+',fields};const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=u;a.download="B1-dinleme-AB.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};</script></html>']
    (folder/'index.html').write_text('\n'.join(lines),encoding='utf-8')
    return packet

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True);p.add_argument('--blind-output',type=Path,required=True)
    args=p.parse_args()
    out=args.output.resolve();blind=args.blind_output.resolve()
    if out==blind or ROOT in out.parents or ROOT in blind.parents or out==ROOT or blind==ROOT:
        raise ValueError('Use separate output folders outside the source tree')
    out.mkdir(parents=True,exist_ok=True);blind.mkdir(parents=True,exist_ok=True)
    c=Content(ROOT/'content/curriculum.sqlite3')
    results=[];forms=[]
    try:
        with tempfile.TemporaryDirectory(prefix='exam-ab-') as temp:
            tmp=Path(temp)
            models={'tiny':install_model('whisper',tmp/'models'),
                    'small':install_small(tmp/'models')}
            voice=install_model('piper',tmp/'models')
            for index,(rid,target) in enumerate(TARGETS.items()):
                record=c.get('exam',rid);original=c.audio_file('exam',rid,ROOT/'audio')
                if original is None:raise ValueError(f'{rid}: missing audio')
                check_original(record,original)
                candidate=tmp/(rid+'-candidate.mp3')
                make_candidate(record,voice,tmp/(rid+'-synth.wav'),candidate)
                a=assess(record,original,models,tmp,rid+'-original')
                b=assess(record,candidate,models,tmp,rid+'-candidate')
                mapping={'A':'original','B':'candidate'} if index%2==0 else {'A':'candidate','B':'original'}
                f=blind_form(record)
                for label,filename in zip('AB',f['tracks']):
                    shutil.copyfile(original if mapping[label]=='original' else candidate,blind/filename)
                forms.append(f)
                row={'id':rid,'source_sha256':hashlib.sha256(record['listening'].encode('utf-8')).hexdigest(),
                     'focus_question':target['focus'],'source_script':record['listening'],
                     'original':a,'candidate':b,'blind_mapping':mapping,
                     'decision':decision(a,b,target['focus'])}
                results.append(row)
                print(json.dumps(row,ensure_ascii=True),flush=True)
    finally:c.close()
    packet=export_blind(forms,blind)
    report={'packet_sha256':packet['packet_sha256'],'piper_model_sha256':spec('piper')[1],
            'piper_config_sha256':spec('piper-config')[1],'small_model_sha256':SMALL_SHA256,
            'length_scale':1.12,'sentence_silence':0.40,'items':results,
            'limitation':'ASR comparison only. No human review, no automatic replacement or learner scoring.'}
    (out/'candidate-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Audio candidate summary: '+json.dumps({r['id']:r['decision'] for r in results},ensure_ascii=True))
if __name__=='__main__':main()
