"""Restore the exact 934-function layout, cold-build and run the original native populations."""
import argparse,concurrent.futures,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","basis-source","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--evidence",type=Path);ap.add_argument("--parent-package",type=Path);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);basis=c.direct(a.basis_source);out=c.direct(a.output)
 idx=c.index(pkg,a.inputs_sha256);basepkg=repo/c.relative(idx["basis_namespace"]);bi=c.parse(c.read(basepkg/"INPUTS.json",idx["basis_index"])[0])
 for name,pin in bi["files"].items():c.read(basepkg/c.relative(name),pin)
 parentpkg=c.direct(a.parent_package)if a.parent_package else repo/c.relative(idx["parent_namespace"])
 pi=c.parse(c.read(parentpkg/"INPUTS.json",idx["parent_index"])[0])
 for name,pin in pi["files"].items():c.read(parentpkg/c.relative(name),pin)
 c.need(pi["source_outputs"]==idx["pre_layout_source_outputs"],"exact published root64 predecessor")
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key])
 c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents and basis not in out.parents,"fresh execution output")
 out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];phases=[]
 def phase(label,args,timeout=900):
  p=c.phase(out,label,python+args,timeout);phases.append(p);return p
 report={"schema":"heptatorch.capacity-layout.public.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
 try:
  phase("restore-original-regression-basis",[basepkg/"restore.py","--repository",repo,"--output",out/"original-basis","--inputs-sha256",idx["basis_index"]["sha256"]])
  phase("restore-root64-four-functions",[parentpkg/"restore.py","--basis-source",basis,"--output",out/"pre-layout","--inputs-sha256",idx["parent_index"]["sha256"]])
  phase("layout-forward60",[pkg/"layout/apply.py","--basis",out/"pre-layout","--output",out/"candidate","--inputs-sha256",idx["layout_index"]["sha256"]])
  phase("layout-reverse60",[pkg/"layout/apply.py","--basis",out/"candidate","--output",out/"restored-parent","--inputs-sha256",idx["layout_index"]["sha256"],"--reverse"])
  phase("cold42-and-link",[pkg/"cold.py","--repository",repo,"--root",out,"--compiler",a.compiler,"--linker",a.linker,"--inputs-sha256",a.inputs_sha256])
  cold_raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(cold_raw);native=out/"cold-qualification-v1/cold1"
  c.need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32257,"complete new native image")
  products={}
  for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(native/name,idx["products"][key])[1]
  products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"])[1]
  evidence=c.direct(a.evidence)if a.evidence else out/"evidence"
  if not a.evidence:
   evidence.mkdir()
   with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
    jobs=[pool.submit(phase,"restore-evidence-"+label,[repo/c.relative(dep["namespace"])/"restore_evidence.py","--output",evidence/label,"--inputs-sha256",dep["evidence_index"]["sha256"]],900)for label,dep in bi["dependencies"].items()]
    for job in jobs:job.result()
  rq={"basis_package":str(basepkg),"basis_source":str(out/"original-basis"),"evidence":str(evidence),"output":str(out/"regression"),"candidate":str(out/"candidate"),"cold_report":cold_pin["path"],"cold_pin":{k:cold_pin[k]for k in("bytes","sha256")},"common":bi["files"]["public_common.py"],"inputs":idx["basis_index"],"controller":c.read(pkg/"regression.py",idx["files"]["regression.py"])[0].decode()}
  rqp=c.put(out/"regression-request.json",c.encoded(rq));image=products["image"]
  populations=[("original16","independent/run.py",16),("selfmul16","independent/self_mul_controls.py",16),("seeds10","independent/seed_controls10.py",10),("leaf6","independent/tracked_seed6.py",6),("view6","view6/tracked_view6.py",6),("computed6","computed6/computed_seed6.py",6),("leafmul16","leafmul16/self_mul_controls.py",16)]
  jobs=[(label,[pkg/c.relative(program),"--client",out/"candidate/client","--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/label],300)for label,program,count in populations]
  jobs.append(("original192-and2130plus14",[basepkg/"invoke_json.py","--program",pkg/"regression.py","--program-sha256",idx["files"]["regression.py"]["sha256"],"--input",out/"regression-request.json","--input-sha256",rqp["sha256"]],2100))
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(phase,*job)for job in jobs]
   for future in futures:
    try:future.result()
    except BaseException as error:errors.append(str(error))
  c.need(not errors,"complete populations: "+"; ".join(errors))
  reports={};cases=0
  for label,program,count in populations:
   raw,pin=c.read(out/label/"report.json");value=c.parse(raw)
   c.need(value["status"]=="PASS"and value["cases"]==value["passed"]==count and value["failed"]==0 and value["complete_population"],"complete "+label)
   for row in value["results"]:c.need(row["lifetime"]["status"]=="PASS"and row["wire_replay"],"every lifetime and full wire replay "+label)
   c.need(value["image"]==idx["products"]["image"],"same exact image "+label)
   reports[label]={"pin":pin,"value":value};cases+=count
  c.need(cases==76,"complete 76 independent cases")
  c.need(reports["leaf6"]["value"]["reference"]==idx["files"]["independent/torch-reference.json"],"fixed actual Torch leaf observations")
  c.need(reports["view6"]["value"]["reference"]==idx["files"]["view6/torch-reference.json"],"fixed actual Torch view observations")
  c.need(reports["computed6"]["value"]["reference"]==idx["files"]["computed6/torch-reference.json"],"fixed actual Torch computed-seed observations")
  raw,rp=c.read(out/"regression/REPORT.json");rg=c.parse(raw)
  c.need(rg["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14","all original joint regression")
  for key in("image","runtime","manifest"):c.need({k:rg["products"][key][k]for k in("bytes","sha256")}==idx["products"][key],"all regression populations same products")
  reports["regression"]={"pin":rp,"value":rg};c.unchanged()
  report.update(status="PASS_ALL76_AND192_AND_ORIGINAL2130_PLUS14",functions=3963,units=42,external_calls=32257,call_headroom=511,independent_cases=76,independent_lifetime=76,independent_full_wire=76,original16_passed=16,original16_failed=0,selfmul16=16,seed_controls=10,tracked_leaf_controls=6,tracked_view_controls=6,computed_seed_controls=6,leaf_selfmul_controls=16,focused192=192,original_numerical=2130,original_protocol=14,original_numerical_fields=358756,reports=reports,products=products,cold=cold_pin,all_input_bytes_and_nine_fields_unchanged=True,original_comparators_and_numeric_expectations_unchanged=True,current_torch_executed=False,all17_gates_closed=False,default_runtime_promoted=False)
  rp=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"image":image}).decode(),end="",flush=True)
 except BaseException as error:
  report.update(status="FAIL_PUBLIC_CAPACITY_LAYOUT_REPRODUCTION",error_type=type(error).__name__,error=str(error))
  if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
  raise
if __name__=="__main__":main()
