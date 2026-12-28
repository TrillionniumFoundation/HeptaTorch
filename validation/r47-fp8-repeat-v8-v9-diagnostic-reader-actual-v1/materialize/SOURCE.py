import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(d):
 p=Path(d["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular transport")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable transport")
 finally:os.close(fd)
 need(pin(b)=={k:d[k]for k in("bytes","sha256")},"complete transport part");return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete fresh file readback");return dict(path=str(p),**pin(b))
q=json.loads(sys.argv[1]);C=Path(q["controls"]);C.mkdir(exist_ok=False);D=Path(q["package"]);D.mkdir(exist_ok=False);started=time.time_ns()
put(C/"SOURCE.py",sys.orig_argv[5].encode());put(C/"INPUTS.json",enc(q))
raw=b"".join(read(d)for d in q["parts"]);need(pin(raw)==q["transport"],"complete exact transport")
T=json.loads(raw);need(T["schema"]=="r47.fp8-repeat-diagnostic-package-transfer.v1","transfer schema");rows={}
for name,text in T["files"].items():
 pp=PurePosixPath(name);need(not pp.is_absolute()and pp.parts and all(x not in("..",".","")for x in pp.parts),"strict exact relative member")
 rows[name]=put(D/name,text.encode())
need(len(rows)==q["file_count"],"complete frozen membership")
r=dict(schema="r47.fp8-repeat-diagnostic-package-materialization.v1",status="PASS_FULL_RAW_PACKAGE_MATERIALIZED_ONLY",started_ns=started,finished_ns=time.time_ns(),transport=q["transport"],files=rows,count=len(rows),bytes=sum(x["bytes"]for x in rows.values()),source_gate_executed=False,model_executed=False,native_executed=False)
p=put(C/"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=p,count=len(rows)),sort_keys=True),flush=True)
