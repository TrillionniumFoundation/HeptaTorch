import ast,hashlib,json,os,resource,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(row):
 p=Path(row["path"])
 assert p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents))
 with p.open("rb") as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 c=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:row[k] for k in ("bytes","sha256")}
 return b
def audit(event,args):
 if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("static checker cannot execute another process or network operation")
sys.addaudithook(audit)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
q=json.loads(sys.stdin.buffer.read());started=time.monotonic()
raw={name:read(row) for name,row in q["inputs"].items()}
for name in ("original","controller"):ast.parse(raw[name],filename=q["inputs"][name]["path"])
delta=json.loads(raw["adaptation"]);current=raw["original"]
assert delta["before"]==pin(current) and delta["after"]==pin(raw["controller"])
for r in delta["replacements"]:
 before,after=r["before_utf8"].encode(),r["after_utf8"].encode()
 assert current.count(before)==1;current=current.replace(before,after,1)
assert current==raw["controller"]
for r in reversed(delta["replacements"]):
 before,after=r["before_utf8"].encode(),r["after_utf8"].encode()
 assert current.count(after)==1;current=current.replace(after,before,1)
assert current==raw["original"]
for r in delta["preserved_blocks"]:
 start,end=r["start_utf8"].encode(),r["end_utf8"].encode()
 parts=[]
 for b in (raw["original"],raw["controller"]):
  assert b.count(start)==b.count(end)==1 and b.index(start)<b.index(end)
  parts.append(b[b.index(start):b.index(end)])
 assert parts[0]==parts[1] and pin(parts[0])==r["identity"]
assert len(delta["preserved_blocks"])==4 and len(delta["replacements"])==11
request=json.loads(raw["request"]);launch=json.loads(raw["launch"])
assert request["readback_controller"]==q["inputs"]["controller"]
assert request["controller_adaptation"]==q["inputs"]["adaptation"]
assert request["original_readback_controller"]==q["inputs"]["original"]
assert launch["args"]==["-I","-S","-B","-c",raw["controller"].decode()]
assert launch["stdin"].encode()==raw["request"] and launch["cwd"]==request["execution"]["cwd"]
assert launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296
assert launch["idempotency_key"]=="r47-combined47-3b17-all64-machine-readback-v1"
assert request["native"]["sha256"]=="3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72"
for name,row in q["inputs"].items():assert read(row)==raw[name]
report={"schema":"r47.combined47-machine-adaptation-static-check.v1","status":"PASS_AST_AND_COMPLETE_BYTE_INVERSE",
 "inputs":q["inputs"],"controller_executed":False,"native_executed":False,"machine_qualification":None,
 "full_SOURCE_admission":None,"numerical_qualification":None,"forward_bytes_equal":True,"inverse_bytes_equal":True,
 "preserved_blocks":delta["preserved_blocks"],"elapsed_seconds":time.monotonic()-started,
 "planned_native":request["native"],"planned_idempotency_key":launch["idempotency_key"]}
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=Path(q["output"])
with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==b
print(json.dumps({"status":report["status"],"report":{"path":str(p),**pin(b)},"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True))
