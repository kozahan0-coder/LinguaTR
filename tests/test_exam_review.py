import json
import tempfile
import unittest
from pathlib import Path
from linguatr.engine import Content,Student,Quiz,options_question
from linguatr.exam_guidance import FORM_GUIDE,QUESTION_TEXT,production_blocks,production_context,task_text,RUBRIC_LABELS
from linguatr.practice import practice_questions
from linguatr.learning import record_exam,assessment_status
from linguatr.ai_assessment import CRITERIA,build_request
from unittest.mock import patch
from tools.audit_exam_audio import compare, evidence_present, review_status, blind_item

ROOT=Path(__file__).resolve().parents[1]

class ExamReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.c.close()

    def test_all_forms_evidence_and_original_keys(self):
        count=0;changes=0;forms=set()
        for rid,raw in self.c.db.execute("SELECT id,payload FROM records WHERE category='exam' ORDER BY level,seq"):
            r=json.loads(raw);forms.add(rid)
            for phase,key in [('reading','r'),('listening','l')]:
                qs=practice_questions('exam',r,phase)
                spans=FORM_GUIDE[rid][phase+'_evidence']
                self.assertEqual(len(qs),3);self.assertEqual(len(spans),3)
                for i,(q,old,span) in enumerate(zip(qs,r[key],spans)):
                    with self.subTest(id=rid,phase=phase,index=i):
                        self.assertIn(span,r[phase])
                        expected=options_question(old)
                        self.assertEqual(q['answers'],expected['answers'])
                        self.assertCountEqual(q['options'],expected['options'])
                        self.assertTrue(Quiz([q]).answer(q['answers'][0])[0])
                        for other in q['options']:
                            if other not in q['answers']:self.assertFalse(Quiz([q]).answer(other)[0])
                        if q['prompt']!=expected['prompt']:
                            changes+=1
                            self.assertEqual((expected['prompt'],q['prompt']),QUESTION_TEXT[rid,phase,i])
                        count+=1
            for kind in ('writing','speaking'):
                ctx=production_context(r,kind)
                self.assertEqual(ctx['task'],r[kind]);self.assertEqual(len(ctx['rubric']),4)
                self.assertIn(FORM_GUIDE[rid][kind+'_brief'],task_text(ctx))
                self.assertNotIn(r['listening'],task_text(ctx))
                self.assertEqual(len(RUBRIC_LABELS[kind]),len(CRITERIA[kind]))
            self.assertIn(r['reading'],'\n'.join(production_blocks(r)))
        self.assertEqual(forms,set(FORM_GUIDE));self.assertEqual(len(forms),30)
        self.assertEqual(count,180);self.assertEqual(changes,6)

    def test_historic_attempts_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Student(Path(tmp)/'student.sqlite3')
            try:
                record_exam(s,'B2-1',(3,3),(3,3),'An old writing answer.','Old speech evidence.','reviewer',[2]*4,[2]*4)
                old=s.db.execute('SELECT detail FROM attempts ORDER BY id LIMIT 1').fetchone()[0]
                record_exam(s,'B2-2',(3,3),(3,3),'A new writing answer.','New speech evidence.','reviewer',[2]*4,[2]*4,production_revision='exam-production-1')
                self.assertTrue(assessment_status(self.c,s,'B2')['passed'])
                self.assertNotIn('production_revision',json.loads(old))
                self.assertEqual(s.db.execute('SELECT detail FROM attempts ORDER BY id LIMIT 1').fetchone()[0],old)
                new=json.loads(s.db.execute('SELECT detail FROM attempts ORDER BY id DESC LIMIT 1').fetchone()[0])
                self.assertEqual(new['production_revision'],'exam-production-1')
            finally:s.close()

    def test_ai_receives_current_form_context_and_rubric(self):
        form=self.c.get('exam','B2-1')
        ctx=production_context(form,'writing')
        text=' '.join('The evidence suggests that a broader evaluation should compare different districts and measure outcomes before adopting the policy permanently. The report describes a plausible improvement, but the available results do not establish causation. A reasonable alternative is to continue the experiment with appropriate comparisons and consider the costs, passenger comfort, accessibility, and operational consequences across the city. A comparison group would also help distinguish seasonal changes from the intervention itself.'.split())
        with patch('linguatr.ai_assessment.command',return_value=('engine',['-p','old','-n','384'])):
            _,args=build_request('engine','model','B2','writing',task_text(ctx),text,rubric=ctx['rubric'])
        prompt=args[args.index('-p')+1]
        self.assertIn(form['reading'],prompt)
        self.assertIn(ctx['rubric'][0],prompt)
        self.assertIn('Specific task criteria',prompt)
        self.assertIn('Learner answer:\n'+text,prompt)
        self.assertNotIn(form['listening'],prompt)

    def test_audio_comparison_keeps_negation_and_numbers(self):
        score,diff=compare('Not on Monday. At 7.','On Monday. At 8.')
        self.assertLess(score,1)
        self.assertTrue(any('not' in x['expected'] for x in diff))
        self.assertTrue(any('7' in x['expected'] for x in diff))

    def test_review_evidence_does_not_ignore_negation_or_homophones(self):
        self.assertTrue(evidence_present('ends in seven','It ends in 7.'))
        self.assertFalse(evidence_present('not on Monday','On Monday.'))
        self.assertFalse(evidence_present('two apples','To apples.'))
        self.assertFalse(evidence_present('at six','At seven.'))
        self.assertEqual(review_status(False,True),'small_only')
        self.assertEqual(review_status(False,False),'neither_literal')

    def test_blind_packet_never_contains_answer_key_or_transcript(self):
        for level in ('A0','A1','A2','B1','B2'):
            for i in range(1,7):
                r=self.c.get('exam',f'{level}-{i}')
                item=blind_item(r)
                self.assertEqual(len(item['questions']),3)
                self.assertEqual(item['audio'],r['id']+'.mp3')
                self.assertNotIn(r['listening'],json.dumps(item,ensure_ascii=False))
                for q in item['questions']:
                    self.assertEqual(set(q),{'number','prompt','options'})
                self.assertEqual(item['review']['answers'],['','',''])
