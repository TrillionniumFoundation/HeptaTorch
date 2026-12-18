import hashlib,io,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
q=json.loads(sys.stdin.buffer.read());need(set(q)=={'path','bytes','sha256'},'exact frozen payload receipt')
p=Path(q['path']);a=p.lstat();need(p.is_absolute() and not p.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary single-link frozen payload')
b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'] and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'entire unchanged frozen payload')
v=json.loads(b);need(v['schema']=='heptatorch.class-index-spatial3613.frozen-paired-payload.v1','exact frozen payload schema')
raw=(json.dumps(v['config'],sort_keys=True,indent=2)+'\n').encode()
sys.stdin=io.TextIOWrapper(io.BytesIO(raw),encoding='utf-8')
exec(compile(v['bootstrap'],'<frozen-class-index-spatial3613-paired-bootstrap>','exec'),{'__name__':'__main__'})
