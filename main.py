import sys, os, tempfile
from linguatr import DISPLAY_VERSION
from pathlib import Path
from contextlib import nullcontext
from PySide6.QtCore import QUrl, QStandardPaths, QLockFile, qInstallMessageHandler, QtMsgType
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtQml import QQmlApplicationEngine
from linguatr.engine import Content,Student
from linguatr.controller import Controller

def main():
    if len(sys.argv)==4 and sys.argv[1]=='--rc2-motor-test':
        from linguatr.motor_acceptance import run
        run(Path(sys.argv[3]),sys.argv[2])
        return 0
    if len(sys.argv)==3 and sys.argv[1]=='--rc1-profile-test':
        from linguatr.continuity import verify
        verify(Path(sys.argv[2]))
        return 0
    smoke='--smoke-test' in sys.argv
    if sys.platform.startswith('linux') and (smoke or not any(
            p.is_file() for p in (Path('/usr/share/pipewire/client.conf'), Path('/etc/pipewire/client.conf'),
                                  Path.home()/'.config/pipewire/client.conf'))):
        os.environ.setdefault('QT_AUDIO_BACKEND', 'pulseaudio')
    if smoke:
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        os.environ.setdefault('QT_QUICK_BACKEND','software')
    app=QApplication([a for a in sys.argv if a!='--smoke-test']);app.setOrganizationName('LinguaTR');app.setApplicationName('LinguaTR9Alpha');app.setApplicationVersion(DISPLAY_VERSION)
    root=Path(__file__).resolve().parent
    # Keep the original app identity, including packaged builds, for migration compatibility.
    data=Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    with tempfile.TemporaryDirectory(prefix='linguatr-smoke-') if smoke else nullcontext() as tmp:
        if smoke:data=Path(tmp)
        data.mkdir(parents=True,exist_ok=True)
        lock=QLockFile(str(data/'instance.lock'))
        lock.setStaleLockTime(0)
        if not lock.tryLock(0):
            if not smoke:QMessageBox.warning(None,'LinguaTR','LinguaTR zaten açık veya öğrenci verisi başka bir işlem tarafından kullanılıyor.')
            return 2
        warnings=[]
        def capture(kind,context,message):
            if kind in (QtMsgType.QtWarningMsg,QtMsgType.QtCriticalMsg,QtMsgType.QtFatalMsg):
                warnings.append(message)
            print(message,file=sys.stderr)
        if smoke:qInstallMessageHandler(capture)
        content=Content(root/'content/curriculum.sqlite3');student=Student(data/'student.sqlite3');controller=None
        try:
            controller=Controller(content,student,Path(os.environ.get('LINGUATR_AUDIO',str(root/'audio'))))
            engine=QQmlApplicationEngine();engine.rootContext().setContextProperty('backend',controller);engine.load(QUrl.fromLocalFile(str(root/'qml/Main.qml')))
            if not engine.rootObjects():return 1
            if smoke:
                assert app.applicationVersion()==DISPLAY_VERSION
                assert engine.rootObjects()[0].property('title')=='LinguaTR · '+DISPLAY_VERSION
                controller.startPlacement();app.processEvents();assert controller.ui['view']=='placement'
                controller.navigate('today');controller.nextLesson();app.processEvents();assert controller.ui['view']=='detail'
                controller.tutorForLesson();app.processEvents()
                assert controller.ui['view']=='tutor' and controller.ui['tutorNote']
                controller.nextLesson();controller.startQuiz();app.processEvents();assert controller.ui['view']=='quiz'
                while not controller.quiz.finished:
                    controller.answer(controller.quiz.current['answers'][0]);app.processEvents()
                controller.finish();app.processEvents();assert controller.ui['view']=='list'
                # A loaded root alone does not imply valid runtime bindings.
                for category in ('lesson','vocab','pedagogy','question','model','immersion','speaking','exam','context'):
                    controller.browse(category);app.processEvents();assert controller.ui['rows']
                    controller.open(controller.ui['rows'][0]['id']);app.processEvents();assert controller.ui['view']=='detail'
                for view in ('today','practice','profile','models','memory','tutor'):
                    controller.navigate(view);app.processEvents();assert controller.ui['view']==view
                # Real QML label bindings: instruction must be visible before answering.
                controller.browse('lesson');controller.setLevel('B1');controller.open('c7-B1-63-1')
                controller.startQuiz();app.processEvents()
                window=engine.rootObjects()[0]
                assert window.property('quizPromptVisible')
                assert 'Deny sonrasında -ing' in window.property('quizPromptText')
                controller.answer('having been');app.processEvents()
                assert 'Kabul edildi.' in controller.ui['feedback']
                assert 'waste fiilini' in window.property('quizPromptText')
                controller.answer('to waste');app.processEvents()
                assert window.property('quizFeedbackVisible')
                assert 'Senin cümlen: We avoid to waste food.' in window.property('quizFeedbackText')
                assert 'Avoid sonrasında -ing' in window.property('quizFeedbackText')
                controller.browse('lesson');controller.setLevel('B2');controller.open('c7-B2-lex-037')
                controller.startQuiz();app.processEvents()
                assert window.property('quizPromptVisible')
                assert 'hedef ifadeyi' in window.property('quizPromptText')
                controller.answer('verify survey results');app.processEvents()
                assert 'Kabul edildi.' in window.property('quizFeedbackText')
                assert 'verify survey results' in window.property('quizFeedbackText')
                print('B1-B2 lesson QML prompt and feedback passed.')
                # Representative production-screen smoke with real exam record.
                # The audio audit separately decodes the actual MP3 files; no
                # playback or acoustic claim is made by this offscreen test.
                controller.browse('exam');controller.setLevel('B2');controller.open('B2-1')
                controller.startQuiz();app.processEvents()
                while not controller.quiz.finished:
                    controller.answer(controller.quiz.current['answers'][0]);app.processEvents()
                controller.finish();app.processEvents()
                assert controller.ui['examPhase']=='listening' and not controller.ui['ready']
                assert content.get('exam','B2-1')['listening'] not in '\n'.join(controller.ui['blocks'])
                controller.heard=True
                controller.startQuiz();app.processEvents()
                while not controller.quiz.finished:
                    controller.answer(controller.quiz.current['answers'][0]);app.processEvents()
                controller.finish();app.processEvents()
                assert controller.ui['view']=='exam_production'
                blocks='\n'.join(controller.ui['blocks'])
                assert content.get('exam','B2-1')['reading'] in blocks
                assert content.get('exam','B2-1')['listening'] not in blocks
                assert 'kanıt sınırı' in blocks and 'Anlam/ileti' in blocks
                print('Exam production source and rubric UI smoke passed.')
                # Dictation: authentic record and existing audio gate, no
                # transcript or answer before the student's submission.
                import json
                row=content.db.execute("SELECT id,payload FROM records WHERE category='context' AND json_extract(payload,'$.kind')='dictation' ORDER BY level,seq LIMIT 1").fetchone()
                assert row is not None
                rid,raw=row;record=json.loads(raw)
                controller.browse('context');controller.setLevel(record['level']);controller.open(rid);app.processEvents()
                from linguatr.engine import normalize
                expected=record['correct']
                assert controller.ui['title']=='Dikte · Dinle ve yaz'
                assert normalize(expected) not in normalize('\n'.join(controller.ui['blocks']))
                assert not controller.ui['ready']
                controller.startQuiz();assert controller.view=='detail'
                controller.startDictationAfterPause();assert controller.view=='detail'
                assert not controller.ui['dictationPauseReady']
                # Simulate only the paused player's state to exercise the actual
                # slot, not real audio output. No exam gate is relaxed.
                from unittest.mock import patch
                with patch.object(controller,'_dictation_pause_ready',return_value=True):
                    assert controller.ui['dictationPauseReady']
                    controller.startDictationAfterPause();app.processEvents()
                    assert controller.view=='quiz' and not controller.heard
                    assert window.property('quizPromptVisible')
                controller.open(rid);app.processEvents()
                # Simulated completion for smoke only; real decoding was
                # verified independently, not claimed by this test.
                controller.heard=True;controller.startQuiz();app.processEvents()
                assert controller.view=='quiz' and window.property('quizPromptVisible')
                assert normalize(expected) not in normalize(window.property('quizPromptText'))
                assert not controller.ui['blocks']
                controller.answer(expected);app.processEvents()
                assert window.property('quizFeedbackVisible')
                assert 'Örnek metin: '+expected in window.property('quizFeedbackText')
                print('Dictation transcript hidden until answer; audio gate and feedback passed.')
                invalid=[w for w in warnings if ('Main.qml:' in w or 'qrc:/' in w) and any(t in w for t in ('ReferenceError','TypeError','Binding loop','Unable to assign','Cannot assign','is not a function'))]
                if invalid:
                    print('QML runtime binding failures: '+repr(invalid),file=sys.stderr);return 3
                print(f'Qt smoke passed (platform={app.platformName()}).');return 0
            return app.exec()
        finally:
            if controller:controller.shutdown()
            student.close();content.close();lock.unlock()
            if smoke:qInstallMessageHandler(None)
if __name__=='__main__':sys.exit(main())
