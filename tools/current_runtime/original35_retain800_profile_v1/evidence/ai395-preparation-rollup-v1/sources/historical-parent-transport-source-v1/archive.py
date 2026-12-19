import argparse,hashlib,json,os,stat,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def ident(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')}
def whole(p):
 before=ident(p);need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(before['st_mode'])and before['st_nlink']==1,'whole ordinary original')
 h=hashlib.sha256();size=0
 with p.open('rb')as stream:
  while b:=stream.read(1048576):size+=len(b);h.update(b)
 need(ident(p)==before and size==before['st_size'],'original unchanged throughout full read')
 return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(before['st_mode']),physical=before)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);p.add_argument('--lock-sha256',required=True);a=p.parse_args()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original source transport')
raw=(HERE/'source-lock.json').read_bytes();need(pin(raw)['sha256']==a.lock_sha256,'entire source lock');lock=json.loads(raw)
need({q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'all closed transport sources')
for r in lock['files']:need(pin((HERE/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},'entire transport source')
policy=json.loads((HERE/'policy.json').read_bytes());need(len(policy['inputs'])==2,'both whole historical parents')
out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);os.umask(0o022);rows=[]
for wanted in policy['inputs']:
 q=Path(wanted['original_path']);got=whole(q);need({k:got[k]for k in('bytes','sha256')}==wanted['expected'],'whole exact historical parent source')
 rows.append(dict(path=wanted['member'],original_path=str(q),**got))
archive=out/'complete-parents.tar.xz'
with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT,preset=6)as tar:
 for row in rows:
  info=tarfile.TarInfo(row['path']);info.size=row['bytes'];info.mode=row['mode'];info.mtime=0
  with Path(row['original_path']).open('rb')as stream:tar.addfile(info,stream)
archive.chmod(0o644)
seen=set()
with tarfile.open(archive,'r:xz')as tar:
 for info in tar:
  need(info.isfile()and info.name not in seen,'each original source exactly once in archive');seen.add(info.name)
  expected=next(r for r in rows if r['path']==info.name);h=hashlib.sha256();size=0
  with tar.extractfile(info)as stream:
   while b:=stream.read(1048576):size+=len(b);h.update(b)
  need(dict(bytes=size,sha256=h.hexdigest())=={k:expected[k]for k in('bytes','sha256')}and info.mode==expected['mode'],'independent full source archive recovery')
need(seen=={r['path']for r in rows},'both complete source members')
for row in rows:need(whole(Path(row['original_path']))=={k:row[k]for k in('bytes','sha256','mode','physical')},'all old source bytes and physical identities unchanged')
result=dict(schema='heptatorch.original35.two-historical-parent-source-transfer.v1',status='PASS_TWO_COMPLETE_HISTORICAL_PARENT_SOURCES_ARCHIVED_ONLY',files=rows,file_count=2,file_bytes=sum(r['bytes']for r in rows),archive=whole(archive),source_lock=pin(raw),native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
(out/'index.json').write_bytes(enc(result));(out/'index.json').chmod(0o644)
print(json.dumps(dict(status=result['status'],file_count=2,file_bytes=result['file_bytes'],archive={k:result['archive'][k]for k in('bytes','sha256')},index=pin((out/'index.json').read_bytes())),sort_keys=True))
