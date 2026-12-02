import json, unittest, tempfile, subprocess, shutil, os
from pathlib import Path
from linguatr.engine import Content, Quiz
from linguatr.practice import requires_audio, practice_questions
from tools.preflight import report
ROOT=Path(__file__).resolve().parents[1]

class PracticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.c.close()
    def test_all_objective_records(self):
        totals={}
        for category in ('lesson','immersion','exam','placement','context','question','pedagogy'):
            count=0
            for row in self.c.db.execute('SELECT payload FROM records WHERE category=?',(category,)):
                record=json.loads(row[0])
                for phase in ('reading','listening') if category=='exam' else ('',):
                    quiz=Quiz(practice_questions(category,record,phase))
                    while not quiz.finished:
                        q=quiz.current
                        self.assertTrue(q['prompt'].strip(),(category,record.get('id','unknown')))
                        self.assertTrue(quiz.answer(q['answers'][0])[0],(category,record.get('id','unknown')))
                    count+=1
            totals[category]=count
        self.assertEqual(totals,{'lesson':939,'immersion':1201,'exam':60,'placement':44,'context':11440,'question':7000,'pedagogy':7085})
    def test_full_sentence_instruction(self):
        r=self.c.get('pedagogy','p96:w510-001');q=practice_questions('pedagogy',r)[0]
        self.assertIn(r['task'],q['prompt']);self.assertIn(r['prompt'],q['prompt'])
        self.assertFalse(Quiz([q]).answer('am')[0]);self.assertTrue(Quiz([q]).answer('I am from Ankara.')[0])
    def test_audio_gate(self):
        self.assertTrue(requires_audio('exam',{},'listening'));self.assertFalse(requires_audio('exam',{},'reading'))
        for kind in ('dictation','dinleme'):self.assertTrue(requires_audio('context',{'kind':kind}))
        self.assertFalse(requires_audio('context',{'kind':'okuma'}));self.assertFalse(requires_audio('immersion',{'kind':'reading'}));self.assertTrue(requires_audio('immersion',{'kind':'dialogue'}))
    def test_readonly_diagnostics(self):
        info=report();self.assertEqual(info['integrity'],'ok');self.assertEqual(info['records'],37160)
    @unittest.skipUnless(os.name!='nt' and shutil.which('sh'),'POSIX shell required')
    def test_launcher_diagnostics_no_runtime_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            env=dict(os.environ,LINGUATR_PREVIEW_ROOT=str(ROOT),XDG_DATA_HOME=tmp)
            out=subprocess.check_output(['sh',str(ROOT/'packaging/launch-preview.sh'),'--diagnostics'],env=env,text=True)
            self.assertEqual(json.loads(out)['records'],37160);self.assertEqual(list(Path(tmp).iterdir()),[])
