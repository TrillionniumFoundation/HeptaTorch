"""Reproduce the saved-error compatibility source chain and all native regressions."""
import argparse,concurrent.futures,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def small(pin):return{key:pin[key]for key in("bytes","sha256")}
def read_package(path,pin):
 value=c.parse(c.read(path/"INPUTS.json",pin)[0])
 for name,record in value["files"].items():c.read(path/c.relative(name),record)
 return value
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","basis-source","output","compiler","linker"):
  ap.add_argument("--"+name,type=Path,required=True)
 for name in("evidence","parent-package","capacity-package"):ap.add_argument("--"+name,type=Path)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository)
 basis=c.direct(a.basis_source);out=c.direct(a.output);idx=c.index(pkg,a.inputs_sha256)
 basepkg=repo/c.relative(idx["basis_namespace"]);bi=read_package(basepkg,idx["basis_index"])
 parentpkg=c.direct(a.parent_package)if a.parent_package else repo/c.relative(idx["parent_namespace"])
 pi=read_package(parentpkg,idx["parent_index"])
 capacitypkg=c.direct(a.capacity_package)if a.capacity_package else repo/c.relative(idx["capacity_namespace"])
 ci=read_package(capacitypkg,idx["capacity_index"])
 c.need(pi["source_outputs"]==idx["pre_layout_source_outputs"],"exact published root64 predecessor")
 c.need(ci["source_outputs"]==idx["capacity_source_outputs"]
  and ci["layout_index"]==idx["layout_index"]and ci["parent_index"]==idx["parent_index"],
  "exact published capacity predecessor")
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key])
 controls=c.parse(c.read(pkg/"CONTROLS.json",idx["files"]["CONTROLS.json"])[0])
 c.need(controls==idx["control_plan"]and controls["total_native_cases"]==108
  and controls["current76_cases"]==76 and controls["actual_reference_cases"]==16
  and controls["transaction_cases"]==16,"complete fixed control population")
 c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents and basis not in out.parents,
        "fresh execution output")
 out.mkdir(mode=0o700);python=[sys.executable,"-I","-S","-B"];phases=[]
 def phase(label,args,timeout=900):
  result=c.phase(out,label,python+args,timeout);phases.append(result);return result
 report={"schema":"heptatorch.saved-error-compat.public.r40.v1","status":"RUNNING",
         "phases":phases,"full_pytorch_rewrite_complete":False}
 try:
  phase("restore-original-regression-basis",[basepkg/"restore.py","--repository",repo,
   "--output",out/"original-basis","--inputs-sha256",idx["basis_index"]["sha256"]])
  phase("restore-root64-four-functions",[parentpkg/"restore.py","--basis-source",basis,
   "--output",out/"pre-layout","--inputs-sha256",idx["parent_index"]["sha256"]])
  phase("capacity-forward60",[capacitypkg/"layout/apply.py","--basis",out/"pre-layout",
   "--output",out/"capacity","--inputs-sha256",idx["layout_index"]["sha256"]])
  phase("capacity-reverse60",[capacitypkg/"layout/apply.py","--basis",out/"capacity",
   "--output",out/"restored-pre-layout","--inputs-sha256",idx["layout_index"]["sha256"],"--reverse"])
  phase("compatibility-forward60",[pkg/"apply.py","--basis",out/"capacity","--output",out/"candidate",
   "--inputs-sha256",idx["compat_index"]["sha256"]])
  phase("compatibility-reverse60",[pkg/"apply.py","--basis",out/"candidate","--output",out/"restored-capacity",
   "--inputs-sha256",idx["compat_index"]["sha256"],"--reverse"])
  phase("cold42-and-link",[pkg/"cold.py","--repository",repo,"--root",out,
   "--compiler",a.compiler,"--linker",a.linker,"--inputs-sha256",a.inputs_sha256])
  raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(raw)
  native=out/"cold-qualification-v1/cold1"
  c.need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32276,
         "complete exact cumulative native image")
  products={}
  for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
   products[key]=c.read(native/name,idx["products"][key])[1]
  products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"])[1]
  evidence=c.direct(a.evidence)if a.evidence else out/"evidence"
  if not a.evidence:
   evidence.mkdir()
   with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
    jobs=[pool.submit(phase,"restore-evidence-"+label,
     [repo/c.relative(dep["namespace"])/"restore_evidence.py","--output",evidence/label,
      "--inputs-sha256",dep["evidence_index"]["sha256"]],900)for label,dep in bi["dependencies"].items()]
    for job in jobs:job.result()
  front_index=c.put(out/"FRONTEND_ENVELOPE.json",c.encoded({
   "schema":"heptatorch.saved-error-compat.selected-frontend.r40.v1","modules":idx["modules"]}))
  derivation=c.read(pkg/"CLIENT_DERIVATION.json",idx["files"]["CLIENT_DERIVATION.json"])[1]
  rq={"basis_package":str(basepkg),"basis_source":str(out/"original-basis"),
   "evidence":str(evidence),"output":str(out/"regression"),"candidate":str(out/"candidate"),
   "cold_report":cold_pin["path"],"cold_pin":small(cold_pin),"common":bi["files"]["public_common.py"],
   "inputs":idx["basis_index"],"frontend":{"client":str(out/"candidate/client/heptatorch"),
   "client_index":front_index,"modules":idx["modules"]},"client_derivation":derivation,
   "controller":c.read(pkg/"regression.py",idx["files"]["regression.py"])[0].decode()}
  request=c.put(out/"regression-request.json",c.encoded(rq));image=products["image"];jobs=[]
  for label,control in controls["phases"].items():
   args=[pkg/c.relative(control["driver"]),"--client",out/"candidate/client",
         "--binary",native/"heptatorch","--expected-image-sha256",image["sha256"],"--output",out/label]
   if "reference"in control:args+=["--reference",pkg/c.relative(control["reference"])]
   jobs.append((label,args,600))
  jobs.append(("original192-and2130plus14",[basepkg/"invoke_json.py","--program",pkg/"regression.py",
   "--program-sha256",idx["files"]["regression.py"]["sha256"],"--input",out/"regression-request.json",
   "--input-sha256",request["sha256"]],2100))
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(phase,*job)for job in jobs]
   for future in futures:
    try:future.result()
    except BaseException as error:errors.append(str(error))
  c.need(not errors,"complete native populations: "+"; ".join(errors))
  reports={};original_cases=0;extra_cases=0
  for label,control in controls["phases"].items():
   raw,record=c.read(out/label/"report.json");value=c.parse(raw);count=control["cases"]
   c.need(value["status"]=="PASS"and value["cases"]==value["passed"]==count and value["failed"]==0
    and value["complete_population"],"complete population "+label)
   c.need(value["image"]==idx["products"]["image"],"all controls use the identical native image")
   for row in value["results"]:
    c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"],
           "every numerical result, lifetime and complete wire replay "+label)
   if "reference"in control:
    c.need(value["actual_torch_reference"]==idx["files"][control["reference"]]
     and value["observed_error_attempts"]==control["error_attempts"]
     and value["complete84_descriptors_and_all8_tables_observed"]
     and value["complete_owner_bytes_replayed"],"complete physical error observations "+label)
    extra_cases+=count
   else:original_cases+=count
   reports[label]={"pin":record,"value":value}
  c.need(original_cases==76 and extra_cases==32,"all76 plus reference16 and transaction16")
  for label,path in idx["reference_bindings"].items():
   c.need(reports[label]["value"]["reference"]==idx["files"][path],"unchanged fixed actual reference "+label)
  raw,record=c.read(out/"regression/REPORT.json");regression=c.parse(raw)
  c.need(regression["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14"
   and regression["changed_frontend_modules"]==["_tensor.py"]
   and regression["all_other_12_frontend_modules_unchanged"]
   and regression["all_numerical_protocol_observers_and_expectations_unchanged"],
   "all original regression and exact selected frontend")
  for key in("image","runtime","manifest"):
   c.need(small(regression["products"][key])==idx["products"][key],"original regression same products")
  reports["regression"]={"pin":record,"value":regression};c.unchanged()
  report.update(status="PASS_ALL108_AND192_AND_ORIGINAL2130_PLUS14",functions=3963,units=42,
   external_calls=32276,call_headroom=492,independent_cases=76,independent_lifetime=76,
   independent_full_wire=76,actual_reference_cases=16,actual_error_attempts=40,
   transaction_cases=16,transaction_error_attempts=16,focused192=192,original_numerical=2130,
   original_protocol=14,original_numerical_fields=358756,reports=reports,products=products,cold=cold_pin,
   source_forward_and_reverse60=True,capacity_whole_function_migrations_retained=934,
   native_changed_functions=["partial_command","dtype_original_object_command"],
   changed_client_modules=["_tensor.py"],all_input_bytes_and_nine_fields_unchanged=True,
   original_numerical_and_protocol_expectations_unchanged=True,
   leaf16_terminal_error_observations_explicitly_corrected=True,
   current_torch_executed=False,all17_gates_closed=False,default_runtime_promoted=False)
  receipt=c.put(out/"report.json",c.encoded(report))
  print(c.encoded({"status":report["status"],"report":receipt,"image":image}).decode(),end="",flush=True)
 except BaseException as error:
  report.update(status="FAIL_PUBLIC_SAVED_ERROR_REPRODUCTION",error_type=type(error).__name__,error=str(error))
  if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
  raise
if __name__=="__main__":main()
