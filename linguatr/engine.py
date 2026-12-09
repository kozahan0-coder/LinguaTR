"""Platform-neutral, lazy SQLite repositories and learning operations."""
import datetime as dt
import hashlib
import json
import random
import re
import sqlite3
import unicodedata
from pathlib import Path
from contextlib import closing

LEVELS=('A0','A1','A2','B1','B2')
MAX_LEGACY_BYTES=8_000_000
MAX_LEGACY_DB_BYTES=512*1024*1024

def normalize(text):
    text=unicodedata.normalize('NFKC',str(text)).casefold().replace('’',"'")
    return ' '.join(text.strip().rstrip('.!?').split())

_CONTRACTIONS = {
    "i'm": "i am", "you're": "you are", "we're": "we are", "they're": "they are",
    "he's": "he is", "she's": "she is", "it's": "it is",
    "i've": "i have", "you've": "you have", "we've": "we have", "they've": "they have",
    "can't": "cannot", "won't": "will not", "shan't": "shall not",
}
for auxiliary in ("do", "does", "did", "is", "are", "was", "were", "have", "has",
                  "had", "could", "would", "should", "must", "need", "might"):
    _CONTRACTIONS[auxiliary + "n't"] = auxiliary + " not"
for subject in ("i", "you", "we", "they", "he", "she", "it"):
    _CONTRACTIONS[subject + "'ll"] = subject + " will"
_ENGLISH_CONTRACTION = re.compile(r"\b[a-z]+(?:'[a-z]+)+\b")
_FINAL_WEAK_FORM = re.compile(r"\s(?:i'm|(?:you|we|they)'re|(?:he|she|it)'s|\w+'(?:ve|ll))(?=[.!?,;:]|$)")
_INVERTED_NEGATIVE = re.compile(r"\b([a-z]+n't) (i|you|we|they|he|she|it)\b")


def _expanded(text):
    def inverted(match):
        auxiliary = _CONTRACTIONS.get(match[1])
        if auxiliary is None:
            return match[0]
        verb = 'can' if auxiliary == 'cannot' else auxiliary.split()[0]
        return f'{verb} {match[2]} not'
    text = _INVERTED_NEGATIVE.sub(inverted, text)
    return _ENGLISH_CONTRACTION.sub(lambda m: _CONTRACTIONS.get(m[0], m[0]), text)


def correct(answer, options, *, exact=False, frame=('', '')):
    """Score equivalent typed forms without changing durable keys or marked choices."""
    given = normalize(answer)
    targets = tuple(options)
    if not given:
        return False
    if any(given == normalize(target) for target in targets):
        return True
    if exact:
        return False
    before, after = frame
    sentence = normalize(before + str(answer).strip() + after)
    if _FINAL_WEAK_FORM.search(sentence):  # e.g. "Yes, I'm."
        return False
    expanded = _expanded(sentence)
    return any(expanded == _expanded(normalize(before + str(target).strip() + after))
               for target in targets)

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
        with self.db:
            return self.db.execute('INSERT INTO attempts(category,item,at,score,total,detail) VALUES(?,?,?,?,?,?)',(category,item,dt.datetime.now(dt.timezone.utc).isoformat(),score,total,json.dumps(detail or {},ensure_ascii=False))).lastrowid
    def pending_lesson(self, item):
        row = self.db.execute(
            "SELECT id FROM attempts WHERE category='lesson_pending' AND item=? "
            "AND score=total AND total>0 ORDER BY id DESC LIMIT 1", (item,)
        ).fetchone()
        return row[0] if row else None

    def complete_production(self, item, pending_id, text, self_checked):
        """Promote this exact objective attempt once, keeping its id, time and score."""
        text = text.strip()
        if len(text) > 12000 or not (text or self_checked):
            return False
        if text and not any(ch.isalpha() for ch in text):
            return False
        evidence = {'production': 'written' if text else 'self_check', 'self_checked': self_checked}
        with self.db:
            result = self.db.execute(
                "UPDATE attempts SET category='lesson', detail=? WHERE id=? AND item=? "
                "AND category='lesson_pending' AND score=total AND total>0",
                (json.dumps(evidence, ensure_ascii=False), pending_id, item))
            if result.rowcount and text:
                draft = self.db.execute(
                    "INSERT INTO attempts(category,item,at,detail) VALUES('lesson_draft',?,?,?)",
                    (item, dt.datetime.now(dt.timezone.utc).isoformat(),
                     json.dumps({'text': text}, ensure_ascii=False)))
                evidence['draft_id'] = draft.lastrowid
                self.db.execute('UPDATE attempts SET detail=? WHERE id=?',
                                (json.dumps(evidence, ensure_ascii=False), pending_id))
        return result.rowcount == 1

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
    def _read_legacy(self,path):
        """Read one bounded RC7 snapshot before making any student DB changes."""
        path=Path(path)
        if path.suffix.lower() in ('.sqlite3','.db','.sqlite'):
            path=path.resolve(strict=True)
            if not path.is_file() or path.stat().st_size>MAX_LEGACY_DB_BYTES:
                raise ValueError('Snapshot database too large or invalid')
            with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=5)) as c:
                c.execute('PRAGMA trusted_schema=OFF')
                c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,MAX_LEGACY_BYTES+1024)
                c.execute('BEGIN')
                if c.execute('PRAGMA page_count').fetchone()[0]*c.execute('PRAGMA page_size').fetchone()[0]>MAX_LEGACY_DB_BYTES:
                    raise ValueError('Snapshot database too large')
                try:
                    row=c.execute("""SELECT CASE WHEN typeof(payload) IN ('blob','text')
                                      AND length(CAST(payload AS BLOB))<=?
                                      THEN CAST(payload AS BLOB) END, sha
                                      FROM snapshots ORDER BY id DESC LIMIT 1""",(MAX_LEGACY_BYTES,)).fetchone()
                except sqlite3.DataError as exc:
                    raise ValueError('Snapshot too large') from exc
            if not row:raise ValueError('No snapshot')
            raw=row[0]
            if not isinstance(raw,bytes):raise ValueError('Snapshot too large or invalid')
            if hashlib.sha256(raw).hexdigest()!=row[1]:raise ValueError('Snapshot checksum mismatch')
        else:
            with path.open('rb') as stream:
                raw=stream.read(MAX_LEGACY_BYTES+1)
        if len(raw)>MAX_LEGACY_BYTES:raise ValueError('Snapshot too large')
        data=json.loads(raw)
        if not isinstance(data,dict) or data.get('schemaVersion')!='4.9' or not isinstance(data.get('completedLessons'),list) or not isinstance(data.get('adaptive510'),dict):raise ValueError('Invalid RC7 snapshot')
        return hashlib.sha256(raw).hexdigest(),raw.decode('utf-8-sig'),data
    def _archive_legacy(self,sha,raw):
        self.db.execute('INSERT OR IGNORE INTO legacy VALUES(?,?,?)',(sha,dt.datetime.now(dt.timezone.utc).isoformat(),raw))
    def import_legacy(self,path):
        """Archive exact RC7 state; no unverified mapping or modification of original."""
        sha,raw,_=self._read_legacy(path)
        with self.db:self._archive_legacy(sha,raw)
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
        q=self.current
        ok=correct(text, q['answers'], exact=bool(q.get('options') or q.get('exact_form')),
                   frame=q.get('frame', ('', '')))
        self.results.append(ok);self.index+=1
        why=q.get('why','')
        if 'reviewed_parts' in q:
            before,after=q['reviewed_parts']
            why='Senin cümlen: '+before+str(text).strip()[:200]+after+'\n'+why
            if not ok:
                why+='\nBu yanıt bu kontrolün kabul listesinde değil. Hedef anlamı ve yapıyı örnekle karşılaştır; başka geçerli İngilizce ifadeler de olabilir.'
        return ok,q['answers'],why

def lesson_questions(record):
    """Compatibility entry point for callers using the original engine API."""
    from .practice import lesson_questions as compile_questions
    return compile_questions(record)

def options_question(q):
    choices=list(q['options']);idx=q.get('correct',q.get('answer'))
    answer=choices[idx] if isinstance(idx,int) else idx
    random.shuffle(choices)
    return {'prompt':q.get('prompt',q.get('q','')),'answers':[answer],'options':choices,'why':q.get('why','')}
