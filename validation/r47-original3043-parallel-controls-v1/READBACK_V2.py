import ast,hashlib,json,os,resource,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
s=time.monotonic();c=Path("/home/qq/HeptaTorch-work/r47-original3043-parallel-root-v1/controls-v1");out=Path("/home/qq/HeptaTorch-work/r47-original3043-parallel-root-v1/control-readback-v2");out.mkdir(exist_ok=False)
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
m=parse(mraw);locks=[".hepta-lock-03ac38d28b8f1b30f31844ce",".hepta-lock-096c77c1233e1e3357b0c8ba",".hepta-lock-0af21762be7b81e99780257a",".hepta-lock-1134790e9cf183f8fd63ddf0",".hepta-lock-23a4e7e9fd02ca1f318947f3",".hepta-lock-24263ce7e53e225b53f272ad",".hepta-lock-2600f88e520021abd188dafb",".hepta-lock-286686726a3b6543086e5716",".hepta-lock-437c7b1529265ccac563858c",".hepta-lock-51b5286a491e5150700b1247",".hepta-lock-57361956668cc7907b1e3c72",".hepta-lock-627bd3950399472e49a049cb",".hepta-lock-6913eefe1d3ead652f1e29b2",".hepta-lock-755b67bee14547e393979ece",".hepta-lock-765dd958cba245c42ea28515",".hepta-lock-7efb236a2d021b8fa92b9435",".hepta-lock-802ea32301eb54f0a353b1a9",".hepta-lock-8a9fa4eb3efdfafaab4f20ff",".hepta-lock-912d4e46ad56f1a239aec118",".hepta-lock-9a078e5f200fb2c019b3409d",".hepta-lock-9c0a3dfeaddb3488e12600ae",".hepta-lock-a6b864b9ea2070787c9ef6a1",".hepta-lock-be284231452fc25f6eab7a73",".hepta-lock-c8cf51e1f367f42cd7b57824",".hepta-lock-cbfd5f3684f69ac7602796ea",".hepta-lock-dd7d48f16c69751f952267ff",".hepta-lock-e7d7d14ad2b44ca5492ad2cc",".hepta-lock-ec30c6266a9dba031f26713f",".hepta-lock-fb56e03f27becc528ed1d981",".hepta-lock-fd8943cce8a05462a36dc6d9"]
assert set(x.name for x in c.iterdir())==set(m["files"])|{"CONTROL_MANIFEST.json"}|set(locks)
for name in locks:
 p=c/name;assert p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and p.read_bytes()==b""
r=[]
for name,e in sorted(m["files"].items()):
 p=c/name;assert p.is_file() and not p.is_symlink() and p.stat().st_nlink==1
 raw=p.read_bytes();assert pin(raw)==e,name
 if name.endswith(".py"):ast.parse(raw,filename=str(p))
 elif name.endswith(".json"):parse(raw)
 r.append({"file":name,**pin(raw),"complete_readback":True})
report={"schema":"r47.original3043.parallel-control-readback.v1","status":"PASS","manifest":pin(mraw),"verified_files":r,"observed_transport_lock_files":locks,"prior_readback_failure_preserved":True,"files_including_manifest":len(r)+1,"elapsed_seconds":time.monotonic()-s,"compiler_executed":False,"native_executed":False,"SOURCE_qualification":None}
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (out/"REPORT.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert (out/"REPORT.json").read_bytes()==raw
print(json.dumps({"status":"PASS","report":{"path":str(out/"REPORT.json"),**pin(raw)},"files":len(r)+1,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
