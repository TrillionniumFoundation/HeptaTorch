#!/usr/bin/env python3
"""Reconstruct the combined client and execute the original200, assignment84 and training8."""
import argparse,hashlib,json,pathlib,sys,types
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("parent-client14","native","source-inputs-sha256","output"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P=pathlib.Path(__file__).absolute().parent;raw=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==a.source_inputs_sha256
I=json.loads(raw)
for n,e in I["files"].items():
 rel=pathlib.PurePosixPath(n);assert not rel.is_absolute()and".."not in rel.parts
 b=(P/n).read_bytes();assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"]
def module(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
module("common",P/"common.py")
from common import *
import concurrent.futures,copy,subprocess,time,traceback
read(P/"SOURCE_INPUTS.json",{"bytes":len(raw),"sha256":a.source_inputs_sha256})
for n,e in I["files"].items():read(P/n,e)
O=pathlib.Path(a.output).absolute();parent=pathlib.Path(a.parent_client14).absolute();native=pathlib.Path(a.native).absolute()
assert not O.exists()and all(O!=p and O not in p.parents and p not in O.parents for p in(P,parent,native.parent))
O.mkdir(parents=True);report={"status":"RUNNING","full_pytorch_rewrite_complete":False}
try:
 materializer=module("combined_materialize",P/"materialize.py");source=materializer.materialize(P,parent,O/"source",native)
 specs=json.loads(read(P/"CONTROLS.json"));original=read(P/"controls200/PLAN.json");plan=json.loads(original);old=copy.deepcopy(plan)
 plan["owner"]["path"]=str(P/"controls200/owner_observer.py");inverse=copy.deepcopy(plan);inverse["owner"]["path"]=old["owner"]["path"];assert enc(inverse)==original
 bound=put(O/"METHODS_PLAN.json",enc(plan));put(O/"METHODS_PLAN_DERIVATION.json",enc({"before":pin(original),"after":bound,"only_change":"owner.path","whole_plan_inverse":True,"all_original200_cases_tolerances_unchanged":True}))
 def pathpin(rel):return {"path":str(P/rel),**I["files"][rel]}
 common={"source":source}
 requests={
 "methods200":{**common,"output":str(O/"methods200"),"cases":200,"controls":{"plan":bound,"worker":pathpin("controls200/WORKER.py"),"reference":pathpin("controls200/REFERENCE.json")},"comparator":pathpin("controls200/compare.py"),"owner_dependencies":[pathpin("controls200/owner_observer.py"),pathpin("controls200/owner_client.py")]},
 "assign84":{**common,"output":str(O/"assign84"),"population":84,"controls_root":str(P/"controls84"),"controls":specs["assign84"],"reference":pathpin("controls84/REFERENCE.json")},
 "training8":{**common,"output":str(O/"training8"),"population":8,"controls_root":str(P/"controls8"),"controls":specs["training8"],"reference":pathpin("controls8/REFERENCE.json")}}
 def execute(name):
  request=requests[name];controller="observer_controller.py"if name=="methods200"else"assignment_controller.py"
  argv=["/usr/bin/python3","-I","-B","-S",str(P/controller)];start=time.monotonic()
  with(O/(name+".stdout")).open("xb")as out,(O/(name+".stderr")).open("xb")as err:r=subprocess.run(argv,input=enc(request),stdout=out,stderr=err,timeout=1000)
  proc={"argv":argv,"exit_code":r.returncode,"seconds":time.monotonic()-start,"stdin":pin(enc(request)),"stdout":pin(read(O/(name+".stdout"))),"stderr":pin(read(O/(name+".stderr"))),"stdout_EOF":True,"stderr_EOF":True}
  put(O/(name+".PROCESS.json"),enc(proc));return name,proc
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:processes=dict(pool.map(execute,requests))
 results={name:json.loads(read(O/name/"REPORT.json"))for name in requests}
 assert all(p["exit_code"]==0 for p in processes.values())
 assert results["methods200"]["passed"]==results["methods200"]["owner_and_fresh_replay"]==200
 assert results["assign84"]["assignment_passed"]==80 and results["assign84"]["ownership_probe_passed"]==4
 assert results["training8"]["assignment_passed"]==8 and results["training8"]["ownership_probe_passed"]==0
 assert results["methods200"]["maximum_absolute_difference"]==0
 restored=json.loads(read(pathlib.Path(source["path"]),source))
 for n,p in restored["after"].items():read(pathlib.Path(restored["client14"])/n,p)
 read(native,restored["native"]);stable()
 report.update(status="PASS_PUBLIC_COMBINED_CLIENT_200_ASSIGN80_OWNER4_TRAINING8",source=source,native=restored["native"],processes=processes,groups={n:{"report":{"path":str(O/n/"REPORT.json"),**pin(read(O/n/"REPORT.json"))},"passed":results[n]["passed"]}for n in requests},methods200_numerical_fields=results["methods200"]["numerical_fields"],methods200_maximum_absolute_difference=0,all_original_workers_comparators_cases_unchanged=True,complete_source14_reconstructed=True,native_recompiled=False,parent_hardsigmoid208_population_rerun_here=False,all_bound_inputs_unchanged=True)
except BaseException as e:report.update(status="FAIL_PUBLIC_COMBINED_CLIENT_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"groups":report.get("groups"),"error":report.get("error")},sort_keys=True));sys.exit(0 if report["status"]=="PASS_PUBLIC_COMBINED_CLIENT_200_ASSIGN80_OWNER4_TRAINING8"else 1)
