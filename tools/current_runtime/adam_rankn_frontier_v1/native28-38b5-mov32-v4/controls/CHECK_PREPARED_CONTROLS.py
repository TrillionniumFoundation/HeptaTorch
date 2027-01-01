#!/usr/bin/env python3
"""Read-only complete Python control and exact fallback inverse validation; no Torch or native."""
import argparse,ast,hashlib,json,resource,signal,time,os,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--controls",type=Path,required=True);ap.add_argument("--relation",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(status="FAIL",native_executed=False,Torch_executed=False,source_VM_executed=False,proof_kind="whole source control identities and fallback exact inverse",files=[])
 try:
  rr=a.relation.read_bytes();relation=json.loads(rr)
  roles={"ORIGINAL_NATIVE_HELPERS.py":"original_helper","ORIGINAL_PIPE_SUPERVISOR.py":"original_supervisor","CHECK_NATIVE_ADAM28.py":"new_worker","RUN_NATIVE_ADAM28_ONCE.py":"new_outer","PREPARE_NATIVE_ADAM28.py":"new_preparer"};bodies={}
  for name,key in roles.items():
   p=a.controls/name;b=p.read_bytes();need(pin(b)==relation[key],"exact complete Python control");ast.parse(b);compile(b,str(p),"exec",dont_inherit=True);bodies[name]=b;report["files"].append(dict(name=name,content=pin(b)))
  old=bodies["ORIGINAL_NATIVE_HELPERS.py"].decode();new=bodies["CHECK_NATIVE_ADAM28.py"].decode()
  def function(src,name):
   t=ast.parse(src);n=next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==name);return ast.get_source_segment(src,n)+"\n"
  before=function(old,"exact_original_rankn_fallback");after=function(new,"exact_original_f32_rankn_fallback")
  need(before==relation["fallback"]["before"]and after==relation["fallback"]["after"],"whole original and new source-owned fallback")
  made=before
  for edit in relation["fallback"]["edits"]:need(made.count(edit["before"])==1,"unique full source edit");made=made.replace(edit["before"],edit["after"])
  need(made==after,"all fallback guards except exact dtype/name changes preserved")
  for edit in reversed(relation["fallback"]["edits"]):need(made.count(edit["after"])==1,"unique inverse source edit");made=made.replace(edit["after"],edit["before"])
  need(made==before,"whole fallback inverse")
  for version in relation["explicit_rebinding"]["whole_before_after"]:
   need(pin(version["before"].encode())==version["before_pin"] and pin(version["after"].encode())==version["after_pin"],"complete old/new control pins")
   need(bodies[version["file"]].decode()==version["after"],"actual successor control")
   generated=version["before"]
   for edit in version["edits"]:
    need(generated.count(edit["before"])==1,"unique native binding forward");generated=generated.replace(edit["before"],edit["after"])
   need(generated==version["after"],"complete native binding forward")
   for edit in reversed(version["edits"]):
    need(generated.count(edit["after"])==1,"unique native binding inverse");generated=generated.replace(edit["after"],edit["before"])
   need(generated==version["before"],"complete native binding inverse")
  outer=bodies["RUN_NATIVE_ADAM28_ONCE.py"].decode()
  need("S.supervise(argv,a.directory,outer_seconds=150,CPU_seconds=90)"in outer,"same exact original bounded supervisor entry")
  need("finish_ok=True;row[\"status\"]"in new and new.index("row[\"terminal\"]=P.ensure_session_gone")<new.index("finish_ok=True;row[\"status\"]"),"finish only after native EOF/trace/identity check")
  for name,b in bodies.items():need((a.controls/name).read_bytes()==b,"complete control final readback")
  need(a.relation.read_bytes()==rr,"source relation unchanged")
  report.update(status="PASS_COMPLETE_NATIVE28_CONTROLS_SOURCE_ONLY",relation=pin(rr),fallback_before=pin(before.encode()),fallback_after=pin(after.encode()),all5_AST=True,all4_fallback_edits_inverse=True,original_helpers_unchanged=True,original_supervise_unchanged=True,damaged_Owner_tests=False,malformed_wire_tests=False)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>10 or report["wall_seconds"]>15):report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 raw=enc(report);(a.output/"REPORT.json").write_bytes(raw);print(json.dumps(report),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
