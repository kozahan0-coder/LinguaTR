import json
import unittest
from pathlib import Path
from linguatr.engine import Content,Quiz,normalize
from linguatr.practice import practice_questions,audio_route,dictation_prompt,DICTATION_INSTRUCTION,dictation_pause_ready,dictation_source_relation

ROOT=Path(__file__).resolve().parents[1]

class DictationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.c.close()

    def test_all_real_dictation_records_preserve_keys_and_audio(self):
        count=0;relations={}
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
                source=self.c.get('immersion',r['sourceId'])
                relation=dictation_source_relation(r['correct'],source['text'])
                self.assertNotEqual(relation,'needs_review')
                relations[relation]=relations.get(relation,0)+1
        self.assertEqual(count,832)
        self.assertEqual(relations,{'initial_sentence':711,'initial_sentence_after_label':121})
        print('Real dictation checks:',count)

    def test_prompt_with_answer_is_replaced(self):
        self.assertEqual(dictation_prompt({'prompt':'Write: Hello there.','correct':'Hello there.'}),DICTATION_INSTRUCTION)
        self.assertEqual(dictation_prompt({'prompt':'İlk cümleyi yaz.','correct':'Hello there.'}),'İlk cümleyi yaz.')

    def test_pause_gate_is_only_for_dictation_practice(self):
        state={'view':'detail','audio_mode':'content','paused':True,'position_ms':1800,'has_error':False}
        record={'kind':'dictation'}
        self.assertTrue(dictation_pause_ready('context',record,**state))
        for change in ({'position_ms':0},{'paused':False},{'view':'quiz'},{'audio_mode':''},{'has_error':True}):
            with self.subTest(change=change):
                self.assertFalse(dictation_pause_ready('context',record,**(state|change)))
        for cat,rec in [('exam',record),('immersion',record),('context',{'kind':'dinleme'})]:
            self.assertFalse(dictation_pause_ready(cat,rec,**state))

    def test_source_prefix_not_arbitrary_excerpt(self):
        self.assertEqual(dictation_source_relation('Hello.','A: Hello. Next.'),'initial_sentence_after_label')
        self.assertEqual(dictation_source_relation('Next.','Hello. Next.'),'needs_review')
