import json, tempfile, unittest, subprocess, shutil, wave
from pathlib import Path
from linguatr.engine import Student
from linguatr.memory import ErrorMemory
from linguatr.models import discover, configure
from linguatr.speech import whisper_command, synthesis_command, read_transcript, validate_audio
from linguatr.recording import write_pcm16

class SpeechMemory(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.p=Path(self.tmp.name).resolve(); self.student=Student(self.p/'student.sqlite3')
    def tearDown(self): self.student.close(); self.tmp.cleanup()
    def file(self,name):
        p=self.p/name;p.write_bytes(b'test');return p
    def test_discover(self):
        self.file('model.gguf');self.file('ggml-base.en.bin');self.file('random.bin');self.file('voice.onnx');self.file('voice.onnx.json');self.file('bad.onnx')
        self.assertEqual({x['name'] for x in discover(self.p)},{'model.gguf','ggml-base.en.bin','voice.onnx'})
        self.assertEqual(discover(''),[])
    def test_configure(self):
        exe=self.file('engine');model=self.file('model.gguf');configure(self.student,'llama',exe,model)
        self.assertEqual(self.student.setting('ai_model'),str(model)); self.assertEqual(self.student.setting('ai_exe'),str(exe))
        with self.assertRaises(ValueError):configure(self.student,'piper',exe,self.file('voice.onnx'))
        self.assertIsNone(self.student.setting('piper_model'))
    def test_whisper_args(self):
        exe=self.file('whisper-cli');model=self.file('ggml-base.bin');wav=self.p/'recording.wav';write_pcm16(wav,b'\x01\x00'*16000,16000,1)
        program,args=whisper_command(exe,model,wav,self.p/'result');self.assertEqual(program,str(exe));self.assertEqual(args[args.index('-f')+1],str(wav));self.assertIn('-otxt',args)
        write_pcm16(wav,b'\0\0'*22050,22050,1)
        with self.assertRaises(ValueError):whisper_command(exe,model,wav,self.p/'result')
    def test_transcript(self):
        p=self.p/'result.txt';p.write_text('Hello there.\n',encoding='utf-8');self.assertEqual(read_transcript(p),'Hello there.')
        p.write_text(' ');self.assertRaises(ValueError,read_transcript,p)
    def test_piper_stdin(self):
        exe=self.file('piper');model=self.file('voice.onnx');self.file('voice.onnx.json');program,args,data=synthesis_command(exe,model,'Hello\nWorld; not a command',self.p/'output.wav')
        self.assertEqual(program,str(exe));self.assertNotIn('Hello',args);self.assertEqual(data,b'Hello World; not a command\n');self.assertIn('--output_file',args)
    @unittest.skipUnless(shutil.which('espeak'),'eSpeak not installed')
    def test_real_espeak(self):
        wav=self.p/'sample.wav';program,args,data=synthesis_command('', '', 'Hello. This is a test.',wav,True)
        subprocess.run([program,*args],input=data,check=True,timeout=20,capture_output=True);self.assertGreater(validate_audio(wav),0.5)
    def test_memory_dedup_and_review(self):
        m=ErrorMemory(self.student);a=m.add('A1','She go.','She goes.','Third person.');b=m.add('A1','she go','she goes','Other note')
        self.assertEqual(a,b);self.assertEqual(len(m.list('A1')),1);self.assertEqual(m.list('B1'),[])
        m.review(a,True);self.assertEqual(m.list('A1')[0]['streak'],1);self.assertIn('She goes.',m.context('A1'));m.delete(a);self.assertEqual(m.list('A1'),[])
    def test_memory_persistence_and_backup(self):
        m=ErrorMemory(self.student);m.add('B2','an evidence','evidence','Uncountable.');p=self.p/'backup.sqlite3';self.student.backup(p)
        other=Student(p)
        try:self.assertEqual(len(ErrorMemory(other).list('B2')),1);self.assertEqual(other.stats(),{})
        finally:other.close()
    def test_memory_invalid(self):
        m=ErrorMemory(self.student)
        for args in [('B3','one','two','why'),('A1','a','a','why'),('A1','a','b','')]:
            with self.assertRaises(ValueError):m.add(*args)
        self.assertEqual(m.list('A1'),[])

class AssessmentAI(unittest.TestCase):
    def setUp(self):
        from linguatr.engine import Content
        self.tmp=tempfile.TemporaryDirectory();self.s=Student(Path(self.tmp.name)/'student.sqlite3');self.c=Content(Path(__file__).resolve().parents[1]/'content/curriculum.sqlite3')
    def tearDown(self):self.s.close();self.c.close();self.tmp.cleanup()
    def result(self,text,kind):
        from linguatr.ai_assessment import CRITERIA
        return json.dumps({'criteria':[{'name':k,'score':2,'quote':text[:4],'feedback':'Deneme geri bildirimi'} for k in CRITERIA[kind]]})
    def test_evidence(self):
        from linguatr.ai_assessment import evidence_ok,parse_result
        self.assertFalse(evidence_ok('hello '*80,'B2','writing'));self.assertFalse(evidence_ok('I am here','B2','writing'));self.assertTrue(evidence_ok('My name is Alex','A0','writing'))
        with self.assertRaises(ValueError):parse_result(self.result('False quote','writing'),'My name is Alex','writing')
    def test_bound_review_and_three_forms(self):
        from linguatr.ai_assessment import save_result,get_reviews,fingerprint,study_ready
        from linguatr.learning import record_exam,assessment_status
        forms=self.c.list('exam','A0')[0]
        for i,form in enumerate(forms[:3]):
            text=['My name is Alex','I like red apples','I live in Ankara'][i];spoken=['I am from Turkey','My bag is green','Today is a sunny day'][i]
            record_exam(self.s,form['id'],(3,3),(3,3),text,spoken,speech_source='confirmed_whisper')
            aid=self.s.db.execute('SELECT last_insert_rowid()').fetchone()[0]
            with self.assertRaises(ValueError):save_result(self.s,aid,'writing','wrong',self.result(text,'writing'))
            for kind,answer in [('writing',text),('speaking',spoken)]:save_result(self.s,aid,kind,fingerprint(answer),self.result(answer,kind))
            self.assertEqual(len(get_reviews(self.s,aid)),2);self.assertEqual(study_ready(self.c,self.s,'A0'),i==2)
        self.assertFalse(assessment_status(self.c,self.s,'A0')['passed'])
        self.s.db.execute("UPDATE attempts SET detail=json_set(detail,'$.speech_source','manual') WHERE id=?",(aid,));self.s.db.commit()
        self.assertFalse(study_ready(self.c,self.s,'A0'))
        self.s.db.execute("UPDATE attempts SET detail=json_set(detail,'$.speech_source','confirmed_whisper') WHERE id=?",(aid,));self.s.db.commit()
        self.assertTrue(study_ready(self.c,self.s,'A0'))
        self.s.db.execute('UPDATE attempts SET detail=json_set(detail,\'$.writing\',\'different text\') WHERE id=?',(aid,));self.s.db.commit()
        self.assertFalse(study_ready(self.c,self.s,'A0'))

    def test_resample(self):
        from linguatr.recording import whisper_wav
        p=Path(self.tmp.name);a=p/'source.wav';b=p/'converted.wav'
        write_pcm16(a,b'\x10\x00\x20\x00'*48000,48000,2)
        self.assertAlmostEqual(whisper_wav(a,b),1)
        with wave.open(str(b),'rb') as w:self.assertEqual((w.getframerate(),w.getnchannels(),w.getnframes()),(16000,1,16000));self.assertEqual(w.readframes(1),b'\x18\x00')

    def test_all_roleplay_turns(self):
        from linguatr.roleplay import RoleSession
        rows=self.c.db.execute("SELECT payload FROM records WHERE category='speaking' AND json_extract(payload,'$.kind')='role'").fetchall();self.assertEqual(len(rows),151)
        for row in rows:
            r=json.loads(row[0]);roles={x['speaker'] for x in r['lines']}
            for role in roles:
                session=RoleSession(r,role)
                while not session.finished:
                    state=session.state()
                    if state['mine']:
                        with self.assertRaises(ValueError):session.advance('')
                    session.advance(state['line'] if state['mine'] else '')
                self.assertEqual(len(session.responses),sum(x['speaker']==role for x in r['lines']))
