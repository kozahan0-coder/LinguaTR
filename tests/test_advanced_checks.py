import unittest
from pathlib import Path
from linguatr.engine import Content, Quiz, correct
from linguatr.practice import practice_questions
from linguatr.advanced_checks import CHECKS

ROOT=Path(__file__).resolve().parents[1]


class AdvancedCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Content(ROOT/'content/curriculum.sqlite3')

    @classmethod
    def tearDownClass(cls):
        cls.c.close()

    def test_verified_real_rows(self):
        self.assertEqual(len(CHECKS),61)
        for key,review in CHECKS.items():
            rid,num=key.rsplit(':',1)
            with self.subTest(key=key):
                r=self.c.get('lesson',rid)
                self.assertIn(r['level'],('B1','B2'))
                example=r['examples'][-2:][int(num)-1]
                self.assertEqual([example.get('before',''),example['answer'],example.get('after',''),example['tr']],review['source'])
                q=practice_questions('lesson',r)[int(num)-1]
                self.assertIn(review['instruction'],q['prompt'])
                self.assertIn(example['tr'],q['prompt'])
                self.assertIn('___',q['prompt'])
                for answer in [example['answer'],*review['alternatives']]:
                    ok,_,feedback=Quiz([q]).answer(answer)
                    self.assertTrue(ok)
                    self.assertIn('Senin cümlen: '+example.get('before','')+answer+example.get('after',''),feedback)
                    self.assertIn(review['explanation'],feedback)
                ok,_,feedback=Quiz([q]).answer(review['reject'])
                self.assertFalse(ok)
                self.assertIn('Senin cümlen:',feedback)
                self.assertIn(review['explanation'],feedback)
                self.assertFalse(correct(review['reject'],q['answers']))

    def test_no_global_relaxation(self):
        self.assertFalse(correct('left',['gone']))
        self.assertFalse(correct('ensure',['guarantee']))
        self.assertFalse(correct('would have met',['would not have missed']))

    def test_stale_override_rejected(self):
        r=self.c.get('lesson','c7-B1-01-1')
        r['examples'][-1]['tr']='Different meaning'
        with self.assertRaisesRegex(ValueError,'yeniden doğrulayın'):
            practice_questions('lesson',r)
