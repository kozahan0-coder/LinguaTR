"""Local model library; discovers only user-selected roots, never executes downloads."""
from pathlib import Path
from .speech import model_file, executable

SPECS={'llama':('.gguf','llama-cli'),'whisper':('.bin','whisper-cli'),'piper':('.onnx','piper')}

def discover(root):
    if not str(root).strip():return []
    root=Path(root).expanduser().resolve()
    if not root.is_dir():raise ValueError('Model klasörü bulunamadı.')
    result=[]
    # Bounded scan; do not follow directory symlinks or scan the whole disk.
    import os
    scanned=0
    for directory,dirs,files in os.walk(root,followlinks=False):
        if len(Path(directory).relative_to(root).parts)>=3:dirs[:]=[]
        for name in sorted(files):
            scanned+=1
            if scanned>10000 or len(result)>=200:return result
            p=Path(directory)/name
            if p.is_symlink():continue
            for kind,(ext,_) in SPECS.items():
                if p.suffix.lower()!=ext:continue
                if kind=='whisper' and not name.lower().startswith('ggml-'):continue
                if kind=='piper' and not Path(str(p)+'.json').is_file():continue
                try:
                    if p.stat().st_size:result.append({'kind':kind,'path':str(p),'name':name,'bytes':p.stat().st_size})
                except OSError:pass
    return result

def configure(student,kind,exe,model):
    if kind not in SPECS:raise ValueError('Bilinmeyen motor.')
    ext,default=SPECS[kind];p=model_file(model,ext);program=executable(exe,default)
    if kind=='piper' and not Path(str(p)+'.json').is_file():raise ValueError('Piper yapılandırma dosyası eksik.')
    prefix='ai' if kind=='llama' else kind
    student.set(prefix+'_exe',program);student.set(prefix+'_model',str(p))
