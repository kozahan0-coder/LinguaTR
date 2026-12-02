import json
import unittest
from pathlib import Path
from linguatr.engine import Content,Quiz,normalize
from linguatr.practice import practice_questions,audio_route,dictation_prompt,DICTATION_INSTRUCTION

ROOT=Path(__file__).resolve().parents[1]

class DictationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.c.close()

    def test_all_real_dictation_records_preserve_keys_and_audio(self):
        count=0
        for rid,raw in self.c.db.execute("SELECT id,payload FROM records WHERE category='context' AND json_extract(payload,'$.kind')='dictation'"):
            r=json.loads(raw)
            with self.subTest(id=rid):
                count+=1
                q,=practice_questions('context',r)
                self.assertEqual(q['answers'],r.get('accept') or [r['correct']])
                self.assertNotIn(normalize(r['correct']),normalize(q['prompt']))
                self.assertTrue(q['dictation'])
                self.assertTrue(Quiz([q]).answer(r['correct'])[0])
                self.assertFalse(Quiz([q]).answer('This is not the dictated text.')[0])
                self.assertEqual(audio_route('context',r,rid),('packaged','immersion:'+r['sourceId']))
                self.assertIsNotNone(self.c.audio_file('immersion',r['sourceId'],ROOT/'audio'))
        self.assertGreater(count,0)
        print('Real dictation checks:',count)

    def test_prompt_with_answer_is_replaced(self):
        self.assertEqual(dictation_prompt({'prompt':'Write: Hello there.','correct':'Hello there.'}),DICTATION_INSTRUCTION)
        self.assertEqual(dictation_prompt({'prompt':'İlk cümleyi yaz.','correct':'Hello there.'}),'İlk cümleyi yaz.')
