import hashlib,os,stat,tempfile,unittest,zipfile
from pathlib import Path
from linguatr.installers import install_engine,audio_inventory
from linguatr.engine import Content

class EngineInstallTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.archive=self.root/'engine.zip';self.dest=self.root/'store'
    def make(self,entries):
        with zipfile.ZipFile(self.archive,'w') as z:
            for name,data in entries:
                if isinstance(name, str):
                    entry = zipfile.ZipInfo(name)
                    # Preserve the archive entry spelling on every host.
                    entry.filename = name
                else:
                    entry = name
                z.writestr(entry,data)
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()
    def install(self,digest,**kwargs):return install_engine('llama',self.archive,digest,self.dest,windows=False,**kwargs)
    def test_valid_install_no_execution(self):
        digest=self.make([('bin/llama-cli',b'not an actual executable'),('bin/lib.so',b'dependency')]);p=self.install(digest)
        self.assertEqual(p.read_bytes(),b'not an actual executable');self.assertEqual((p.parent/'lib.so').read_bytes(),b'dependency')
        if os.name!='nt':self.assertTrue(os.access(p,os.X_OK))
        with self.assertRaises(FileExistsError):self.install(digest)
    def test_windows_layout(self):
        d=self.make([('llama-cli.exe',b'EXE'),('llama.dll',b'DLL')]);p=install_engine('llama',self.archive,d,self.dest,windows=True);self.assertTrue(p.is_file());self.assertTrue((p.parent/'llama.dll').is_file())
    def test_wrong_digest(self):
        self.make([('llama-cli',b'payload')]);
        with self.assertRaisesRegex(ValueError,'SHA-256'):self.install('0'*64)
        self.assertEqual(list(self.dest.iterdir()),[])
    def test_traversal(self):
        for name in ('../evil','/absolute','bin\\evil','C:/evil','bin/CON.txt','bin/end.','bin/../evil'):
            with self.subTest(name=name):
                d=self.make([('llama-cli',b'x'),(name,b'bad')]);
                with self.assertRaises(ValueError):self.install(d)
        self.assertEqual(list(self.dest.iterdir()),[])
    def test_symlink(self):
        i=zipfile.ZipInfo('link');i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16
        d=self.make([('llama-cli',b'x'),(i,b'../evil')]);
        with self.assertRaises(ValueError):self.install(d)
    def test_collision(self):
        d=self.make([('llama-cli',b'x'),('lib.so',b'x'),('LIB.SO',b'y')]);
        with self.assertRaises(ValueError):self.install(d)
    def test_missing_or_multiple_programs(self):
        for entries in [[('README',b'x')],[('a/llama-cli',b'x'),('b/llama-cli',b'y')]]:
            with self.subTest(entries=entries):
                d=self.make(entries)
                with self.assertRaises(ValueError):self.install(d)
    def test_cancel_mid_extract(self):
        d=self.make([('llama-cli',b'x'*2000000)]);cancel=[False]
        def progress(*args):cancel[0]=True
        with self.assertRaises(InterruptedError):self.install(d,cancelled=lambda:cancel[0],progress=progress)
        self.assertEqual(list(self.dest.iterdir()),[])

class AudioTests(unittest.TestCase):
    def test_audio_root(self):
        c=Content(Path(__file__).resolve().parents[1]/'content/curriculum.sqlite3');self.addCleanup(c.close)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):audio_inventory(c,root)
            name=c.db.execute('select filename from audio limit 1').fetchone()[0];(root/name).write_bytes(b'x')
            path,n,total=audio_inventory(c,root);self.assertEqual(path,root.resolve());self.assertEqual(n,1);self.assertGreater(total,900)
