"""Native LinguaTR 9 backup validation and safe replacement (not a merge)."""
import datetime as dt
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

REQUIRED = {
    'settings': ('key','value'), 'attempts': ('id','category','item','at','score','total','detail'),
    'reviews': ('item','streak','due'), 'legacy_lessons': ('item','passed','payload'),
    'legacy': ('sha','imported','payload'),
}
OPTIONAL = {
    'error_notes': ('id','level','original','correction','explanation','key','streak','due'),
    'migrations': ('sha','report'), 'legacy_imported_items': ('category','item'),
    'ai_reviews': ('attempt','kind','digest','result'),
}
MAX_BYTES=512*1024*1024


def _check(db):
    db.execute('PRAGMA trusted_schema=OFF')
    if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
        raise ValueError('SQLite bütünlük kontrolü başarısız.')
    schema=db.execute("SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
    tables={name for kind,name in schema if kind=='table'}
    if not REQUIRED.keys()<=tables or not tables<=(REQUIRED.keys()|OPTIONAL.keys()):
        raise ValueError('Bu dosya desteklenen LinguaTR 9 öğrenci yedeği değil.')
    if any(kind!='table' and (kind!='index' or name!='attempt_item') for kind,name in schema):
        raise ValueError('Yedekte beklenmeyen SQLite nesnesi var.')
    for table in tables:
        cols=tuple(r[1] for r in db.execute(f'PRAGMA table_info({table})'))
        if cols!=(REQUIRED|OPTIONAL)[table]:raise ValueError('Yedek tablo yapısı geçersiz: '+table)
    for table,column in [('settings','value'),('attempts','detail'),('legacy_lessons','payload'),('legacy','payload'),('migrations','report'),('ai_reviews','result')]:
        if table not in tables:continue
        for (raw,) in db.execute(f'SELECT {column} FROM {table}'):
            try:value=json.loads(raw)
            except (ValueError,TypeError):raise ValueError('Yedekte geçersiz JSON var: '+table) from None
            if table!='settings' and not isinstance(value,list if table=='ai_reviews' else dict):raise ValueError('Yedekte geçersiz kayıt: '+table)
    for score,total in db.execute('SELECT score,total FROM attempts'):
        if (score is None)!=(total is None) or (score is not None and not (type(score) is int and type(total) is int and 0<=score<=total and total>0)):
            raise ValueError('Yedekte geçersiz başarı kaydı var.')
    return {t:db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in sorted(tables)}


def _source(path):
    path=Path(path).resolve(strict=True)
    if not path.is_file() or path.stat().st_size>MAX_BYTES:raise ValueError('Yedek dosyası geçersiz veya çok büyük.')
    return sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=5)


def inspect_backup(path):
    with closing(_source(path)) as db:return _check(db)


def write_backup(db,destination):
    """Publish only a verified complete snapshot, never overwrite an existing file."""
    dest=Path(destination)
    if dest.exists():raise FileExistsError(dest)
    fd,temp=tempfile.mkstemp(prefix='.linguatr-backup-',suffix='.sqlite3',dir=dest.parent)
    os.close(fd)
    try:
        with closing(sqlite3.connect(temp)) as target:
            db.backup(target)
            _check(target)
        # Exclusive creation; do not overwrite even if another process created it.
        os.link(temp,dest)
    finally:
        Path(temp).unlink(missing_ok=True)
    return dest


def restore_backup(student,source):
    """Replace active DB after validation and an automatic pre-restore snapshot.

    Caller must hold exclusive application lock and stop other jobs. The
    existing sqlite connection stays valid, including references in ErrorMemory.
    """
    path=Path(source).resolve(strict=True)
    if path==student.path.resolve():raise ValueError('Etkin veritabanı geri yükleme kaynağı olamaz.')
    with closing(_source(path)) as src, closing(sqlite3.connect(':memory:')) as staged:
        _check(src)
        src.backup(staged)
        counts=_check(staged)
        name='before-restore-'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.sqlite3'
        undo=write_backup(student.db,student.path.parent/name)
        try:
            staged.backup(student.db)
            _check(student.db)
        except Exception:
            with closing(_source(undo)) as original:original.backup(student.db)
            raise
    return {'counts':counts,'undo':str(undo)}
