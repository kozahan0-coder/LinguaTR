"""Conservative RC7 progress migration; imported completion is not exam evidence."""
import json
from .engine import LEVELS

def migrate(student,content,path):
    sha=student.import_legacy(path)
    payload=json.loads(student.db.execute('SELECT payload FROM legacy WHERE sha=?',(sha,)).fetchone()[0]); course=payload.get('course7',{})
    if not isinstance(course,dict): course={}
    ids={r[0] for r in content.db.execute("SELECT id FROM records WHERE category='lesson'")}
    with student.db:
        student.db.execute('CREATE TABLE IF NOT EXISTS legacy_lessons(item TEXT PRIMARY KEY, passed INTEGER NOT NULL, payload TEXT NOT NULL)')
        student.db.execute('CREATE TABLE IF NOT EXISTS migrations(sha TEXT PRIMARY KEY, report TEXT NOT NULL)')
        old=student.db.execute('SELECT report FROM migrations WHERE sha=?',(sha,)).fetchone()
        if old: return json.loads(old[0])
        count=passed=0
        for key,value in course.items():
            if key not in ids or not isinstance(value,dict): continue
            ok=value.get('passed') is True and any(type(value.get(k)) is int and 0<=value[k]<=4 for k in ('first','latest'))
            student.db.execute('INSERT INTO legacy_lessons VALUES(?,?,?) ON CONFLICT(item) DO UPDATE SET passed=max(passed,excluded.passed)',(key,int(ok),json.dumps(value,ensure_ascii=False)))
            count+=1; passed+=int(ok)
        adaptive=payload['adaptive510']; level=adaptive.get('level'); minutes=adaptive.get('minutes')
        for key,val,valid in [('level',level,level in LEVELS),('minutes',minutes,minutes in (20,30,45,60))]:
            if valid: student.db.execute('INSERT OR IGNORE INTO settings VALUES(?,?)',(key,json.dumps(val)))
        report={'matched':count,'passed':passed,'unmatched':len(course)-count,'archived':True}
        student.db.execute('INSERT INTO migrations VALUES(?,?)',(sha,json.dumps(report)))
    return report


def migrate_extended(student,content,path):
    """Import compatible RC7 schedules and practice history, not exam evidence.

    Existing native reviews win. Imported activity has no native score, and
    each item is imported at most once across snapshots. Full originals remain archived.
    """
    import datetime as dt
    report=migrate(student,content,path);sha=student.import_legacy(path)
    payload=json.loads(student.db.execute('SELECT payload FROM legacy WHERE sha=?',(sha,)).fetchone()[0])
    def mapping(v):return v if isinstance(v,dict) else {}
    def ids(category):return {r[0] for r in content.db.execute('SELECT id FROM records WHERE category=?',(category,))}
    def date_from_ms(value):
        if type(value) not in (int,float) or not 0<=value<=4102444800000:return None
        try:return dt.datetime.fromtimestamp(value/1000,dt.timezone.utc).date().isoformat()
        except (ValueError,OverflowError,OSError):return None
    stats={'reviews':0,'activities':0,'drafts':0,'unmatched_extended':0,'skipped_existing':0}
    with student.db:
        student.db.execute('CREATE TABLE IF NOT EXISTS legacy_imported_items(category TEXT,item TEXT,PRIMARY KEY(category,item))')
        vocab=ids('vocab')
        for key,r in mapping(payload.get('srs')).items():
            if key not in vocab or not isinstance(r,dict):stats['unmatched_extended']+=1;continue
            due=date_from_ms(r.get('nextReview'));reps=r.get('reps')
            if not due or type(reps) not in (int,float) or not 0<=reps<=100000:stats['unmatched_extended']+=1;continue
            cur=student.db.execute('INSERT OR IGNORE INTO reviews VALUES(?,?,?)',(key,min(5,int(reps)),due))
            stats['reviews']+=cur.rowcount;stats['skipped_existing']+=1-cur.rowcount
        immersion=mapping(payload.get('immersion74')); course=mapping(payload.get('course7'))
        groups=[('immersion',mapping(immersion.get('records')),'activities'),('speaking',mapping(payload.get('speaking75')),'activities'),('immersion_draft',mapping(immersion.get('drafts')),'drafts'),('lesson_draft',course,'drafts')]
        for category,records,kind in groups:
            allowed=ids(category.removesuffix('_draft'))
            for key,r in records.items():
                if key not in allowed or not isinstance(r,dict):stats['unmatched_extended']+=1;continue
                text=r.get('draft' if category=='lesson_draft' else 'text','')
                if kind=='drafts' and (not isinstance(text,str) or not text.strip()):continue
                if kind=='activities' and (type(r.get('attempts')) is not int or r['attempts']<1):stats['unmatched_extended']+=1;continue
                if student.db.execute('SELECT 1 FROM attempts WHERE category=? AND item=? LIMIT 1',(category,key)).fetchone():stats['skipped_existing']+=1;continue
                cur=student.db.execute('INSERT OR IGNORE INTO legacy_imported_items VALUES(?,?)',(category,key))
                if not cur.rowcount:stats['skipped_existing']+=1;continue
                detail={'legacy_rc7':True,'legacy_record':r}
                if kind=='drafts':detail['text']=text[:4000]
                student.db.execute('INSERT INTO attempts(category,item,at,score,total,detail) VALUES(?,?,?,NULL,NULL,?)',(category,key,dt.datetime.now(dt.timezone.utc).isoformat(),json.dumps(detail,ensure_ascii=False)))
                stats[kind]+=1
    return {**report,**stats}
