"""Audit the actual 30 bundled examination MP3s using a pinned offline model.

This is an ASR comparison, not a human listening-quality certification.
Never modify original audio, source scripts, question keys or learner data.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import wave
from difflib import SequenceMatcher
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr.engine import Content
from linguatr.downloads import install_model
from linguatr.speech import whisper_command,read_transcript
from linguatr.exam_guidance import FORM_GUIDE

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

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    c=Content(ROOT/'content/curriculum.sqlite3')
    results=[]
    try:
        with tempfile.TemporaryDirectory(prefix='exam-audio-') as tmp:
            tmp=Path(tmp)
            model=install_model('whisper',tmp/'model')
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
                exe,argv=whisper_command('',str(model),wav,tmp/rid)
                subprocess.run([exe,*argv,'-t','4'],check=True,timeout=120,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                transcript=read_transcript(tmp/(rid+'.txt'))
                score,diff=compare(r['listening'],transcript)
                item={'id':rid,'mp3':audio.name,'sha256':digest,'seconds':round(duration,2),
                      'script':r['listening'],'asr':transcript,'token_similarity':score,'differences':diff,
                      'reviewer_evidence':FORM_GUIDE[rid]['listening_evidence'],
                      'human_listening_review':'pending'}
                results.append(item)
                print(json.dumps(item,ensure_ascii=True),flush=True)
            assert len(results)==30 and len({x['id'] for x in results})==30
    finally:c.close()
    (args.output/'exam-audio-review.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'decoded':len(results),'below_0_85': [r['id'] for r in results if r['token_similarity']<.85],
             'human_review':'pending; ASR is not proof of intelligibility or exact semantic match'}
    (args.output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Exam audio audit: '+json.dumps(summary,ensure_ascii=True))

if __name__=='__main__':main()
