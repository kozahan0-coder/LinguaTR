"""Recover previously verified installer bytes from this repository's Git objects."""
import base64
import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out = Path(os.environ['RUNNER_TEMP']) / 'linguatr-release'
out.mkdir()
manifest = json.loads(Path('depot/kurucular.json').read_text())
checksums = []
for name, info in manifest.items():
    if name not in ('LinguaTR_9.0_Ubuntu_amd64.deb', 'LinguaTR_9.0_Windows_Setup.exe'):
        raise ValueError(name)
    dest = out / name
    digest = hashlib.sha256()
    def read_blob(oid):
        api_path = f"repos/{os.environ['GITHUB_REPOSITORY']}/git/blobs/{oid}"
        response = subprocess.check_output(['gh', 'api', api_path])
        obj = json.loads(response)
        if obj['sha'] != oid or obj['encoding'] != 'base64':
            raise ValueError(oid)
        return base64.b64decode(obj['content'])

    with dest.open('xb') as packet, ThreadPoolExecutor(max_workers=3) as pool:
        for data in pool.map(read_blob, info['blobs']):
            digest.update(data)
            packet.write(data)
    if digest.hexdigest() != info['sha256'] or dest.stat().st_size != info['size']:
        raise ValueError(name)
    checksums.append(f"{digest.hexdigest()}  {name}")
    print(f"{name}: {dest.stat().st_size} bytes verified", flush=True)
name = 'LinguaTR_9.0_Tam_Kaynak.zip'
digest = hashlib.sha256()
with (out / name).open('xb') as dest:
    for part in sorted(Path('paket').glob('part-*')):
        data = part.read_bytes()
        digest.update(data)
        dest.write(data)
if digest.hexdigest() != '4cdd6833a4ea907eed141e54c585b786049518b281ddeb1d63516beb64489d3a':
    raise ValueError(name)
checksums.append(f'{digest.hexdigest()}  {name}')
(out / 'SHA256SUMS').write_text('\n'.join(checksums)+'\n', encoding='ascii')
