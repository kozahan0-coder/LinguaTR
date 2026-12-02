"""Exercise the production QML window and real media engines with a disposable student DB."""
import argparse
import json
import os
import tempfile
import time
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
os.environ.setdefault('QT_QUICK_BACKEND','software')
if sys.platform.startswith('linux'):
    os.environ.setdefault('QT_AUDIO_BACKEND','pulseaudio')
from PySide6.QtCore import QPointF, Qt, QUrl, qVersion
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from linguatr.controller import Controller
from linguatr.engine import Content, Student, LEVELS


def wait_for(app, predicate, seconds, message):
    deadline=time.monotonic()+seconds
    while not predicate():
        if time.monotonic()>deadline:
            raise RuntimeError(message())
        app.processEvents()
        QTest.qWait(15)
    app.processEvents()


def click_visible(window, label):
    def match(item):
        if item.isVisible() and item.property('text') == label and item.metaObject().indexOfSignal('clicked()') >= 0:
            return item
        for child in item.childItems():
            result=match(child)
            if result is not None:
                return result
    button=match(window.contentItem())
    assert button is not None, label
    point=button.mapToScene(QPointF(button.width()/2,button.height()/2)).toPoint()
    assert 0 <= point.x() < window.width() and 0 <= point.y() < window.height(), (label,point)
    QTest.mouseClick(window,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,point)


def run(models=None, live=False):
    app=QApplication([])
    with tempfile.TemporaryDirectory(dir=models) as tmp:
        c=Content(ROOT/'content/curriculum.sqlite3')
        s=Student(Path(tmp)/'student.sqlite3')
        b=Controller(c,s,ROOT/'audio')
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty('backend',b)
        engine.load(QUrl.fromLocalFile(str(ROOT/'qml/Main.qml')))
        win=engine.rootObjects()[0]
        try:
            QTest.qWait(150)
            frame=win.grabWindow()
            assert not frame.isNull() and frame.width()>=760
            click_visible(win,'Hiç İngilizce bilmiyorum · A0')
            assert b.view=='detail' and b.cat=='lesson'
            print(f'Qt {qVersion()} rendered {frame.width()}x{frame.height()}; first lesson opened by mouse.',flush=True)
            for level in LEVELS:
                b.navigate('practice');b.setLevel(level);b.browse('exam')
                b.open(b.ui['rows'][0]['id'])
                b.startQuiz()
                while not b.quiz.finished:b.answer(b.quiz.current['answers'][0])
                b.finish();assert b.exam_phase=='listening'
                b.startQuiz();assert b.view=='detail'
                b.player.setPlaybackRate(8.0);b.play()
                wait_for(app,lambda:b.heard,30,lambda:f'{level}: {b.player.mediaStatus()}, {b.message}')
                b.startQuiz()
                while not b.quiz.finished:b.answer(b.quiz.current['answers'][0])
                b.finish();assert b.view=='exam_production'
                b.submitExam('This is a written test response.','',False,'','',False)
                assert b.view=='exam_result' and len(b.ui['examFeedback'])==4
                assert not b.ui['assessment']['passed']
                print(level,'reading 3/3, decoded complete MP3, listening 3/3; speaking missing; no pass.',flush=True)
            if models:
                b.navigate('models')
                for key, prefix, pattern in [('whisper','whisper','ggml-tiny.en.bin'),('piper','piper','en_US-lessac-medium.onnx'),('1.5','ai','*1.5b*q4_k_m.gguf')]:
                    folder=s.path.parent/'models'/('llama' if prefix=='ai' else prefix)
                    folder.mkdir(parents=True,exist_ok=True)
                    if not live or key=='1.5':
                        src=next(models.glob(pattern));os.link(src,folder/src.name)
                        if key=='piper':os.link(Path(str(src)+'.json'),folder/(src.name+'.json'))
                    b.downloadModel(key)
                    wait_for(app,lambda:not b.download_busy,150,lambda:b.download_progress)
                    assert Path(s.setting(prefix+'_model','missing')).is_file(), b.message
                    print(key,'activated via model center',flush=True)
                b.navigate('today');b.setLevel('A1');b.navigate('tutor')
                b.askTutor('conversation','Say hello to a new student in one short English sentence.')
                wait_for(app,lambda:not b.ai_busy,150,lambda:b.message)
                assert 'hazır' in b.message and len(b.ai_text.strip())>3, (b.ai_text,b.message)
                print('Real local teacher:',b.ai_text.strip()[:350],flush=True)
                b.speakText('I will meet you at the train station at nine.',False)
                wait_for(app,lambda:not b.speech_busy,60,lambda:b.message)
                assert b.speech_target.is_file(), b.message
                from shutil import copyfile
                b.rec_path=Path(b.rec_tmp.name)/'synthetic-input.wav'
                copyfile(b.speech_target,b.rec_path)
                b.transcribe()
                wait_for(app,lambda:not b.speech_busy,90,lambda:b.message)
                assert 'station' in b.transcript.lower(), (b.transcript,b.message)
                print('Real Piper to Whisper:',b.transcript,flush=True)
        finally:
            win.close()
            b.shutdown()
            del engine
            s.close();c.close()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--models',type=Path)
    p.add_argument('--live-speech-downloads',action='store_true')
    args=p.parse_args()
    run(args.models,args.live_speech_downloads)
