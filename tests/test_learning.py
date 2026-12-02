import hashlib,json,tempfile,unittest
from pathlib import Path
from linguatr.engine import Content, Student, LEVELS
from linguatr.learning import Placement, daily_plan, record_exam, assessment_status
from linguatr.migration import migrate
from linguatr.tutor import command
ROOT=Path(__file__).resolve().parents[1]
class Workflows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.content=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.content.close()
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name).resolve();self.s=Student(self.p/'student.sqlite3')
    def tearDown(self):self.s.close();self.tmp.cleanup()
    def test_placement_full(self):
        p=Placement(self.content);n=0
        while not p.recommendation:p.answer(p.quiz.current['answers'][0]);n+=1
        self.assertEqual(n,44);self.assertEqual(p.recommendation,'B2')
    def test_placement_stop(self):
        for i,level in enumerate(LEVELS):
            p=Placement(self.content)
            while not p.recommendation:p.answer('' if p.index==i else p.quiz.current['answers'][0])
            self.assertEqual(p.recommendation,LEVELS[min(i,3)]);self.assertEqual(list(p.results),list(LEVELS[:i+1]))
    def test_all_plans(self):
        for level in LEVELS:
            for minutes in (20,30,45,60):
                with self.subTest(level=level,minutes=minutes):
                    p=daily_plan(self.content,self.s,level,minutes);self.assertEqual(sum(x['minutes'] for x in p),minutes);self.assertEqual(len(p),6)
                    for x in p:self.assertEqual(self.content.get(x['category'],x['id'])['level'],level)
    def test_plan_failure_priority(self):
        rows,_=self.content.list('lesson','B1');rid=rows[3]['id'];self.s.attempt('lesson',rid,0,2)
        self.assertEqual(daily_plan(self.content,self.s,'B1',30)[0]['id'],rid)
    def test_exam_all_levels(self):
        for level in LEVELS:
            forms,_=self.content.list('exam',level);ids=[r['id'] for r in forms];self.assertEqual(len(ids),6)
            record_exam(self.s,ids[0],(3,3),(2,3),'written','reviewer heard speech','reviewer',[2]*4,[2]*4)
            self.assertFalse(assessment_status(self.content,self.s,level)['passed'])
            record_exam(self.s,ids[1],(2,3),(3,3),'written','reviewer heard speech','reviewer',[2]*4,[2]*4)
            self.assertTrue(assessment_status(self.content,self.s,level)['passed'])
    def test_exam_first_attempt_and_self(self):
        ids=[x['id'] for x in self.content.list('exam','A0')[0]]
        record_exam(self.s,ids[0],(3,3),(3,3),'a','b','self',[3]*4,[3]*4)
        for x in ids[:2]:record_exam(self.s,x,(3,3),(3,3),'a','b','reviewer',[3]*4,[3]*4)
        self.assertFalse(assessment_status(self.content,self.s,'A0')['passed'])
    def test_exam_invalid(self):
        for args in [((4,3),(3,3),'x','y','self',None,None),((3,3),(3,3),'','y','reviewer',[2]*4,[2]*4),((3,3),(3,3),'x','y','reviewer',[2]*3,[2]*4)]:
            with self.assertRaises(ValueError):record_exam(self.s,'A0-1',*args)
        self.assertEqual(self.s.stats(),{})
    def test_migrate(self):
        rid=self.content.list('lesson','A1')[0][0]['id'];raw=json.dumps({'schemaVersion':'4.9','completedLessons':[],'adaptive510':{'level':'A1','minutes':45},'course7':{rid:{'passed':True,'latest':3,'draft':'x'},'bad':{'passed':True,'latest':4}}}).encode();path=self.p/'legacy.json';path.write_bytes(raw)
        a=migrate(self.s,self.content,path);self.assertEqual(a,{'matched':1,'passed':1,'unmatched':1,'archived':True});self.assertEqual(migrate(self.s,self.content,path),a);self.assertTrue(self.s.lesson_passed(rid));self.assertEqual(self.s.stats(),{});self.assertEqual(self.s.setting('level'),'A1');self.assertEqual(path.read_bytes(),raw)
    def test_migrate_existing_preferences(self):
        self.s.set('level','B2');path=self.p/'old.json';path.write_text(json.dumps({'schemaVersion':'4.9','completedLessons':[],'adaptive510':{'level':'A0'},'course7':{}}));migrate(self.s,self.content,path);self.assertEqual(self.s.setting('level'),'B2')
    def test_tutor_command(self):
        exe=self.p/'llama-cli';exe.touch();model=self.p/'a model.gguf';model.touch();program,args=command(str(exe),str(model),'B1','writing','test ; echo hello');self.assertEqual(program,str(exe));self.assertIn(str(model),args);self.assertIn('test ; echo hello',args[args.index('-p')+1]);self.assertIn('--single-turn',args)
        with self.assertRaises(ValueError):command(str(exe),str(model),'B1','writing','')
        with self.assertRaises(ValueError):command(str(exe),str(self.p/'missing.gguf'),'B1','writing','test')
if __name__=='__main__':unittest.main()
