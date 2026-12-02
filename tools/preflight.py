"""Read-only diagnostics, usable before Qt is installed."""
import importlib.util, json, platform, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def report(root=ROOT):
    db=Path(root)/'content/curriculum.sqlite3'
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as c:
        integrity=c.execute('PRAGMA quick_check').fetchone()[0]
        counts=dict(c.execute('SELECT category,count(*) FROM records GROUP BY category'))
    return {'platform':platform.platform(),'python':platform.python_version(),
            'qt_available':importlib.util.find_spec('PySide6') is not None,
            'integrity':integrity,'records':sum(counts.values()),'counts':counts}

if __name__=='__main__':
    result=report();print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(result['integrity']!='ok')
