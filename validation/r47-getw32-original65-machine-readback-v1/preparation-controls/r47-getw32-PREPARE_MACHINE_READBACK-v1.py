"""Create-only materialization of frozen getter32 machine-readback controls; no native execution."""
import argparse,ast,hashlib,json,os,resource,stat,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True);ap.add_argument("--bundle-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 started=time.monotonic();out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
 assert resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)
 raw=Path(a.bundle).read_bytes();assert hashlib.sha256(raw).hexdigest()==a.bundle_sha256;q=json.loads(raw)
 assert q["schema"]=="r47.getw32.machine-readback-control-bundle.v1"and len(q["files"])==10
 target=Path(q["target"]);assert target.is_absolute()and not any(p.is_symlink()for p in(target,*target.parents));target.mkdir(parents=True,exist_ok=False)
 data={};rows={}
 for name,e in q["files"].items():
  assert Path(name).name==name and name not in("..",".")
  b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")};data[name]=b
  if name.endswith(".py"):ast.parse(b);compile(b,str(target/name),"exec")
  rows[name]=write(target/name,b)
 inv=json.loads(data["COMPLETE_READBACK_CONTROL_INVERSE.json"]);x=inv["controller"]["whole_before_utf8"]
 assert pin(x.encode())==inv["controller"]["before"]
 for e in inv["controller"]["edits"]:assert x.count(e["before_utf8"])==1;x=x.replace(e["before_utf8"],e["after_utf8"])
 assert x==inv["controller"]["whole_after_utf8"]and x.encode()==data["READBACK.py"]and pin(x.encode())==inv["controller"]["after"]
 for e in reversed(inv["controller"]["edits"]):assert x.count(e["after_utf8"])==1;x=x.replace(e["after_utf8"],e["before_utf8"])
 assert x==inv["controller"]["whole_before_utf8"]
 for key,name in(("request","READBACK_REQUEST.json"),("launch","READBACK_LAUNCH.json")):
  e=inv[key];assert pin(e["whole_before_utf8"].encode())==e["before"]and pin(e["whole_after_utf8"].encode())==e["after"]and e["whole_after_utf8"].encode()==data[name]
 assert inv["runner"]["whole_before_utf8"]==inv["runner"]["whole_after_utf8"]and inv["runner"]["whole_after_utf8"].encode()==data["RUN_READBACK.py"]
 assert pin(data["original_inspect_stack.py"])==inv["original_inspector_unchanged"]
 E=json.loads(data["ENDPOINT.json"]);B=Path(E["binding"]["path"]).read_bytes()
 assert pin(B)=={k:E["binding"][k]for k in("bytes","sha256")}
 fn=B[B.index(b"def verify(read,q):"):];assert pin(fn)==inv["original3503_verify"]
 for name,b in data.items():assert (target/name).read_bytes()==b
 R={"schema":"r47.getw32.machine-readback-controls-preparation.v1","status":"PASS_FROZEN_READBACK_CONTROLS_ONLY","bundle":{"path":a.bundle,**pin(raw)},"controls":rows,"all10_read_back":True,"complete22_controller_edits_inverse":True,"original3503_verify":pin(fn),"unchanged_original_runner":pin(data["RUN_READBACK.py"]),"unchanged_original_inspector":pin(data["original_inspect_stack.py"]),"observed_process":{"pid":os.getpid(),"session":os.getsid(0),"rlimit_as":list(resource.getrlimit(resource.RLIMIT_AS))},"elapsed_seconds":time.monotonic()-started,"compiler_executed":False,"native_executed":False}
 rp=write(out/"REPORT.json",enc(R));print(json.dumps({"status":R["status"],"report":rp},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
