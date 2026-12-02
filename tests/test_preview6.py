import json,sqlite3,tempfile,unittest
from contextlib import closing
from pathlib import Path
from linguatr.engine import Student
from linguatr.memory import ErrorMemory
from linguatr.backup import restore_backup,inspect_backup

class NativeBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.student=Student(self.root/'student.sqlite3');self.addCleanup(self.student.close)
        self.student.set('level','A1');self.student.attempt('lesson','first',2,2)
    def test_restore_keeps_connection_and_undo(self):
        memory=ErrorMemory(self.student);memory.add('A1','I goes','I go','Özne uyumu')
        path=self.student.backup(self.root/'old.sqlite3');before=path.read_bytes()
        self.student.set('level','B2');self.student.attempt('lesson','new',2,2)
        memory.add('B2','I has','I have','Özne uyumu')
        result=restore_backup(self.student,path)
        self.assertEqual(self.student.setting('level'),'A1');self.assertFalse(self.student.done('lesson','new'))
        self.assertEqual(len(memory.list('A1')),1);self.assertEqual(memory.list('B2'),[])
        self.assertEqual(path.read_bytes(),before)
        with closing(sqlite3.connect(result['undo'])) as db, db:
            self.assertEqual(json.loads(db.execute("SELECT value FROM settings WHERE key='level'").fetchone()[0]),'B2')
        self.assertEqual(result['counts']['attempts'],1)
    def test_restore_old_without_optional_table(self):
        backup=self.student.backup(self.root/'no-memory.sqlite3')
        ErrorMemory(self.student).add('A1','I goes','I go','Özne uyumu')
        restore_backup(self.student,backup)
        self.assertEqual(ErrorMemory(self.student).list('A1'),[])
    def test_no_overwrite(self):
        p=self.root/'exists.sqlite3';p.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):self.student.backup(p)
        self.assertEqual(p.read_bytes(),b'keep')
    def test_wrong_db(self):
        path=self.root/'wrong.sqlite3'
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE snapshots(id INTEGER)')
        with self.assertRaises(ValueError):restore_backup(self.student,path)
        self.assertEqual(self.student.setting('level'),'A1');self.assertFalse(list(self.root.glob('before-restore*')))
    def test_corrupt(self):
        p=self.root/'bad.sqlite3';p.write_bytes(b'not sqlite')
        with self.assertRaises(sqlite3.DatabaseError):restore_backup(self.student,p)
        self.assertTrue(self.student.lesson_passed('first'))
    def test_schema_trigger_rejected(self):
        p=self.student.backup(self.root/'trigger.sqlite3')
        with closing(sqlite3.connect(p)) as db, db:
            db.execute('CREATE TRIGGER surprise AFTER INSERT ON settings BEGIN DELETE FROM attempts; END')
        with self.assertRaises(ValueError):restore_backup(self.student,p)
        self.assertTrue(self.student.lesson_passed('first'))
    def test_invalid_json_rejected(self):
        p=self.student.backup(self.root/'json.sqlite3')
        with closing(sqlite3.connect(p)) as db, db:
            db.execute("UPDATE attempts SET detail='broken'")
        with self.assertRaises(ValueError):inspect_backup(p)
    def test_invalid_score_rejected(self):
        p=self.student.backup(self.root/'score.sqlite3')
        with closing(sqlite3.connect(p)) as db, db:
            db.execute('UPDATE attempts SET score=99')
        with self.assertRaises(ValueError):restore_backup(self.student,p)
        self.assertTrue(self.student.lesson_passed('first'))
    def test_same_db(self):
        with self.assertRaises(ValueError):restore_backup(self.student,self.student.path)
    def test_cleanup_on_bad_source(self):
        with self.student.db:self.student.db.execute("UPDATE attempts SET detail='bad'")
        target=self.root/'invalid.sqlite3'
        with self.assertRaises(ValueError):self.student.backup(target)
        self.assertFalse(target.exists());self.assertFalse(list(self.root.glob('.linguatr-backup-*')))
