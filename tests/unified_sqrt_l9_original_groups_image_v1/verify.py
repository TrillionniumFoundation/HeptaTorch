"""Verify the whole prior2350 image-source inverse and original2322 profile bytes."""
import ast,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD_IMAGE_SHA='6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d'
BASE_SHA='cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'complete ordinary image source')
    raw=path.read_bytes();b=path.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable whole source bytes and identity');return raw
def verify():
    proof=json.loads(read(HERE/'source-inverse.json'))
    raw=read(HERE/'image.py');old=gzip.decompress(read(HERE/'basis-exact2350-image.py.gz'))
    need(pin(raw)==proof['derived'] and pin(old)==proof['original'] and pin(old)['sha256']==OLD_IMAGE_SHA,'whole exact original and successor image source')
    text=raw.decode()
    for row in reversed(proof['edits']):
        need(text.count(row['after'])==row['count'],'whole exact image inverse replacement count')
        text=text.replace(row['after'],row['before'])
    need(text.encode()==old,'entire exact2350 image source recovered')
    need(pin(read(HERE/'basis-original2322-admission.py'))['sha256']==BASE_SHA,'whole unchanged underlying original2322 profile')
    def functions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    a,b=functions(old),functions(raw);changed={n for n in a if a[n]!=b[n]}
    need(set(a)==set(b) and changed=={'derive','validate','admit_build'},'only complete source/build admission definitions changed')
    need(proof['changed_definitions']==sorted(changed),'exact admission-only source declaration census')
    for name,row in proof['complete_source_files'].items():
        need(Path(name).name==name and pin(read(HERE/name))==row,'every complete fixed image-source file')
    actual={p.name for p in HERE.iterdir() if p.is_file()}
    need(actual==set(proof['complete_source_files'])|{'source-inverse.json'},'whole exact image-source package census')
    return proof
