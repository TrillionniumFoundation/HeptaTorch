#!/usr/bin/env python3
"""Check exact private identities, full source composition, and refusal boundaries."""
import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/heptatorch-r56-baseline/runtime/current110")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def load_module(path):
 raw=path.read_bytes();ast.parse(raw);m=types.ModuleType("_private_preparer_test");m.__file__=str(path)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1536*1024*1024,1536*1024*1024));signal.alarm(90)
started=time.monotonic();cpu=time.process_time()
C=load_module(ROOT/"PREPARE_CAPACITY.py")
q,data=C.fixed_assets(ROOT)
E=C.module("_actual_original_entry",data["original/current110.py"],ROOT/"original/current110.py")
ctx=E.load(BASE)
source,fact=C.source_candidate(E,ctx,data)
expected=json.loads((ROOT/"SOURCE_DERIVATION_ACTUAL.json").read_bytes())
need(fact["after"]==expected["source_summary"]and len(source)==110,"exact complete source check")
observed=[]
def refusal(label,call,fragment=None):
 try:call()
 except (AssertionError,ValueError,KeyError,FileNotFoundError)as e:
  if fragment is not None:need(fragment in str(e),"specified refusal "+label)
  observed.append({"name":label,"error_type":type(e).__name__,"message":str(e)});return
 raise AssertionError("negative accepted: "+label)
def mutated_profile(label,change):
 d=dict(data);p=json.loads(d["PROFILE.candidate.json"]);change(p);d["PROFILE.candidate.json"]=enc(p)
 refusal(label,lambda:C.source_candidate(E,ctx,d))
mutated_profile("16MiB-cap-raised",lambda p:p["original14_limits"].update(image_bytes=16781312))
mutated_profile("stack-limit-raised",lambda p:p["original14_limits"].update(stack_bytes=16777216))
mutated_profile("compile-population-shrunk",lambda p:p["original_tool_calls"].update(compiler=63))
mutated_profile("child-timeout-expanded",lambda p:p["original_tool_calls"].update(per_call_timeout_seconds=240))
mutated_profile("outer-budget-expanded",lambda p:p["original_supervised_gate"].update(timeout_seconds=1200))
mutated_profile("inherited-image",lambda p:p.update(expected_native_sha256="8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"))
mutated_profile("runtime-qualification",lambda p:p.update(runtime_qualified=True))
mutated_profile("SOURCE-qualification",lambda p:p.update(full_pytorch_rewrite_complete=True))
mutated_profile("wrong-new-census",lambda p:p["source_counts"].update(instructions=210404))
mutated_profile("missing-member",lambda p:p["files"].pop(next(iter(p["files"]))))
mutated_profile("wrong-source-origin",lambda p:p["source_origin_index"].update(sha256="0"*64))
d=dict(data);d["source/FUNCTION.after.hepta"]=d["source/FUNCTION.after.hepta"].replace(b'"value":664',b'"value":656',1)
refusal("function-after-substitution",lambda:C.source_candidate(E,ctx,d))
for name in("current110.py","current110_supervised65.py","current110_machine64.py"):
 inv=json.loads(data["inverses/"+name+".json"]);inv["steps"][0]["offset"]+=1
 refusal("inverse-offset-"+name,lambda x=enc(inv):C.verify_inverse(x))
refusal("path-traversal",lambda:C.relative(ROOT,"../outside"))
guard=ROOT/"path-guard";guard.mkdir(exist_ok=False);(guard/"target").write_bytes(b"x");(guard/"alias").symlink_to(guard/"target")
refusal("symlink-input",lambda:C.clean(guard/"alias"),"ordinary absolute path")
saved=sys.argv[:]
try:
 sys.argv=["PREPARE_CAPACITY.py","--assets",str(ROOT),"--baseline-package",str(BASE),"--baseline-native-report",str(ROOT/"missing-native/REPORT.json"),"--output",str(guard)]
 refusal("existing-output",C.main,"fresh output")
 sys.argv[-1]=str(BASE/"never-created-capacity-output")
 refusal("output-within-active-package",C.main,"disjoint")
finally:sys.argv=saved
need(not(BASE/"never-created-capacity-output").exists(),"no write inside active package")
E.recheck(ctx);C.recheck()
r={"schema":"heptatorch.capacity-ci.private-controls-check.v2","status":"PASS_PURE_PRIVATE_SOURCE_AND_REFUSALS",
 "complete_source":fact,"source_members":len(source),"whole_controller_inverse_counts":[1,3,6],"negative_count":len(observed),"negative_results":observed,
 "all18_assets_fully_read":len(q["files"])==18,"active_PROFILE_unchanged":True,"baseline64_actual_readback_executed":False,
 "candidate_native_executed":False,"candidate_machine_executed":False,"qualification":None,
 "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
raw=enc(r)
with(ROOT/"PRIVATE_CONTROLS_ACTUAL.json").open("xb")as f:f.write(raw)
print(json.dumps({"status":r["status"],"negative_count":r["negative_count"],"report":pin(raw),"elapsed_seconds":r["elapsed_seconds"]},sort_keys=True))
