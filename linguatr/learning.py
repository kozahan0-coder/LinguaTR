"""Independent learning workflows. No GUI or network dependencies."""
from itertools import combinations
import datetime as dt
import json
import math
from .engine import LEVELS, Quiz, options_question

class Placement:
    def __init__(self, content):
        self.groups = {l:[content.get('placement',r['id']) for r in content.list('placement',l)[0]] for l in LEVELS}
        self.index=0; self.results={}; self.quiz=self._quiz(); self.recommendation=None
    def _quiz(self): return Quiz([options_question(q) for q in self.groups[LEVELS[self.index]]])
    def answer(self,text):
        if self.recommendation is not None: raise ValueError('Tarama bitti')
        self.quiz.answer(text)
        if self.quiz.finished:
            level=LEVELS[self.index]; score=sum(self.quiz.results); total=len(self.quiz.results)
            self.results[level]={'score':score,'total':total}
            if score < math.ceil(total*.75): self.recommendation=LEVELS[min(self.index,3)]
            elif self.index==4: self.recommendation='B2'
            else: self.index+=1; self.quiz=self._quiz()


def assessment_status(content, student, level):
    forms,_=content.list('exam',level); first=[]
    for form in forms:
        row=student.db.execute("SELECT detail FROM attempts WHERE category='exam' AND item=? ORDER BY id LIMIT 1",(form['id'],)).fetchone()
        if not row: continue
        d=json.loads(row[0]); first.append(d)
    def good(d,k):
        x=d.get(k); return isinstance(x,list) and len(x)==2 and type(x[0]) is int and x[1]==3 and 2<=x[0]<=3
    def reviewed(d):
        r=d.get('review',{}); return r.get('source')=='reviewer' and bool(d.get('writing','').strip()) and bool(d.get('speaking_evidence','').strip()) and all(isinstance(r.get(k),list) and len(r[k])==4 and all(type(n) is int and 2<=n<=3 for n in r[k]) for k in ('writing','speaking'))
    passed=any(all(good(d,k) for d in pair for k in ('reading','listening')) and all(sum(d[k][0] for d in pair)>=5 for k in ('reading','listening')) and all(reviewed(d) for d in pair) for pair in combinations(first,2))
    return {'attempted':len(first),'forms':len(forms),'reading':sum(good(d,'reading') for d in first),'listening':sum(good(d,'listening') for d in first),'passed':passed}


def record_exam(student,item,reading,listening,writing,speaking_evidence,source='self',writing_scores=None,speaking_scores=None,*,speech_source='manual',production_revision=None):
    for x in (reading,listening):
        if not isinstance(x,(tuple,list)) or len(x)!=2 or type(x[0]) is not int or x[1]!=3 or not 0<=x[0]<=3: raise ValueError('Geçersiz sınav sonucu')
    if source not in ('self','reviewer'): raise ValueError('Geçersiz değerlendirme kaynağı')
    if speech_source not in ('manual','confirmed_whisper'):raise ValueError('Geçersiz konuşma kaynağı')
    review={'source':source}
    for k,vals in [('writing',writing_scores),('speaking',speaking_scores)]:
        if vals is not None:
            if len(vals)!=4 or any(type(v) is not int or not 0<=v<=3 for v in vals): raise ValueError('Dört ölçüt için 0–3 puan gerekli')
            review[k]=list(vals)
    if source=='reviewer' and (not writing.strip() or not speaking_evidence.strip() or len(review)!=3): raise ValueError('Bağımsız değerlendirme için iki üretim kanıtı ve ölçüt puanları gerekli')
    detail={'reading':list(reading),'listening':list(listening),'writing':writing[:12000],'speaking_evidence':speaking_evidence[:12000],'speech_source':speech_source,'review':review,'status':'internal_only'}
    if production_revision is not None:
        if production_revision!='exam-production-1':raise ValueError('Bilinmeyen üretim görev sürümü')
        detail['production_revision']=production_revision
    student.attempt('exam',item,detail=detail)


def daily_plan(content,student,level,minutes):
    if minutes not in (20,30,45,60): raise ValueError('Geçersiz süre')
    # Use observed first-attempt scores; a missing score is not zero proficiency.
    from collections import defaultdict
    latest = {}
    for cat, item, score, total in student.db.execute(
            'SELECT category,item,score,total FROM attempts ORDER BY id'):
        latest[cat, item] = (score, total)
    passed = completed_lessons(student)
    reviews = dict(student.db.execute('SELECT item,due FROM reviews'))
    today = dt.date.today().isoformat()
    buckets = defaultdict(list)
    for row in content.db.execute(
            "SELECT category,id,title,CASE WHEN category='immersion' THEN json_extract(payload,'$.kind') END "
            "FROM records WHERE level=? AND category IN ('lesson','vocab','immersion','pedagogy','speaking') ORDER BY seq", (level,)):
        category, item, title, kind = row
        group = ('reading' if kind == 'reading' else 'listening') if category == 'immersion' else category
        score, total = latest.get((category, item), (None, None))
        if category == 'vocab' and item in reviews:
            if reviews[item] > today:
                continue
            rank = (0, reviews[item])
        elif category == 'lesson' and item in passed:
            continue
        elif total and score < total:
            rank = (0, '')
        else:
            rank = (2 if (category, item) in latest else 1, '')
        buckets[group].append((rank, category, item, title))
    items = []
    for group,label in [('lesson','Yeni ders / konu tekrarı'), ('vocab','Kelime tekrarı'),
                        ('reading','Okuma'), ('listening','Dinleme'), ('pedagogy','Cümle pratiği'),
                        ('speaking','Konuşma / üretim')]:
        if not buckets[group]:
            if group == 'lesson':
                forms = content.list('exam', level)[0]
                form = next((f for f in forms if ('exam', f['id']) not in latest), None)
                if form:
                    items.append({'category':'exam','id':form['id'],'title':form['title'],'label':'Seviye sonu değerlendirmesi'})
            continue
        _, category, item, title = min(buckets[group], key=lambda record: record[0])
        items.append({'category':category,'id':item,'title':title,'label':label})
    if items:
        base, extra = divmod(minutes, len(items))
        for i, row in enumerate(items):
            row['minutes'] = base + int(i < extra)
    return items


def completed_lessons(student):
    return {row[0] for row in student.db.execute(
        "SELECT item FROM attempts WHERE category='lesson' AND score=total AND total>0 "
        "UNION SELECT item FROM legacy_lessons WHERE passed=1")}


def exam_feedback(student, attempt):
    row = student.db.execute("SELECT detail FROM attempts WHERE id=? AND category='exam'", (attempt,)).fetchone()
    if not row:
        return []
    data = json.loads(row[0])
    lines = []
    for name, key, tip in [('Okuma', 'reading', 'Metinde cevabını destekleyen ifadeyi bul.'),
                           ('Dinleme', 'listening', 'Kaydı yeniden dinle ve anahtar ayrıntıları not et.')]:
        score, total = data[key]
        lines.append(f'{name} · {score}/{total}. ' + (tip if score < total else 'Tüm sorular doğru.'))
    review = data.get('review', {})
    for name, key, field in [('Yazma','writing','writing'), ('Konuşma','speaking','speaking_evidence')]:
        evidence = data.get(field, '').strip()
        scores = review.get(key)
        note = 'Yanıt kaydedildi.' if evidence else 'Henüz yanıt yok.'
        if scores and evidence:
            label = 'Değerlendirici beyanı' if review.get('source') == 'reviewer' else 'Öz değerlendirme'
            note += ' ' + label + ' · ' + ', '.join(f'{v}/3' for v in scores)
        lines.append(f'{name} · {note}')
    return lines
