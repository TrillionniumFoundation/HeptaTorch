#!/usr/bin/env python3
"""Reproduce the owned gradient reset/fill and first leaf contribution version delta."""
import argparse,concurrent.futures,copy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def small(value):return {key:value[key]for key in("bytes","sha256")}
def members(root):
 result=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for name in dirs:c.need(not(Path(directory)/name).is_symlink(),"direct source directories")
  for name in files:result.append((Path(directory)/name).relative_to(root).as_posix())
 return sorted(result)
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("repository","basis-source","output","compiler","linker"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);repo=c.direct(a.repository);out=c.direct(a.output);basis=c.direct(a.basis_source)
 raw,index_pin=c.read(pkg/"INPUTS.json");c.need(c.sha(raw)==a.inputs_sha256,"fixed public input index");idx=c.parse(raw)
 c.need(idx["schema"]=="heptatorch.gradfill-version.inputs.r41.v1","public gradfill version schema")
 for name,record in idx["files"].items():c.read(pkg/c.relative(name),record)
 seedpkg=repo/c.relative(idx["parent_seed_namespace"]);seed=c.parse(c.read(seedpkg/"INPUTS.json",idx["parent_seed_index"])[0])
 c.need(c.parse(c.read(pkg/"parent-seed-INPUTS.json",idx["files"]["parent-seed-INPUTS.json"])[0])==seed,"complete published seed index unchanged")
 for name,pin in seed["files"].items():c.read(seedpkg/c.relative(name),pin)
 component=pkg/"component";component_index=c.parse(c.read(component/"COMPONENT_INPUTS.json",idx["component_inputs"])[0])
 c.need(members(component)==sorted(list(component_index["files"])+["COMPONENT_INPUTS.json"]),"whole original portable component membership")
 contract=c.parse(c.read(component/"CONTRACT.json",component_index["files"]["CONTRACT.json"])[0])
 c.need(contract["before"]["files"]==seed["after_files"]==idx["before_files"]and contract["after"]["files"]==idx["after_files"],"complete sixty published parent and target identities")
 c.need(seed["modules"]==idx["modules"]and contract["limits"]==seed["limits"]==idx["limits"],"unchanged client13 and all14 compiler limits")
 parentpkg=repo/c.relative(seed["parent_namespace"]);parent=c.parse(c.read(parentpkg/"INPUTS.json",seed["parent_index"])[0])
 c.need(parent["modules"]==idx["modules"],"complete retained original client13")
 for name,record in parent["files"].items():c.read(parentpkg/c.relative(name),record)
 for name,record in seed["highaxis14_files"].items():c.read(repo/c.relative(name),record)
 for key,path in(("compiler",a.compiler),("linker",a.linker)):c.read(c.direct(path),idx["tools"][key])
 c.need(not out.exists()and out.parent.is_dir()and basis not in out.parents and pkg not in out.parents,"fresh independent public output")
 out.mkdir(mode=0o700);py=[sys.executable,"-I","-S","-B"];phases=[]
 def phase(label,args,timeout=900):
  value=c.phase(out,label,py+args,timeout);phases.append(value);return value
 report={"schema":"heptatorch.gradfill-version.public.r41.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False}
 try:
  phase("restore-prior-records",[pkg/"restore_records.py","--archive",pkg/"lineage/ARCHIVE.json","--archive-sha256",idx["lineage_archive"]["sha256"],"--output",out/"prior-records"],900)
  history_raw,history_pin=c.read(out/"prior-records-restoration.json");history=c.parse(history_raw)
  c.need(history["status"]=="PASS_ALL_ORIGINAL_RECORDS_RESTORED"and history["records"]==idx["lineage_record_count"]and history["all_full_bytes_and_nine_fields"],"complete historical source and failure records physically restored")
  basis_members=members(basis);expected=sorted(idx["before_files"]);extra=sorted(set(basis_members)-set(expected));c.need(extra in([] ,["apply-report.json"])and set(basis_members)==set(expected)|set(extra),"exact published seed source membership")
  parent_receipt=None
  if extra:
   raw,parent_receipt=c.read(basis/"apply-report.json");v=c.parse(raw)
   c.need(v["schema"]=="heptatorch.seed-axes.whole60-transform.r41.v1"and v["status"]=="PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM"and v["direction"]=="forward"and v["source_files"]==60 and v["all60_whole_byte_inverse"]and v["paired13_frontend_modules_unchanged"],"whole original published seed transform receipt")
   c.need(small(v["input_index"])==idx["parent_seed_index"]and set(v["output_files"])==set(expected),"parent receipt exact input and membership")
   for name,pin in idx["before_files"].items():c.need(c.read(basis/c.relative(name),pin)[1]==v["output_files"][name],"parent output all nine fields and bytes")
  exact_basis=out/"basis-source60";exact_basis.mkdir(mode=0o700);projected={}
  for name,pin in idx["before_files"].items():
   body,source_pin=c.read(basis/c.relative(name),pin);target_pin=c.put(exact_basis/c.relative(name),body);c.need(c.read(exact_basis/c.relative(name),pin)[1]==target_pin,"complete source staging")
   projected[name]={"input":source_pin,"output":target_pin}
  c.need(members(basis)==basis_members and members(exact_basis)==expected,"complete original and staged source membership")
  projection_pin=c.put(out/"basis-projection.json",c.encoded({"status":"PASS_EXACT_PUBLISHED_SEED60_PROJECTION","source":str(basis),"parent_seed_index":idx["parent_seed_index"],"source_members":basis_members,"original_transform_receipt":parent_receipt,"files":projected,"source_files":60,"all_source_bytes_and_nine_fields_preserved":True,"native_credit_transferred":False}))
  phase("component-forward60",[component/"apply.py","--basis",exact_basis,"--output",out/"candidate","--report",out/"source-forward.json","--inputs-sha256",idx["component_inputs"]["sha256"]])
  phase("component-reverse60",[component/"apply.py","--basis",out/"candidate","--output",out/"restored-basis","--report",out/"source-reverse.json","--inputs-sha256",idx["component_inputs"]["sha256"],"--reverse"])
  source=out/"candidate";proofs={}
  for label,directory,files,direction,status,calls in(("forward",source,idx["after_files"],"forward","PASS_SOURCE_FORWARD",32305),("reverse",out/"restored-basis",idx["before_files"],"reverse","PASS_SOURCE_REVERSE",32300)):
   raw,pin=c.read(out/("source-"+label+".json"));value=c.parse(raw)
   c.need(value["status"]==status and value["direction"]==direction and value["source_files"]==60 and value["functions"]==3966 and value["units"]==42 and value["external_calls"]==calls and value["all_original934_positions_retained"]and value["all_other_functions_unchanged"]and value["all13_client_modules_unchanged"]and value["all_inputs_and_nine_fields_unchanged"],"all original portable source predicates")
   c.need(value["changed_functions"]==[r["function"]for r in contract["changes"]]and value["owner_move"]==contract["owner_move"]and members(directory)==sorted(files),"only exact three functions and sole complete owner move")
   for name,expected_pin in files.items():
    _,actual=c.read(directory/c.relative(name),expected_pin);c.need({k:actual[k]for k in("bytes","sha256","physical")}==value["inputs"][actual["path"]],"complete target source physical binding")
   proofs[label]=pin
  builder=c.module(source/"tools/current_runtime/build.py",idx["after_files"]["tools/current_runtime/build.py"],"gradfill_public_builder")
  manifest=c.parse(c.read(source/"tools/current_runtime/source/manifest.json",idx["products"]["manifest"])[0])
  def bind(path,digest):
   value,_=c.read(path);c.need(c.sha(value)==digest,"complete manifest source binding");return value
  runtime,units,summary=builder.check_sources(manifest,source/"tools/current_runtime/source",bind)
  calls=sum(sum(name.decode()in parsed["imports"]for name in builder.CALL.findall(body))for _,body,parsed in units)
  c.need(summary==idx["source_check"]and len(units)==42 and calls==32305 and builder.LIMITS==idx["limits"],"all source constraints and actual external call census")
  qual=out/"source-qualification-v1";qual.mkdir();c.unchanged()
  src={"schema":"heptatorch.seed-gradfill-version.source-qualified.r41.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":summary,"external_calls":{"parent":32300,"union":32305,"delta":5,"headroom":463},"limits":idx["limits"],"wholebody_inverse":True,"source_forward_and_reverse":proofs,"published_seed_projection":projection_pin,"accepted_inputs":[{"path":name,"bytes":record["bytes"],"sha256":record["sha256"],"identity":[record["physical"][key]for key in c.FIELDS]}for name,record in sorted(c.WATCH.items())]}
  sp=c.put(qual/"report.json",c.encoded(src));d=c.parse(c.read(pkg/"cold-request-template.json",idx["files"]["cold-request-template.json"])[0]);original=copy.deepcopy(d)
  c.need(d["runtime"]["functions"]==3966 and d["source_external_calls"]==32305 and d["limits"]==idx["limits"],"unchanged original cold request population")
  d.update(root=str(out),recovery=str(repo/c.relative(seed["recovery_namespace"])),compiler=str(a.compiler),linker=str(a.linker),source_report=sp,driver_files={})
  for name in("run.py","cold-plan.py","cold-request-template.json","invoke_json.py"):
   _,record=c.read(pkg/name,idx["files"][name]);d["driver_files"][record["path"]]={key:record[key]for key in("bytes","sha256","physical")}
  reverse=copy.deepcopy(d)
  for key in("root","recovery","compiler","linker","source_report","driver_files"):reverse[key]=original[key]
  c.need(reverse==original,"whole cold request inverse except exact execution bindings")
  qp=c.put(qual/"cold-request.json",c.encoded(d));c.put(qual/"cold-binding-inverse.json",c.encoded({"original":original,"actual":d,"whole_inverse":True}))
  phase("actual42-compile-and-link",[pkg/"invoke_json.py","--program",pkg/"cold-plan.py","--program-sha256",idx["files"]["cold-plan.py"]["sha256"],"--input",qual/"cold-request.json","--input-sha256",qp["sha256"]],900)
  raw,cold_pin=c.read(out/"cold-qualification-v1/report.json");cold=c.parse(raw);native=out/"cold-qualification-v1/cold1"
  c.need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32305 and cold["native_compiler_and_linker_processes"]==43 and cold["identical_whole_products"]==46 and cold["objects_reused"]is False,"actual full original cold43 and ELF census")
  products={}
  for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):products[key]=c.read(native/name,idx["products"][key])[1]
  products["build"]=c.read(native/"build.json",cold["products"]["cold1"]["build"])[1]
  for name,pin in idx["objects"].items():c.read(native/c.relative(name),pin)
  c.need(len(idx["objects"])==42,"all forty-two object bytes exact")
  controls=c.parse(c.read(parentpkg/"CONTROLS.json",parent["files"]["CONTROLS.json"])[0])
  c.need(controls==parent["control_plan"]and controls["total_native_cases"]==108,"all frozen original parent108 controls")
  high=repo/c.relative(seed["highaxis_namespace"]);jobs=[("highaxis14",[high/"run.py","--repository",repo,"--client",source/"client","--binary",native/"heptatorch","--expected-image-sha256",idx["products"]["image"]["sha256"],"--output",out/"highaxis14"],900)]
  for label,control in controls["phases"].items():
   args=[parentpkg/c.relative(control["driver"]),"--client",source/"client","--binary",native/"heptatorch","--expected-image-sha256",idx["products"]["image"]["sha256"],"--output",out/label]
   if "reference"in control:args+=["--reference",parentpkg/c.relative(control["reference"])]
   jobs.append((label,args,600))
  for label,control in idx["new_controls"].items():
   directory=pkg/c.relative(control["package"]);original_cli=control["original_cli"]
   args=[directory/"native_probe.py","--client",source/"client","--binary",native/"heptatorch","--expected-image-sha256",idx["products"]["image"]["sha256"],"--reference",directory/control["reference"],"--output",out/label]
   restore=list(map(str,args));restore[0]=original_cli[4];restore[2]="<candidate>/client";restore[4]="<cold>/heptatorch";restore[8]=original_cli[12];restore[10]="<new-output>"
   c.need(["python3","-I","-S","-B"]+restore==original_cli,"complete original control invocation inverse except execution paths")
   c.put(out/(label+"-invocation.json"),c.encoded({"original":original_cli,"actual":list(map(str,py+args)),"whole_inverse":True,"only_path_bindings_changed":True}))
   jobs.append((label,args,900))
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(phase,*job)for job in jobs]
   for future in futures:
    try:future.result()
    except BaseException as error:errors.append(str(error))
  c.need(not errors,"all original control phases: "+"; ".join(errors));reports={}
  raw,hp=c.read(out/"highaxis14/report.json");value=c.parse(raw)
  c.need(value["status"]=="PASS"and value["cases"]==value["passed"]==value["lifetime_passed"]==value["wire_replay_passed"]==14 and value["failed"]==0 and value["complete_actual_torch_population"]and not value["diagnostic_image"],"all original fourteen numerical lifetime and wire gates")
  c.need(value["image"]==idx["products"]["image"]and value["client"]==idx["modules"]and value["reference"]==seed["highaxis_reference"]and value["controller"]==seed["highaxis14_files"][seed["highaxis_namespace"]+"/run.py"],"unchanged original14 observer/reference and same native/client")
  for row in value["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"]and row["failed_comparisons"]==[],"every original14 predicate")
  reports["highaxis14"]={"pin":hp,"value":value};original_cases=extra_cases=0
  for label,control in controls["phases"].items():
   raw,record=c.read(out/label/"report.json");value=c.parse(raw);count=control["cases"]
   c.need(value["status"]=="PASS"and value["cases"]==value["passed"]==count and value["failed"]==0 and value["complete_population"],"complete original parent population "+label)
   c.need(value["image"]==idx["products"]["image"],"same actual native image for "+label)
   for row in value["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["wire_replay"],"all original numeric lifetime and wire predicates "+label)
   if "reference"in control:
    c.need(value["actual_torch_reference"]==parent["files"][control["reference"]]and value["observed_error_attempts"]==control["error_attempts"]and value["complete84_descriptors_and_all8_tables_observed"]and value["complete_owner_bytes_replayed"],"all original error84/table8 raw observations "+label);extra_cases+=count
   else:original_cases+=count
   reports[label]={"pin":record,"value":value}
  c.need(original_cases==76 and extra_cases==32,"complete unchanged parent108 population")
  for label,path in parent["reference_bindings"].items():c.need(reports[label]["value"]["reference"]==parent["files"][path],"same fixed parent reference "+label)
  new_cases=0
  for label,control in idx["new_controls"].items():
   raw,record=c.read(out/label/"report.json");value=c.parse(raw)
   c.need(value["schema"]==control["report_schema"]and value["status"]=="PASS"and value["cases"]==value["passed"]==16 and value["failed"]==0 and value["complete_population"]and value["native_sessions_attempted"]==32,"all sixteen original native and replay sessions "+label)
   c.need(value["image"]==idx["products"]["image"]and value["client"]==idx["modules"]and value["runner"]==idx["files"][control["package"]+"/native_probe.py"],"same exact native/client and unchanged observer "+label)
   c.need(value[control["reference_key"]]==idx["files"][control["package"]+"/"+control["reference"]],"complete unchanged original reference "+label)
   c.need(value["complete84_descriptors_and_all8_tables_observed"]and value["complete_owner_bytes_replayed"]and value["all_input_bytes_and_nine_fields_unchanged"]and value["native_atomic57_protocol_unchanged"]and value["strong_wrappers_held_until_explicit_release"]and value["cleanup_attempts_continue_after_each_failure"],"every original physical owner/protocol/lifetime predicate "+label)
   for row in value["results"]:c.need(row["status"]=="PASS"and row["lifetime"]["status"]=="PASS"and row["lifetime"]["all_public_handles_revoked"]and row["wire_replay"]and row["mismatches"]==[]and bool(row["ownership"]),"all sixteen complete case predicates "+label)
   reports[label]={"pin":record,"value":value};new_cases+=16
  c.need(new_cases==32,"complete owned16 and protocol16 population")
  regression=c.parse(c.read(pkg/"recorded/regression192-2130-report.json",idx["files"]["recorded/regression192-2130-report.json"])[0])
  c.need(regression["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14"and regression["all_numerical_protocol_observers_and_expectations_unchanged"],"complete separately recorded same-image regression")
  for key in("image","runtime","manifest"):c.need(small(regression["products"][key])==idx["products"][key],"separate regression exact products")
  for directory,files in((source,idx["after_files"]),(out/"restored-basis",idx["before_files"]),(exact_basis,idx["before_files"])):c.need(members(directory)==sorted(files),"complete source membership after all native execution")
  c.need(members(basis)==basis_members,"original parent membership remains unchanged")
  c.unchanged()
  report.update(status="PASS_PUBLIC_NEW32_PARENT122_AND_COLD43",source_forward_and_reverse60=True,source_projection=projection_pin,source_proofs=proofs,all42_objects_and_image_exact=True,
   functions=3966,units=42,external_calls=32305,call_headroom=463,highaxis_cases=14,parent_control_cases=108,new_owned16=16,new_protocol16=16,actual_native_cases=154,
   complete_154_lifetime_and_wire=True,all_new32_complete84_and_all8_tables=True,actual_parent_error_attempts=40,parent_transaction_error_attempts=16,
   public_cold_native_processes=43,changed_native_functions=[r["function"]for r in contract["changes"]],additional_owner_move=contract["owner_move"],changed_source_files=idx["changed_source_files"],
   paired_frontend_unchanged=True,original934_owner_migrations_retained=True,products=products,cold=cold_pin,reports=reports,
   all_input_bytes_and_nine_fields_unchanged=True,all_original_observers_and_expectations_unchanged=True,current_torch_executed=False,
   owned_constructor_evidence=idx["owned_constructor_evidence"],all_six_original_failure_categories_retained=True,prior_records_restoration=history_pin,
   separate_recorded_same_image_regression={"focused":192,"numerical":2130,"protocol":14,"report":idx["files"]["recorded/regression192-2130-report.json"],"rerun_by_this_public_wrapper":False},
   original35_qualified_here=False,all17_gates_closed=False,default_runtime_promoted=False)
  receipt=c.put(out/"report.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":receipt,"image":products["image"]}).decode(),end="",flush=True)
 except BaseException as error:
  report.update(status="FAIL_PUBLIC_GRADFILL_VERSION_REPRODUCTION",error_type=type(error).__name__,error=str(error))
  if not(out/"report.json").exists():c.put(out/"report.json",c.encoded(report))
  raise
if __name__=="__main__":main()
