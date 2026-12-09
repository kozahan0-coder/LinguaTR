import sys, os, tempfile
from linguatr import DISPLAY_VERSION
from pathlib import Path
from contextlib import nullcontext
from PySide6.QtCore import QObject, QMetaObject, QUrl, QStandardPaths, QLockFile, qInstallMessageHandler, QtMsgType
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
                lesson_id = controller.rid
                assert not student.lesson_passed(lesson_id)
                controller.finish();app.processEvents();assert controller.ui['view']=='lesson_production'
                assert all(controller.record[key] in controller.ui['blocks'] for key in ('task','criteria'))
                window = engine.rootObjects()[0]
                submit = window.findChild(QObject, 'submitLesson')
                check = window.findChild(QObject, 'lessonSelfCheck')
                assert submit.property('visible') and not submit.property('enabled')
                controller.browse('lesson');controller.open(lesson_id);controller.startQuiz();app.processEvents()
                assert controller.ui['view']=='lesson_production' and not student.lesson_passed(lesson_id)
                assert QMetaObject.invokeMethod(check, 'click')
                assert submit.property('enabled') and QMetaObject.invokeMethod(submit, 'click')
                app.processEvents();assert controller.ui['view']=='list' and student.lesson_passed(lesson_id)
                controller.nextLesson();controller.startQuiz()
                while not controller.quiz.finished:controller.answer('incorrect test answer')
                failed_id = controller.rid
                controller.finish()
                assert controller.ui['view']=='list' and not student.lesson_passed(failed_id)
                controller.open(failed_id);controller.startQuiz()
                while not controller.quiz.finished:controller.answer(controller.quiz.current['answers'][0])
                controller.finish();app.processEvents()
                assert not check.property('checked') and not submit.property('enabled')
                draft = window.findChild(QObject, 'productionDraft')
                draft.setProperty('text', 'Good morning, Ada.')
                assert submit.property('enabled') and QMetaObject.invokeMethod(submit, 'click')
                assert student.lesson_passed(failed_id) and student.latest_draft('lesson', failed_id)=='Good morning, Ada.'
                # A loaded root alone does not imply valid runtime bindings.
                for category in ('lesson','vocab','pedagogy','question','model','immersion','speaking','exam','context'):
                    controller.browse(category);app.processEvents();assert controller.ui['rows']
                    controller.open(controller.ui['rows'][0]['id']);app.processEvents();assert controller.ui['view']=='detail'
                for view in ('today','practice','profile','models','memory','tutor'):
                    controller.navigate(view);app.processEvents();assert controller.ui['view']==view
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
