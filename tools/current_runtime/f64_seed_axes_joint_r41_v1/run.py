#!/usr/bin/env python3
"""Reproduce the physical high-axis seed increment, cold43 and frozen14+108 controls."""
import argparse,concurrent.futures,copy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def small(value):return {key:value[key]for key in("bytes","sha256")}
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("repository","basis-source","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);basis=c.direct(a.basis_source)
 raw,index_pin=c.read(pkg/"INPUTS.json");c.need(c.sha(raw)==a.inputs_sha256,"fixed public input index");idx=c.parse(raw)
 c.need(idx["schema"]=="heptatorch.seed-axes.inputs.r41.v1","seed reproduction schema")
 for name,record in idx["files"].items():c.read(pkg/c.relative(name),record)
 parentpkg=repo/c.relative(idx["parent_namespace"]);parent=c.parse(c.read(parentpkg/"INPUTS.json",idx["parent_index"])[0])
 c.need(parent["source_outputs"]==idx["before_files"]and parent["modules"]==idx["modules"],"full published parent source and client")
 for name,record in parent["files"].items():c.read(parentpkg/c.relative(name),record)
 for name,record in idx["highaxis14_files"].items():c.read(repo/c.relative(name),record)
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key])
 c.need(not out.exists()and out.parent.is_dir()and basis not in out.parents and pkg not in out.parents,"fresh public output")
 out.mkdir(mode=0o700);py=[sys.executable,"-I","-S","-B"];phases=[]
 def phase(label,args,timeout=900):
  value=c.phase(out,label,py+args,timeout);phases.append(value);return value
 report={"schema":"heptatorch.seed-axes.public.r41.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
 try:
  phase("seed-forward60",[pkg/"apply.py","--basis",basis,"--output",out/"candidate","--inputs-sha256",a.inputs_sha256])
  phase("seed-reverse60",[pkg/"apply.py","--basis",out/"candidate","--output",out/"restored-basis","--inputs-sha256",a.inputs_sha256,"--reverse"])
  source=out/"candidate";proofs={}
  for label,directory,files,direction in(("forward",source,idx["after_files"],"forward"),("reverse",out/"restored-basis",idx["before_files"],"reverse")):
   raw,pin=c.read(directory/"apply-report.json");value=c.parse(raw)
   c.need(value["status"]=="PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM"and value["direction"]==direction and value["source_files"]==60
    and value["all60_whole_byte_inverse"]and value["paired13_frontend_modules_unchanged"],"complete actual source forward/reverse")
   c.need(set(value["output_files"])==set(files),"all60 output membership")
   for name,expected in files.items():c.need(c.read(directory/c.relative(name),expected)[1]==value["output_files"][name],"exact complete transformed file")
   proofs[label]=pin
  builder=c.module(source/"tools/current_runtime/build.py",idx["after_files"]["tools/current_runtime/build.py"],"seed_public_builder")
  manifest=c.parse(c.read(source/"tools/current_runtime/source/manifest.json",idx["products"]["manifest"])[0])
  def bind(path,digest):
   value,_=c.read(path);c.need(c.sha(value)==digest,"complete manifest source binding");return value
  runtime,units,summary=builder.check_sources(manifest,source/"tools/current_runtime/source",bind)
  calls=sum(sum(name.decode()in parsed["imports"]for name in builder.CALL.findall(body))for _,body,parsed in units)
  c.need(summary==idx["source_check"]and len(units)==42 and calls==32300 and builder.LIMITS==idx["limits"],"all source constraints and actual call census")
  qual=out/"source-qualification-v1";qual.mkdir()
  c.unchanged()
  src={"schema":"heptatorch.seed-axes.source-qualified.r41.v1","status":"PASS","source_only":True,"native_executed":False,
   "runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":summary,
   "external_calls":{"parent":32276,"union":32300,"delta":24,"headroom":468},"limits":idx["limits"],"wholebody_inverse":True,
   "source_forward_and_reverse":proofs,"accepted_inputs":[{"path":name,"bytes":record["bytes"],"sha256":record["sha256"],
   "identity":[record["physical"][key]for key in c.FIELDS]}for name,record in sorted(c.WATCH.items())]}
  sp=c.put(qual/"report.json",c.encoded(src));d=c.parse(c.read(pkg/"cold-request-template.json",idx["files"]["cold-request-template.json"])[0]);original=copy.deepcopy(d)
  c.need(d["runtime"]["functions"]==3966 and d["source_external_calls"]==32300 and d["limits"]==idx["limits"],"unchanged original actual cold request population")
  d.update(root=str(out),recovery=str(repo/c.relative(idx["recovery_namespace"])),compiler=str(a.compiler),linker=str(a.linker),source_report=sp,driver_files={})
  for name in("run.py","cold-plan.py","cold-request-template.json","invoke_json.py"):
   _,record=c.read(pkg/name,idx["files"][name]);d["driver_files"][record["path"]]={key:record[key]for key in("bytes","sha256","physical")}
  reverse=copy.deepcopy(d)
  for key in("root","recovery","compiler","linker","source_report","driver_files"):reverse[key]=original[key]
  c.need(reverse==original,"complete cold request inverse except explicit execution bindings")
  qp=c.put(qual/"cold-request.json",c.encoded(d));c.put(qual/"cold-binding-inverse.json",c.encoded({"original":original,"actual":d,"whole_inverse":True}))
  phase("actual42-compile-and-link",[pkg/"invoke_json.py","--program",pkg/"cold-plan.py","--program-sha256",idx["files"]["cold-plan.py"]["sha256"],"--input",qual/"cold-request.json","--input-sha256",qp["sha256"]],900)
  raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(raw);native=out/"cold-qualification-v1/cold1"
  c.need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32300 and cold["native_compiler_and_linker_processes"]==43
   and cold["identical_whole_products"]==46 and cold["objects_reused"]is False,"actual full original cold43 and ELF census")
  products={}
  for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(native/name,idx["products"][key])[1]
  products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"])[1]
  for name,pin in idx["objects"].items():c.read(native/c.relative(name),pin)
  c.need(len(idx["objects"])==42,"every compiled object exact")
  controls=c.parse(c.read(parentpkg/"CONTROLS.json",parent["files"]["CONTROLS.json"])[0])
  c.need(controls==parent["control_plan"]and controls["total_native_cases"]==108,"all original frozen parent108 controls")
  high=repo/c.relative(idx["highaxis_namespace"]);jobs=[("highaxis14",[high/"run.py","--repository",repo,"--client",source/"client",
   "--binary",native/"heptatorch","--expected-image-sha256",idx["products"]["image"]["sha256"],"--output",out/"highaxis14"],900)]
  for label,control in controls["phases"].items():
   args=[parentpkg/c.relative(control["driver"]),"--client",source/"client","--binary",native/"heptatorch",
    "--expected-image-sha256",idx["products"]["image"]["sha256"],"--output",out/label]
   if "reference"in control:args+=["--reference",parentpkg/c.relative(control["reference"])]
   jobs.append((label,args,600))
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(phase,*job)for job in jobs]
   for future in futures:
    try:future.result()
    except BaseException as error:errors.append(str(error))
  c.need(not errors,"all frozen native phases: "+"; ".join(errors));reports={}
  raw,hp=c.read(out/"highaxis14/report.json");high_report=c.parse(raw)
  c.need(high_report["status"]=="PASS"and high_report["cases"]==high_report["passed"]==high_report["lifetime_passed"]==high_report["wire_replay_passed"]==14
   and high_report["failed"]==0 and high_report["complete_actual_torch_population"]and not high_report["diagnostic_image"],"all exact original14 numerical/lifetime/wire gates")
  c.need(high_report["image"]==idx["products"]["image"]and high_report["client"]==idx["modules"],"same actual native and complete client")
  c.need(high_report["reference"]==idx["highaxis_reference"]and high_report["controller"]==idx["highaxis14_files"][idx["highaxis_namespace"]+"/run.py"],"unchanged original14 reference and observer")
  for row in high_report["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"]and row["failed_comparisons"]==[],"all original14 per-case predicates")
  reports["highaxis14"]={"pin":hp,"value":high_report};original_cases=extra_cases=0
  for label,control in controls["phases"].items():
   raw,record=c.read(out/label/"report.json");value=c.parse(raw);count=control["cases"]
   c.need(value["status"]=="PASS"and value["cases"]==value["passed"]==count and value["failed"]==0 and value["complete_population"],"complete original population "+label)
   c.need(value["image"]==idx["products"]["image"],"same actual native image for "+label)
   for row in value["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"],"all original numeric/lifetime/wire predicates "+label)
   if "reference"in control:
    c.need(value["actual_torch_reference"]==parent["files"][control["reference"]]and value["observed_error_attempts"]==control["error_attempts"]
     and value["complete84_descriptors_and_all8_tables_observed"]and value["complete_owner_bytes_replayed"],"all original error84/table8 raw observations "+label);extra_cases+=count
   else:original_cases+=count
   reports[label]={"pin":record,"value":value}
  c.need(original_cases==76 and extra_cases==32,"complete unchanged parent108 population")
  for label,path in parent["reference_bindings"].items():c.need(reports[label]["value"]["reference"]==parent["files"][path],"same fixed reference "+label)
  regression=c.parse(c.read(pkg/"recorded/regression192-2130-report.json",idx["files"]["recorded/regression192-2130-report.json"])[0])
  c.need(regression["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14"and regression["all_numerical_protocol_observers_and_expectations_unchanged"],"complete separately recorded prior same-image regression")
  for key in("image","runtime","manifest"):c.need(small(regression["products"][key])==idx["products"][key],"prior regression same exact products")
  c.unchanged()
  report.update(status="PASS_PUBLIC_SEED14_AND_PARENT108_AND_COLD43",source_forward_and_reverse60=True,all42_objects_and_image_exact=True,
   functions=3966,units=42,external_calls=32300,call_headroom=468,highaxis_cases=14,parent_control_cases=108,actual_native_cases=122,
   complete_122_lifetime_and_wire=True,actual_error_attempts=40,transaction_error_attempts=16,
   public_cold_native_processes=43,changed_native_functions=["stridedlayout60021_reduce"],added_helpers=idx["helpers"],changed_source_files=3,
   paired_frontend_unchanged=True,original934_owner_migrations_retained=True,products=products,cold=cold_pin,reports=reports,
   all_input_bytes_and_nine_fields_unchanged=True,all_original_observers_and_expectations_unchanged=True,current_torch_executed=False,
   separate_recorded_same_image_regression={"focused":192,"numerical":2130,"protocol":14,"report":idx["files"]["recorded/regression192-2130-report.json"],"rerun_by_this_public_wrapper":False},
   original35_qualified_here=False,all17_gates_closed=False,default_runtime_promoted=False)
  receipt=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":receipt,"image":products["image"]}).decode(),end="",flush=True)
 except BaseException as error:
  report.update(status="FAIL_PUBLIC_SEED_REPRODUCTION",error_type=type(error).__name__,error=str(error))
  if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
  raise
if __name__=="__main__":main()
