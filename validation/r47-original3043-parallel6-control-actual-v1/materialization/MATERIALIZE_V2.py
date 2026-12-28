"""Materialize and verify the separate six-task original3043 candidate."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(45)
D=Path(__file__).parent
OLD=Path("/home/qq/HeptaTorch-work/r47-original3043-parallel-root-v1/controls-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  ident=lambda s:tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
  before=ident(s);b=f.read();assert before==ident(os.fstat(f.fileno()))==ident(p.stat())
 return b
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def relation(r,files):
 before=r["whole_before_utf8"].encode();after=r["whole_after_utf8"].encode()
 assert pin(before)==r["before"]and pin(after)==r["after"]
 assert read(OLD/r["file"])==before and files[r["file"]]==after
 if "edits"in r:
  cur=before.decode()
  for e in r["edits"]:
   a=e["before_utf8"];b=e["after_utf8"];assert cur.count(a)==e["count"];cur=cur.replace(a,b)
  assert cur.encode()==after
  for e in reversed(r["edits"]):
   a=e["before_utf8"];b=e["after_utf8"];assert cur.count(b)==e["count"];cur=cur.replace(b,a)
  assert cur.encode()==before
 else:
  cur=json.loads(before)
  for e in r["changes"]:
   assert len(e["path"])==1;k=e["path"][0]
   assert (k in cur)==e["before_present"]
   if e["before_present"]:assert cur[k]==e["before"]
   if e["after_present"]:cur[k]=e["after"]
   else:del cur[k]
  assert cur==json.loads(after)
  for e in reversed(r["changes"]):
   k=e["path"][0];assert (k in cur)==e["after_present"]
   if e["after_present"]:assert cur[k]==e["after"]
   if e["before_present"]:cur[k]=e["before"]
   else:del cur[k]
  assert cur==json.loads(before)
 return {"file":r["file"],"whole_forward_and_inverse":True,"before":r["before"],"after":r["after"]}
def main():
 start=time.monotonic();manifest_raw=read(D/"PACKAGE_MANIFEST_V2.json")
 assert pin(manifest_raw)==json.loads(sys.argv[1])
 manifest=json.loads(manifest_raw);files={}
 for e in manifest["parts"]:
  raw=read(D/e["name"]);assert pin(raw)=={k:e[k]for k in("bytes","sha256")}
  for r in json.loads(raw)["files"]:
   n=r["name"];assert "/"not in n and n not in files
   b=r["text"].encode();assert pin(b)=={k:r[k]for k in("bytes","sha256")}==manifest["files"][n];files[n]=b
 assert set(files)==set(manifest["files"])and len(files)==21
 reviews=[]
 for name in("CONTROL_WHOLE_INVERSE.json","matching-prepare.WHOLE_INVERSE.json","matching-execute.WHOLE_INVERSE.json"):
  reviews.extend(relation(r,files)for r in json.loads(files[name])["relations"])
 assert len(reviews)==15
 assert files["ORIGINAL_WORKER.py"]==read(OLD/"ORIGINAL_WORKER.py")
 for n,b in files.items():
  if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec")
  if n.endswith(".json"):json.loads(b)
 for mode in("prepare","execute"):
  label="matching-"+mode;p=json.loads(files[label+".PARENT_REQUEST.json"]);launch=json.loads(files[label+".LAUNCH.json"])
  assert p["contract"]["population"]==3043 and p["contract"]["tasks"]==24
  assert p["contract"]["maximum_live_task_processes"]==6 and p["contract"]["native_children_total"]==48
  assert p["contract"]["timeout_seconds"]==launch["timeout_seconds"]==1200
  assert p["contract"]["memory_max_bytes"]==launch["memory_max_bytes"]==4294967296
  assert launch["stdin"].encode()==files[label+".PARENT_REQUEST.json"]
 c=D/"controls-v1";c.mkdir(exist_ok=False)
 for n,b in files.items():put(c/n,b)
 assert set(p.name for p in c.iterdir())==set(files)
 for n,b in files.items():assert read(c/n)==b
 for e in manifest["parts"]:assert pin(read(D/e["name"]))=={k:e[k]for k in("bytes","sha256")}
 assert read(D/"PACKAGE_MANIFEST_V2.json")==manifest_raw
 report={"schema":"r47.parallel6.materialization-actual.v1","status":"PASS_COMPLETE_CONTROLS_AST_AND15_WHOLE_INVERSES","elapsed_seconds":time.monotonic()-start,"files":manifest["files"],"relations":reviews,"HIA_executed":False,"native_executed":False,"qualification":None,"all_inputs_unchanged":True}
 put(D/"MATERIALIZATION_REPORT_V2.json",enc(report));print(json.dumps({"status":report["status"],"report":dict(path=str(D/"MATERIALIZATION_REPORT_V2.json"),**pin(enc(report)))},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as e:
  b=enc({"status":"FAIL_MATERIALIZATION","type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"native_executed":False})
  put(D/"MATERIALIZATION_FAILURE_V2.json",b);raise
