import unittest
from pathlib import Path
from collections import Counter
from linguatr.engine import Content, Quiz, correct, normalize
from linguatr.practice import practice_questions
from linguatr.advanced_review import review_rows, PREVIOUS, NEW, CHANGED, UNCHANGED, ORDINAL, review_question

ROOT=Path(__file__).resolve().parents[1]

class FullAdvancedReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Content(ROOT/'content/curriculum.sqlite3')
        cls.rows=review_rows(cls.c)

    @classmethod
    def tearDownClass(cls):cls.c.close()

    def test_full_source_and_all_decisions(self):
        self.assertEqual(len(self.rows),1054)
        self.assertEqual(Counter(r['level'] for r in self.rows),{'B1':504,'B2':550})
        self.assertEqual(len(PREVIOUS),78)
        self.assertEqual(len(NEW),976)
        self.assertEqual(CHANGED|UNCHANGED,NEW)
        self.assertFalse(CHANGED&UNCHANGED)
        self.assertEqual(sum(r['decision']=='changed' for r in self.rows),61+len(CHANGED))
        for row in self.rows:
            rid,n=row['id'],row['check']
            with self.subTest(id=rid,check=n):
                r=self.c.get('lesson',rid)
                q=practice_questions('lesson',r)[n-1]
                self.assertEqual(q['answers'][0],row['original_key'])
                self.assertEqual(len({normalize(a) for a in q['answers']}),len(q['answers']))
                for a in row['accepted']:
                    ok,_,feedback=Quiz([q]).answer(a)
                    self.assertTrue(ok)
                    if row['decision']=='changed':
                        self.assertIn('Senin cümlen:',feedback)
                if row['decision']=='changed':
                    self.assertTrue(row['reject'])
                    ok,_,feedback=Quiz([q]).answer(row['reject'])
                    self.assertFalse(ok)
                    self.assertIn('Senin cümlen:',feedback)
                    self.assertIn('Örnek cümle:',feedback)
                    self.assertIn('başka geçerli İngilizce ifadeler',feedback)

    def test_translation_mismatch_and_lexical_articles(self):
        for rid,n,part in [('c7-B1-lex-038',2,'saat altıda'),
                          ('c7-B1-lex-093',2,'taş köprü'),
                          ('c7-B1-lex-104',2,'son akşam vapurunu')]:
            q=practice_questions('lesson',self.c.get('lesson',rid))[n-1]
            self.assertIn(part,q['prompt'])
        r=self.c.get('lesson','c7-B2-lex-037')
        q=practice_questions('lesson',r)[0]
        self.assertTrue(correct('verify survey results',q['answers']))
        self.assertTrue(correct('check survey results',q['answers']))
        self.assertFalse(correct('verify the available evidence',q['answers']))
        self.assertFalse(correct('verify survey results',['verify the survey results']))

    def test_context_fingerprint(self):
        r=self.c.get('lesson','c7-B1-02-1')
        r['examples'][-2]['after']=' changed source.'
        with self.assertRaisesRegex(ValueError,'yeniden doğrulayın'):
            practice_questions('lesson',r)

    def test_semicolon_in_gloss(self):
        for i in range(30,34):
            r=self.c.get('lesson',f'c7-B2-lex-{i:03d}')
            for q,e in zip(practice_questions('lesson',r),r['examples'][-2:]):
                self.assertTrue(correct(e['answer'],q['answers']))
                self.assertIn('Ders hedefi:',q['why'])

    def test_spelling_not_global(self):
        self.assertFalse(correct('organize',['organise']))
        self.assertFalse(correct('a plan',['the plan']))
        q=practice_questions('lesson',self.c.get('lesson','c7-B2-lex-040'))[0]
        self.assertTrue(correct('enhance organizational resilience',q['answers']))
