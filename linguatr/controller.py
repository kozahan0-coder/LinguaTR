from pathlib import Path
from . import DISPLAY_VERSION
import tempfile
import uuid
import os
import sys
import codecs
import time
import shutil
import json
import random
import wave
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl, QProcess, QTimer, QBuffer, QIODevice, QProcessEnvironment
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QAudioSource, QAudioFormat, QMediaDevices
from .learning import Placement, daily_plan, assessment_status, record_exam, completed_lessons, exam_feedback
from .migration import migrate_extended
from .tutor import command, completion_text, course_note, process_diagnostic, retry_empty_or_crashed_cpu
from .recording import write_pcm16, whisper_wav
from .speech import bundled_executable, whisper_command, synthesis_command, read_transcript, validate_audio
from .memory import ErrorMemory
from .roleplay import RoleSession
from .models import discover, configure
from .downloads import install_model, CATALOG
from .installers import install_engine, audio_inventory
from .hardware import inventory, apply_cli, cli_settings, retry_on_cpu
import threading
import queue
from .ai_assessment import build_request, answer_for, fingerprint, save_result, get_reviews, study_ready
from .engine import Content, Student, Quiz, LEVELS
from .practice import requires_audio, practice_questions, audio_route, DICTATION_TITLE, DICTATION_INSTRUCTION, dictation_prompt, dictation_pause_ready
from .lesson_support import study_support
from .backup import restore_backup
from .native_invocation import NativeInvocation
from .exam_guidance import production_blocks, production_context, task_text

CATEGORIES={'lesson':'Kurs','vocab':'Kelime','pedagogy':'Soru bankası','question':'Eski soru bankası','model':'Kullanım modelleri','immersion':'Okuma ve dinleme','speaking':'Konuşma','exam':'Seviye değerlendirmesi','context':'Bağlam pratiği','placement':'Başlangıç taraması'}
class Controller(QObject):
    changed=Signal()
    def __init__(self,content,student,audio):
        super().__init__();self.content=content;self.student=student;self.default_audio=Path(audio);self.audio=Path(student.setting("audio_root",str(audio)));self.cat='lesson';self.level=student.setting('level','A0');self.level=self.level if self.level in LEVELS else 'A0';self.query='';self.offset=0;self.record=None;self.rid='';self.quiz=None;self.feedback='';self.message='';self.view='today';self.revealed=False;self.exam_phase='';self.exam_read=None;self.exam_listen=None;self.heard=False;self.audio_mode='';self.finished=False
        self.tutor_lesson=None
        self.tutor_note=""
        self.guides=json.loads((content.path.parent/'level_guides.json').read_text(encoding='utf-8'))
        self.placement=None;self.plan=[];self.minutes=student.setting("minutes",30);self.minutes=self.minutes if self.minutes in (20,30,45,60) else 30;self.refreshPlan()
        self.ai_metrics={};self.ai_first_output=None;self.ai_started_at=0.0;self.ai_invocation=None;self.speech_invocation=None;self.ai=QProcess(self);self.ai.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels);self.ai.readyReadStandardOutput.connect(self._ai_output);self.ai.readyReadStandardError.connect(self._ai_error_output);self.ai.finished.connect(self._ai_finished);self.ai.errorOccurred.connect(self._ai_error);self.ai_timer=QTimer(self);self.ai_timer.setSingleShot(True);self.ai_timer.timeout.connect(self._ai_timeout);self.ai_text='';self.ai_err='';self.ai_busy=False;self.ai_cancelled=False;self.ai_exam=None;self.last_exam=None
        self.recorder=None;self.rec_buffer=None;self.rec_format=None;self.rec_path=None;self.rec_tmp=tempfile.TemporaryDirectory(prefix='linguatr-recording-',ignore_cleanup_errors=True);self.rec_timer=QTimer(self);self.rec_timer.setSingleShot(True);self.rec_timer.timeout.connect(self.stopRecording)
        self.role_session=None;self.memory=ErrorMemory(student);self.model_rows=[];self.hardware=inventory(student.path.parent);self.download_busy=False;self.download_progress="";self.download_queue=queue.Queue(maxsize=32);self.download_cancel=threading.Event();self.download_worker=None;self.download_timer=QTimer(self);self.download_timer.timeout.connect(self._download_poll);self.transcript="";self.speech_busy=False;self.speech_kind="";self.speech_target=None;self.speech_input=b"";self.speech_epoch=0;self.epoch=0
        self.speech=QProcess(self);self.speech.started.connect(self._speech_started);self.speech.finished.connect(self._speech_finished);self.speech.errorOccurred.connect(self._speech_error);self.speech_timer=QTimer(self);self.speech_timer.setSingleShot(True);self.speech_timer.timeout.connect(self.cancelSpeech)
        self.player=QMediaPlayer(self);self.output=QAudioOutput(self);self.player.setAudioOutput(self.output);self.output.setVolume(0.8);self.player.mediaStatusChanged.connect(self._media_status);self.player.playbackStateChanged.connect(lambda *_:self.changed.emit());self.player.errorOccurred.connect(self._audio_error)
    def _media_status(self,status):
        if status==QMediaPlayer.MediaStatus.EndOfMedia and self.audio_mode=="content" and self.view=='detail' and self.record and requires_audio(self.cat,self.record,self.exam_phase):self.heard=True;self.changed.emit()
    def _audio_error(self,*_):self.message='Ses oynatılamadı; dinleme kanıtı kaydedilmedi.';self.heard=False;self.changed.emit()
    def _dictation_pause_ready(self):
        return dictation_pause_ready(self.cat,self.record or {},view=self.view,
            audio_mode=self.audio_mode,paused=self.player.playbackState()==QMediaPlayer.PlaybackState.PausedState,
            position_ms=self.player.position(),has_error=self.player.error()!=QMediaPlayer.Error.NoError)

    @Property('QVariantMap',notify=changed)
    def ui(self):
        rows,total=self.content.list(self.cat,self.level,self.query,self.offset) if self.view=='list' else ([],0)
        r=self.record or {}; blocks=[]; prompt=''; options=[]; progress=''; audio=False; ready=False; audio_hint=''; audio_setup=False
        if self.view=='detail':
            if self.cat=='lesson':
                blocks=[r.get('rule',''),r.get('contrast','')]+[x.get('before','')+x['answer']+x.get('after','')+'\n'+x.get('tr','') for x in r['examples'][:-2]]+[r.get('task',''),r.get('criteria','')]+study_support(r)
                ready=True
            elif self.cat=='vocab':
                blocks=[r.get('en',''),r.get('ipa','')]
                if self.revealed:blocks +=[r.get('tr',''),r.get('coll',''),r.get('exEn',''),r.get('exTr',''),r.get('altMeaning','')]
            elif self.cat=='immersion':
                audio=r.get('kind')!='reading';blocks=[r.get('text','')] if not audio or self.revealed else ['Sesi dinle; sonra anlama sorularına geç.'];ready=not audio or self.heard
            elif self.cat=='exam':
                audio=self.exam_phase=='listening';blocks=[r['reading']] if not audio else ['Ses tamamlanmadan dinleme soruları açılmaz.'];ready=not audio or self.heard
            elif self.cat=='speaking':blocks=[r.get(k,'') for k in ('task','prompt','target','tip')]+([r.get('text',''),r.get('model',''),str(r.get('checks',''))] if self.revealed else [])
            elif self.cat=='model':blocks=[r.get(k,'') for k in ('en','tr','type','ex','et')]
            elif self.cat=='context':
                audio=r.get('kind') in ('dictation','dinleme')
                if r.get('kind')=='dictation':
                    blocks=[DICTATION_INSTRUCTION,dictation_prompt(r)]
                    if blocks[0]==blocks[1]:blocks.pop()
                elif r.get('kind')=='dinleme':
                    blocks=['Örnek sesi dinle; metin gizli.']
                else:
                    blocks=[r.get('context',''),r.get('prompt','')]
                ready=not audio or self.heard
                if r.get('kind')=='dinleme':
                    if self.student.setting('piper_model',''):
                        audio_hint='Yerel Piper ile ses oluşturulur; internet gerekmez.'
                    elif os.name!='nt' and shutil.which('espeak'):
                        audio_hint='Yerel eSpeak ile ses oluşturulur. Daha doğal ses için Piper modelini kurabilirsin.'
                    else:
                        audio_hint='Bu etkinlik için yerel Piper ses modeli gerekir. Model merkezinden kur.';audio_setup=True
            else:blocks=[r.get(k,'') for k in ('task','prompt','hint','q')];ready=True
        if self.view=='quiz' and self.quiz and not self.quiz.finished:
            if self.cat=='exam' and self.exam_phase=='reading':blocks=[r.get('reading','')]
            elif self.cat=='immersion' and r.get('kind')=='reading':blocks=[r.get('text','')]
            elif self.cat=='context' and not requires_audio(self.cat,r):blocks=[r.get('context','')]
            q=self.quiz.current;prompt=q['prompt'];options=q.get('options',[]);progress=f'{self.quiz.index+1} / {len(self.quiz.questions)}'
        if self.view=='quiz' and self.quiz and self.quiz.finished:progress='Bölüm tamamlandı' if self.cat=='exam' else f'{sum(self.quiz.results)} / {len(self.quiz.results)}'
        if self.view=='placement' and self.placement and self.placement.recommendation is None:
            q=self.placement.quiz.current;prompt=q['prompt'];options=q.get('options',[]);progress=f'{LEVELS[self.placement.index]} · {self.placement.quiz.index+1}/{len(self.placement.quiz.questions)}'
        if self.view=='exam_production':blocks=production_blocks(r)+['Bağımsız değerlendirici notu veya kendi öz değerlendirmen. Kayıt geçicidir. Whisper transkriptini kontrol et; manuel değerlendirme doğrulanmamıştır.']
        return {'tutorNote':self.tutor_note, 'bundledEngines': {k:bool(bundled_executable(n)) for k,n in [('ai','llama-cli'),('whisper','whisper-cli'),('piper','piper')]},
                'guide': self.guides[self.level], 'versionLabel':DISPLAY_VERSION, 'audioHint':audio_hint,'audioSetup':audio_setup,
                'lessonProgress': self.lesson_progress,
                'examFeedback': exam_feedback(self.student,self.last_exam) if self.view=='exam_result' else [],
                'audioRoot':str(self.audio),'playing':self.player.playbackState()==QMediaPlayer.PlaybackState.PlayingState,'paused':self.player.playbackState()==QMediaPlayer.PlaybackState.PausedState,'onboarded':self.student.setting('onboarded',False) or bool(self.student.stats()) or bool(self.student.setting('placement_result',None)),'dataPath':str(self.student.path),'roleState':self.role_session.state() if self.role_session else {},'roleChoices':list(dict.fromkeys(x['speaker'] for x in r.get('lines',[]))) if self.cat=='speaking' and r.get('kind')=='role' else [],'hasExamHistory':bool(self.cat=='exam' and self.rid and self.student.done('exam',self.rid)),'aiReviews':get_reviews(self.student,self.last_exam) if self.view=='exam_result' and self.last_exam else {},'aiStudyReady':study_ready(self.content,self.student,self.level) if self.view=='exam_result' else False,'notes':self.memory.list(self.level) if self.view=='memory' else [],'models':self.model_rows,'hardware':self.hardware,'downloadBusy':self.download_busy,'downloadProgress':self.download_progress,'aiThreads':self.student.setting('ai_threads',self.hardware['recommendedThreads']),'aiContext':self.student.setting('ai_context',4096),'aiGpuLayers':self.student.setting('ai_gpu_layers',0),'aiMetrics':self.ai_metrics,'whisperExe':self.student.setting('whisper_exe',''),'whisperModel':self.student.setting('whisper_model',''),'piperExe':self.student.setting('piper_exe',''),'piperModel':self.student.setting('piper_model',''),'speechBusy':self.speech_busy,'transcript':self.transcript,'itemId':self.rid,'savedDraft':self.student.latest_draft(self.cat,self.rid) if self.view=='detail' and self.cat in ('lesson','speaking','immersion') else '','recording':self.recorder is not None,'recordAvailable':self.rec_path is not None,'aiText':self.ai_text,'aiBusy':self.ai_busy,'aiExe':self.student.setting('ai_exe',''),'aiModel':self.student.setting('ai_model',''),'plan':self.plan if self.view=='today' else [],'minutes':self.minutes,'assessment':assessment_status(self.content,self.student,self.level) if self.view in ('today','profile','exam_result') or (self.view=='list' and self.cat=='exam') else {},'placementResult':self.placement.recommendation if self.placement else '', 'view':self.view,'category':self.cat,'categoryTitle':CATEGORIES[self.cat],'level':self.level,'levels':list(LEVELS),'rows':rows,'total':total,'offset':self.offset,'query':self.query,'title':DICTATION_TITLE if self.cat=='context' and r.get('kind')=='dictation' else r.get('title') or r.get('en') or r.get('id') or CATEGORIES[self.cat],'blocks':[str(x) for x in blocks if x],'feedback':self.feedback,'message':self.message,'prompt':prompt,'options':options,'progress':progress,'audio':audio,'ready':ready,'dictationPractice':self.cat=='context' and r.get('kind')=='dictation','dictationPauseReady':self._dictation_pause_ready(),'revealed':self.revealed,'finished':self.finished,'stats':self.student.stats(),'due':self.student.due(),'counts':self.content.counts() if self.view=='profile' else {},'examPhase':self.exam_phase}
    def reset(self):self.audio_mode='';self.role_session=None;self.epoch+=1;self.cancelSpeech();self.transcript="";self.discardRecording();self.player.stop();self.player.setSource(QUrl());self.audio_mode="";self.heard=False;self.record=None;self.quiz=None;self.finished=False;self.feedback='';self.message='';self.revealed=False;self.exam_phase='';self.exam_read=None;self.exam_listen=None
    @Slot(str)
    def navigate(self,view):
        self.tutor_lesson=None;self.tutor_note=''
        self.reset();self.view=view
        if view=="today":self.refreshPlan()
        self.changed.emit()
    @Slot(str)
    def browse(self,cat):
        if cat not in CATEGORIES:return
        self.reset();self.cat=cat;self.query='';self.offset=0;self.view='list';self.changed.emit()
    @Slot(str)
    def setLevel(self,level):
        if level not in LEVELS or self.view not in ('today','list','practice','profile','placement_result'):return
        self.level=level;self.student.set('level',level);self.student.set('onboarded',True);self.offset=0;self.refreshPlan();self.changed.emit()
    @Slot(str)
    def search(self,text):self.query=text;self.offset=0;self.changed.emit()
    @Slot(int)
    def page(self,direction):
        if self.view!='list':return
        _,total=self.content.list(self.cat,self.level,self.query,0,1);self.offset=min(max(0,self.offset+direction*60),max(0,(total-1)//60*60));self.changed.emit()
    @Slot()
    def nextLesson(self):
        self.student.set('onboarded',True)
        offset=0
        while True:
            rows,total=self.content.list('lesson',self.level,offset=offset)
            for row in rows:
                if not self.student.lesson_passed(row['id']):self.cat='lesson';self.open(row['id']);return
            offset+=len(rows)
            if offset>=total:break
        self.browse('exam');self.message='Konu kontrolleri tamamlandı; bu, seviye yeterliliği değildir.';self.changed.emit()
    @Slot(str)
    def open(self,id):
        try:record=self.content.get(self.cat,id)
        except KeyError:self.message='İçerik bulunamadı.';self.changed.emit();return
        self.reset();self.rid=id;self.record=record;self.view='detail';self.exam_phase='reading' if self.cat=='exam' else '';self.changed.emit()
    @Slot()
    def reveal(self):self.revealed=True;self.changed.emit()
    @Slot(bool)
    def review(self,known):
        if self.view!='detail' or self.cat!='vocab' or not self.revealed or self.finished:return
        self.student.review(self.rid,known);self.student.attempt('vocab',self.rid,detail={'self_report':known});self.finished=True;self.message='Tekrar kaydı oluşturuldu.';self.changed.emit()
    @Slot()
    def play(self):
        if self.view!='detail' or not self.record:return
        route,key=audio_route(self.cat,self.record,self.rid,self.exam_phase)
        if route=='tts':
            self.heard=False
            fallback=not bool(self.student.setting('piper_model',''))
            if fallback and (os.name=='nt' or not shutil.which('espeak')):
                self.message='Bu dinleme etkinliği için Piper modelini Model Merkezi üzerinden kur.';self.changed.emit();return
            self._speak_text(self.record['context'],fallback,True);return
        if route!='packaged':
            self.heard=False;self.message='Bu etkinliğin geçerli ses kaynağı yok.';self.changed.emit();return
        category,source=key.split(':',1)
        p=self.content.audio_file(category,source,self.audio)
        if not p:self.heard=False;self.message='Ses paketi bulunamadı. Profil ekranından audio klasörünü seç.';self.changed.emit();return
        self.heard=False;self.audio_mode='';self.player.stop();self.audio_mode="content";self.player.setSource(QUrl.fromLocalFile(str(p.resolve())));self.player.play();self.changed.emit()
    @Slot()
    def pauseAudio(self):
        if self.player.playbackState()==QMediaPlayer.PlaybackState.PlayingState:self.player.pause()
        self.changed.emit()
    @Slot()
    def resumeAudio(self):
        if self.view=='detail' and self.audio_mode=='content' and self.player.playbackState()==QMediaPlayer.PlaybackState.PausedState:self.player.play()
        self.changed.emit()
    @Slot()
    def startQuiz(self):
        r=self.record
        if self.view!='detail' or not r:return
        if requires_audio(self.cat,r,self.exam_phase) and not self.heard:return
        self._begin_quiz(r)

    @Slot()
    def startDictationAfterPause(self):
        # Explicit learner action after pausing real playback; do not mark
        # the entire recording as heard or relax the exam listening gate.
        if not self._dictation_pause_ready():return
        self._begin_quiz(self.record)

    def _begin_quiz(self,r):
        try:qs=practice_questions(self.cat,r,self.exam_phase)
        except ValueError as e:self.message=str(e);self.changed.emit();return
        self.audio_mode='';self.player.stop();self.quiz=Quiz(qs);self.view='quiz';self.finished=False;self.feedback='';self.changed.emit()
    @Slot(str)
    def answer(self,text):
        if self.view!='quiz' or not self.quiz or self.quiz.finished or not text.strip():return
        question=self.quiz.current
        ok,answers,why=self.quiz.answer(text)
        if self.cat=='exam':self.feedback=''
        elif question.get('dictation'):
            self.feedback=('Kabul edildi.' if ok else 'Yazımını dinlediğin örnekle karşılaştır.')+'\nSenin yazdığın: '+text.strip()[:12000]+'\nÖrnek metin: '+answers[0]+'\n'+why
        elif question.get('review_mode'):
            self.feedback=('Kabul edildi.' if ok else 'Bu kontrolde kabul edilen örnekler: '+ ' / '.join(answers[:8]))+'\n'+why
        else:self.feedback=('Doğru.' if ok else 'Beklenen: '+ ' / '.join(answers))+'\n'+why
        if self.quiz.finished:
            score,total=sum(self.quiz.results),len(self.quiz.results)
            if self.cat=='exam':
                if self.exam_phase=='reading':self.exam_read=(score,total)
                else:self.exam_listen=(score,total)
            else:self.student.attempt(self.cat,self.rid,score,total)
            self.finished=True
        self.changed.emit()
    @Slot()
    def finish(self):
        if self.view!='quiz' or not self.quiz or not self.quiz.finished:return
        if self.cat=='exam' and self.exam_phase=='reading':self.exam_phase='listening';self.view='detail';self.quiz=None;self.finished=False;self.feedback='';self.heard=False;self.changed.emit();return
        if self.cat=='exam' and self.exam_listen:
            self.view='exam_production';self.changed.emit();return
        if self.cat=='lesson':
            self.refreshPlan()
            if self.lesson_progress['passed']==self.lesson_progress['total']:
                self.browse('exam')
                return
        self.browse(self.cat)
    @Slot(str)
    def saveDraft(self,text):
        if self.cat not in ('lesson','speaking','immersion') or not text.strip():return
        self.student.attempt(self.cat+'_draft',self.rid,detail={'text':text[:12000]});self.message='Taslak kaydedildi; yeterlilik puanı verilmedi.';self.changed.emit()
    @Slot(str)
    def importLegacy(self,url):
        try:
            report=migrate_extended(self.student,self.content,QUrl(url).toLocalFile() or url);self.level=self.student.setting('level',self.level);self.minutes=self.student.setting('minutes',self.minutes);self.refreshPlan();self.message=f"{report['matched']} ders kaydı eşlendi, {report['passed']} tamamlanmış ders korundu. {report['reviews']} kelime tekrar kaydı, {report['activities']} çalışma ve {report['drafts']} taslak aktarıldı. Diğer alanlar arşivde; kaynak değişmedi."
        except Exception as e:self.message=str(e)
        self.changed.emit()
    @Slot(str)
    def backup(self,url):
        try:self.student.backup(QUrl(url).toLocalFile() or url);self.message='SQLite yedeği oluşturuldu.'
        except Exception as e:self.message=str(e)
        self.changed.emit()

    @Slot(str)
    def restoreNative(self,url):
        if self.view!='profile' or self.ai_busy or self.speech_busy or self.download_busy or self.recorder is not None:
            self.message='Geri yüklemeden önce devam eden işlemleri bitir.';self.changed.emit();return
        try:
            source=QUrl(url).toLocalFile() or url
            report=restore_backup(self.student,source)
            self.reset();self.memory=ErrorMemory(self.student);self.last_exam=None;self.placement=None;self.ai_text='';self.model_rows=[]
            level=self.student.setting('level','A0');self.level=level if level in LEVELS else 'A0'
            minutes=self.student.setting('minutes',30);self.minutes=minutes if minutes in (20,30,45,60) else 30
            self.audio=Path(self.student.setting('audio_root',str(self.default_audio)))
            self.refreshPlan();self.message='Yedek geri yüklendi. Önceki kayıtların yedeği: '+report['undo']
        except Exception as e:self.message='Geri yükleme başarısız: '+str(e)
        self.changed.emit()

    def refreshPlan(self):
        self.plan=daily_plan(self.content,self.student,self.level,self.minutes)
        lessons={r[0] for r in self.content.db.execute("SELECT id FROM records WHERE category='lesson' AND level=?", (self.level,))}
        self.lesson_progress={'passed':len(lessons & completed_lessons(self.student)), 'total':len(lessons)}

    @Slot(int)
    def setMinutes(self,n):
        if n not in (20,30,45,60):return
        self.minutes=n;self.student.set('minutes',n);self.refreshPlan();self.changed.emit()
    @Slot(str,str)
    def openTask(self,cat,rid):
        if cat in CATEGORIES:self.cat=cat;self.open(rid)
    @Slot()
    def startPlacement(self):
        self.reset();self.placement=Placement(self.content);self.view='placement';self.changed.emit()
    @Slot(str)
    def placementAnswer(self,text):
        if self.view!='placement' or not self.placement or self.placement.recommendation:return
        self.placement.answer(text)
        if self.placement.recommendation:
            self.student.set('onboarded',True);self.student.set('placement_result',{'level':self.placement.recommendation,'results':self.placement.results});self.view='placement_result'
        self.changed.emit()
    @Slot()
    def applyPlacement(self):
        if self.placement and self.placement.recommendation:
            self.setLevel(self.placement.recommendation);self.navigate('today')
    @Slot(str,str,bool,str,str,bool)
    def submitExam(self,writing,spoken,reviewer,w_scores,s_scores,confirmed):
        if self.view!='exam_production' or self.recorder is not None or self.speech_busy:return
        try:
            w=[int(x.strip()) for x in w_scores.split(',')] if w_scores.strip() else None
            sp=[int(x.strip()) for x in s_scores.split(',')] if s_scores.strip() else None
            speech_source='confirmed_whisper' if confirmed and self.rec_path and self.rec_path.is_file() and self.transcript.strip() and spoken.strip()==self.transcript.strip() else 'manual'
            record_exam(self.student,self.rid,self.exam_read,self.exam_listen,writing,spoken,'reviewer' if reviewer else 'self',w,sp,speech_source=speech_source,production_revision='exam-production-1')
            self.last_exam=self.student.db.execute('SELECT last_insert_rowid()').fetchone()[0];self.discardRecording();self.view='exam_result';self.message='Sınav kaydedildi. Manuel inceleme kimliği doğrulanmaz; resmî yeterlilik belgesi değildir.'
        except (ValueError,TypeError) as e:self.message=str(e)
        self.changed.emit()

    @Slot(str,str)
    def setAiPaths(self,exe,model):
        self.student.set('ai_exe',QUrl(exe).toLocalFile() or exe);self.student.set('ai_model',QUrl(model).toLocalFile() or model);self.changed.emit()
    @Slot()
    def tutorForLesson(self):
        if self.view!='detail' or self.cat!='lesson' or not self.record or self.ai_busy:return
        lesson=self.record
        self.reset();self.view='tutor';self.tutor_lesson=lesson
        self.tutor_note=course_note(self.content,self.level,'',lesson)
        self.ai_text=''
        self.changed.emit()

    @Slot(str,str)
    def askTutor(self,mode,text):
        if self.ai_busy:return
        try:
            self.tutor_note=course_note(self.content,self.level,text,self.tutor_lesson) if mode=='lesson' else ''
            history=self.memory.context(self.level)
            context=(self.tutor_note+'\n'+history).strip()
            exe,args=command(self.student.setting('ai_exe',''),self.student.setting('ai_model',''),self.level,mode,text,context)
        except (ValueError,OSError) as e:self.message=str(e);self.changed.emit();return
        self.ai_exam=None;self.ai_text='';self.ai_err='';self.ai_busy=True;self.ai_cancelled=False;self.message='Yerel model çalışıyor.';self._start_ai(exe,args)
    def _start_ai(self, exe, args):
        self.ai_decoder=codecs.getincrementaldecoder('utf-8')(errors='replace')
        self.ai_program=exe
        self.ai_started_at=time.monotonic();self.ai_first_output=None;self.ai_metrics={}
        self.ai_args=self._runtime_args(args)
        self.ai_gpu_retry=self.ai_args[self.ai_args.index('-ngl')+1]!='0'
        self.ai_requested_layers=int(self.ai_args[self.ai_args.index('-ngl')+1]);self.ai_used_fallback=False;self.ai_timed_out=False;self.ai_cpu_retried=False;self.ai_attempts=[]
        try:
            if os.name=='nt':
                self.ai_invocation=NativeInvocation(self.student.path.parent,'ai',exe,self.ai_args)
                self.ai_args=self.ai_invocation.args
            self._prepare_process(self.ai, exe, self.ai_invocation)
        except (OSError,ValueError) as e:
            self._release_invocation('ai');self.ai_busy=False;self.ai_exam=None;self.message=str(e);self.changed.emit();return
        self.ai.setProgram(exe)
        self.ai.setArguments(self.ai_args)
        self.ai.start()
        self.ai_timer.start(180000)
        self.changed.emit()

    def _release_invocation(self,kind):
        invocation=getattr(self,kind+'_invocation',None)
        if invocation is not None:
            setattr(self,kind+'_invocation',None)
            try:invocation.close()
            except OSError:pass # Windows may temporarily retain a file handle.

    def _prepare_process(self, process, program, invocation=None):
        env=QProcessEnvironment.systemEnvironment()
        if env.contains('LD_LIBRARY_PATH_ORIG'):
            env.insert('LD_LIBRARY_PATH',env.value('LD_LIBRARY_PATH_ORIG'))
        elif getattr(sys,'frozen',False):
            env.remove('LD_LIBRARY_PATH')
        if os.name=='nt':
            root=Path(sys.executable).parent
            env.insert('PATH',str(Path(program).resolve().parent)+os.pathsep+str(root/'PySide6')+os.pathsep+str(root)+os.pathsep+env.value('PATH'))
        process.setProcessEnvironment(env)
        process.setWorkingDirectory(str(invocation.cwd if invocation else Path(program).resolve().parent))

    def _ai_output(self):
        chunk=self.ai_decoder.decode(bytes(self.ai.readAllStandardOutput()))
        if chunk.strip() and self.ai_first_output is None:self.ai_first_output=time.monotonic()-self.ai_started_at
        self.ai_text=(self.ai_text+chunk)[-30000:];self.changed.emit()
    def _ai_error_output(self):self.ai_err=(self.ai_err+bytes(self.ai.readAllStandardError()).decode('utf-8','replace'))[-4000:]
    def _ai_finished(self,code,status):
        self.ai_timer.stop();self._ai_output();self._ai_error_output()
        self.ai_text = completion_text(self.ai_text + self.ai_decoder.decode(b'', final=True))
        diag=process_diagnostic(code,status==QProcess.ExitStatus.NormalExit,self.ai_timed_out,self.ai_text)
        diag['layers']=int(self.ai_args[self.ai_args.index('-ngl')+1])
        self.ai_attempts.append(diag)
        failed=code!=0 or not diag['normalExit'] or not diag['outputChars'] or self.ai_timed_out
        retry=retry_on_cpu(self.ai_args,self.ai_gpu_retry,self.ai_cancelled,failed)
        if retry is not None:
            self.ai_gpu_retry=False;self.ai_used_fallback=True;self.ai_timed_out=False
            self.ai_args=retry;self.ai_first_output=None
            self.ai_decoder=codecs.getincrementaldecoder('utf-8')(errors='replace')
            self.ai_text=''; self.ai_err=''; self.ai_busy=True
            self.message='GPU ile çalıştırma başarısız oldu. Aynı istek CPU ile tekrar deneniyor.'
            self.ai.setArguments(self.ai_args);self.ai.start();self.ai_timer.start(180000);self.changed.emit()
            return
        retry=retry_empty_or_crashed_cpu(self.ai_args,diag,self.ai_cancelled,self.ai_cpu_retried or self.ai_used_fallback) if failed else None
        if retry is not None:
            self.ai_cpu_retried=True;self.ai_args=retry;self.ai_first_output=None
            self.ai_decoder=codecs.getincrementaldecoder('utf-8')(errors='replace')
            self.ai_text='';self.ai_err='';self.message='Yerel yanıt boş veya süreç kesildi. Bir kez yeniden deneniyor.'
            self.ai.setArguments(self.ai_args);self.ai.start();self.ai_timer.start(180000);self.changed.emit();return
        self.ai_busy=False
        self._release_invocation('ai')
        self.ai_metrics={'requestedLayers':self.ai_requested_layers,'usedLayers':int(self.ai_args[self.ai_args.index('-ngl')+1]),'fallback':self.ai_used_fallback,'seconds':round(time.monotonic()-self.ai_started_at,2),'firstOutput':round(self.ai_first_output,2) if self.ai_first_output is not None else -1,'ok':not failed and not self.ai_cancelled,'cpuRetried':self.ai_cpu_retried,'attempts':self.ai_attempts.copy()}
        self.message='İstek iptal edildi.' if self.ai_cancelled else ('Yerel model zaman sınırını aştı.' if self.ai_timed_out else ('Öğretmen yanıtı hazır; bu bir sınav puanı değildir.' if not failed else 'Yerel model çalışmadı (kod '+str(code)+', '+('normal' if diag['normalExit'] else 'kesildi')+', çıktı '+str(diag['outputChars'])+' karakter): '+(self.ai_err[-600:] or 'Boş yanıt veya süreç hatası.')))
        if self.ai_exam and not self.ai_cancelled and not failed:
            try:save_result(self.student,*self.ai_exam,self.ai_text);self.message='AI çalışma değerlendirmesi kaydedildi; bağımsız eğitmen sonucu değildir.'
            except ValueError as e:self.message=str(e)
        self.ai_exam=None;self.changed.emit()
    def _ai_error(self,error):
        if error!=QProcess.ProcessError.FailedToStart:return # finished handles crashes
        self._release_invocation('ai');self.ai_exam=None
        self.ai_timer.stop();self.ai_busy=False;self.message='Yerel model başlatılamadı: '+self.ai.errorString();self.changed.emit()
    def _ai_timeout(self):
        self.ai_timed_out=True;self.ai.kill();self.message='Yerel model zaman sınırını aştı.';self.changed.emit()
    @Slot()
    def cancelTutor(self):
        if self.ai_busy:self.ai_cancelled=True;self.ai.kill()
    def shutdown(self):
        self.ai_cancelled=True
        self.ai_timer.stop()
        self.download_cancel.set();self.download_timer.stop()
        if self.download_worker and self.download_worker.is_alive():
            self.download_worker.join(timeout=0.5)
        self.cancelSpeech()
        if self.speech.state()!=QProcess.ProcessState.NotRunning:self.speech.waitForFinished(3000)
        if self.ai.state()!=QProcess.ProcessState.NotRunning:self.ai.kill();self.ai.waitForFinished(3000)
        self._release_invocation('ai');self._release_invocation('speech')
        self.player.stop()
        self.discardRecording();self.rec_tmp.cleanup()

    @Slot()
    def startRecording(self):
        if self.recorder is not None or not (self.view in ('exam_production','roleplay') or (self.view=='detail' and self.cat=='speaking')):return
        if self.speech_busy:return
        self.transcript='';self.discardRecording();self.player.stop();self.audio_mode='';device=QMediaDevices.defaultAudioInput()
        if device.isNull():self.message='Mikrofon bulunamadı.';self.changed.emit();return
        fmt=QAudioFormat();fmt.setSampleRate(16000);fmt.setChannelCount(1);fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not device.isFormatSupported(fmt):
            preferred=device.preferredFormat();fmt.setSampleRate(preferred.sampleRate());fmt.setChannelCount(min(2,preferred.channelCount()))
        if not device.isFormatSupported(fmt):self.message='Mikrofon PCM16 biçimini desteklemiyor.';self.changed.emit();return
        self.rec_format=fmt;self.rec_buffer=QBuffer(self);self.rec_buffer.open(QIODevice.OpenModeFlag.WriteOnly);self.recorder=QAudioSource(device,fmt,self);self.recorder.start(self.rec_buffer);self.rec_timer.start(90000);self.message='Kayıt başladı (en fazla 90 saniye).';self.changed.emit()
    @Slot()
    def stopRecording(self):
        if self.recorder is None:return
        self.rec_timer.stop();self.recorder.stop();raw=bytes(self.rec_buffer.data());fmt=self.rec_format;self.rec_buffer.close();self.rec_buffer.deleteLater();self.recorder.deleteLater();self.recorder=None;self.rec_buffer=None
        try:
            path=Path(self.rec_tmp.name)/(uuid.uuid4().hex+'.wav');seconds=write_pcm16(path,raw,fmt.sampleRate(),fmt.channelCount());self.rec_path=path;self.message=f'{seconds:.1f} saniyelik kayıt hazır. Dinle; otomatik telaffuz puanı verilmez.'
        except (OSError,ValueError,wave.Error,EOFError) as e:self.rec_path=None;self.message=str(e)
        self.changed.emit()
    @Slot()
    def listenRecording(self):
        if self.rec_path and self.recorder is None:
            self.audio_mode='recording';self.player.setSource(QUrl.fromLocalFile(str(self.rec_path)));self.player.play()
    @Slot()
    def discardRecording(self):
        self.rec_timer.stop()
        if self.recorder is not None:
            self.recorder.stop();self.recorder.deleteLater();self.rec_buffer.close();self.rec_buffer.deleteLater();self.recorder=None;self.rec_buffer=None
        if self.rec_path:
            self.player.stop();self.player.setSource(QUrl())
            try:self.rec_path.unlink(missing_ok=True)
            except OSError:pass
            self.rec_path=None

    def _runtime_args(self,args):
        try:return apply_cli(args,(self.student.setting('ai_threads',self.hardware['recommendedThreads']),self.student.setting('ai_context',4096),self.student.setting('ai_gpu_layers',0)))
        except ValueError:return apply_cli(args,(self.hardware['recommendedThreads'],4096,0))
    @Slot(int,int,int)
    def saveRuntime(self,threads,context,layers):
        try:
            cli_settings(threads,context,layers)
            for k,v in [('ai_threads',threads),('ai_context',context),('ai_gpu_layers',layers)]:self.student.set(k,v)
            self.message='AI çalışma ayarı kaydedildi. GPU uyumluluğu henüz ölçülmedi.'
        except ValueError as e:self.message=str(e)
        self.changed.emit()
    @Slot()
    def applyAmdProfile(self):
        from .hardware import amd_profile
        threads, context, layers=amd_profile(self.hardware)
        self.saveRuntime(threads,context,layers)
        self.message=('AMD Vulkan için '+str(layers)+' katman istendi (deneysel). Motor hata verirse istek bir kez CPU ile tekrarlanır.'
                      if layers else 'Bu cihazda uygun AMD VRAM bilgisi bulunamadı. CPU profili seçildi.')
        self.changed.emit()

    @Slot()
    def refreshHardware(self):
        self.hardware=inventory(self.student.path.parent);self.changed.emit()
    @Slot(str)
    def downloadModel(self,key):
        if self.download_busy or key not in (*CATALOG, 'whisper', 'piper'):return
        self.download_busy=True;self.download_progress='İndirme hazırlanıyor';self.download_cancel.clear();self._download_bytes=(0,0)
        kind='ai' if key in CATALOG else key
        root=self.student.path.parent/'models'/('llama' if kind=='ai' else kind)
        def progress(n,total):self._download_bytes=(n,total)
        def run():
            try:self.download_queue.put(('ok',(kind,str(install_model(key,root,self.download_cancel.is_set,progress)))))
            except Exception as e:self.download_queue.put(('error',str(e)))
        self.download_worker=threading.Thread(target=run,daemon=True);self.download_worker.start();self.download_timer.start(250);self.changed.emit()
    @Slot()
    def cancelDownload(self):
        self.download_cancel.set();self.download_progress='İptal ediliyor…';self.changed.emit()
    def _download_poll(self):
        try:status,result=self.download_queue.get_nowait()
        except queue.Empty:
            n,total=self._download_bytes
            if not self.download_cancel.is_set():self.download_progress=f'{n/1e6:.1f} MB'+(f' / {total/1e6:.1f} MB' if total else '')
            self.changed.emit();return
        self.download_timer.stop();self.download_busy=False
        # A cancel after the worker publishes a verified file but before the
        # Qt poll consumes its result must not activate a new model/engine.
        if status in ('ok','engine') and self.download_cancel.is_set():
            self.download_progress='İndirme iptal edildi.';self.message=self.download_progress;self.changed.emit();return
        if status=='ok':
            kind,path=result
            self.student.set(kind+'_model',path)
            self.download_progress='SHA-256 doğrulandı'
            self.message='Model seçildi · '+Path(path).name
        elif status=='engine':
            kind,path=result;prefix='ai' if kind=='llama' else kind
            self.student.set(prefix+'_exe',path);self.download_progress='Arşiv doğrulandı ve kuruldu';self.message='Motor yolu kaydedildi. Henüz çalıştırılmadı; uyumlu model gerekli.'
        else:self.download_progress=result;self.message=result
        self.changed.emit()

    @Slot(str)
    def selectAudioRoot(self,url):
        try:
            path,found,total=audio_inventory(self.content,QUrl(url).toLocalFile() or url)
            self.audio=path;self.student.set('audio_root',str(path));self.message=f'Ses klasörü: {found}/{total} dosya bulundu.'
        except (OSError,ValueError) as e:self.message=str(e)
        self.changed.emit()
    @Slot(str,str,str)
    def installEngineArchive(self,kind,url,digest):
        if self.download_busy or self.ai_busy or self.speech_busy:return
        self.download_busy=True;self.download_progress='Arşiv doğrulanıyor…';self.download_cancel.clear();self._download_bytes=(0,0)
        root=self.student.path.parent/'engines';archive=QUrl(url).toLocalFile() or url
        def progress(n,total):self._download_bytes=(n,total)
        def run():
            try:self.download_queue.put(('engine',(kind,str(install_engine(kind,archive,digest,root,self.download_cancel.is_set,progress)))))
            except Exception as e:self.download_queue.put(('error',str(e)))
        self.download_worker=threading.Thread(target=run,daemon=True);self.download_worker.start();self.download_timer.start(250);self.changed.emit()
    @Slot(str,str,str)
    def configureModel(self,kind,exe,model):
        try:configure(self.student,kind,exe,model);self.message='Yerel model kaydedildi; motor henüz çalıştırılmadı.'
        except (OSError,ValueError,wave.Error,EOFError) as e:self.message=str(e)
        self.changed.emit()
    @Slot(str)
    def scanModels(self,root):
        try:self.model_rows=discover(QUrl(root).toLocalFile() or root);self.message=f'{len(self.model_rows)} yerel model bulundu.'
        except (OSError,ValueError,wave.Error,EOFError) as e:self.message=str(e)
        self.changed.emit()
    @Slot(str,str,str)
    def addNote(self,original,correction,explanation):
        try:self.memory.add(self.level,original,correction,explanation);self.message='Onayladığın hata notu kaydedildi.'
        except ValueError as e:self.message=str(e)
        self.changed.emit()
    @Slot(int,bool)
    def reviewNote(self,id,known):
        self.memory.review(id,known);self.changed.emit()
    @Slot(int)
    def deleteNote(self,id):
        self.memory.delete(id);self.changed.emit()
    def _run_speech(self,kind,program,args,target,data=b''):
        if self.speech.state()!=QProcess.ProcessState.NotRunning:return
        self.speech_kind=kind;self.speech_target=target;self.speech_input=data;self.speech_epoch=self.epoch;self.speech_busy=True
        try:
            if os.name=='nt':
                motor='whisper' if kind=='whisper' else ('piper' if '--model' in args else 'espeak')
                self.speech_invocation=NativeInvocation(self.student.path.parent,motor,program,args,target)
                args=self.speech_invocation.args
            self._prepare_process(self.speech,program,self.speech_invocation)
        except (OSError,ValueError) as e:
            self._release_invocation('speech');self.speech_busy=False;self.speech_kind='';self.message=str(e);self.changed.emit();return
        self.speech.setProgram(program);self.speech.setArguments(args);self.speech.start();self.speech_timer.start(120000);self.changed.emit()
    @Slot()
    def transcribe(self):
        if not self.rec_path or self.recorder is not None or self.speech_busy:return
        try:
            base=Path(self.rec_tmp.name)/uuid.uuid4().hex
            prepared=base.with_suffix('.wav');whisper_wav(self.rec_path,prepared)
            program,args=whisper_command(self.student.setting('whisper_exe',''),self.student.setting('whisper_model',''),prepared,base)
            self.transcript='';self._run_speech('whisper',program,args,base.with_suffix('.txt'))
        except (OSError,ValueError,wave.Error,EOFError) as e:self.message=str(e);self.changed.emit()
    @Slot(str,bool)
    def speakText(self,text,fallback):self._speak_text(text,fallback)
    def _speak_text(self,text,fallback,content_audio=False):
        if self.speech_busy or self.recorder is not None:return
        try:
            target=Path(self.rec_tmp.name)/(uuid.uuid4().hex+'.wav')
            program,args,data=synthesis_command('' if fallback else self.student.setting('piper_exe',''),self.student.setting('piper_model',''),text,target,fallback)
            self._run_speech('content_tts' if content_audio else 'tts',program,args,target,data)
        except (OSError,ValueError,wave.Error,EOFError) as e:self.message=str(e);self.changed.emit()
    def _speech_started(self):
        if self.speech_input:self.speech.write(self.speech_input)
        self.speech.closeWriteChannel();self.speech_input=b''
    def _speech_finished(self,code,status):
        self.speech_timer.stop();self.speech_busy=False
        err=bytes(self.speech.readAllStandardError()).decode('utf-8','replace')[-500:];self.speech.readAllStandardOutput()
        if self.speech_epoch!=self.epoch or not self.speech_kind:self._release_invocation('speech');self.changed.emit();return
        try:
            if code!=0:raise ValueError('Ses motoru başarısız: '+err)
            if self.speech_invocation:self.speech_invocation.publish()
            if self.speech_kind=='whisper':self.transcript=read_transcript(self.speech_target);self.message='Transkripti kontrol et; telaffuz puanı değildir.'
            else:
                validate_audio(self.speech_target);self.audio_mode='content' if self.speech_kind=='content_tts' else 'tts';self.player.setSource(QUrl.fromLocalFile(str(self.speech_target)));self.player.play();self.message='Örnek ses hazır.'
        except (OSError,ValueError,wave.Error,EOFError) as e:self.message=str(e)
        self._release_invocation('speech');self.speech_kind='';self.changed.emit()
    def _speech_error(self,error):
        if error!=QProcess.ProcessError.FailedToStart:return
        self._release_invocation('speech');self.speech_timer.stop();self.speech_busy=False;self.speech_kind='';self.message='Ses motoru başlatılamadı: '+self.speech.errorString();self.changed.emit()
    @Slot()
    def cancelSpeech(self):
        active=self.speech_busy;self.speech_timer.stop();self.speech_kind='';self.speech_busy=False
        if self.speech.state()!=QProcess.ProcessState.NotRunning:self.speech.kill()
        if active:self.changed.emit()

    @Slot(str)
    def assessExam(self,kind):
        if self.view!='exam_result' or self.ai_busy or not self.last_exam:return
        try:
            item,text=answer_for(self.student,self.last_exam,kind);form=self.content.get('exam',item)
            row=self.student.db.execute('SELECT detail FROM attempts WHERE id=?',(self.last_exam,)).fetchone()
            detail=json.loads(row[0])
            context=production_context(form,kind) if detail.get('production_revision')=='exam-production-1' else None
            exe,args=build_request(self.student.setting('ai_exe',''),self.student.setting('ai_model',''),form['level'],kind,task_text(context) if context else form[kind],text,rubric=context['rubric'] if context else None)
        except (ValueError,OSError,KeyError) as e:self.message=str(e);self.changed.emit();return
        self.ai_exam=(self.last_exam,kind,fingerprint(text));self.ai_text='';self.ai_err='';self.ai_busy=True;self.ai_cancelled=False;self.message='Yerel model sınav yanıtını inceliyor.';self._start_ai(exe,args)

    @Slot()
    def openFirstExamResult(self):
        if self.cat!='exam' or self.view!='detail':return
        row=self.student.db.execute("SELECT id FROM attempts WHERE category='exam' AND item=? ORDER BY id LIMIT 1",(self.rid,)).fetchone()
        if row:self.last_exam=row[0];self.view='exam_result';self.changed.emit()

    @Slot(str)
    def startRole(self,role):
        if self.view!='detail' or self.cat!='speaking' or self.record.get('kind')!='role':return
        try:self.role_session=RoleSession(self.record,role);self.view='roleplay';self.changed.emit()
        except ValueError as e:self.message=str(e);self.changed.emit()
    @Slot()
    def playRole(self):
        if self.view!='roleplay' or not self.role_session or self.role_session.finished:return
        self._speak_text(self.role_session.state()['line'],not bool(self.student.setting('piper_model','')))
    @Slot(str)
    def advanceRole(self,text):
        if self.view!='roleplay' or not self.role_session or self.speech_busy or self.recorder is not None:return
        try:
            self.role_session.advance(text);self.transcript='';self.discardRecording();self.player.stop()
            if self.role_session.finished:
                self.student.attempt('speaking',self.rid,detail={'role':self.role_session.role,'responses':self.role_session.responses,'kind':'fixed_role','self_report':True});self.message='Rol çalışması kaydedildi; yeterlilik puanı verilmedi.'
        except ValueError as e:self.message=str(e)
        self.changed.emit()
