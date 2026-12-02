"""Verify the separate audio pack without copying it or altering student data."""
import hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from linguatr.engine import Content

def verify(content,folder):
    files={r[0] for r in content.db.execute('SELECT DISTINCT filename FROM audio')}
    bad=[]
    for name in sorted(files):
        path=Path(folder)/name
        try:
            if hashlib.sha256(path.read_bytes()).hexdigest()!=Path(name).stem:bad.append(name)
        except OSError:bad.append(name)
    return len(files),bad
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('python tools/verify_audio.py /path/to/audio')
    c=Content(ROOT/'content/curriculum.sqlite3')
    try:total,bad=verify(c,sys.argv[1])
    finally:c.close()
    print(f'{total-len(bad)}/{total} verified')
    for name in bad:print(name)
    sys.exit(bool(bad))
