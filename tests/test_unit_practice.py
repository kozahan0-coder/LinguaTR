import json
import unittest
from collections import Counter
from pathlib import Path

from linguatr.engine import Content
from linguatr.lesson_support import study_support
from linguatr.practice import practice_questions
from linguatr.unit_practice import UNIT_PRACTICE
from linguatr.advanced_checks import CHECKS


class CurriculumPracticeTests(unittest.TestCase):
    def test_unit_tasks_and_scored_lesson_checks(self):
        root = Path(__file__).resolve().parents[1]
        content = Content(root / 'content/curriculum.sqlite3')
        self.addCleanup(content.close)
        units = Counter()
        checks = 0
        for row in content.db.execute("SELECT payload FROM records WHERE category='lesson'"):
            lesson = json.loads(row[0])
            if lesson['level'] in ('A0', 'A1'):
                group = lesson['group']
                units[group] += 1
                contrast, task, check = UNIT_PRACTICE[group]
                blocks = study_support(lesson)
                self.assertTrue(all(any(text in block for block in blocks)
                                    for text in (contrast, task, check)), lesson['id'])
            else:
                self.assertEqual(study_support(lesson), [], lesson['id'])
            questions = practice_questions('lesson', lesson)
            self.assertEqual(len(questions), 2)
            for number, (question, example) in enumerate(zip(questions, lesson['examples'][-2:]),1):
                self.assertEqual(question['prompt'].splitlines()[0], example['tr'])
                self.assertIn('___', question['prompt'])
                review=CHECKS.get(f"{lesson['id']}:{number}")
                self.assertEqual(question['answers'], [example['answer']]+(review['alternatives'] if review else []))
                self.assertIn(example['before'] + example['answer'] + example['after'],
                              question['why'])
                checks += 1
        self.assertEqual(units, {unit: 5 for unit in UNIT_PRACTICE})
        self.assertEqual(len(units), 36)
        self.assertEqual(checks, 1878)
