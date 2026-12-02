"""User-approved local error notes, independent of examination scores."""
import datetime as dt
from .engine import normalize, LEVELS

class ErrorMemory:
    def __init__(self,student):
        self.db=student.db
        self.db.execute('CREATE TABLE IF NOT EXISTS error_notes(id INTEGER PRIMARY KEY, level TEXT NOT NULL, original TEXT NOT NULL, correction TEXT NOT NULL, explanation TEXT NOT NULL, key TEXT UNIQUE NOT NULL, streak INTEGER NOT NULL DEFAULT 0, due TEXT NOT NULL)')
    def add(self,level,original,correction,explanation):
        if level not in LEVELS or any(not isinstance(x,str) or not x.strip() or len(x)>2000 for x in (original,correction,explanation)): raise ValueError('Üç alanı da doldur (en fazla 2000 karakter).')
        if normalize(original)==normalize(correction): raise ValueError('Düzeltme ilk ifadeden farklı olmalı.')
        key='\x1f'.join((level,normalize(original),normalize(correction)))
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO error_notes(level,original,correction,explanation,key,due) VALUES(?,?,?,?,?,?)',(level,original.strip(),correction.strip(),explanation.strip(),key,dt.date.today().isoformat()))
        return self.db.execute('SELECT id FROM error_notes WHERE key=?',(key,)).fetchone()[0]
    def list(self,level):
        fields=('id','original','correction','explanation','due','streak')
        return [dict(zip(fields,r)) for r in self.db.execute('SELECT id,original,correction,explanation,due,streak FROM error_notes WHERE level=? ORDER BY due,id LIMIT 100',(level,))]
    def context(self,level):
        return '\n'.join(f"Learner-approved note: {r['original']} -> {r['correction']} ({r['explanation']})" for r in self.list(level)[:5])[:1500]
    def review(self,id,known):
        row=self.db.execute('SELECT streak FROM error_notes WHERE id=?',(id,)).fetchone()
        if not row: raise ValueError('Not bulunamadı.')
        n=min(5,row[0]+1) if known else 0
        due=(dt.date.today()+dt.timedelta(days=[1,2,4,7,14,30][n])).isoformat()
        with self.db:self.db.execute('UPDATE error_notes SET streak=?,due=? WHERE id=?',(n,due,id))
    def delete(self,id):
        with self.db:self.db.execute('DELETE FROM error_notes WHERE id=?',(id,))
