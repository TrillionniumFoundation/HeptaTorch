import hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ordinary(p):
 p=pathlib.Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def read(r):
 p=ordinary(r["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input")
  b=f.read();c=os.fstat(f.fileno())
 d=p.stat()
 need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 need(pin(b)=={k:r[k]for k in("bytes","sha256")},"exact whole input")
 return b
def put(p,b):
 p=ordinary(p)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 r=dict(path=str(p),**pin(b));need(read(r)==b,"whole output readback");return r
q=json.loads(sys.stdin.buffer.read());need(q["schema"]=="r54.c8fd.v3-complete-preflight-transport.v1"and len(q["inputs"])==2,"exact two readbacks")
out=ordinary(q["output"]);need(not out.exists(),"new output");out.mkdir()
records=[]
for i,r in enumerate(q["inputs"],1):
 b=read(r);need(len(b)<2097152,"bounded input")
 c=zlib.compress(b,9);need(zlib.decompress(c)==b,"complete transport inverse")
 cr=put(out/("readback-v%d.json.zlib"%i),c)
 need(read(r)==b,"fresh unchanged source")
 records.append(dict(original=r,compressed=cr,format="single-zlib",whole_bytes_preserved=True,original_not_parsed_or_reserialized=True))
report=dict(schema=q["schema"],status="PASS_COMPLETE_PREFLIGHT_AND_OWNER_TRANSPORT_ONLY",records=records,
 source_executed=False,models_executed=False,native_executed=False,original_qualification_changed=False,
 original_inputs_read_only=True,resource=dict(cpu_seconds=15,alarm_seconds=30,memory_max_bytes=134217728))
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
row=put(out/"REPORT.json",raw)
fd=os.open(out,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
print(json.dumps(dict(status=report["status"],report=row),sort_keys=True),flush=True)
