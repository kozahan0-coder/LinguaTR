"""Package a Linux PyInstaller onedir build. No root privileges required."""
import os, shutil, subprocess, tempfile, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from linguatr import DEB_VERSION

def build(bundle,output):
    bundle=Path(bundle).resolve();output=Path(output).resolve()
    if not (bundle/'LinguaTR').is_file() or not (bundle/'_internal/content/curriculum.sqlite3').is_file():raise ValueError('Eksik PyInstaller Linux paketi')
    if len(list((bundle/'_internal/audio').glob('*.mp3')))!=931:raise ValueError('Eksik ses arşivi')
    output.parent.mkdir(parents=True,exist_ok=True)
    arch=subprocess.check_output(['dpkg','--print-architecture'],text=True).strip()
    with tempfile.TemporaryDirectory(prefix='linguatr-deb-') as tmp:
        root=Path(tmp);(root/'DEBIAN').mkdir();(root/'opt').mkdir();shutil.copytree(bundle,root/'opt/linguatr',symlinks=True)
        (root/'DEBIAN/control').write_text(f'Package: linguatr-desktop\nVersion: {DEB_VERSION}\nArchitecture: {arch}\nMaintainer: LinguaTR Project\nSection: education\nPriority: optional\nDepends: libc6 (>= 2.39), libstdc++6, libgcc-s1, libgl1, libegl1, libxkbcommon0, libxkbcommon-x11-0, libxcb-cursor0, libxcb-icccm4, libxcb-keysyms1, libxcb-shape0, libxcb-xinerama0, libxcb-xkb1, libx11-xcb1, libfontconfig1, libdbus-1-3, libpulse0, libgomp1, libglib2.0-0t64, libvulkan1, libcurl4t64, ca-certificates\nRecommends: mesa-vulkan-drivers, espeak\nDescription: LinguaTR offline English learning desktop\n Native Qt desktop application. Audio and AI models are optional.\n')
        dest=root/'usr/share/applications';dest.mkdir(parents=True)
        (dest/'linguatr-desktop.desktop').write_text('[Desktop Entry]\nType=Application\nName=LinguaTR 9\nExec=/opt/linguatr/LinguaTR\nTerminal=false\nCategories=Education;Languages;\n')
        subprocess.run(['dpkg-deb','-Zxz','-z1','--threads-max=2','--root-owner-group','--build',str(root),str(output)],check=True)
    return output

if __name__=='__main__':build(ROOT/'dist/LinguaTR',ROOT/'dist/LinguaTR_9.0_Ubuntu_amd64.deb')
