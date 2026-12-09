import json,sqlite3,tempfile,unittest,hashlib
from pathlib import Path
from linguatr.engine import Content,Student,Quiz,lesson_questions,options_question,correct
ROOT=Path(__file__).resolve().parents[1]
class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.content=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.content.close()
    def test_counts(self):
        self.assertEqual(self.content.counts(),{'lesson':939,'vocab':6000,'question':7000,'model':3000,'immersion':1201,'speaking':421,'exam':30,'placement':44,'pedagogy':7085,'context':11440})
    def test_integrity(self):self.assertEqual(self.content.db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
    def test_pagination(self):
        rows,total=self.content.list('lesson','A0',limit=60);second,_=self.content.list('lesson','A0',offset=60);self.assertEqual(total,80);self.assertEqual(len(second),20);self.assertFalse(set(x['id'] for x in rows)&set(x['id'] for x in second))
    def test_search(self):
        rows,total=self.content.list('vocab','A0','water');self.assertGreater(total,0);self.assertTrue(any(x['id']=='v1' for x in rows));self.assertEqual(self.content.list('vocab',query="' OR 1=1 --")[1],0)
    def test_all_lesson_checks(self):
        for row in self.content.db.execute("SELECT payload FROM records WHERE category='lesson'"):
            q=Quiz(lesson_questions(json.loads(row[0])))
            self.assertEqual([item['kind'] for item in q.questions], ['gap', 'gap', 'meaning', 'order'])
            self.assertIn(q.questions[2]['answers'][0], q.questions[2]['options'])
            order = q.questions[3]
            pieces = order['prompt'].splitlines()[-1].split(' / ')
            self.assertNotEqual(' '.join(pieces), order['answers'][0])
            self.assertCountEqual(' '.join(pieces).split(), order['answers'][0].split())
            while not q.finished:self.assertTrue(q.answer(q.current['answers'][0])[0])
    def test_all_exam_keys(self):
        for row in self.content.db.execute("SELECT payload FROM records WHERE category='exam'"):
            form=json.loads(row[0]);self.assertEqual(len(form['r']),3);self.assertEqual(len(form['l']),3)
            for item in form['r']+form['l']:
                q=options_question(item);self.assertIn(q['answers'][0],q['options']);self.assertEqual(q['answers'][0],item['options'][item['answer']])
    def test_immersion_questions(self):
        for row in self.content.db.execute("SELECT payload FROM records WHERE category='immersion'"):
            for item in json.loads(row[0])['questions']:
                q=options_question(item);self.assertIn(q['answers'][0],q['options'])
    def test_normalization(self):self.assertTrue(correct('  I don’t know. ',["I don't know"]));self.assertFalse(correct('',['x']))
    def test_student(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);s=Student(p/'student.sqlite3');s.set('level','B1');s.attempt('lesson','abc',1,2);self.assertFalse(s.lesson_passed('abc'));s.attempt('lesson','abc',2,2);self.assertTrue(s.lesson_passed('abc'));s.review('v1',True);self.assertEqual(s.due(),0);s.backup(p/'backup.sqlite3');s.close();s=Student(p/'student.sqlite3');self.assertEqual(s.setting('level'),'B1');self.assertTrue(s.lesson_passed('abc'));s.close()
    def test_legacy_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);raw=json.dumps({'schemaVersion':'4.9','completedLessons':[],'adaptive510':{},'course7':{'old':{'passed':True}}}).encode();old=p/'old.json';old.write_bytes(raw);s=Student(p/'new.sqlite3');sha=s.import_legacy(old);s.import_legacy(old);self.assertEqual(s.db.execute('SELECT count(*) FROM legacy').fetchone()[0],1);self.assertEqual(sha,hashlib.sha256(raw).hexdigest());self.assertEqual(old.read_bytes(),raw);self.assertEqual(s.stats(),{});s.close()
    def test_readonly(self):
        with self.assertRaises(sqlite3.OperationalError):self.content.db.execute('DELETE FROM records')
if __name__=='__main__':unittest.main()
