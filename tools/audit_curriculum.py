"""Read-only curriculum audit and reviewer packets; not a CEFR quality certificate."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr.engine import Content,LEVELS,normalize
from linguatr.practice import practice_questions,requires_audio,audio_route
from linguatr.lesson_support import study_support

OBJECTIVE=('lesson','immersion','exam','placement','context','question','pedagogy')
SAMPLED=('lesson','vocab','immersion','speaking','pedagogy','context','placement')


def spread(rows,count):
    if len(rows)<=count:return rows
    return [rows[i*(len(rows)-1)//(count-1)] for i in range(count)]


def question_findings(q):
    findings=[]
    if not str(q.get('prompt','')).strip():findings.append('empty_prompt')
    answers=[normalize(a) for a in q.get('answers',[])]
    if not answers or not all(answers):findings.append('empty_answer')
    options=[normalize(a) for a in q.get('options',[])]
    if options:
        if any(not a for a in options):findings.append('empty_option')
        if len(set(options))!=len(options):findings.append('duplicate_normalized_options')
        if sum(a in set(answers) for a in options)!=1:findings.append('answer_option_count_not_one')
    return findings


def run(content,audio):
    counts=defaultdict(Counter);findings=[];samples=defaultdict(lambda:defaultdict(list))
    audio_map=dict(content.db.execute('SELECT record_id,filename FROM audio'))
    audio_ids=set(audio_map);routes=Counter();supplements=Counter();missing_files=set()
    phases=Counter();all_exams=[]
    for row in content.db.execute('SELECT category,id,level,title,payload FROM records ORDER BY category,level,seq'):
        category,rid,level,title,raw=row
        record=json.loads(raw);counts[level][category]+=1
        def flag(code,**extra):findings.append({'level':level,'category':category,'id':rid,'code':code,**extra})
        if level not in LEVELS:flag('unknown_level')
        if not str(title).strip():flag('empty_title')
        if category=='lesson':
            for field in ('rule','contrast','task','criteria'):
                if not str(record.get(field,'')).strip():flag('lesson_missing_'+field)
            if len(record.get('examples',[]))<3:flag('too_few_lesson_examples')
            extra=study_support(record)
            if extra:supplements[level]+=1
        if category=='exam':
            all_exams.append({'level':level,'id':rid,'title':title,'record':record})
            for field in ('reading','writing','speaking'):
                if not str(record.get(field,'')).strip():flag('exam_missing_'+field)
            if category+':'+rid not in audio_ids:flag('exam_missing_audio')
        if category in OBJECTIVE:
            for phase in ('reading','listening') if category=='exam' else ('',):
                try:questions=practice_questions(category,record,phase)
                except (ValueError,KeyError,TypeError,IndexError) as e:
                    flag('question_compile_error',phase=phase,error=type(e).__name__);continue
                phases[level,category,phase]+=len(questions)
                if category=='exam' and len(questions)!=3:flag('exam_wrong_question_count',phase=phase)
                for i,q in enumerate(questions):
                    for code in question_findings(q):flag(code,phase=phase,question=i+1)
                route,key=audio_route(category,record,rid,phase)
                if route!='none':routes[level,route]+=1
                if route=='packaged':
                    if key not in audio_ids:flag('missing_packaged_audio_reference',phase=phase,source=key)
                    elif not (Path(audio)/audio_map[key]).is_file():
                        missing_files.add(audio_map[key]);flag('missing_packaged_audio_file',phase=phase,source=key)
                elif route in ('invalid_tts','invalid_reference'):flag(route,phase=phase)
        if category in SAMPLED:samples[level][category].append((rid,title))
    packets={}
    for level in LEVELS:
        packets[level]={'review_instructions':'Check Turkish explanation, English naturalness, level fit, single correct answer, feedback and production tasks. Mark pass/revise with rationale; do not infer certification.',
                        'exams':[e for e in all_exams if e['level']==level],
                        'samples':{}}
        for category in SAMPLED:
            picked=spread(samples[level][category],5 if category=='lesson' else 3)
            packets[level]['samples'][category]=[{'id':rid,'title':title,'record':content.get(category,rid)} for rid,title in picked]
        if counts[level]['exam']!=6:findings.append({'level':level,'category':'exam','id':'','code':'exam_form_count_not_six'})
    report={'scope':'Structural checks and reviewer sample only; semantic quality not certified.',
            'records':sum(sum(c.values()) for c in counts.values()),
            'counts':dict(counts),'objective_question_counts':[{'level':l,'category':c,'phase':p,'count':n} for (l,c,p),n in sorted(phases.items())],
            'audio_manifest_records':len(audio_ids),'unique_audio_files':len(set(audio_map.values())),'missing_audio_files':len(missing_files),'audio_routes':[{'level':l,'route':r,'count':n} for (l,r),n in sorted(routes.items())],'guided_lesson_supplements':dict(supplements),'exam_forms':len(all_exams),
            'finding_counts':dict(Counter(f['code'] for f in findings)),
            'findings':findings}
    return report,packets


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    content=Content(ROOT/'content/curriculum.sqlite3')
    try:report,packets=run(content,ROOT/'audio')
    finally:content.close()
    args.output.mkdir(parents=True,exist_ok=True)
    for name,data in [('audit',report),*packets.items()]:
        (args.output/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    # Export every advanced check, separate blind prompt and original key;
    # small artifact for human/assistant review without the 768 MB installer bundle.
    c=Content(ROOT/'content/curriculum.sqlite3')
    try:
        advanced=[]
        for rid,raw in c.db.execute("SELECT id,payload FROM records WHERE category='lesson' AND level IN ('B1','B2') ORDER BY level,seq"):
            r=json.loads(raw)
            for number,e in enumerate(r['examples'][-2:],1):
                advanced.append({'id':rid,'check':number,'level':r['level'],'group':r.get('group',''),
                                 'title':r.get('title',''),'rule':r.get('rule',''),
                                 'before':e.get('before',''),'after':e.get('after',''),'tr':e.get('tr',''),
                                 'key':e['answer'],'known_wrong':e.get('wrong','')})
        assert len(advanced)==1054
        (args.output/'advanced-checks.json').write_text(json.dumps(advanced,ensure_ascii=False,indent=2),encoding='utf-8')
        from linguatr.advanced_review import review_rows
        decisions=review_rows(c)
        (args.output/'advanced-review.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2),encoding='utf-8')
        changed=[r for r in decisions if r['decision']=='changed']
        stats={'reviewed':len(decisions),'new_reviewed':sum(r['review_round']=='remaining-976' for r in decisions),
               'changed':len(changed),'new_changed':sum(r['review_round']=='remaining-976' for r in changed),
               'with_alternatives':sum(len(r['accepted'])>1 for r in decisions),
               'by_level':{level:{'reviewed':sum(r['level']==level for r in decisions),
                                  'changed':sum(r['level']==level for r in changed)} for level in ('B1','B2')}}
        (args.output/'advanced-review-summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
        print('B1-B2 semantic review coverage: '+json.dumps(stats,ensure_ascii=True))
    finally:c.close()
    from linguatr.practice import dictation_source_relation
    # Report actual source alignment and historical pre-answer disclosure.
    # Read-only: do not rewrite a key if a source excerpt needs investigation.
    c=Content(ROOT/'content/curriculum.sqlite3')
    try:
        dictations=[]
        for rid,raw in c.db.execute("SELECT id,payload FROM records WHERE category='context' AND json_extract(payload,'$.kind')='dictation' ORDER BY level,seq"):
            r=json.loads(raw);source=c.get('immersion',r['sourceId'])
            expected=normalize(r['correct']);script=normalize(source.get('text',''))
            dictations.append({'id':rid,'level':r['level'],'source_id':r['sourceId'],
                               'old_context':r.get('context',''),'old_prompt':r.get('prompt',''),
                               'original_answer':r['correct'],'source_text':source.get('text',''),
                               'old_context_contains_answer':bool(expected and expected in normalize(r.get('context',''))),
                               'source_relation':'exact' if expected==script else 'excerpt' if expected and expected in script else 'not_literal',
                               'first_sentence_relation':dictation_source_relation(r['correct'],source.get('text','')),
                               'new_prompt':practice_questions('context',r)[0]['prompt']})
        assert dictations
        stats={'total':len(dictations),'old_context_contains_answer':sum(x['old_context_contains_answer'] for x in dictations),
               'source_relations':dict(Counter(x['source_relation'] for x in dictations)),
               'first_sentence_relations':dict(Counter(x['first_sentence_relation'] for x in dictations))}
        (args.output/'dictation-review.json').write_text(json.dumps(dictations,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Dictation source audit: '+json.dumps(stats,ensure_ascii=True))
        print('Dictation example: '+json.dumps(dictations[0],ensure_ascii=True))
    finally:c.close()
    from linguatr.exam_guidance import FORM_GUIDE, production_context, QUESTION_TEXT
    form_review=[]
    for level,packet in packets.items():
        for entry in packet['exams']:
            r=entry['record'];rid=entry['id']
            items=[]
            for phase,k in [('reading','r'),('listening','l')]:
                for i,(q,compiled,span) in enumerate(zip(r[k],practice_questions('exam',r,phase),FORM_GUIDE[rid][phase+'_evidence'])):
                    assert span in r[phase],(rid,phase,i,span)
                    items.append({'phase':phase,'number':i+1,'before':q['q'],'after':compiled['prompt'],
                                  'answer':compiled['answers'][0],'source_evidence':span})
            form_review.append({'id':rid,'level':level,'items':items,'writing':production_context(r,'writing'),
                                'speaking':production_context(r,'speaking'),'human_audio_review':'pending'})
    assert len(form_review)==30
    (args.output/'exam-form-review.json').write_text(json.dumps(form_review,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Exam form review: 30 forms, 180 source evidence spans, 60 production briefs, '+str(len(QUESTION_TEXT))+' prompt clarifications')
    print(json.dumps({k:v for k,v in report.items() if k!='findings'},ensure_ascii=True))
    assert report['records']==37160 and report['exam_forms']==30
    assert report['missing_audio_files']==0
    blockers={k:v for k,v in report['finding_counts'].items() if k not in ('lesson_missing_contrast','lesson_missing_task','lesson_missing_criteria')}
    assert not blockers,blockers
    assert sum(report['guided_lesson_supplements'].values())==180


if __name__=='__main__':main()
