import copy
import json
import tempfile
import unittest
from pathlib import Path
from linguatr.engine import Content
from tools.listening_review import build_packet,compare_submissions,export_pack,validate_submission
ROOT=Path(__file__).resolve().parents[1]

class ListeningReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content=Content(ROOT/'content/curriculum.sqlite3')
        cls.packet,cls.keys=build_packet(cls.content,ROOT/'audio')
    @classmethod
    def tearDownClass(cls):cls.content.close()
    def submission(self,code):
        # Synthetic test fixture ONLY. Never counted as human evidence.
        return {'schema':self.packet['schema'],'packet_sha256':self.packet['packet_sha256'],'reviewer':code,'independent':True,
                'forms':[{'id':f['id'],'sha256':f['sha256'],'clarity':'clear','pace':'appropriate','pronunciation':'','notes':'',
                          'answers':[{'number':q['number'],'answer':self.keys[f['id'],q['number']],'evidence':'Synthetic test evidence'} for q in f['questions']]} for f in self.packet['forms']]}
    def test_packet_deterministic_and_blind(self):
        again,_=build_packet(self.content,ROOT/'audio')
        self.assertEqual(again,self.packet)
        self.assertEqual(len(self.packet['forms']),30)
        for f in self.packet['forms']:
            r=self.content.get('exam',f['id'])
            self.assertNotIn(r['listening'],json.dumps(f,ensure_ascii=False))
            for q in f['questions']:self.assertEqual(set(q),{'number','prompt','options'})
    def test_complete_review_and_disagreement(self):
        a,b=self.submission('a'),self.submission('b')
        result=compare_submissions(self.packet,self.keys,a,b)
        self.assertEqual(result['both_report_key'],90)
        self.assertEqual(result['follow_up'],0)
        b['forms'][0]['answers'][0]['answer']=None
        b['forms'][0]['answers'][0]['evidence']='Synthetic unclear test'
        b['forms'][0]['clarity']='partly_unclear'
        b['forms'][0]['notes']='Synthetic test'
        result=compare_submissions(self.packet,self.keys,a,b)
        self.assertEqual(result['both_report_key'],89)
        self.assertEqual(result['follow_up'],3)
        self.assertEqual(result['items'][0]['status'],'unclear_reported')
    def test_invalid_reviews_rejected(self):
        base=self.submission('a')
        for mutation in ('missing','hash','empty_evidence','invalid_answer','duplicate','declaration','packet'):
            x=copy.deepcopy(base)
            if mutation=='missing':x['forms'].pop()
            if mutation=='hash':x['forms'][0]['sha256']='bad'
            if mutation=='empty_evidence':x['forms'][0]['answers'][0]['evidence']=''
            if mutation=='invalid_answer':x['forms'][0]['answers'][0]['answer']='not an option'
            if mutation=='duplicate':x['forms'][1]=copy.deepcopy(x['forms'][0])
            if mutation=='declaration':x['independent']=False
            if mutation=='packet':x['packet_sha256']='wrong'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_submission(self.packet,x)
        with self.assertRaises(ValueError):compare_submissions(self.packet,self.keys,base,self.submission('A'))
    def test_export_actual_audio_and_html(self):
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            out=Path(td);packet=export_pack(self.content,ROOT/'audio',out)
            self.assertEqual(packet,self.packet)
            self.assertEqual(len(list(out.glob('*.mp3'))),30)
            for f in packet['forms']:
                self.assertEqual(hashlib.sha256((out/f['audio']).read_bytes()).hexdigest(),f['sha256'])
            html=(out/'index.html').read_text(encoding='utf-8')
            self.assertNotIn('__PACKET_JSON__',html)
            self.assertIn(packet['packet_sha256'],html)
            self.assertIn('Taslağı JSON kaydet',html)
