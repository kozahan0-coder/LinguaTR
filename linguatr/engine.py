"""Platform-neutral, lazy SQLite repositories and learning operations."""
import datetime as dt
import hashlib
import json
import random
import sqlite3
import unicodedata
from pathlib import Path
from contextlib import closing

LEVELS=('A0','A1','A2','B1','B2')

def normalize(text):
    text=unicodedata.normalize('NFKC',str(text)).casefold().replace('’',"'")
    return ' '.join(text.strip().rstrip('.!?').split())

def correct(answer, options):
    return bool(normalize(answer)) and normalize(answer) in {normalize(x) for x in options}

class Content:
    def __init__(self,path):
        self.path=Path(path).resolve()
        if not self.path.is_file():raise FileNotFoundError(self.path)
        self.db=sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True)
        self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA query_only=ON')
    def counts(self):
        return dict(self.db.execute('SELECT category,count(*) FROM records GROUP BY category').fetchall())
    def list(self,category,level='',query='',offset=0,limit=60):
        where=['category=?']; args=[category]
        if level:where.append('level=?');args.append(level)
        if query:where.append('instr(search,?)>0');args.append(query.casefold())
        filter_sql=' AND '.join(where)
        total=self.db.execute('SELECT count(*) FROM records WHERE '+filter_sql,args).fetchone()[0]
        rows=self.db.execute('SELECT id,title,level FROM records WHERE '+filter_sql+' ORDER BY seq LIMIT ? OFFSET ?',args+[max(1,min(100,limit)),max(0,offset)]).fetchall()
        return [dict(r) for r in rows],total
    def get(self,category,id):
        row=self.db.execute('SELECT payload FROM records WHERE category=? AND id=?',(category,id)).fetchone()
        if row is None:raise KeyError((category,id))
        return json.loads(row[0])
    def audio_file(self,category,id,root):
        r=self.db.execute('SELECT filename FROM audio WHERE record_id=?',(category+':'+id,)).fetchone()
        if not r:return None
        file=Path(root)/r[0]
        return file if file.is_file() else None
    def close(self):self.db.close()

class Student:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path,timeout=5)
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA busy_timeout=5000')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL); CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,category TEXT NOT NULL,item TEXT NOT NULL,at TEXT NOT NULL,score INTEGER,total INTEGER,detail TEXT NOT NULL);CREATE INDEX IF NOT EXISTS attempt_item ON attempts(category,item,id);CREATE TABLE IF NOT EXISTS reviews(item TEXT PRIMARY KEY,streak INTEGER NOT NULL,due TEXT NOT NULL);CREATE TABLE IF NOT EXISTS legacy_lessons(item TEXT PRIMARY KEY,passed INTEGER NOT NULL,payload TEXT NOT NULL); CREATE TABLE IF NOT EXISTS legacy(sha TEXT PRIMARY KEY,imported TEXT NOT NULL,payload TEXT NOT NULL);''')
    def setting(self,k,default=None):
        r=self.db.execute('SELECT value FROM settings WHERE key=?',(k,)).fetchone();return json.loads(r[0]) if r else default
    def set(self,k,v):
        with self.db:self.db.execute('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(k,json.dumps(v,ensure_ascii=False)))
    def attempt(self,category,item,score=None,total=None,detail=None):
        if (score is None)!=(total is None) or (score is not None and not (type(score) is int and type(total) is int and 0<=score<=total and total>0)):raise ValueError('Invalid score')
        with self.db:self.db.execute('INSERT INTO attempts(category,item,at,score,total,detail) VALUES(?,?,?,?,?,?)',(category,item,dt.datetime.now(dt.timezone.utc).isoformat(),score,total,json.dumps(detail or {},ensure_ascii=False)))
    def review(self,item,ok):
        r=self.db.execute('SELECT streak FROM reviews WHERE item=?',(item,)).fetchone();n=(r[0] if r else 0)+1 if ok else 0
        due=(dt.date.today()+dt.timedelta(days=[1,2,4,7,14,30][min(n,5)])).isoformat()
        with self.db:
            self.db.execute('INSERT INTO reviews VALUES(?,?,?) ON CONFLICT(item) DO UPDATE SET streak=excluded.streak,due=excluded.due',(item,n,due))
    def latest_draft(self,category,item):
        row=self.db.execute('SELECT detail FROM attempts WHERE category=? AND item=? ORDER BY id DESC LIMIT 1',(category+'_draft',item)).fetchone()
        if not row:return ''
        value=json.loads(row[0]).get('text','')
        return value if isinstance(value,str) else ''
    def due(self):return self.db.execute('SELECT count(*) FROM reviews WHERE due<=?',(dt.date.today().isoformat(),)).fetchone()[0]
    def done(self,category,item):return self.db.execute('SELECT 1 FROM attempts WHERE category=? AND item=? LIMIT 1',(category,item)).fetchone() is not None
    def lesson_passed(self,item):return self.db.execute("SELECT 1 FROM attempts WHERE category='lesson' AND item=? AND score=total AND total>0 UNION SELECT 1 FROM legacy_lessons WHERE item=? AND passed=1 LIMIT 1",(item,item)).fetchone() is not None
    def stats(self):return dict(self.db.execute('SELECT category,count(DISTINCT item) FROM attempts GROUP BY category').fetchall())
    def import_legacy(self,path):
        """Archive exact RC7 state; no unverified mapping or modification of original."""
        path=Path(path)
        if path.suffix in ('.sqlite3','.db','.sqlite'):
            with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as c:
                row=c.execute('SELECT payload,sha FROM snapshots ORDER BY id DESC LIMIT 1').fetchone()
            if not row:raise ValueError('No snapshot')
            raw=row[0] if isinstance(row[0],bytes) else row[0].encode()
            if hashlib.sha256(raw).hexdigest()!=row[1]:raise ValueError('Snapshot checksum mismatch')
        else:raw=path.read_bytes()
        if len(raw)>8_000_000:raise ValueError('Snapshot too large')
        data=json.loads(raw)
        if not isinstance(data,dict) or data.get('schemaVersion')!='4.9' or not isinstance(data.get('completedLessons'),list) or not isinstance(data.get('adaptive510'),dict):raise ValueError('Invalid RC7 snapshot')
        sha=hashlib.sha256(raw).hexdigest()
        with self.db:self.db.execute('INSERT OR IGNORE INTO legacy VALUES(?,?,?)',(sha,dt.datetime.now(dt.timezone.utc).isoformat(),raw.decode('utf-8-sig')))
        return sha
    def backup(self,destination):
        from .backup import write_backup
        return write_backup(self.db,destination)
    def close(self):self.db.close()

class Quiz:
    def __init__(self,questions):
        if not questions:raise ValueError('No questions')
        self.questions=questions;self.index=0;self.results=[]
    @property
    def finished(self):return self.index>=len(self.questions)
    @property
    def current(self):return self.questions[self.index] if not self.finished else None
    def answer(self,text):
        if self.finished:raise ValueError('Quiz finished')
        q=self.current;ok=correct(text,q['answers']);self.results.append(ok);self.index+=1
        return ok,q['answers'],q.get('why','')

def lesson_questions(record):
    # Keep final examples out of the teaching panel. These are practice checks, not CEFR evidence.
    rows=record['examples']; selected=rows[-2:]
    return [{'prompt':x.get('before','')+'___'+x.get('after',''),'answers':[x['answer']],'why':x.get('tr','')} for x in selected]

def options_question(q):
    choices=list(q['options']);idx=q.get('correct',q.get('answer'))
    answer=choices[idx] if isinstance(idx,int) else idx
    random.shuffle(choices)
    return {'prompt':q.get('prompt',q.get('q','')),'answers':[answer],'options':choices,'why':q.get('why','')}
