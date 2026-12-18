import hashlib, json, os, stat, sys
from pathlib import Path

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete bootstrap source')
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole bootstrap source')
    return raw

need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated paired bootstrap')
C=json.load(sys.stdin);os.umask(0o022);root=Path(C['root']);root.mkdir(parents=True,exist_ok=False)
with (root/'bootstrap-config.json').open('x') as f:f.write(json.dumps(C,sort_keys=True,indent=2)+'\n')
directory=root/'repository/tools/current_runtime/class_index_weighted3471_v1';directory.mkdir(parents=True,exist_ok=False)
for name,row in sorted(C['files'].items()):
    need(Path(name).name==name,'simple native source name')
    raw=row['content'].encode();need(pin(raw)==row['pin'],'complete frozen controller source')
    path=directory/name
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,'complete controller physical readback')
config=root/'sampled-build-config.json'
with config.open('x') as f:f.write(json.dumps(C['configuration'],sort_keys=True,indent=2)+'\n')
fd=os.open(config,os.O_RDONLY)
os.dup2(fd,0);os.close(fd)
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(directory/'resource_build.py')])
