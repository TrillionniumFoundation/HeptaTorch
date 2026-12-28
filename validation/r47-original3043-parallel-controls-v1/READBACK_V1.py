import ast,hashlib,json,os,resource,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
s=time.monotonic();c=Path("/home/qq/HeptaTorch-work/r47-original3043-parallel-root-v1/controls-v1");out=Path("/home/qq/HeptaTorch-work/r47-original3043-parallel-root-v1/control-readback-v1");out.mkdir(exist_ok=False)
def pin(x):return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def parse(x):
 def unique(rows):
  d={}
  for k,v in rows:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(x,object_pairs_hook=unique)
mraw=(c/"CONTROL_MANIFEST.json").read_bytes();assert pin(mraw)=={"bytes":4666,"sha256":"454b53c4dde8d9c13a0e969b5cbae01f0871273d968af8d8aa41a18bbee67a15"}
m=parse(mraw);assert set(x.name for x in c.iterdir())==set(m["files"])|{"CONTROL_MANIFEST.json"}
r=[]
for name,e in sorted(m["files"].items()):
 p=c/name;assert p.is_file() and not p.is_symlink() and p.stat().st_nlink==1
 raw=p.read_bytes();assert pin(raw)==e,name
 if name.endswith(".py"):ast.parse(raw,filename=str(p))
 elif name.endswith(".json"):parse(raw)
 r.append({"file":name,**pin(raw),"complete_readback":True})
report={"schema":"r47.original3043.parallel-control-readback.v1","status":"PASS","manifest":pin(mraw),"verified_files":r,"files_including_manifest":len(r)+1,"elapsed_seconds":time.monotonic()-s,"compiler_executed":False,"native_executed":False,"SOURCE_qualification":None}
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (out/"REPORT.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert (out/"REPORT.json").read_bytes()==raw
print(json.dumps({"status":"PASS","report":{"path":str(out/"REPORT.json"),**pin(raw)},"files":len(r)+1,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
