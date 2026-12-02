"""Build native SQLite content from the evaluated RC7 export; no browser at runtime."""
import argparse, base64, hashlib, json, sqlite3
from pathlib import Path

def build(export, old, db, audio):
    data=json.loads(Path(export).read_text()); old=Path(old); audio=Path(audio); audio.mkdir(parents=True,exist_ok=True)
    db=Path(db); db.parent.mkdir(parents=True,exist_ok=True)
    if db.exists(): raise FileExistsError(db)
    c=sqlite3.connect(db)
    c.executescript('''CREATE TABLE records(category TEXT NOT NULL,id TEXT NOT NULL,level TEXT,title TEXT NOT NULL,search TEXT NOT NULL,seq INTEGER NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(category,id)); CREATE INDEX by_level ON records(category,level,seq); CREATE TABLE audio(record_id TEXT PRIMARY KEY,filename TEXT NOT NULL,sha256 TEXT NOT NULL); CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);''')
    assets={}; count={}
    def add_audio(key, val):
        if val.endswith('.mp3'):
            if Path(val).name!=val: raise ValueError(val)
            raw=(old/val).read_bytes()
        else: raw=base64.b64decode(val,validate=True)
        sha=hashlib.sha256(raw).hexdigest(); name=sha+'.mp3'
        if sha not in assets: (audio/name).write_bytes(raw);assets[sha]=name
        c.execute('INSERT INTO audio VALUES(?,?,?)',(key,name,sha))
    with c:
        for category,rows in data.items():
            if category in ('audio','cefr'): continue
            count[category]=len(rows)
            for i,row in enumerate(rows):
                key=row.get('id',f'placement-{i+1:03d}'); title=row.get('title') or row.get('en') or row.get('prompt') or row.get('q') or key
                search=' '.join(str(row.get(k,'')) for k in ('title','en','tr','topic','group','prompt','q','family')).casefold()
                c.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?)',(category,key,row.get('level',''),title,search,i,json.dumps(row,ensure_ascii=False,separators=(',',':'))))
                if category=='exam' and row.get('audio'):add_audio('exam:'+key,row['audio'])
        for key,val in data['audio'].items(): add_audio('immersion:'+key,val)
        for k,v in {'source':'8.0 RC7','schema':1,'counts':count,'cefr':data['cefr'],'audio_unique':len(assets)}.items():c.execute('INSERT INTO meta VALUES(?,?)',(k,json.dumps(v,ensure_ascii=False)))
    assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'; c.execute('VACUUM');c.close(); print(count, 'unique audio',len(assets))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('export');p.add_argument('old');p.add_argument('db');p.add_argument('audio');a=p.parse_args();build(a.export,a.old,a.db,a.audio)
