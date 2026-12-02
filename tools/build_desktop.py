"""Build on the target OS with Qt and PyInstaller installed; never cross-compile."""
import os,platform,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def command():
    native='windows-x64' if os.name=='nt' else 'linux-x64'
    if not (ROOT/'native'/native).is_dir() or len(list((ROOT/'audio').glob('*.mp3')))!=931:
        raise ValueError('Dağıtım için platform motorları ve 931 ses dosyası gerekli.')
    return [sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed','--name','LinguaTR','--distpath',str(ROOT/'dist'),'--workpath',str(ROOT/'build'),'--specpath',str(ROOT/'build'), '--add-data',str(ROOT/'docs/third-party')+':licenses','--add-data',str(ROOT/'audio')+':audio','--add-data',str(ROOT/'native'/native)+':native/'+native,'--add-data',str(ROOT/'qml')+':qml','--add-data',str(ROOT/'content')+':content','--hidden-import','PySide6.QtMultimedia', '--hidden-import','PySide6.QtQml','--hidden-import','PySide6.QtQuick',str(ROOT/'main.py')]

if __name__=='__main__':
    if platform.system() not in ('Linux','Windows'):raise SystemExit('Linux / Windows build only')
    (ROOT/'build').mkdir(exist_ok=True)
    subprocess.run(command(),cwd=ROOT,check=True)
