"""Native installed-window and profile checks for disposable GitHub-hosted runners."""
import argparse
import os
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def require_runner():
    if os.environ.get('GITHUB_ACTIONS')!='true' or not os.environ.get('RUNNER_TEMP'):
        raise RuntimeError('Only run on a disposable Actions runner')


def read_rows(path):
    with closing(sqlite3.connect(path.resolve(strict=True).as_uri()+'?mode=ro',uri=True)) as db:
        assert db.execute('PRAGMA quick_check').fetchone()[0]=='ok'
        names=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        return {name:db.execute('SELECT * FROM "'+name.replace('"','""')+'" ORDER BY 1').fetchall() for name in names}


def check(profile):
    assert (profile/'RC1_TEST_FIXTURE').is_file()
    assert not (profile/'instance.lock').exists()
    assert read_rows(profile/'student.sqlite3')==read_rows(profile/'old.sqlite3')
    print('Actual installed profile unchanged:',profile.name,flush=True)


def seed(profile):
    # Import the unmodified Student implementation from the published beta SHA.
    sys.path.insert(0,str(ROOT/'previous-source'))
    from linguatr.continuity import seed as write_fixture
    with closing(sqlite3.connect((ROOT/'content/curriculum.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)) as db:
        lesson=db.execute("SELECT id FROM records WHERE category='lesson' AND level='A1' ORDER BY seq LIMIT 1").fetchone()[0]
    write_fixture(profile,lesson_id=lesson,existing=True)
    check(profile)


def wait_for(predicate,seconds=45):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        result=predicate()
        if result:return result
        time.sleep(.25)
    raise TimeoutError('Installed window or profile did not become ready')


def windows_handle(pid):
    import ctypes
    from ctypes import wintypes
    user=ctypes.windll.user32
    hits=[]
    callback_type=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
    @callback_type
    def visit(hwnd,_):
        owner=wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd,ctypes.byref(owner))
        if owner.value==pid and user.IsWindowVisible(hwnd):
            title=ctypes.create_unicode_buffer(512)
            user.GetWindowTextW(hwnd,title,len(title))
            if title.value.startswith('LinguaTR'):
                hits.append(hwnd)
        return True
    user.EnumWindows(visit,0)
    return hits[0] if hits else None


def linux_handle():
    # EWMH lists managed client windows, not transient/unmapped X11 children.
    result=subprocess.run(['wmctrl','-l'],capture_output=True,text=True,check=True,timeout=5)
    for line in result.stdout.splitlines():
        fields=line.split(maxsplit=3)
        if len(fields)==4 and fields[3].startswith('LinguaTR'):
            return fields[0]
    return None


def launch(profile,command):
    assert not (profile/'instance.lock').exists(), 'Unexpected live profile'
    wm=None
    if os.name!='nt':
        wm=subprocess.Popen(['openbox'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(.7)
    proc=subprocess.Popen(command,cwd=Path(command[0]).parent)
    try:
        def ready():
            if proc.poll() is not None:
                raise RuntimeError(f'Installed application exited early: {proc.returncode}')
            if not (profile/'instance.lock').is_file() or not (profile/'student.sqlite3').is_file():
                return None
            return windows_handle(proc.pid) if os.name=='nt' else linux_handle()
        hwnd=wait_for(ready)
        print('Visible native Qt window opened with real profile',flush=True)
        if os.name=='nt':
            import ctypes
            if not ctypes.windll.user32.PostMessageW(hwnd,0x0010,0,0):
                raise RuntimeError('WM_CLOSE failed')
        else:
            # Send a normal EWMH close request to the exact managed window.
            # Unlike Alt+F4 this does not depend on focus or key timing.
            subprocess.run(['wmctrl','-ic',hwnd],check=True,timeout=10)
        assert proc.wait(timeout=45)==0
        assert not (profile/'instance.lock').exists(), 'Profile lock not released'
        print('Normal window close released the profile lock',flush=True)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
        if wm is not None:
            wm.terminate();wm.wait(timeout=10)


def main():
    require_runner()
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['launch','seed','check'])
    p.add_argument('profile',type=Path)
    p.add_argument('command',nargs=argparse.REMAINDER)
    a=p.parse_args()
    if a.action=='launch':
        if not a.command:raise ValueError('Missing installed executable')
        launch(a.profile,a.command)
    elif a.action=='seed':
        seed(a.profile)
    else:
        check(a.profile)


if __name__=='__main__':
    main()
