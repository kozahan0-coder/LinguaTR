import tempfile
import unittest
from pathlib import Path
from linguatr.engine import Content,Student,LEVELS
from linguatr.learning import record_exam,assessment_status
from linguatr.tutor import process_diagnostic,retry_empty_or_crashed_cpu
from tools.audit_curriculum import question_findings,run,ROOT


class ProcessResultTests(unittest.TestCase):
    def test_normal_output_no_retry(self):
        d=process_diagnostic(0,True,False,'Hello')
        self.assertIsNone(retry_empty_or_crashed_cpu(['-ngl','0'],d,False,False))

    def test_empty_output_one_retry(self):
        d=process_diagnostic(0,True,False,' ')
        a=['-ngl','0']
        self.assertEqual(retry_empty_or_crashed_cpu(a,d,False,False),a+['--seed','42'])
        self.assertIsNone(retry_empty_or_crashed_cpu(a,d,False,True))

    def test_crash_retry_and_normal_error_not_retried(self):
        a=['-ngl','0']
        self.assertIsNotNone(retry_empty_or_crashed_cpu(a,process_diagnostic(-1,False,False,'partial'),False,False))
        self.assertIsNone(retry_empty_or_crashed_cpu(a,process_diagnostic(1,True,False,''),False,False))

    def test_cancel_timeout_gpu_not_retried(self):
        self.assertIsNone(retry_empty_or_crashed_cpu(['-ngl','0'],process_diagnostic(0,True,False,''),True,False))
        self.assertIsNone(retry_empty_or_crashed_cpu(['-ngl','0'],process_diagnostic(-1,False,True,''),False,False))
        self.assertIsNone(retry_empty_or_crashed_cpu(['-ngl','12'],process_diagnostic(-1,False,False,''),False,False))


class CurriculumAuditTests(unittest.TestCase):
    def test_duplicate_and_ambiguous_options(self):
        self.assertEqual(question_findings({'prompt':'Choose','answers':['yes'],'options':['Yes','yes.','no']}),['duplicate_normalized_options','answer_option_count_not_one'])
        self.assertEqual(question_findings({'prompt':'Choose','answers':['yes'],'options':['yes','no']}),[])

    def test_all_levels_packet(self):
        c=Content(ROOT/'content/curriculum.sqlite3');self.addCleanup(c.close)
        r,p=run(c,ROOT/'audio')
        self.assertEqual(r['records'],37160)
        self.assertEqual(r['exam_forms'],30)
        for key in ('lesson_missing_contrast', 'lesson_missing_task', 'lesson_missing_criteria'):
            self.assertEqual(r['finding_counts'][key], 0)
        self.assertFalse(r['guided_lesson_supplements'])
        self.assertEqual(set(p),set(LEVELS))
        for level in LEVELS:
            self.assertEqual(len(p[level]['exams']),6)
            self.assertEqual(len(p[level]['samples']['lesson']), {'A0': 80, 'A1': 100}.get(level, 5))

    def test_all_levels_boundary_and_first_attempt(self):
        c=Content(ROOT/'content/curriculum.sqlite3');self.addCleanup(c.close)
        for level in LEVELS:
            with self.subTest(level=level), tempfile.TemporaryDirectory() as tmp:
                s=Student(Path(tmp)/'student.sqlite3')
                try:
                    ids=[f['id'] for f in c.list('exam',level)[0]]
                    def rec(i,r,l,source='reviewer',w='Written answer',sp='Spoken answer',scores=(2,2,2,2)):
                        record_exam(s,ids[i],(r,3),(l,3),w,sp,source,list(scores),list(scores))
                    rec(0,2,2)
                    rec(1,2,2)
                    self.assertFalse(assessment_status(c,s,level)['passed'])
                    rec(1,3,3)
                    self.assertFalse(assessment_status(c,s,level)['passed'])
                    rec(2,3,3,'self')
                    self.assertFalse(assessment_status(c,s,level)['passed'])
                    rec(3,3,3,scores=(2,2,1,2))
                    self.assertFalse(assessment_status(c,s,level)['passed'])
                    rec(4,3,3)
                    self.assertTrue(assessment_status(c,s,level)['passed'])
                finally:s.close()
