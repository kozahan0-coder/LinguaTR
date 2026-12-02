"""Build a real source-runtime Debian package, without pretending it bundles Qt."""
import shutil, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def build(output,source=ROOT):
    source=Path(source);output=Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='linguatr-preview-deb-') as tmp:
        root=Path(tmp); app=root/'opt/linguatr-preview';app.mkdir(parents=True)
        for name in ('linguatr','qml','content'):
            shutil.copytree(source/name,app/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        for name in ('main.py','requirements.txt','README_TR.md'):
            shutil.copy2(source/name,app/name)
        (app/'tools').mkdir();shutil.copy2(source/'tools/preflight.py',app/'tools/preflight.py')
        (root/'DEBIAN').mkdir();(root/'DEBIAN/control').write_text('''Package: linguatr-preview
Version: 9.0~beta6
Architecture: all
Maintainer: LinguaTR Project
Section: education
Priority: optional
Depends: python3 (>= 3.10), python3-venv, util-linux, libgl1, libegl1, libxkbcommon0, libxcb-cursor0, libdbus-1-3
Recommends: espeak
Description: LinguaTR native Qt desktop source-runtime preview
 Qt is installed into the user's virtual environment on first launch.
 Network access may be required. Audio and AI are optional separate packages.
''')
        bin=root/'usr/bin';bin.mkdir(parents=True);shutil.copy2(source/'packaging/launch-preview.sh',bin/'linguatr-preview');(bin/'linguatr-preview').chmod(0o755)
        desktop=root/'usr/share/applications';desktop.mkdir(parents=True)
        (desktop/'linguatr-preview.desktop').write_text('[Desktop Entry]\nType=Application\nName=LinguaTR 9 Preview\nComment=İngilizce öğrenme – ilk açılış Qt kurulumu\nExec=linguatr-preview\nTerminal=true\nCategories=Education;Languages;\nIcon=applications-education\n')
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(output)],check=True)
    return output

if __name__=='__main__':
    import sys
    build(sys.argv[1] if len(sys.argv)>1 else ROOT/'dist/LinguaTR_9.0_Beta6_Preview.deb')
