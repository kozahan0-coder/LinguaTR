"""Build a per-user NSIS setup from CPython's embeddable ZIP and official Windows Qt wheels."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr import DISPLAY_VERSION, WINDOWS_FILE_VERSION
INPUTS = {
    'python-3.12.10-embed-amd64.zip': '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3',
    'pyside6_essentials-6.12.0-cp310-abi3-win_amd64.whl': 'c9a95102aa23c1f86516a30d5a9be37552d324eee7e567eb7508973f1218cb42',
    'pyside6_addons-6.12.0-cp310-abi3-win_amd64.whl': '98d8d62010da6605344cee83e5c96fb846170a1f2d924523f10f5d92078b02b0',
    'shiboken6-6.12.0-cp310-abi3-win_amd64.whl': 'a1906cb8116869178c64b6bab52623bbc8b4ceed7b30bfc3c9aa0f6e67f6438e',
}

def include(name, archive):
    if archive.endswith('.zip') or archive.startswith('shiboken') or '.dist-info/' in name:
        return True
    if any(part in name.split('/') for part in ('include', 'typesystems', 'glue', 'scripts', 'metatypes', 'doc', 'translations', 'libexec')):
        return False
    if name.endswith(('.exe', '.lib', '.pyi', '.qmltypes', '.pdb', '.h')):
        return False
    if archive.startswith('pyside6_addons'):
        leaf = name.rsplit('/', 1)[-1].lower()
        return ('multimedia' in name.lower() or leaf.startswith(('avcodec-', 'avformat-', 'avutil-', 'swresample-', 'swscale-')))
    return True

def build(cache, work, output, makensis):
    work.mkdir(parents=True, exist_ok=True)
    payload = work/'payload'
    payload.mkdir()  # Build into a fresh staging tree.
    for name, digest in INPUTS.items():
        path = cache/name
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError('Unexpected input: '+name)
        with ZipFile(path) as z:
            for entry in z.infolist():
                if include(entry.filename, name):
                    z.extract(entry, payload)
    (payload/'python312._pth').write_text('python312.zip\n.\n', encoding='ascii')
    for name in ('content','qml','audio','linguatr'):
        shutil.copytree(ROOT/name, payload/name, ignore=shutil.ignore_patterns('__pycache__'))
    if len(list((payload/'audio').glob('*.mp3')))!=931:
        raise ValueError('931 ders sesi gerekli.')
    shutil.copy2(ROOT/'main.py',payload)
    shutil.copytree(ROOT/'native/windows-x64', payload/'native/windows-x64')
    notices = ROOT/'docs'/'third-party'
    if notices.is_dir():
        shutil.copytree(notices, payload/'licenses')
    uninstall = work/'uninstall.nsh'
    lines=[]
    for path in sorted(payload.rglob('*'),key=lambda p:len(p.parts),reverse=True):
        rel=str(path.relative_to(payload)).replace('/','\\')
        lines.append(('RMDir' if path.is_dir() else 'Delete')+' "$INSTDIR\\'+rel+'"')
    uninstall.write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
    output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run([makensis,'-V2','-DPAYLOAD='+str(payload.resolve()),'-DOUTPUT='+str(output.resolve()),
                    '-DUNINSTALL_FILES='+str(uninstall.resolve()),'-DAPP_VERSION='+DISPLAY_VERSION,'-DFILE_VERSION='+WINDOWS_FILE_VERSION,str(ROOT/'packaging/windows.nsi')],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('cache','work','output'):p.add_argument(name,type=Path)
    p.add_argument('--makensis',default='makensis')
    args=p.parse_args()
    build(args.cache,args.work,args.output,args.makensis)
