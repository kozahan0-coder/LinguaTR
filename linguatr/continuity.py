"""Disposable cross-version fixture; never use a real student profile."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .engine import Student
from .backup import restore_backup


def seed(directory):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=False)
    with closing(Student(directory/'student.sqlite3')) as s:
        s.set('level','A1')
        s.set('minutes',45)
        s.attempt('lesson','rc1-fixture-lesson',2,2)
        s.review('v1',True)
        s.attempt('lesson_draft','rc1-fixture-lesson',detail={'text':'I am learning English.'})
        s.backup(directory/'old.sqlite3')
    (directory/'RC1_TEST_FIXTURE').write_text('anonymous RC1 fixture\n',encoding='ascii')


def rows(db):
    return {t:db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()
            for t in ('settings','attempts','reviews','legacy_lessons','legacy')}


def verify(directory):
    directory=Path(directory)
    if (directory/'RC1_TEST_FIXTURE').read_text(encoding='ascii')!='anonymous RC1 fixture\n':
        raise ValueError('Not an RC1 disposable fixture')
    with closing(Student(directory/'student.sqlite3')) as s:
        with closing(sqlite3.connect((directory/'old.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)) as old:
            expected=rows(old)
        assert rows(s.db)==expected
        assert s.setting('level')=='A1' and s.setting('minutes')==45
        assert s.lesson_passed('rc1-fixture-lesson')
        assert s.latest_draft('lesson','rc1-fixture-lesson')=='I am learning English.'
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
