"""Bridge Unicode Windows paths to legacy narrow-argv native engines.

QProcess sets the working directory with the Unicode Windows API. The engine
sees only ASCII relative file names; Python handles original paths and UTF-8.
No original file is moved, renamed, or overwritten.
"""
import os
import shutil
import tempfile
from pathlib import Path


class NativeInvocation:
    def __init__(self,root,kind,program,args,target=None):
        self.args=list(args)
        self.target=Path(target) if target is not None else None
        self.result=None
        self.temp=tempfile.TemporaryDirectory(prefix='native-',dir=root)
        self.cwd=Path(self.temp.name)
        try:
            if kind=='ai':
                self.input('-m','model.gguf')
                i=self.args.index('-p')
                (self.cwd/'prompt.txt').write_text(self.args[i+1],encoding='utf-8',newline='\n')
                self.args[i:i+2]=['-f','prompt.txt']
            elif kind=='whisper':
                self.input('-m','model.bin')
                self.input('-f','input.wav')
                self.replace('-of','result')
                self.result=self.cwd/'result.txt'
            elif kind=='piper':
                self.input('--model','voice.onnx')
                self.input('--config','voice.onnx.json')
                self.replace('--output_file','result.wav')
                self.result=self.cwd/'result.wav'
                # Piper's bundled phonemizer must not depend on the Unicode
                # executable path or current directory for its voice data.
                data=Path(program).resolve().parent/'espeak-ng-data'
                if data.is_dir():
                    shutil.copytree(data,self.cwd/'espeak-ng-data')
                    self.args.extend(['--espeak_data','espeak-ng-data'])
            elif kind=='espeak':
                self.replace('-w','result.wav')
                self.result=self.cwd/'result.wav'
            else:
                raise ValueError('Unknown native motor')
        except BaseException:
            self.close()
            raise

    def replace(self,flag,value):
        i=self.args.index(flag)+1
        old=self.args[i]
        self.args[i]=value
        return old

    def input(self,flag,name):
        source=Path(self.replace(flag,name)).resolve(strict=True)
        dest=self.cwd/name
        try:
            os.link(source,dest)
        except OSError:
            # Cross-volume/read-only filesystems cannot hardlink. Never
            # overwrite the original; check free space before a private copy.
            if shutil.disk_usage(self.cwd).free<source.stat().st_size+100_000_000:
                raise ValueError('Yerel motor için geçici kopyaya yeterli disk alanı yok.')
            shutil.copyfile(source,dest)

    def publish(self):
        if self.result is not None:
            if not self.result.is_file() or self.result.stat().st_size==0:
                raise ValueError('Yerel motor çıktı dosyası oluşturmadı.')
            if self.result.stat().st_size>(100_000 if self.result.suffix=='.txt' else 100*1024*1024):
                raise ValueError('Yerel motor çıktı boyutu geçersiz.')
            if self.target.exists():
                raise FileExistsError(self.target)
            with self.result.open('rb') as src, self.target.open('xb') as dst:
                shutil.copyfileobj(src,dst)

    def close(self):
        self.temp.cleanup()
