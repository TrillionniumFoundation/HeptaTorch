import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable read")
 finally:os.close(fd)
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete write readback")
 return dict(path=str(p),**pin(b))
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"flags")
t=time.time_ns();q=json.loads(sys.argv[1]);o=Path(q["output"]);need(not o.exists(),"fresh isolated output")
pieces=[]
for r in q["transport"]["parts"]:
 b=read(r["path"]);need(pin(b)=={k:r[k]for k in("bytes","sha256")},"whole transport part");pieces.append(b)
raw=b"".join(pieces);need(pin(raw)=={k:q["transport"][k]for k in("bytes","sha256")},"whole transport")
bundle=json.loads(raw);need(bundle["schema"]=="r47.exact-archive-materialization.v1"and set(bundle["files"])==set(q["files"]),"exact 46 members")
o.mkdir(mode=0o700);package=o/"package";package.mkdir()
outs={}
for name,text in bundle["files"].items():
 p=Path(name);need(not p.is_absolute()and".."not in p.parts,"relative member")
 b=text.encode();need(pin(b)==q["files"][name],"fixed exact file");outs[name]=put(package/p,b)
need(len(outs)==46,"all frozen members")
put(o/"MATERIALIZE.py",sys.orig_argv[5].encode())
put(o/"INPUTS.json",enc(q))
r=dict(schema="r47.fp8.owner6.protocol4.archive.materialization.v1",status="PASS",started_ns=t,finished_ns=time.time_ns(),transport=pin(raw),files=outs,source_gate_executed=False,model_executed=False,compiler_executed=False,native_executed=False)
rp=put(o/"REPORT.json",enc(r));print(json.dumps(dict(status="PASS",files=len(outs),package=str(package),report=rp),sort_keys=True),flush=True)
