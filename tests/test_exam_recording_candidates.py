import json
import tempfile
import unittest
from pathlib import Path
from linguatr.engine import Content
from tools.compare_exam_recordings import TARGETS,check_original,blind_form,export_blind,decision
ROOT=Path(__file__).resolve().parents[1]

class ExamRecordingCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=Content(ROOT/'content/curriculum.sqlite3')
    @classmethod
    def tearDownClass(cls):cls.c.close()

    def test_targets_bound_to_actual_source_and_audio(self):
        for rid,target in TARGETS.items():
            r=self.c.get('exam',rid)
            audio=self.c.audio_file('exam',rid,ROOT/'audio')
            self.assertEqual(check_original(r,audio),target)
            with tempfile.TemporaryDirectory() as td:
                bad=Path(td)/audio.name;bad.write_bytes(b'bad')
                with self.assertRaises(ValueError):check_original(r,bad)

    def test_blind_pack_contains_questions_not_source_or_keys(self):
        forms=[blind_form(self.c.get('exam',rid)) for rid in TARGETS]
        self.assertEqual(sum(len(f['questions']) for f in forms),6)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);packet=export_blind(forms,root)
            page=(root/'index.html').read_text(encoding='utf-8')
            self.assertEqual(page.count('<audio controls'),4)
            self.assertEqual(page.count('<select id='),12)
            self.assertIn(packet['packet_sha256'],page)
            for f in forms:
                r=self.c.get('exam',f['id'])
                self.assertNotIn(r['listening'],json.dumps(packet,ensure_ascii=False))
                self.assertNotIn(r['listening'],page)
                for q in f['questions']:self.assertEqual(set(q),{'number','prompt','options'})

    def test_asr_gain_does_not_authorize_replacement(self):
        def result(vals):return {m:{'literal_evidence':vals} for m in ('tiny','small')}
        a=result([False,True,True]);b=result([True,True,True])
        d=decision(a,b,1)
        self.assertEqual((d['original_matches'],d['candidate_matches']),(4,6))
        self.assertTrue(d['eligible_for_human_comparison'])
        self.assertFalse(d['replacement_authorized'])
        self.assertFalse(decision(a,result([True,False,True]),1)['eligible_for_human_comparison'])
