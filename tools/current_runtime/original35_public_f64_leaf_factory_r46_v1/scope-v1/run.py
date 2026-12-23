#!/usr/bin/env python3
"""Execute both original192 scope requests and replay every retained byte."""
import ast, hashlib, importlib.util, json, os, stat, struct, sys, traceback, types
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
C=Path("/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/execution-prepared-resume4-v44-f846-complete-control-order/candidate")
P=Path(__file__).resolve().parent
D=R/"build/original35-public192-scope-r46-v1/actual-scope-v1"
D.mkdir(parents=True,exist_ok=False)
sys.path[:0]=[str(C/"tests/public_f64_logical"),str(C/"tests")]
import common
import native as logical_native
from f64_view import native as view_native, evidence
from f64_view.legacy_binding import StrictInputs
from f64_view.legacy_successors import Successor
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(v,label):
 if not v: raise AssertionError(label)
def physical(p):
 s=p.stat()
 return {n:str(getattr(s,n)) for n in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
class Inputs(common.Inputs):
 def __init__(self):super().__init__();self.physical={}
 def bind(self,path,expected=None):
  p=Path(path).absolute();before=physical(p);raw=super().bind(p,expected);after=physical(p)
  require(before==after,"all nine physical input fields stable while reading")
  key=str(p);require(key not in self.physical or self.physical[key]==after,"all nine physical fields stable across reads: "+key)
  self.physical[key]=after
  return raw
def module(path,name,inputs,package=None):
 raw=inputs.bind(path);m=types.ModuleType(name);m.__file__=str(path);m.__package__=package
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
inputs=Inputs()
report={"schema":"heptatorch.original192.explicit-leaf-scope.r46.v1","status":"RUNNING","original_scope_requests":2,"full_original192_qualified":False,"full_original35_qualified":False,"Torch_executed_by_this_run":False,"native_attempted":False}
code=0
try:
 for folder in ("f64_view","numeric_predicates","half_logical","public_f64_logical"):
  for p in sorted((C/"tests"/folder).glob("*.py")): inputs.bind(p)
 for p in sorted(P.iterdir()):
  if p.is_file(): inputs.bind(p)
 for p in sorted(P.parent.iterdir()):
  if p.is_file(): inputs.bind(p)
 profile_path=R/"tools/current_runtime/original35_current_profile_r46_v1/qualification.py"
 profile=module(profile_path,"original192_actual4066_profile",inputs)
 b1=R/"build/native-leaf-view-selection-copy-sgd-r46-v1"
 b2=R/"build/native-leaf-view-selection-copy-sgd-r46-v1-independent2"
 built=profile.admit_build(b1,inputs.bind,"6337d3b6e252a8c8d8401710dbdaca0113db111b691f51ca6971f6c30f1a96e1")
 second=profile.admit_build(b2,inputs.bind,"f2334df11613adbba3730fd68abcb1c198280e65b5c4a4e64158361828e7e73e")
 require(built["source_sha256"]=="0e6e4414c307772fdc4245bde602c507e5556e7efdf247eb1c1e8248dfecb1ba" and built["native_sha256"]=="42545a2a7414310e9f7a2580c1999513c5864b76c9842a6ab97caf4ac61aaec5","exact admitted4066 source and image")
 require(built["functions"]==second["functions"]==4066 and len(built["units"])==len(second["units"])==43,"complete4066/43 two-cold profiles")
 for u in built["units"]:
  name=u["name"];require(inputs.bind(b1/(name+".o"))==inputs.bind(b2/(name+".o")),"all43 actual object bytes equal")
 for name in ("link.request.bin","heptatorch"):
  require(inputs.bind(b1/name)==inputs.bind(b2/name),"actual cold product bytes equal: "+name)
 report.update(source_sha256=built["source_sha256"],native_sha256=built["native_sha256"],two_actual_cold_builds_rechecked=True,all43_object_bytes_equal=True)
 view_root=Path("/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/f64-original1124-final44-resume4-v1/actual/native/reference")
 view_execution=view_root.with_name("reference-execution")
 reference=evidence.read_reference(view_root,view_execution,StrictInputs(inputs))
 successor=Successor(reference,built,inputs,C/"tests/f64_view/legacy_successors.py")
 leaf_path=R/"build/original35-public192-scope-r46-v1/torch-leaf-v1/reference.json"
 leaf_raw=inputs.bind(leaf_path,"bfc9331bac20e639146f9301471d0ce82d61c6788bcf4a8bd2b7f1607c101639")
 leaf=json.loads(leaf_raw)
 require(leaf["schema"]=="heptatorch.original192.f64-leaf-factory.actual-torch.v1" and leaf["status"]=="OBSERVED" and leaf["Torch_executed"] is True and leaf["native_executed"] is False,"independent actual single signed-zero reference")
 authority=json.loads(inputs.bind(P/"TORCH_AUTHORITY.json"))
 state=authority["status"]
 require(state["job_id"]=="1a2a3e8b6c7-d253-1482e" and state["exit_code"]==0 and state["state"]=="succeeded" and state["output_complete"] is True and state["output_durable"] is True and state["terminal_publication_confirmed"] is True,"actual reference H authority complete")
 require(authority["request"]["executable"]==leaf["oracle"]["python"] and authority["start"]["job"]["id"]==state["job_id"],"actual reference executable/request binding")
 for p,v in leaf["inputs"].items():
  raw=inputs.bind(p,v["sha256"]);require(len(raw)==v["bytes"],"complete actual leaf reference input")
 require(leaf["inputs_after"]==leaf["inputs"] and leaf["all_inputs_unchanged"] is True,"all actual leaf reference inputs retained")
 require(leaf["oracle"]["version"]=="2.15.0+cpu" and leaf["oracle"]["git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","observed reference wheel identity")
 successor.leaf_factory_reference=leaf
 successor.leaf_factory_reference_sha256=sha(leaf_raw)
 current=module(P/"after.py","f64_view.original192_leaf_scope_r46_v1",inputs,"f64_view")
 derivation=json.loads(inputs.bind(P/"DERIVATION.json"))
 original=inputs.bind(C/"tests/f64_view/legacy_successors.py",derivation["before"]["sha256"])
 restored=inputs.bind(P/"after.py",derivation["after"]["sha256"]).decode()
 for h in reversed(derivation["hunks"]):
  require(restored.count(h["after"])==1,"one exact inverse source hunk")
  restored=restored.replace(h["after"],h["before"],1)
 require(restored.encode()==original,"complete original module restored")
 args=types.SimpleNamespace(binary=b1/"heptatorch")
 wire=logical_native.load_wire(C)
 report["native_attempted"]=True
 actual=current.scope_controls(args,wire,D/"scope-controls",logical_native,successor)
 require(actual["controls"]==2 and actual["retained_refusals"]==0 and actual["leaf_factory_successors"]==actual["view_successors"]==1,"both original scope positions")
 replay=current.replay_scope(args,wire,D/"scope-controls",logical_native,successor,inputs,actual)
 observed=json.loads(inputs.bind(D/"scope-controls/observations.json"))
 require(len(observed["journal"])==2 and [r["label"] for r in observed["journal"]]==["requires-grad-public-f64-create","public-f64-as-strided"] and all(r["status"]==0 for r in observed["journal"]),"complete original two-request journal")
 for mod in list(sys.modules.values()):
  file=getattr(mod,"__file__",None)
  if file:
   p=Path(file)
   if p.suffix==".py" and p.is_relative_to(C):inputs.bind(p)
 report.update(status="PASS_EXACT_TWO_SCOPE_REQUESTS_WITH_FULL_OWNER_WIRE_REPLAY",actual=actual,replay=replay,checks=actual["checks"],frames=actual["frames"],strict_original188_reference_qualified=reference["strict_reference_qualified"],new_leaf_reference_verification_scope=leaf["oracle"]["verification_scope"],new_leaf_full_installation_census_reexecuted=False,source_derivation=derivation)
except BaseException as e:
 code=1
 report.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
finally:
 errors=inputs.recheck()
 report.update(inputs=inputs.records,input_physical_nine_fields=inputs.physical,all_inputs_unchanged=not errors,input_recheck_errors=errors)
 if errors:code=1;report["status"]="FAIL"
 (D/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report.get(k) for k in ("status","checks","frames","error")}),flush=True)
sys.exit(code)
