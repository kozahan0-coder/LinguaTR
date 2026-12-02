"""Pinned, opt-in model downloads. Publish only verified files."""
import hashlib
import os
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

CATALOG = {
    '1.5': ('qwen2.5-1.5b-instruct-q4_k_m.gguf', '6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e', 1_200_000_000),
    '3': ('qwen2.5-3b-instruct-q4_k_m.gguf', '626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d', 2_200_000_000),
}

REVISIONS = {'1.5': '91cad51170dc346986eccefdc2dd33a9da36ead9',
             '3': '7dabda4d13d513e3e842b20f0d435c732f172cbe'}
PIPER_BASE = ('https://huggingface.co/rhasspy/piper-voices/resolve/'
              '7d1912925c997866f80a3948d2122926c87a6058/en/en_US/lessac/medium/')
SPEECH_FILES = {
    'whisper': ('ggml-tiny.en.bin', '921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f', 77704715,
                'https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.en.bin'),
    'piper': ('en_US-lessac-medium.onnx','5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f',63201294,
              PIPER_BASE+'en_US-lessac-medium.onnx'),
    'piper-config': ('en_US-lessac-medium.onnx.json','efe19c417bed055f2d69908248c6ba650fa135bc868b0e6abb3da181dab690a0',4885,
                     PIPER_BASE+'en_US-lessac-medium.onnx.json'),
}

def spec(key):
    if key in SPEECH_FILES:
        return SPEECH_FILES[key]
    name, digest, maximum = CATALOG[key]
    return name, digest, maximum, f'https://huggingface.co/Qwen/Qwen2.5-{key}B-Instruct-GGUF/resolve/{REVISIONS[key]}/{name}'

def verify(path, digest, maximum, cancelled=lambda:False, *, gguf=True):
    h=hashlib.sha256(); size=0
    with Path(path).open('rb') as f:
        if gguf and f.read(4)!=b'GGUF':raise ValueError('GGUF başlığı geçersiz.')
        f.seek(0)
        while True:
            if cancelled():raise InterruptedError('İndirme iptal edildi.')
            chunk=f.read(1024*1024)
            if not chunk:break
            size+=len(chunk)
            if size>maximum:raise ValueError('Model boyut sınırını aştı.')
            h.update(chunk)
    if h.hexdigest()!=digest:raise ValueError('SHA-256 eşleşmedi; dosya kullanılmadı.')

def install_model(key, root, cancelled=lambda:False, progress=lambda n,t:None, opener=urlopen):
    name,digest,maximum,url=spec(key); root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True)
    if key == 'piper':
        install_model('piper-config', root, cancelled, progress, opener)
    out=root/name
    if out.is_symlink():raise ValueError('Sembolik bağlantıya yazılamaz.')
    if out.exists():
        verify(out,digest,maximum,cancelled,gguf=name.endswith('.gguf'));return out
    if shutil.disk_usage(root).free<maximum+100_000_000:raise ValueError('Model için yeterli boş disk alanı yok.')
    fd,temp=tempfile.mkstemp(prefix='.model-',suffix='.part',dir=root);temp=Path(temp)
    try:
        with os.fdopen(fd,'wb') as f:
            if cancelled():raise InterruptedError('İndirme iptal edildi.')
            with opener(Request(url,headers={'User-Agent':'LinguaTR/9.0','Accept-Encoding':'identity'}),timeout=20) as response:
                if urlsplit(response.geturl()).scheme!='https' or response.status!=200:raise ValueError('Geçersiz indirme yanıtı.')
                length=response.headers.get('Content-Length');length=int(length) if length else 0
                if length<0 or length>maximum:raise ValueError('Model boyut sınırını aştı.')
                n=0
                while True:
                    if cancelled():raise InterruptedError('İndirme iptal edildi.')
                    chunk=response.read(1024*1024)
                    if not chunk:break
                    n+=len(chunk)
                    if n>maximum:raise ValueError('Model boyut sınırını aştı.')
                    f.write(chunk);progress(n,length)
                if length and n!=length:raise ValueError('İndirme tamamlanmadı.')
            f.flush();os.fsync(f.fileno())
        verify(temp,digest,maximum,cancelled,gguf=name.endswith('.gguf'))
        if cancelled():raise InterruptedError('İndirme iptal edildi.')
        # Hard link publishes only a complete verified file, never overwrites.
        os.link(temp,out)
        return out
    finally:temp.unlink(missing_ok=True)
