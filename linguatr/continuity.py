"""Disposable cross-version fixture; never use a real student profile."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .engine import Student
from .backup import restore_backup


def seed(directory, lesson_id='rc1-fixture-lesson', existing=False):
    directory=Path(directory)
    if existing:
        if not (directory/'student.sqlite3').is_file() or (directory/'RC1_TEST_FIXTURE').exists():
            raise ValueError('Expected a fresh profile created by the old installed app')
    else:
        directory.mkdir(parents=True,exist_ok=False)
    with closing(Student(directory/'student.sqlite3')) as s:
        if s.db.execute('SELECT count(*) FROM attempts').fetchone()[0] or s.db.execute('SELECT count(*) FROM reviews').fetchone()[0] or s.db.execute('SELECT count(*) FROM settings').fetchone()[0]:
            raise ValueError('Refusing to seed nonempty profile')
        s.set('level','A1')
        s.set('minutes',45)
        s.attempt('lesson',lesson_id,2,2)
        s.review('v1',True)
        s.attempt('lesson_draft',lesson_id,detail={'text':'I am learning English.'})
        s.backup(directory/'old.sqlite3')
    (directory/'RC1_TEST_FIXTURE').write_text(json.dumps({'fixture':'anonymous RC1 fixture','lesson':lesson_id}),encoding='utf-8')


def rows(db):
    from .backup import REQUIRED, OPTIONAL
    tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    return {t:db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()
            for t in sorted(tables & (REQUIRED.keys()|OPTIONAL.keys()))}


def verify(directory):
    directory=Path(directory)
    marker=json.loads((directory/'RC1_TEST_FIXTURE').read_text(encoding='utf-8'))
    if marker.get('fixture')!='anonymous RC1 fixture' or not isinstance(marker.get('lesson'),str):
        raise ValueError('Not an RC1 disposable fixture')
    lesson_id=marker['lesson']
    with closing(Student(directory/'student.sqlite3')) as s:
        with closing(sqlite3.connect((directory/'old.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)) as old:
            expected=rows(old)
        assert rows(s.db)==expected
        assert s.setting('level')=='A1' and s.setting('minutes')==45
        assert s.lesson_passed(lesson_id)
        assert s.latest_draft('lesson',lesson_id)=='I am learning English.'
        assert s.db.execute('SELECT streak FROM reviews WHERE item=?',('v1',)).fetchone()==(1,)
        backup=s.backup(directory/'new.sqlite3')
        s.set('level','B2')
        s.attempt('lesson','rc1-temporary',1,2)
        undo=restore_backup(s,backup)['undo']
        assert rows(s.db)==expected
        with closing(sqlite3.connect(undo)) as db:
            assert json.loads(db.execute("SELECT value FROM settings WHERE key='level'").fetchone()[0])=='B2'
        bad=directory/'bad.json'
        bad.write_text('{}',encoding='ascii')
        try:
            s.import_legacy(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid legacy input accepted')
        assert rows(s.db)==expected
    print('RC1 profile continuity passed (anonymous old-source fixture).',flush=True)
