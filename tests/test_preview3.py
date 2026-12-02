import hashlib, io, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from linguatr.downloads import install_model, verify, spec
from linguatr.hardware import inventory, cli_settings, apply_cli
from linguatr.engine import Student, Content
from linguatr.migration import migrate_extended

class Reply(io.BytesIO):
    status=200
    def __init__(self,data):super().__init__(data);self.headers={'Content-Length':str(len(data))}
    def geturl(self):return 'https://example.com/model.gguf'

class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.data=b'GGUF'+b'model'*500
        self.model=('test.gguf',hashlib.sha256(self.data).hexdigest(),10000,'https://example.com/model.gguf')
        self.p=patch('linguatr.downloads.spec',return_value=self.model);self.p.start();self.addCleanup(self.p.stop)
    def test_verified_download_and_existing(self):
        seen=[];out=install_model('x',self.root,progress=lambda n,t:seen.append((n,t)),opener=lambda *a,**k:Reply(self.data))
        self.assertEqual(out.read_bytes(),self.data);self.assertEqual(seen[-1],(len(self.data),len(self.data)))
        self.assertEqual(install_model('x',self.root,opener=lambda *a,**k:self.fail('unexpected download')),out)
        self.assertEqual(list(self.root.glob('*.part')),[])
    def test_digest_mismatch_cleanup(self):
        with self.assertRaisesRegex(ValueError,'SHA-256'):install_model('x',self.root,opener=lambda *a,**k:Reply(b'GGUFbad'))
        self.assertEqual(list(self.root.iterdir()),[])
    def test_invalid_magic(self):
        with self.assertRaisesRegex(ValueError,'GGUF'):install_model('x',self.root,opener=lambda *a,**k:Reply(b'bad'))
        self.assertEqual(list(self.root.iterdir()),[])
    def test_cancel_cleanup(self):
        state=[False]
        def progress(*_):state[0]=True
        with self.assertRaises(InterruptedError):install_model('x',self.root,lambda:state[0],progress,lambda *a,**k:Reply(self.data))
        self.assertEqual(list(self.root.iterdir()),[])
    def test_no_overwrite(self):
        out=self.root/'test.gguf';out.write_bytes(b'GGUFold')
        with self.assertRaises(ValueError):install_model('x',self.root,opener=lambda *a,**k:self.fail('unexpected download'))
        self.assertEqual(out.read_bytes(),b'GGUFold')
    def test_size_bound(self):
        with self.assertRaisesRegex(ValueError,'boyut'):install_model('x',self.root,opener=lambda *a,**k:Reply(b'GGUF'+b'a'*10001))
        self.assertEqual(list(self.root.iterdir()),[])
    def test_incomplete(self):
        r=Reply(self.data);r.headers['Content-Length']=str(len(self.data)+1)
        with self.assertRaisesRegex(ValueError,'tamamlanmadı'):install_model('x',self.root,opener=lambda *a,**k:r)
        self.assertEqual(list(self.root.iterdir()),[])

class HardwareTests(unittest.TestCase):
    def test_inventory(self):
        h=inventory(Path(__file__).parent);self.assertGreaterEqual(h['threads'],1);self.assertGreater(h['disk'],0);self.assertIn(h['recommendedModel'],('1.5','3'));self.assertIn('gpus',h)
    def test_flags(self):
        args=apply_cli(['-m','x','-c','4096','-n','384'],(8,8192,20));self.assertEqual(args.count('-c'),1);self.assertEqual(args[args.index('-c')+1],'8192');self.assertEqual(args[args.index('-ngl')+1],'20')
        for vals in [(0,4096,0),(4,100,0),(4,4096,100)]:
            with self.assertRaises(ValueError):cli_settings(*vals)

class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.s=Student(self.root/'student.sqlite3');self.c=Content(Path(__file__).resolve().parents[1]/'content/curriculum.sqlite3');self.addCleanup(self.s.close);self.addCleanup(self.c.close)
        self.ids={k:self.c.list(k,'A0')[0][0]['id'] for k in ('lesson','vocab','immersion','speaking')};self.path=self.root/'rc7.json'
    def write(self):
        i=self.ids;obj={'schemaVersion':'4.9','completedLessons':[],'adaptive510':{'level':'A0'},'course7':{i['lesson']:{'passed':True,'first':3,'draft':'My draft'}},'srs':{i['vocab']:{'reps':2,'nextReview':1760000000000},'unknown':{'reps':2,'nextReview':1}},'immersion74':{'records':{i['immersion']:{'attempts':3,'latest':3}},'drafts':{i['immersion']:{'text':'My answer'}}},'speaking75':{i['speaking']:{'attempts':1,'mode':'recorded'}}};self.path.write_text(json.dumps(obj));return self.path.read_bytes()
    def test_migration_history_not_scores(self):
        raw=self.write();result=migrate_extended(self.s,self.c,self.path);self.assertEqual((result['reviews'],result['activities'],result['drafts']),(1,2,2));self.assertEqual(result['unmatched_extended'],1);self.assertEqual(self.path.read_bytes(),raw);self.assertTrue(self.s.lesson_passed(self.ids['lesson']));self.assertEqual(self.s.latest_draft('lesson',self.ids['lesson']),'My draft');self.assertEqual(self.s.latest_draft('immersion',self.ids['immersion']),'My answer');self.assertEqual(self.s.db.execute('SELECT count(*) FROM attempts WHERE score IS NOT NULL').fetchone()[0],0);self.assertEqual(self.s.db.execute('SELECT count(*) FROM attempts WHERE category="exam"').fetchone()[0],0)
        r=migrate_extended(self.s,self.c,self.path);self.assertEqual((r['reviews'],r['activities'],r['drafts']),(0,0,0));self.assertEqual(self.s.db.execute('SELECT count(*) FROM attempts').fetchone()[0],4)
    def test_native_reviews_and_activity_win(self):
        self.write();self.s.review(self.ids['vocab'],True);self.s.attempt('speaking',self.ids['speaking']);before=self.s.db.execute('SELECT * FROM reviews').fetchone();r=migrate_extended(self.s,self.c,self.path);self.assertEqual((r['reviews'],r['activities']),(0,1));self.assertEqual(self.s.db.execute('SELECT * FROM reviews').fetchone(),before)
