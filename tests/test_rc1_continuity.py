import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from linguatr.engine import Student, MAX_LEGACY_BYTES
from linguatr.migration import migrate_extended
from linguatr.backup import restore_backup, inspect_backup


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.s=Student(self.root/'student.sqlite3')
        self.addCleanup(self.s.close)
        self.s.set('level','A1')
        self.s.attempt('lesson','first',2,2)
        self.raw=json.dumps({'schemaVersion':'4.9','completedLessons':[],
                             'adaptive510':{'level':'B2'}}).encode()

    def unchanged(self):
        self.assertEqual(self.s.setting('level'),'A1')
        self.assertTrue(self.s.lesson_passed('first'))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM legacy').fetchone()[0],0)
        self.assertFalse(list(self.root.glob('before-restore-*')))
        self.assertFalse(list(self.root.glob('.linguatr-restore-*')))

    def snapshot(self, raw, sha=None, text=False):
        path=self.root/'legacy.sqlite3'
        with closing(sqlite3.connect(path)) as c, c:
            c.execute('CREATE TABLE snapshots(id INTEGER PRIMARY KEY,payload,sha)')
            c.execute('INSERT INTO snapshots VALUES(1,?,?)',
                      (raw.decode() if text else raw,sha or hashlib.sha256(raw).hexdigest()))
        return path

    def test_large_json_bounded_read(self):
        path=self.root/'large.json'
        with path.open('wb') as f:
            f.truncate(MAX_LEGACY_BYTES+1)
        with patch.object(Path,'read_bytes',side_effect=AssertionError('unbounded read')):
            with self.assertRaisesRegex(ValueError,'too large'):
                self.s.import_legacy(path)
        self.unchanged()

    def test_json_at_exact_limit(self):
        path=self.root/'max.json'
        raw=self.raw+b' '*(MAX_LEGACY_BYTES-len(self.raw))
        path.write_bytes(raw)
        self.assertEqual(self.s.import_legacy(path),hashlib.sha256(raw).hexdigest())

    def test_sqlite_large_blob(self):
        path=self.snapshot(b'x'*(MAX_LEGACY_BYTES+1))
        with self.assertRaisesRegex(ValueError,'too large'):
            self.s.import_legacy(path)
        self.unchanged()

    def test_sqlite_large_text_utf8(self):
        path=self.snapshot(('ü'*(MAX_LEGACY_BYTES//2+1)).encode(),text=True)
        with self.assertRaisesRegex(ValueError,'too large'):
            self.s.import_legacy(path)
        self.unchanged()

    def test_sqlite_valid_text(self):
        path=self.snapshot(self.raw,text=True)
        self.assertEqual(self.s.import_legacy(path),hashlib.sha256(self.raw).hexdigest())

    def test_sqlite_valid_blob(self):
        path=self.snapshot(self.raw)
        self.assertEqual(self.s.import_legacy(path),hashlib.sha256(self.raw).hexdigest())

    def test_sqlite_bad_hash(self):
        path=self.snapshot(self.raw,sha='0'*64)
        with self.assertRaisesRegex(ValueError,'checksum'):
            self.s.import_legacy(path)
        self.unchanged()

    def test_invalid_json(self):
        path=self.root/'bad.json'
        path.write_bytes(b'{}')
        with self.assertRaises(ValueError):
            self.s.import_legacy(path)
        self.unchanged()

    def test_migration_failure_rolls_back_archive(self):
        path=self.root/'legacy.json'
        path.write_bytes(self.raw)
        with patch('linguatr.migration._migrate',side_effect=RuntimeError('injected')):
            with self.assertRaises(RuntimeError):
                migrate_extended(self.s,None,path)
        self.unchanged()

    def test_restore_disk_stage_and_undo(self):
        path=self.s.backup(self.root/'backup.sqlite3')
        self.s.set('level','B2')
        result=restore_backup(self.s,path)
        self.assertEqual(self.s.setting('level'),'A1')
        self.assertTrue(self.s.lesson_passed('first'))
        self.assertEqual(inspect_backup(result['undo'])['attempts'],1)
        self.assertFalse(list(self.root.glob('.linguatr-restore-*')))

    def test_oversize_backup_no_change(self):
        path=self.s.backup(self.root/'backup.sqlite3')
        with patch('linguatr.backup.MAX_BYTES',1):
            with self.assertRaises(ValueError):
                restore_backup(self.s,path)
        self.unchanged()

    def test_restore_rejects_hardlink_to_live_database(self):
        import os
        path=self.root/'alias.sqlite3'
        os.link(self.s.path,path)
        with self.assertRaises(ValueError):
            restore_backup(self.s,path)
        self.unchanged()

    def test_wal_logical_size_limit(self):
        path=self.s.backup(self.root/'wal.sqlite3')
        with closing(sqlite3.connect(path)) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA wal_autocheckpoint=0')
            with db:
                db.execute('INSERT INTO settings VALUES(?,?)',('large',json.dumps('x'*100000)))
            with patch('linguatr.backup.MAX_BYTES',path.stat().st_size+1):
                with self.assertRaises(ValueError):
                    restore_backup(self.s,path)
        self.unchanged()
