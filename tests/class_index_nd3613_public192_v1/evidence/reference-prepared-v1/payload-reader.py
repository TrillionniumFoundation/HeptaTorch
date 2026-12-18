import gzip,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
q=json.loads(sys.stdin.buffer.read());p=Path(q['path']);a=p.lstat()
need(p.is_absolute() and stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary complete fixed reference payload')
packed=p.read_bytes();z=p.lstat();need(len(packed)==q['gzip']['bytes'] and hashlib.sha256(packed).hexdigest()==q['gzip']['sha256'] and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'whole frozen compressed reference payload')
raw=gzip.decompress(packed);need(len(raw)==q['plain']['bytes'] and hashlib.sha256(raw).hexdigest()==q['plain']['sha256'],'whole frozen plain reference payload')
payload=json.loads(raw);need(payload['schema']=='heptatorch.class-index-spatial.reference-payload.v1','exact spatial reference schema')
exec(compile(payload['bootstrap'],'<frozen-spatial-reference-bootstrap>','exec'),{'__name__':'__main__','payload':payload})
