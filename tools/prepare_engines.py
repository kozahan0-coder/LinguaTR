"""Prepare pinned upstream runtime engines; Linux whisper-cli builds on the Linux builder."""
import argparse
import hashlib
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
LLAMA = 'https://github.com/ggml-org/llama.cpp/releases/download/b6500/'
PIPER = 'https://github.com/rhasspy/piper/releases/download/2023.11.14-2/'
WHISPER = 'https://github.com/ggml-org/whisper.cpp/releases/download/v1.8.2/'
ARCHIVES = {
    'linux-x64': {
        'llama': (LLAMA+'llama-b6500-bin-ubuntu-vulkan-x64.zip','ee15538d98808f15d13a474d2554bc708a475e35bf560e1d0d21b9e96bc5f8ea'),
        'piper': (PIPER+'piper_linux_x86_64.tar.gz','a50cb45f355b7af1f6d758c1b360717877ba0a398cc8cbe6d2a7a3a26e225992'),
        'whisper': ('https://codeload.github.com/ggml-org/whisper.cpp/tar.gz/refs/tags/v1.8.2','bcee25589bb8052d9e155369f6759a05729a2022d2a8085c1aa4345108523077')},
    'windows-x64': {
        'llama': (LLAMA+'llama-b6500-bin-win-vulkan-x64.zip','d485ce9cdda9967d2b27a054bb7e16b57a56a332a4b54b2f02964b95ee591548'),
        'piper': (PIPER+'piper_windows_amd64.zip','f3c58906402b24f3a96d92145f58acba6d86c9b5db896d207f78dc80811efcea'),
        'whisper': (WHISPER+'whisper-bin-x64.zip','b1514ebc099765e39fa37eb780b92a140a94c86bb0b3b3d98226b38825979732')}
}

def provision(platform, cache):
    cache.mkdir(parents=True,exist_ok=True)
    parent=ROOT/'native'
    parent.mkdir(exist_ok=True)
    target=parent/platform
    if target.exists():
        raise FileExistsError(f'Existing engine tree: {target}')
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        stage=Path(tmp)/'payload';stage.mkdir()
        for kind,(url,digest) in ARCHIVES[platform].items():
            name='whisper-1.8.2.tar.gz' if 'codeload' in url else url.rsplit('/',1)[1]
            archive=cache/name
            if not archive.exists():
                part=Path(tmp)/(name+'.part')
                with urlopen(url,timeout=60) as src,part.open('wb') as dst:
                    shutil.copyfileobj(src,dst)
                with part.open('rb') as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError(name)
                shutil.copyfile(part, archive)
            with archive.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError(name)
            dest=stage/kind
            if kind=='piper':
                if name.endswith('.zip'):
                    with ZipFile(archive) as z:z.extractall(stage)
                else:
                    with tarfile.open(archive) as t:t.extractall(stage,filter='data')
            elif name.endswith('.zip'):
                dest.mkdir()
                with ZipFile(archive) as z:
                    for info in z.infolist():
                        leaf=Path(info.filename).name
                        if leaf.startswith('LICENSE') or leaf.endswith(('.so','.dll')) or leaf in ('llama-cli','llama-cli.exe','whisper-cli.exe'):
                            (dest/leaf).write_bytes(z.read(info))
                            (dest/leaf).chmod(0o755)
            else:
                if os.name=='nt':raise RuntimeError('Build Linux whisper-cli on Linux.')
                src=Path(tmp)/'source';src.mkdir()
                with tarfile.open(archive) as t:t.extractall(src,filter='data')
                build=Path(tmp)/'build'
                subprocess.run(['cmake','-S',str(next(src.iterdir())),'-B',str(build),'-DCMAKE_BUILD_TYPE=Release',
                                '-DGGML_NATIVE=OFF','-DGGML_AVX512=OFF','-DWHISPER_BUILD_TESTS=OFF','-DBUILD_SHARED_LIBS=OFF'],check=True)
                subprocess.run(['cmake','--build',str(build),'--target','whisper-cli','-j4'],check=True)
                dest.mkdir();shutil.copy2(build/'bin/whisper-cli',dest)
        stage.rename(target)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('platform',choices=list(ARCHIVES))
    p.add_argument('cache',type=Path)
    a=p.parse_args();provision(a.platform,a.cache)
