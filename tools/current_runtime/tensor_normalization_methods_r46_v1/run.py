#!/usr/bin/env python3
"""Reproduce the two Tensor normalization methods with the unchanged fixed200 controls."""
import argparse,hashlib,json,pathlib,sys,types
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("client14","native","torch-python","source-inputs-sha256","output"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P=pathlib.Path(__file__).absolute().parent;raw=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==a.source_inputs_sha256
I=json.loads(raw)
for n,e in I["files"].items():
 p=pathlib.PurePosixPath(n);assert not p.is_absolute()and".."not in p.parts
 b=(P/n).read_bytes();assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"]
def loadmod(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
loadmod("common",P/"common.py")
from common import *
import concurrent.futures,copy,subprocess,time,traceback
read(P/"SOURCE_INPUTS.json",{"bytes":len(raw),"sha256":a.source_inputs_sha256})
for n,e in I["files"].items():read(P/n,e)
source=pathlib.Path(a.client14).absolute();native=pathlib.Path(a.native).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=p and O not in p.parents and p not in O.parents for p in(P,source,native.parent));O.mkdir(parents=True)
report={"status":"RUNNING","full_pytorch_rewrite_complete":False}
try:
 proof=json.loads(read(P/"SOURCE_PROOF.json"));image=proof["native_unchanged"];read(native,image);read(pathlib.Path(a.torch_python).resolve(strict=True))
 M=loadmod("method_materialize",P/"materialize.py");mat=M.materialize(P,source,O/"client14");put(O/"MATERIALIZATION.json",enc(mat))
 oldplan=read(P/"PLAN.json");plan=json.loads(oldplan);original=copy.deepcopy(plan);plan["owner"]["path"]=str(P/"owner_observer.py");read(P/"owner_observer.py",plan["owner"])
 inverse=copy.deepcopy(plan);inverse["owner"]["path"]=original["owner"]["path"];assert enc(inverse)==oldplan
 assert len(plan["cases"])==200 and plan["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 pp=O/"PLAN.json";put(pp,enc(plan));put(O/"PLAN_DERIVATION.json",enc({"before":pin(oldplan),"after":pin(read(pp)),"only_change":"owner.path","whole_plan_inverse":True,"all200_cases_and_tolerances_unchanged":True}))
 env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);env["OMP_NUM_THREADS"]="1";env["MKL_NUM_THREADS"]="1"
 def execute(backend):
  python=a.torch_python if backend=="torch"else"/usr/bin/python3";flags=["-I","-B"]if backend=="torch"else["-I","-B","-S"]
  argv=[python,*flags,str(P/"WORKER.py"),"--backend",backend,"--plan",str(pp),"--output",str(O/backend),"--client",str(O/"client14"),"--native",str(native),"--expected",image["sha256"]];start=time.monotonic()
  with(O/(backend+".stdout")).open("xb")as out,(O/(backend+".stderr")).open("xb")as err:r=subprocess.run(argv,stdout=out,stderr=err,env=env,timeout=600)
  process={"argv":argv,"exit_code":r.returncode,"seconds":time.monotonic()-start,"stdout":pin(read(O/(backend+".stdout"))),"stderr":pin(read(O/(backend+".stderr"))),"stdout_EOF":True,"stderr_EOF":True}
  put(O/(backend+".PROCESS.json"),enc(process));return backend,process
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:processes=dict(pool.map(execute,("torch","native")))
 assert all(p["exit_code"]==0 and p["stderr"]["bytes"]==0 for p in processes.values())
 A=json.loads(read(O/"torch/REPORT.json"));B=json.loads(read(O/"native/REPORT.json"));F=json.loads(read(P/"REFERENCE.json"))
 ids=[c["id"]for c in plan["cases"]];assert all([r["id"]for r in x["cases"]]==ids and x["observed"]==200 for x in(A,B,F))
 C=loadmod("method_comparison",P/"compare.py");C.P=plan;rows=[]
 for frozen,expected,actual in zip(F["cases"],A["cases"],B["cases"]):
  fd,fm,fc=C.compare(frozen["observation"],expected["observation"]);ds,maximum,count=C.compare(expected["observation"],actual["observation"])
  complete=actual["status"]=="PASS_OBSERVATION"and actual.get("audit")is True and actual.get("owner",{}).get("only_descriptor_pages_remain")is True and actual.get("replay",{}).get("all_wire_bytes_equal")is True
  rows.append({"id":actual["id"],"passed":not ds and not fd and complete,"differences":ds,"reference_differences":fd,"reference_maximum_difference":fm,"owner_and_fresh_replay":complete,"numerical_fields":count,"maximum_absolute_difference":maximum})
 comparison={"cases":200,"passed":sum(r["passed"]for r in rows),"rows":rows,"plan":pin(read(pp)),"frozen_reference":pin(read(P/"REFERENCE.json")),"fresh_reference":pin(read(O/"torch/REPORT.json")),"actual":pin(read(O/"native/REPORT.json"))}
 cp=put(O/"COMPARISON.json",enc(comparison));assert comparison["passed"]==200
 for n,e in proof["after"].items():read(O/"client14"/n,e)
 stable();report.update(status="PASS_PUBLIC_FIXED200",passed=200,cases=200,owner_and_fresh_replay=200,numerical_fields=sum(r["numerical_fields"]for r in rows),maximum_absolute_difference=max(r["maximum_absolute_difference"]for r in rows),fresh_reference_maximum_difference=max(r["reference_maximum_difference"]for r in rows),processes=processes,comparison=cp,source_proof=pin(read(P/"SOURCE_PROOF.json")),native=pin(read(native)),materialization=pin(read(O/"MATERIALIZATION.json")),worker_byte_identical=True,all200_cases_and_comparison_unchanged=True,native_imported_oracle_modules=B["native_imported_oracle_modules"],all_bound_inputs_unchanged=True,native_recompiled=False)
except BaseException as e:report.update(status="FAIL_PUBLIC_FIXED200_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"passed":report.get("passed"),"error":report.get("error")},sort_keys=True));sys.exit(0 if report["status"]=="PASS_PUBLIC_FIXED200"else 1)
