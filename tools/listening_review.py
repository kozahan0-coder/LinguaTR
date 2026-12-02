"""Offline, answer-blind listening review; no learner scores are written."""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr.engine import Content,normalize
from linguatr.practice import practice_questions

SCHEMA='linguatr-listening-review-v1'
CLARITY=('clear','partly_unclear','unclear')
PACE=('appropriate','too_fast','too_slow','uncertain')

def digest(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()

def build_packet(content,audio):
    forms=[];keys={}
    for rid,raw in content.db.execute("SELECT id,payload FROM records WHERE category='exam' ORDER BY level,seq"):
        r=json.loads(raw)
        if not re.fullmatch(r'(A0|A1|A2|B1|B2)-[1-6]',rid):raise ValueError('Unexpected exam id')
        mp3=content.audio_file('exam',rid,audio)
        if mp3 is None:raise ValueError(f'{rid}: audio missing')
        sha=hashlib.sha256(mp3.read_bytes()).hexdigest()
        if sha!=mp3.stem:raise ValueError(f'{rid}: audio mismatch')
        questions=[]
        for number,q in enumerate(practice_questions('exam',r,'listening'),1):
            options=sorted(q['options'])
            if len(set(map(normalize,options)))!=len(options):raise ValueError(f'{rid}: duplicate options')
            questions.append({'number':number,'prompt':q['prompt'],'options':options})
            keys[(rid,number)]=q['answers'][0]
        if len(questions)!=3:raise ValueError(f'{rid}: three questions required')
        forms.append({'id':rid,'level':r['level'],'audio':rid+'.mp3','sha256':sha,'questions':questions})
    if len(forms)!=30 or len(keys)!=90:raise ValueError('Incomplete exam bank')
    packet={'schema':SCHEMA,'forms':forms}
    packet['packet_sha256']=digest(packet)
    return packet,keys

def export_pack(content,audio,out):
    packet,_=build_packet(content,audio)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for f in packet['forms']:
        shutil.copyfile(content.audio_file('exam',f['id'],audio),out/f['audio'])
    (out/'packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8')
    payload=json.dumps(packet,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    html=(ROOT/'tools/listening_review.html').read_text(encoding='utf-8')
    if html.count('__PACKET_JSON__')!=1:raise ValueError('Template placeholder missing')
    (out/'index.html').write_text(html.replace('__PACKET_JSON__',payload),encoding='utf-8')
    return packet

def _bounded(value,maximum,required=False):
    if not isinstance(value,str) or len(value)>maximum or (required and not value.strip()):
        raise ValueError('Missing or excessive review text')
    return value.strip()

def validate_submission(packet,submission):
    if not isinstance(submission,dict) or submission.get('schema')!=SCHEMA or submission.get('packet_sha256')!=packet['packet_sha256']:
        raise ValueError('Review belongs to a different packet')
    reviewer=_bounded(submission.get('reviewer'),48,True)
    if submission.get('independent') is not True:raise ValueError('Independent-review declaration required')
    rows=submission.get('forms')
    if not isinstance(rows,list) or len(rows)!=len(packet['forms']):raise ValueError('All forms required')
    seen=set();checked={}
    expected={f['id']:f for f in packet['forms']}
    for row in rows:
        if not isinstance(row,dict) or row.get('id') not in expected or row['id'] in seen:
            raise ValueError('Unknown or duplicate form')
        rid=row['id'];seen.add(rid);f=expected[rid]
        if row.get('sha256')!=f['sha256']:raise ValueError(f'{rid}: audio identity mismatch')
        if row.get('clarity') not in CLARITY or row.get('pace') not in PACE:
            raise ValueError(f'{rid}: incomplete audio ratings')
        pronunciation=_bounded(row.get('pronunciation'),1000)
        notes=_bounded(row.get('notes'),2000)
        if row['clarity']!='clear' and not (pronunciation or notes):raise ValueError(f'{rid}: unclear audio needs a note')
        answers=row.get('answers')
        if not isinstance(answers,list) or len(answers)!=3:raise ValueError(f'{rid}: three answers required')
        for n,(a,q) in enumerate(zip(answers,f['questions']),1):
            if not isinstance(a,dict) or type(a.get('number')) is not int or a['number']!=n or 'answer' not in a:
                raise ValueError(f'{rid}/{n}: invalid question identity')
            if a['answer'] is not None and a['answer'] not in q['options']:raise ValueError(f'{rid}/{n}: invalid answer')
            evidence=_bounded(a.get('evidence'),1000,True)
            checked[(rid,n)]={'answer':a['answer'],'evidence':evidence,
                              'clarity':row['clarity'],'pace':row['pace'],
                              'pronunciation':pronunciation,'notes':notes}
    return reviewer,checked

def compare_submissions(packet,keys,first,second):
    name_a,a=validate_submission(packet,first)
    name_b,b=validate_submission(packet,second)
    if name_a.casefold()==name_b.casefold():raise ValueError('Use distinct reviewer codes')
    rows=[]
    for f in packet['forms']:
        for q in f['questions']:
            k=(f['id'],q['number']);expected=keys[k]
            x,y=a[k],b[k]
            status=('both_report_key' if x['answer']==y['answer']==expected else
                    'unclear_reported' if None in (x['answer'],y['answer']) else
                    'same_nonkey' if x['answer']==y['answer'] else 'reviewer_disagreement')
            flags=[]
            if status!='both_report_key':flags.append(status)
            if any(t['clarity']!='clear' for t in (x,y)):flags.append('clarity')
            if any(t['pace']!='appropriate' for t in (x,y)):flags.append('pace')
            if any(t['pronunciation'] or t['notes'] for t in (x,y)):flags.append('review_notes')
            rows.append({'id':k[0],'number':k[1],'key':expected,'status':status,'flags':flags,
                         'review_a':x,'review_b':y})
    return {'packet_sha256':packet['packet_sha256'],'reviewer_codes':[name_a,name_b],
            'questions':len(rows),'both_report_key':sum(r['status']=='both_report_key' for r in rows),
            'follow_up':sum(bool(r['flags']) for r in rows),'items':rows,
            'limitation':'Self-reported human review; identities, actual playback and educational validity are not independently verified. No automatic acceptance or learner scoring.'}

def read_json(path):
    path=Path(path)
    if path.stat().st_size>2_000_000:raise ValueError('Review file exceeds size limit')
    return json.loads(path.read_text(encoding='utf-8'))

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='mode',required=True)
    pack=sub.add_parser('pack');pack.add_argument('--output',type=Path,required=True)
    compare=sub.add_parser('compare');compare.add_argument('first',type=Path);compare.add_argument('second',type=Path);compare.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    c=Content(ROOT/'content/curriculum.sqlite3')
    try:
        if args.mode=='pack':
            packet=export_pack(c,ROOT/'audio',args.output)
            print('Blind review pack: 30 audio files, 90 questions, '+packet['packet_sha256'])
        else:
            packet,keys=build_packet(c,ROOT/'audio')
            result=compare_submissions(packet,keys,read_json(args.first),read_json(args.second))
            args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
            print(f"Reported key agreement: {result['both_report_key']}/90; follow-up: {result['follow_up']}/90")
    finally:c.close()
if __name__=='__main__':main()
