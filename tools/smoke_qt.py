"""Run the actual entry point and enforce its return code on CI."""
import os,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
env=dict(os.environ,QT_QPA_PLATFORM='offscreen',QT_QUICK_BACKEND='software')
subprocess.run([sys.executable,str(ROOT/'main.py'),'--smoke-test'],env=env,check=True,timeout=120)
