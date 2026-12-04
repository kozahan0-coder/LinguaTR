import json
import unittest
from pathlib import Path
from linguatr.engine import Content
from linguatr.lesson_support import study_support
from linguatr.practice import audio_route

ROOT=Path(__file__).resolve().parents[1]


class GuidedLessonTests(unittest.TestCase):
    def test_legacy_supplement_and_no_answer_leak(self):
        r={'level':'A0','rule':'Rule','examples':[{'answer':'teaching'}, {'answer':'SECRET_ONE'}, {'answer':'SECRET_TWO'}]}
        result=study_support(r)
        self.assertEqual(len(result),3)
        self.assertIn('Rehberli üretim',result[1])
        self.assertNotIn('SECRET',str(result))
        self.assertNotIn('task',r)

    def test_authored_fields_preserved(self):
        r={'level':'B2','examples':[{'answer':'x'}]*3,'contrast':'own','task':'own','criteria':'own'}
        self.assertEqual(study_support(r),[])
        del r['task']
        self.assertEqual(len(study_support(r)),1)

    def test_real_all_lessons(self):
        c=Content(ROOT/'content/curriculum.sqlite3');self.addCleanup(c.close)
        authored = {'A0': [], 'A1': []}
        for (payload,) in c.db.execute("SELECT payload FROM records WHERE category='lesson'"):
            lesson = json.loads(payload)
            with self.subTest(lesson=lesson['id']):
                self.assertEqual(study_support(lesson), [])
                if lesson['level'] in authored:
                    authored[lesson['level']].append(lesson)
        for level, expected in [('A0', 80), ('A1', 100)]:
            lessons = authored[level]
            self.assertEqual(len(lessons), expected)
            for field in ('contrast', 'task', 'criteria'):
                values = [lesson[field].strip() for lesson in lessons]
                self.assertTrue(all(values))
                self.assertEqual(len(set(values)), expected, (level, field))

    def test_audio_routing(self):
        self.assertEqual(audio_route('context',{'kind':'dictation','sourceId':'old'},'current'),('packaged','immersion:old'))
        self.assertEqual(audio_route('context',{'kind':'dinleme','context':'Hello.'},'current'),('tts',None))
        self.assertEqual(audio_route('context',{'kind':'dinleme','context':''},'current'),('invalid_tts',None))
        self.assertEqual(audio_route('context',{'kind':'dictation'},'current'),('invalid_reference',None))
        self.assertEqual(audio_route('exam',{},'f','listening'),('packaged','exam:f'))
        self.assertEqual(audio_route('exam',{},'f','reading'),('none',None))

    def test_real_audio_references(self):
        c=Content(ROOT/'content/curriculum.sqlite3');self.addCleanup(c.close)
        available={r[0] for r in c.db.execute('SELECT record_id FROM audio')}
        # Every scored exam keeps its own recorded audio; practice may use TTS.
        for row in c.db.execute("SELECT id,payload FROM records WHERE category='exam'"):
            kind,key=audio_route('exam',json.loads(row[1]),row[0],'listening')
            self.assertEqual(kind,'packaged')
            self.assertIn(key,available)
