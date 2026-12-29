import ast, hashlib, json, resource, signal, sys, time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink");p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"existing whole byte identity")
 else:
  with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"full output");return dict(path=str(p),**pin(b))
started=time.monotonic();raw=sys.stdin.buffer.read();q=json.loads(raw);base=Path(q["base"])
need(str(base)=="/home/qq/HeptaTorch-work/r47-complex-rankn-fill-on-wide-integer-numeric-v1","isolated root")
out=base/"cold-preparation-v1";out.mkdir(parents=True,exist_ok=False);put(out/"REQUEST.raw.json",raw)
rows={}
for name,row in q["files"].items():
 p=Path(name);need(not p.is_absolute()and".."not in p.parts and str(p)==name,"safe member")
 b=row["whole_utf8"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"whole control")
 rows[name]=put(base/"cold-controls-v1"/name,b)
 if name.endswith(".py"):ast.parse(b,filename=name)
for name in("WHOLE_BUILD_CONTROLLER_INVERSE.json","WHOLE_PREFIX_CONTROLLER_INVERSE.json"):
 v=json.loads(q["files"][name]["whole_utf8"]);a=v["before"]["whole_utf8"].encode();b=v["after"]["whole_utf8"].encode()
 need(pin(a)=={k:v["before"][k]for k in("bytes","sha256")}and pin(b)=={k:v["after"][k]for k in("bytes","sha256")},"inverse identities")
 cur=a
 for e in v["edits"]:
  old,new=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(cur[at:at+len(old)]==old,"forward offset");cur=cur[:at]+new+cur[at+len(old):]
 need(cur==b,"whole forward")
 for e in reversed(v["edits"]):
  old,new=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(cur[at:at+len(new)]==new,"reverse offset");cur=cur[:at]+old+cur[at+len(new):]
 need(cur==a,"whole inverse")
V=json.loads(q["files"]["WHOLE_REQUEST_LAUNCH_INVERSE.json"]["whole_utf8"])
for row in V["records"].values():
 cur=dict(row["before"])
 for e in row["changes"]:
  if e["after_present"]:cur[e["key"]]=e["after"]
  else:cur.pop(e["key"])
 need(cur==row["after"],"JSON forward")
 for e in reversed(row["changes"]):
  if e["before_present"]:cur[e["key"]]=e["before"]
  else:cur.pop(e["key"])
 need(cur==row["before"],"JSON inverse")
for launch,request,controller in(("LAUNCH.json","BUILD_REQUEST.json","DIAGNOSTIC_BUILD.py"),("PREFLIGHT_LAUNCH.json","PREFLIGHT_REQUEST.json","PREFLIGHT.py")):
 l=json.loads(q["files"][launch]["whole_utf8"]);r=json.loads(q["files"][request]["whole_utf8"])
 need(l["args"]==["-I","-S","-B","-c",q["files"][controller]["whole_utf8"]]and l["stdin"]==q["files"][request]["whole_utf8"],"whole exact executed code and stdin")
 need(r["controller"]==rows["DIAGNOSTIC_BUILD.py"],"original builder controller bound")
need(json.loads(q["files"]["LAUNCH.json"]["whole_utf8"])["timeout_seconds"]==600,"original600")
need(json.loads(q["files"]["LAUNCH.json"]["whole_utf8"])["memory_max_bytes"]==4294967296,"original4GiB")
report=dict(schema="r47.complex-rankn-fill.cold-controls-preparation.v1",status="PASS_COLD_CONTROLS_AST_AND_COMPLETE_INVERSES_ONLY",rows=rows,source_or_native_executed=False,elapsed_seconds=time.monotonic()-started)
rp=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
