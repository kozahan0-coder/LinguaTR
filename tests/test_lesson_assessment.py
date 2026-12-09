import json
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from linguatr.engine import Content, Quiz, Student, correct, normalize
from linguatr.learning import completed_lessons
from linguatr.practice import practice_questions

ROOT = Path(__file__).resolve().parents[1]


class AnswerMatchingTests(unittest.TestCase):
    def test_equivalent_forms_in_both_directions(self):
        for full, short in [
                ('I am', "I'm"), ('I am ready.', 'I’m ready!'),
                ('I do not know.', "I don't know"), ('cannot', "can't"),
                ('It is raining', "It's raining"), ('They will stay', "They'll stay"),
                ('We are not going', "We aren't going"), ('We are not going', "We're not going"),
                ('Can you not see it?', "Can't you see it?")]:
            with self.subTest(full=full, short=short):
                self.assertTrue(correct(short, [full]))
                self.assertTrue(correct(full, [short]))

    def test_meaning_spelling_and_stored_keys(self):
        for entered, key in [('its ready', "it's ready"), ('were', "we're"), ("I cant", 'I cannot'),
                             ('do know', "don't know"), ('did not', "don't"), ("Yes, I'm.", 'Yes, I am.'),
                             ("Ada's bag", 'Ada is bag'), ("I'd go", 'I had go'),
                             ('Do not you understand?', "Don't you understand?")]:
            with self.subTest(entered=entered):
                self.assertFalse(correct(entered, [key]))
        self.assertNotEqual(normalize("I'm"), normalize('I am'))
        self.assertFalse(Quiz([{'answers': ['I am'], 'options': ['I am', "I'm"]}]).answer("I'm")[0])

    def test_contractions_as_explicit_lesson_target(self):
        content = Content(ROOT/'content/curriculum.sqlite3')
        self.addCleanup(content.close)
        questions = practice_questions('lesson', content.get('lesson', 'c7-A0-03-5'))
        self.assertIn('kısaltılmış', questions[0]['prompt'])
        self.assertFalse(Quiz(questions).answer('He is')[0])
        self.assertTrue(Quiz(questions).answer('He’s')[0])


class ProductionTests(unittest.TestCase):
    def test_resume_and_submit_once_preserving_preexisting_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'student.sqlite3'
            with closing(Student(path)) as s:
                s.attempt('lesson', 'old', 2, 2)
                s.db.execute("INSERT INTO legacy_lessons VALUES('imported',1,'{}')")
                failed = s.attempt('lesson', 'retry', 3, 4)
                s.attempt('lesson_draft', 'new', detail={'text': 'An old draft'})
                key = s.attempt('lesson_pending', 'new', 4, 4)
            with closing(Student(path)) as s:
                self.assertEqual(completed_lessons(s), {'old', 'imported'})
                self.assertTrue(s.lesson_passed('old'))
                self.assertTrue(s.lesson_passed('imported'))
                self.assertFalse(s.lesson_passed('new'))
                self.assertEqual(s.pending_lesson('new'), key)
                self.assertFalse(s.complete_production('new', key, ' ', False))
                self.assertFalse(s.complete_production('new', key, '...', False))
                self.assertFalse(s.complete_production('new', key, 'a'*12001, False))
                self.assertFalse(s.complete_production('other', key, 'Hello', False))
                self.assertFalse(s.complete_production('retry', failed, '', True))
                self.assertTrue(s.complete_production('new', key, 'Hello, Ada!', False))
                self.assertFalse(s.complete_production('new', key, 'Duplicate', False))
                self.assertIsNone(s.pending_lesson('new'))
                self.assertIn('new', completed_lessons(s))
                self.assertEqual(s.latest_draft('lesson', 'new'), 'Hello, Ada!')
                cat, score, total, raw = s.db.execute(
                    'SELECT category,score,total,detail FROM attempts WHERE id=?', (key,)).fetchone()
                self.assertEqual((cat, score, total), ('lesson', 4, 4))
                evidence = json.loads(raw)
                self.assertEqual(evidence['production'], 'written')
                self.assertFalse(evidence['self_checked'])
                self.assertEqual(s.db.execute('SELECT item,category FROM attempts WHERE id=?',
                                              (evidence['draft_id'],)).fetchone(), ('new', 'lesson_draft'))

    def test_oral_self_check_after_restoring_a_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            backup = Path(tmp)/'copy.sqlite3'
            with closing(Student(Path(tmp)/'a.sqlite3')) as s:
                key = s.attempt('lesson_pending', 'oral', 4, 4)
                s.backup(backup)
            with closing(Student(backup)) as restored:
                self.assertEqual(restored.pending_lesson('oral'), key)
                self.assertTrue(restored.complete_production('oral', key, '', True))
                self.assertTrue(restored.lesson_passed('oral'))
                raw, = restored.db.execute('SELECT detail FROM attempts WHERE id=?', (key,)).fetchone()
                self.assertEqual(json.loads(raw), {'production': 'self_check', 'self_checked': True})
