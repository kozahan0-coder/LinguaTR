"""Installed Qt/controller acceptance with real, pinned local models.

Only disposable CI profiles are accepted. No user data, external teacher API,
mock motor, or model weights are included in the candidate.
"""
import json
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from .controller import Controller
from .downloads import spec, verify
from .engine import Content, Student
from .speech import bundled_executable, validate_audio

MODELS=(('whisper','whisper'),('piper','piper'),('1.5','ai'))
MARKER='RC2_ANONYMOUS_MOTOR_TEST'
ROOT=Path(__file__).resolve().parents[1]


def disposable(profile,phase):
    if os.environ.get('GITHUB_ACTIONS')!='true' or not os.environ.get('RUNNER_TEMP'):
        raise RuntimeError('This acceptance test requires a disposable Actions runner')
    root=Path(os.environ['RUNNER_TEMP']).resolve()
    profile=Path(profile).resolve()
    if profile==root or not profile.is_relative_to(root):
        raise ValueError('Test profile must be under RUNNER_TEMP')
    if phase=='download':
        profile.mkdir(parents=True,exist_ok=False)
        (profile/MARKER).write_text('synthetic test only\n',encoding='ascii')
    elif phase=='reopen':
        if not (profile/MARKER).is_file() or not (profile/'student.sqlite3').is_file():
            raise ValueError('Missing previous acceptance profile')
    else:
        raise ValueError('Unknown acceptance phase')
    return profile


def wait_for(app,predicate,seconds,describe):
    deadline=time.monotonic()+seconds
    while not predicate():
        if time.monotonic()>=deadline:
            raise TimeoutError(describe())
        app.processEvents()
        QTest.qWait(25)
    app.processEvents()


def verified_models(student):
    for key,kind in MODELS:
        name,digest,maximum,_=spec(key)
        path=Path(student.setting(kind+'_model',''))
        expected=student.path.parent/'models'/('llama' if kind=='ai' else kind)/name
        assert path.resolve()==expected.resolve(),f'{kind}: unexpected model path'
        verify(path,digest,maximum,gguf=name.endswith('.gguf'))
        if key=='piper':
            config,digest,maximum,_=spec('piper-config')
            verify(path.parent/config,digest,maximum,gguf=False)
        assert not list(path.parent.glob('*.part')),f'{kind}: partial files remain'
        print(f'{kind}: pinned SHA-256 verified',flush=True)


def block_python_network():
    # Local CLI child processes are not subject to Python audit hooks.
    # This is a no-Python-network assertion, not an OS firewall test.
    def guard(event,args):
        if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr'):
            raise RuntimeError('Network access in local reopen test')
    sys.addaudithook(guard)


def exercise(app,b):
    b.navigate('today');b.setLevel('A1');b.navigate('tutor')
    start=time.monotonic()
    b.askTutor('conversation','Yeni öğrenciye İngilizce bir cümleyle merhaba de. Say hello to a new student.')
    wait_for(app,lambda:not b.ai_busy,200,lambda:'Tutor timed out: '+b.message)
    print('Teacher attempt diagnostics:',json.dumps(b.ai_metrics,ensure_ascii=True),flush=True)
    assert 'hazır' in b.message and b.ai_text.strip(),b.message
    print('Real Qwen response:',json.dumps(b.ai_text.strip()[:300],ensure_ascii=True),flush=True)
    print(f'CPU teacher elapsed {time.monotonic()-start:.2f}s',flush=True)
    assert b.ai_metrics['ok'] and b.ai_metrics['usedLayers']==0 and b.ai_metrics['firstOutput']>=0
    print('Teacher timing metrics:',json.dumps(b.ai_metrics),flush=True)
    print('Hardware inventory:',json.dumps(b.hardware,ensure_ascii=True),flush=True)
    assert b.ai_args[b.ai_args.index('-ngl')+1]=='0'
    sentence='I will meet you at the train station at nine.'
    b.speakText(sentence,False)
    wait_for(app,lambda:not b.speech_busy,130,lambda:'Piper timed out: '+b.message)
    assert b.speech_target and b.speech_target.is_file(),b.message
    assert validate_audio(b.speech_target)>0
    print('Real Piper WAV generated',flush=True)
    from shutil import copyfile
    b.rec_path=Path(b.rec_tmp.name)/'synthetic input.wav'
    copyfile(b.speech_target,b.rec_path)
    b.transcribe()
    wait_for(app,lambda:not b.speech_busy,130,lambda:'Whisper timed out: '+b.message)
    assert 'station' in b.transcript.lower(),(b.transcript,b.message)
    print('Real Whisper transcript:',json.dumps(b.transcript,ensure_ascii=True),flush=True)
    assert b.student.db.execute("SELECT count(*) FROM attempts WHERE category='exam'").fetchone()[0]==0
    assert not list(b.student.path.parent.glob('native-*')), 'Native staging files remain'


def run(profile,phase):
    # The installed Windows embedded runtime does not inherit the source CI
    # job's UTF-8 mode. Redirected stdout may otherwise be cp1252.
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8',errors='backslashreplace')
    profile=disposable(profile,phase)
    if phase=='reopen':
        block_python_network()
    if sys.platform.startswith('linux'):
        os.environ.setdefault('QT_AUDIO_BACKEND','pulseaudio')
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    os.environ.setdefault('QT_QUICK_BACKEND','software')
    app=QApplication([])
    c=Content(ROOT/'content/curriculum.sqlite3')
    s=Student(profile/'student.sqlite3')
    b=None
    engine=None
    try:
        for name in ('llama-cli','whisper-cli','piper'):
            assert bundled_executable(name),f'Bundled native engine missing: {name}'
        b=Controller(c,s,ROOT/'audio')
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty('backend',b)
        engine.load(QUrl.fromLocalFile(str(ROOT/'qml/Main.qml')))
        assert engine.rootObjects(),'QML did not load'
        app.processEvents()
        print(f'Installed Qt platform={app.platformName()} phase={phase}',flush=True)
        b.navigate('models')
        if phase=='download':
            for key,kind in MODELS:
                assert not s.setting(kind+'_model','')
                b.downloadModel(key)
                wait_for(app,lambda:not b.download_busy,900,lambda:f'{kind} timed out: {b.download_progress}')
                assert s.setting(kind+'_model',''),(kind,b.message)
                assert b.download_progress=='SHA-256 doğrulandı',b.download_progress
                print(f'{kind}: live model-center download completed',flush=True)
        verified_models(s)
        # CPU default is preserved; neither GPU nor external engines are selected.
        assert all(not s.setting(k+'_exe','') for k in ('ai','whisper','piper'))
        assert s.setting('ai_gpu_layers',0)==0
        exercise(app,b)
        print(f'RC2 real installed motor acceptance passed: {phase}',flush=True)
    finally:
        if engine and engine.rootObjects():
            engine.rootObjects()[0].close()
        if b:b.shutdown()
        del engine
        s.close();c.close()
