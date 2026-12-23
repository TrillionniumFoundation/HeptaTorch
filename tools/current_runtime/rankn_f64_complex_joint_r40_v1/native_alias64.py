"""Execute immutable alias64 fixture against one selected native image and replay all wire bytes."""
import hashlib,json,os,stat,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);F=Path(q["fixture"]);os.umask(0o077);O.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {"path":str(p),"bytes":len(b),"sha256":sha(b)}
def mod(pin,name):
 p=Path(pin["path"]);b=p.read_bytes();need(len(b)==pin["bytes"] and sha(b)==pin["sha256"],"helper pinned "+name)
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated controller")
 put("controller.py",q["source"].encode());put("input.json",js(q))
 c=mod(q["common"],"alias64_common");watch={}
 raw,ir=c.read(F/"FIXTURE_INPUTS.json");need(sha(raw)==q["fixture_sha256"],"frozen complete fixture index");watch[ir["path"]]=ir;idx=json.loads(raw)
 need(idx["schema"]=="heptatorch.complex-rankn-alias64.fixture.r40.v1","fixture schema");pins={}
 for name,pin in idx["files"].items():
  b,r=c.read(F/name,pin);watch[r["path"]]=r
  if name.startswith("source/"):pins[Path(name).name]={"path":str(F/name),"bytes":len(b),"sha256":sha(b)}
 plan=json.loads((F/"plan.json").read_bytes());need(len(plan)==64 and len({x["id"] for x in plan})==64,"fixed64")
 for pin in q["products"].values():
  _,r=c.read(pin["path"],pin);watch[r["path"]]=r
 for name,pin in q["modules"].items():
  _,r=c.read(Path(q["bindings"])/name,pin);watch[r["path"]]=r
 need(set(q["products"])=={"image","runtime","manifest","build"} and len(q["modules"])==13,"complete native inputs")
 profile={"schema":"heptatorch.complex-rankn-alias64.profile.r40.v1","bindings":q["bindings"],"modules":q["modules"],
  "products":q["products"],"source":pins,"plan":{"path":str(F/"plan.json"),"bytes":idx["files"]["plan.json"]["bytes"],"sha256":idx["files"]["plan.json"]["sha256"]},"cases":64}
 pp=put("profile.json",js(profile))
 sup=mod(q["supervisor"],"alias64_supervisor");ck=mod(q["checker"],"alias64_checker")
 for pin in (q["checker"],q["supervisor"],q["common"]):
  _,r=c.read(pin["path"],pin);watch[r["path"]]=r
 put("inputs-before.json",js(watch))
 argv=[sys.executable,"-I","-S","-B",str(F/"source/runner.py"),"--profile",pp["path"],"--profile-sha256",pp["sha256"]]
 n=ck.run_phase(O,"native64",argv+["--mode","native","--output",str(O/"native")],900,sup.supervise)
 print(json.dumps({"phase":"native64","status":"terminal_zero"}),flush=True)
 p=ck.run_phase(O,"replay64",argv+["--mode","replay","--replay",str(O/"native"),"--output",str(O/"replay")],900,sup.supervise)
 nr=json.loads((O/"native/report.json").read_bytes());rr=json.loads((O/"replay/report.json").read_bytes())
 raw=(O/"native/case-results.jsonl").read_bytes();need(raw==(O/"replay/case-results.jsonl").read_bytes() and rr["saved_wire_complete_bytes_equal"],"full wire observation equality")
 rows=[json.loads(x) for x in raw.splitlines()];need([r["case_id"] for r in rows]==[x["id"] for x in plan],"exact case order")
 groups={};fail=[]
 for case,row in zip(plan,rows):
  g=groups.setdefault(case["kind"],{"cases":0,"captured":0,"raised":0});g["cases"]+=1;g["captured"]+=row["semantic"]["status"]=="CAPTURED";g["raised"]+=row["semantic"]["status"]=="RAISED"
  if row["semantic"]["status"]!="CAPTURED":fail.append({"case":case,**row})
 failed=put("failed-contracts.json",js(fail));put("inputs-after.json",js(c.unchanged(watch)))
 report={"schema":"heptatorch.complex-rankn-alias64.qualification.r40.v1","status":"PASS_NATIVE_ALIAS64" if not fail and nr["lifetime_pass"] else "COMPLETE_WITH_FAILED_CONTRACTS",
  "cases":64,"groups":groups,"captured":nr["captured"],"raised":nr["raised"],"lifetime_pass":nr["lifetime_pass"],"native_frames":nr["frames"],"native_commands":nr["commands"],
  "full_saved_wire_bytes_equal":True,"phases":[n,p],"fixture_sha256":q["fixture_sha256"],"products":q["products"],"failed_contracts":failed,
  "all_inputs_bytes_and_nine_fields_unchanged":True,"actual_torch_comparison_pending":True,"full_pytorch_rewrite_complete":False}
 rp=put("report.json",js(report));print(json.dumps({"report":rp,**{k:report[k] for k in ("status","groups","captured","raised","lifetime_pass","native_frames","native_commands")}}),flush=True)
except BaseException:
 put("failure.json",js({"error":traceback.format_exc()}));raise
