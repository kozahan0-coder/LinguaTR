"""Create the current source archive. Audio is distributed with installers and in the original audio pack."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {'dist','build','audio','native','__pycache__','.git','.venv'}

def snapshot(output, full=False):
    excluded=EXCLUDED-{'audio','native'} if full else EXCLUDED
    with ZipFile(output, 'w', ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in sorted(ROOT.rglob('*')):
            rel = path.relative_to(ROOT)
            if path.is_file() and not excluded.intersection(rel.parts) and path.suffix not in ('.pyc','.part') and path.name!='core':
                bundle.write(path, rel.as_posix())

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--full',action='store_true',help='Include both platform engines and the original audio')
    args=parser.parse_args()
    snapshot(args.output,args.full)
