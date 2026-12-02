import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from linguatr.downloads import install_model
from linguatr.engine import Content, Student
from linguatr.hardware import amd_profile
from linguatr.learning import daily_plan, exam_feedback, record_exam
from linguatr.tutor import completion_text, course_note


class ReleaseTests(unittest.TestCase):
    def test_amd_profile_without_device_and_with_vram(self):
        hw={'gpus':[],'available':8*1024**3,'recommendedThreads':6}
        self.assertEqual(amd_profile(hw),(6,4096,0))
        hw['gpus']=[{'vendor':'AMD','vram':12*1024**3}]
        self.assertEqual(amd_profile(hw),(6,4096,36))

    def test_tutor_cites_the_actual_course(self):
        content=Content(Path(__file__).resolve().parents[1]/'content/curriculum.sqlite3')
        self.addCleanup(content.close)
        note=course_note(content,'A1','I am a student. Neden am kullanılıyor?')
        self.assertIn('I ile am kullanılır',note)
        self.assertEqual(course_note(content,'A1','bambaşka bir soru'),'')

    def test_cli_end_marker(self):
        self.assertEqual(completion_text('{"test":1} [end of text]\n\n'),'{"test":1}')
        self.assertEqual(completion_text('Read [end of text] aloud.'),'Read [end of text] aloud.')

    def test_level_end_and_unscored_speaking(self):
        root=Path(__file__).resolve().parents[1]
        c=Content(root/'content/curriculum.sqlite3')
        self.addCleanup(c.close)
        with tempfile.TemporaryDirectory() as tmp:
            s=Student(Path(tmp)/'student.db')
            try:
                for row in c.db.execute("SELECT id FROM records WHERE category='lesson' AND level='A0'"):
                    s.attempt('lesson',row[0],2,2)
                self.assertEqual(daily_plan(c,s,'A0',30)[0]['category'],'exam')
                self.assertEqual(daily_plan(c,s,'A1',30)[0]['category'],'lesson')
                record_exam(s,'A0-1',(2,3),(1,3),'My name is Eva.','')
                result=exam_feedback(s,s.db.execute('SELECT max(id) FROM attempts').fetchone()[0])
                self.assertIn('2/3',result[0])
                self.assertIn('1/3',result[1])
                self.assertIn('Henüz yanıt yok',result[3])
            finally:s.close()

    def test_piper_pair_partial_failure_then_retry(self):
        class Reply(io.BytesIO):
            status=200
            headers={}
            def geturl(self):return 'https://example.com/model'
        blobs={'piper-config':b'{}','piper':b'onnx model'}
        def spec(key):
            data=blobs[key]
            return ('voice.onnx'+('.json' if key.endswith('config') else ''),
                    hashlib.sha256(data).hexdigest(),len(data),'https://example.com/'+key)
        def opener(req,**opts):return Reply(blobs[req.full_url.split('/')[-1]])
        with tempfile.TemporaryDirectory() as tmp, patch('linguatr.downloads.spec',spec):
            with self.assertRaises(ValueError):
                install_model('piper',tmp,opener=lambda req,**kw:Reply(b'{}'))
            self.assertFalse((Path(tmp)/'voice.onnx').exists())
            model=install_model('piper',tmp,opener=opener)
            self.assertEqual(model.read_bytes(),blobs['piper'])
            self.assertEqual(Path(str(model)+'.json').read_bytes(),b'{}')
