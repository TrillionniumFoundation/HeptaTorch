"""Lossless transport of five completed input-preparation artifacts; no model or SOURCE."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row

resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
q=parse(sys.stdin.buffer.read());code=sys.orig_argv[-1].encode()
need(pin(code)==q["controller"]and len(q["files"])==5 and sum(r["bytes"]for r in q["files"])==3433345,"complete fixed archive controller and5 files")
out=ordinary(q["output"]);need(not out.exists(),"new archive only");out.mkdir(parents=True)
wall=time.monotonic_ns();cpu=time.process_time_ns();chunks=[];rows=[];offset=0
for row in q["files"]:
 raw=read(row);chunks.append(raw);rows.append(dict(source=row,offset=offset));offset+=len(raw)
whole=b"".join(chunks);packed=zlib.compress(whole,6)
need(zlib.decompress(packed)==whole,"entire lossless byte transport")
compressed=put(out/"COMPLETE5.bin.zlib",packed)
for row,original in zip(q["files"],chunks):need(read(row)==original,"every complete original unchanged")
index=put(out/"INDEX.json",dict(schema="r47.page-cursor.complete5-input-artifact-byte-transport.v1",files=rows,compressed=compressed,decoded=pin(whole),original_bytes_unmodified=True))
report=put(out/"REPORT.json",dict(schema="r47.page-cursor.complete5-input-artifact-transport-result.v1",status="PASS_COMPLETE5_BYTE_TRANSPORT_ONLY",controller=q["controller"],index=index,compressed=compressed,decoded=pin(whole),all5_original_inputs_reread=True,elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=10,timeout_seconds=30,memory_max_bytes=268435456),SOURCE_executed=False,model_executed=False,full_SOURCE_admission=None))
put(out/"REQUEST.json",q);put(out/"CONTROLLER.py",code)
print(json.dumps(dict(report=report,status="PASS_COMPLETE5_BYTE_TRANSPORT_ONLY"),sort_keys=True),flush=True)
