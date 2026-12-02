"""Opt-in local engine ZIP installation. Hash supplied by user from trusted source.
No network, no execution of archive contents, no writes outside the private engine store.
"""
import hashlib, os, re, shutil, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath

NAMES={'llama':'llama-cli','whisper':'whisper-cli','piper':'piper'}
MAX_BYTES=2*1024**3
MAX_FILES=10000

def install_engine(kind, archive, digest, root, cancelled=lambda:False, progress=lambda n,t:None, windows=None):
    if kind not in NAMES:raise ValueError('Bilinmeyen motor.')
    digest=digest.strip().lower()
    if not re.fullmatch('[0-9a-f]{64}',digest):raise ValueError('Kaynağın doğrulanmış SHA-256 özeti gerekli.')
    archive=Path(archive).expanduser().resolve();root=Path(root).resolve()
    if not archive.is_file() or archive.stat().st_size>MAX_BYTES:raise ValueError('Geçersiz veya çok büyük ZIP.')
    root.mkdir(parents=True,exist_ok=True)
    dest=root/(kind+'-'+digest)
    if dest.exists() or dest.is_symlink():raise FileExistsError('Bu arşiv zaten kurulu; mevcut motorun üzerine yazılmadı.')
    expected=NAMES[kind]+('.exe' if (os.name=='nt' if windows is None else windows) else '')
    def check_cancel():
        if cancelled():raise InterruptedError('Kurulum iptal edildi.')
    with archive.open('rb') as src:
        h=hashlib.sha256()
        while True:
            check_cancel();data=src.read(1024*1024)
            if not data:break
            h.update(data)
        if h.hexdigest()!=digest:raise ValueError('SHA-256 eşleşmedi; motor kurulmadı.')
        src.seek(0)
        with zipfile.ZipFile(src) as z:
            infos=z.infolist();seen=set();candidates=[];total=0
            if not infos or len(infos)>MAX_FILES:raise ValueError('ZIP dosya sayısı geçersiz.')
            for i in infos:
                check_cancel();name=i.orig_filename;parts=name.rstrip('/').split('/')
                if not name or '\\' in name or any(not p or p in ('.','..') or p.endswith(('.', ' ')) or re.search(r'[:<>"|?*\x00-\x1f]',p) or re.fullmatch(r'(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',p,re.I) for p in parts):raise ValueError('Güvensiz arşiv yolu.')
                mode=i.external_attr>>16;typ=stat.S_IFMT(mode)
                if typ not in (0,stat.S_IFREG,stat.S_IFDIR):raise ValueError('Arşiv bağlantısı veya özel dosya reddedildi.')
                folded='/'.join(parts).casefold()
                if folded in seen:raise ValueError('Çakışan arşiv yolu.')
                seen.add(folded);total+=i.file_size
                if not i.is_dir() and parts[-1].casefold()==expected.casefold():candidates.append('/'.join(parts))
            if len(candidates)!=1:raise ValueError(f'Arşivde tek bir {expected} olmalı.')
            if total>MAX_BYTES or shutil.disk_usage(root).free<total+10*1024**2:raise ValueError('Arşiv boyutu veya boş disk alanı yetersiz.')
            with tempfile.TemporaryDirectory(prefix='.engine-',dir=root) as tmp:
                stage=Path(tmp)/'payload';stage.mkdir();n=0
                for i in infos:
                    check_cancel();out=stage.joinpath(*PurePosixPath(i.filename).parts)
                    if i.is_dir():out.mkdir(parents=True,exist_ok=True);continue
                    out.parent.mkdir(parents=True,exist_ok=True)
                    with z.open(i) as inp,out.open('xb') as f:
                        while True:
                            check_cancel();data=inp.read(1024*1024)
                            if not data:break
                            n+=len(data)
                            if n>total:raise ValueError('Arşiv boyutu sınırı aşıldı.')
                            f.write(data);progress(n,total)
                    if os.name!='nt':out.chmod(0o755 if (i.external_attr>>16)&0o111 or i.filename==candidates[0] else 0o644)
                program=stage/candidates[0]
                if not program.stat().st_size:raise ValueError('Motor dosyası boş.')
                check_cancel()
                # Reserve destination without overwriting any previous install, even under concurrency.
                dest.mkdir()
                try:stage.rename(dest/'payload')
                except BaseException:
                    dest.rmdir();raise
    return dest/'payload'/candidates[0]


def audio_inventory(content, folder):
    folder=Path(folder).expanduser().resolve()
    if not folder.is_dir():raise ValueError('Ses klasörü bulunamadı.')
    files={r[0] for r in content.db.execute('SELECT DISTINCT filename FROM audio')}
    # Verify file names and presence only; complete hashes can be checked with verify_audio.py.
    found=sum((folder/f).is_file() for f in files)
    if not found:raise ValueError('Bu klasörde LinguaTR ses arşivi bulunamadı (audio klasörünü seç).')
    return folder,found,len(files)
