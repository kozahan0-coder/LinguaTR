"""Offline speech commands. No shell, network, or automatic executable downloads."""
import os
import platform
import shutil
import wave
from pathlib import Path


def bundled_executable(name):
    folder = {'llama-cli':'llama', 'whisper-cli':'whisper', 'piper':'piper'}.get(name)
    if not folder or platform.machine().lower() not in ('x86_64', 'amd64'):
        return None
    subdir = 'windows-x64' if os.name=='nt' else 'linux-x64'
    filename = name+'.exe' if os.name=='nt' else name
    path = Path(__file__).resolve().parents[1]/'native'/subdir/folder/filename
    return str(path) if path.is_file() else None


def executable(value, default):
    value = str(value or '').strip()
    p = Path(value).expanduser() if value else None
    bundled = bundled_executable(default)
    found = (str(p.resolve()) if p and p.is_file() else shutil.which(value)) if value else (bundled or shutil.which(default))
    if not found: raise ValueError(f'{default} bulunamadı; çalıştırılabilir dosyayı seçin.')
    return found


def model_file(value, suffix):
    if not value: raise ValueError('Model dosyası seçilmedi.')
    p=Path(value).expanduser().resolve()
    if not p.is_file() or p.suffix.lower()!=suffix or p.stat().st_size==0: raise ValueError(f'Geçerli {suffix} model dosyası gerekli.')
    return p


def whisper_command(exe, model, recording, output):
    p=Path(recording)
    with wave.open(str(p),'rb') as w:
        if w.getsampwidth()!=2 or w.getframerate()!=16000 or w.getnchannels()!=1: raise ValueError('Whisper için 16 kHz mono PCM16 kayıt gerekli.')
        if not 0.25<=w.getnframes()/w.getframerate()<=95: raise ValueError('Kayıt süresi geçersiz.')
    return executable(exe,'whisper-cli'), ['-m',str(model_file(model,'.bin')),'-f',str(p.resolve()),'-l','en','-nt','-otxt','-of',str(Path(output).resolve())]


def synthesis_command(exe, model, text, output, fallback=False):
    if not isinstance(text,str) or not text.strip() or len(text)>6000: raise ValueError('Seslendirme metni 1–6000 karakter olmalı.')
    if fallback:
        return executable(exe,'espeak'),['-v','en-us','-s','145','-w',str(output),'--stdin'],text.encode('utf-8')
    p=model_file(model,'.onnx'); cfg=Path(str(p)+'.json')
    if not cfg.is_file(): raise ValueError('Piper .onnx.json yapılandırması modelin yanında bulunmalı.')
    return executable(exe,'piper'),['--model',str(p),'--config',str(cfg),'--output_file',str(output)],(text.replace('\n',' ')+'\n').encode('utf-8')


def read_transcript(path):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>100_000: raise ValueError('Whisper geçerli transkript oluşturmadı.')
    text=p.read_text(encoding='utf-8-sig').strip()
    if not text or len(text)>12000: raise ValueError('Transkript boş veya çok uzun.')
    return text


def validate_audio(path):
    with wave.open(str(path),'rb') as w:
        if not w.getnframes() or w.getframerate()<8000: raise ValueError('Ses dosyası geçersiz.')
        return w.getnframes()/w.getframerate()
