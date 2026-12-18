"""All80 broadcast observations and the whole current fixed215 actual custody."""
import gzip,json
from pathlib import Path
import binding,cases,model,derive

STATE_KEYS={"left","right","target","left_gradient","right_gradient","target_gradient"}
def clean(value):
 binding.need(value is not None and set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},"whole literal raw reference value")
 binding.need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]==value["snapshot"]["version"]==value["identity"]["version"],"unmodified actual Version observations")
 result={k:value[k] for k in ("snapshot","identity")};model.reference_value(result);return result

def same_object(left,right):
 return all(left["identity"][k]==right["identity"][k] for k in ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"))

def validate_rows(rows,observed):
 binding.need(len(rows)==len(observed)==168 and cases.digest(rows)==cases.POPULATION_SHA256,"entire derived168 broadcast population")
 totals=dict(events=0,backwards=0,errors=0,mutations=0)
 for sample,row in zip(rows,observed):
  binding.need(set(row)=={"id","input_sha256","scope","initial","results","calls","held_seeds_before","held_seeds_after","held_gradient_creation","held_gradients_after","final","final_surviving_graph","actual_forward_calls","actual_backward_calls","actual_mutation_calls","actual_Torch_executed","native_executed","expected_gradient_values_versions_layouts_calculated_by_host"},"every original observation field retained")
  binding.need(row["id"]==sample["id"] and row["scope"]==sample["scope"] and row["input_sha256"]==cases.digest(sample) and row["calls"]==len(sample["actions"]) and row["actual_Torch_executed"] is True and row["native_executed"] is False and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False,"exact actual-only case identity")
  binding.need(row["actual_forward_calls"]==1 and row["actual_backward_calls"]==sum(a.startswith("backward_") for a in sample["actions"]) and row["actual_mutation_calls"]==sum(a.startswith("mutate_") for a in sample["actions"]),"complete actual operation census")
  binding.need(set(row["initial"])==STATE_KEYS and all(row["initial"][k] is None for k in ("left_gradient","right_gradient","target_gradient")),"whole initial graph and empty gradients")
  for i,label in enumerate(("left","right")):
   value=clean(row["initial"][label]);s=value["snapshot"];r=sample["tensors"][i]
   binding.need(all(s[k]==r[k] for k in ("shape","strides","offset","physical_hex")) and s["version"]==0 and value["identity"]["is_leaf"] and value["identity"]["requires_grad"]==sample["requires_grad"][i],"every original literal operand bit and geometry")
  target=clean(row["initial"]["target"])
  binding.need(target["identity"]["grad_fn"]=={"add":"AddBackward0","sub":"SubBackward0","mul":"MulBackward0","div":"DivBackward0"}[sample["operation"]] and target["identity"]["retains_grad"]==sample["retained"] and all(target["identity"]["storage_impl"]!=row["initial"][k]["identity"]["storage_impl"] for k in ("left","right")),"actual independent binary graph and retained flag")
  binding.need(row["held_seeds_before"]==row["held_seeds_after"] and len(row["held_seeds_before"])==3,"all three complete actual seed objects unchanged")
  for value in row["held_seeds_before"]:clean(value)
  previous=row["initial"];public=[True,True];seen={};created=[];errors=0
  binding.need([e["action"] for e in row["results"]]==sample["actions"],"complete frozen actual event order")
  for index,event in enumerate(row["results"]):
   action=event["action"]
   binding.need(event["status"] in ("success","error") and event["before"]==previous and event["public_variables_before"]==public,"whole actual cross-event continuity")
   for side in ("before","after"):
    binding.need(set(event[side])==STATE_KEYS,"all six complete source/target/gradient observations")
    for value in event[side].values():
     if value is not None:clean(value)
   binding.need(event["before"]["target"]==event["after"]["target"]==row["initial"]["target"],"whole original target remains unchanged")
   if action.startswith("release_"):
    binding.need(event["status"]=="success" and event["actual_Torch_operator_calls"]==0,"actual public-variable release event")
    if action in ("release_left","release_both"):public[0]=False
    if action in ("release_right","release_both"):public[1]=False
    expected_after=dict(event["before"])
    for side,label in enumerate(("left","right")):
     if not sample["requires_grad"][side] and not public[side]:expected_after[label]=None
    binding.need(event["after"]==expected_after,"complete differentiable graph and only actual released no-grad public absence after source Python release")
   elif action.startswith("mutate_"):
    at=0 if action=="mutate_left" else 1;label=("left","right")[at]
    binding.need(event["status"]=="success" and event["side"]==at and event["fill_value"]==1.25 and event["actual_Torch_operator_calls"]==1,"declared actual no_grad fill mutation")
    before,after=event["before"][label],event["after"][label]
    binding.need(same_object(before,after) and after["snapshot"]["version"]==before["snapshot"]["version"]+1,"actual same object and one mutation Version increment")
    for key in STATE_KEYS-{label}:
     if sample["shared_parent"] and key in ("left","right"):continue
     binding.need(event["before"][key]==event["after"][key],"all unrelated complete observations unchanged by mutation")
   else:
    binding.need(action.startswith("backward_") and event["actual_Torch_operator_calls"]==1 and event["create_graph"] is False,"literal actual backward")
    seed_index=1 if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved") else (0 if action=="backward_free" else int(action.rsplit("_",1)[1]))
    retain=action not in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved","backward_free") and seed_index<2
    binding.need(event["seed_index"]==seed_index and event["retain_graph"]==retain,"all original actual seed and retain_graph choices")
    binding.need(all(event["before"][k]==event["after"][k] for k in ("left","right")),"backward leaves both entire operands unchanged")
    if event["status"]=="error":
     errors+=1
     binding.need(not sample["retained"] and event["exception_type"]=="RuntimeError" and event["before"]==event["after"],"actual no-hook genuine error and complete unchanged state")
     if action=="backward_saved_error":binding.need("modified by an inplace operation" in event["message"],"actual Saved-version error text")
     else:binding.need(action=="backward_freed_error" and "backward through the graph a second time" in event["message"],"actual freed-Saved error text")
    else:
     for at,label in enumerate(("left_gradient","right_gradient","target_gradient")):
      value=event["after"][label];enabled=sample["requires_grad"][at] if at<2 else sample["retained"]
      binding.need((value is not None)==enabled,"all selected actual gradient bindings")
      if value is not None:
       identity=value["identity"]["tensor_impl"]
       if identity not in seen:seen[identity]=value;created.append(dict(event=index,label=label,first=value))
   if sample["shared_parent"]:
    binding.need(event["after"]["left"]==event["after"]["right"] and event["after"]["left_gradient"]==event["after"]["right_gradient"],"both graph edges resolve to the same actual leaf and gradient")
   binding.need(event["public_variables_after"]==public,"exact actual variable lifetime")
   previous=event["after"]
  binding.need(errors==sample["error_events"] and row["final"]==previous and row["held_gradient_creation"]==created,"every genuine error and every first held gradient in actual order")
  binding.need(len(row["held_gradients_after"])==len(created),"whole held gradient population")
  for first,last in zip(created,row["held_gradients_after"]):
   clean(last);binding.need(same_object(first["first"],last),"actual held gradient cannot change TensorImpl or Storage identity")
  surviving=row["final_surviving_graph"]
  binding.need(set(surviving)==STATE_KEYS,"complete final surviving graph")
  for k in STATE_KEYS:
   value=surviving[k]
   if value is not None:clean(value)
   if k in ("left","right") and not sample["requires_grad"][("left","right").index(k)]:binding.need(value is None,"released noAD Python source has no AccumulateGrad edge")
   else:binding.need(value==previous[k],"every final graph/gradient object survives source Python releases")
  totals["events"]+=len(row["results"]);totals["backwards"]+=row["actual_backward_calls"];totals["errors"]+=errors;totals["mutations"]+=row["actual_mutation_calls"]
 binding.need((totals["events"],totals["backwards"],totals["errors"],totals["mutations"])==(480,444,15,24),"all168 complete actual broadcast reference counts")
 return totals

def read_reference(directory):
 import argparse
 HERE=Path(__file__).resolve().parent;C=binding.config()
 reference=Path(directory).absolute()
 binding.need(str(reference)==C["reference_root"],"same complete actual fixed215 reference")
 complete={}
 for name,want in C["reference_files"].items():
  path=reference/name;binding.need(binding.identity(path)==want,"entire literal fixed reference file "+name);complete[str(path)]=want
 out=reference/"actual";source=reference/"source"
 outer=json.loads(binding.read(out/"report.json"))
 binding.need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH168_F64_BROADCAST_AND_FULL_CUSTODY"
  and outer["error"] is None and outer["Torch_executed"] and not outer["native_executed"]
  and not outer["native_qualified"] and outer["all_inputs_unchanged"]
  and outer["entire_before_after_custody_equal"] and outer["lock_released_before_join"]
  and outer["private_files"]==17467 and outer["official_members"]==12567,"whole completed current fixed215 coordinator")
 basis_raw=binding.read(HERE/"basis-fixed215-broadcast168-run.py")
 binding.need(basis_raw==binding.read(source/"run.py"),"whole actual fixed215 coordinator preserved")
 proof=json.loads(binding.read(HERE/"fixed215-validation-derivation.json"))
 binding.need(derive.pin(basis_raw)==proof["whole_original"],"entire fixed215 reader basis")
 text=basis_raw.decode();start=text.index(proof["start_marker"]);end=text.index(proof["end_marker"],start)
 validation="\n".join(line[8:] if line.startswith(" "*8) else line for line in text[start:end].split("\n"))+"\n"
 binding.need(derive.pin(validation.encode())==proof["block"] and validation.encode()==binding.read(HERE/"fixed215-validation-block.py")
  and proof["complete_original_validation_block_unchanged"],"all original current fixed215 validation statements unchanged")
 environment_path=Path(C["environment_path"]);environment_raw=binding.read(environment_path)
 binding.need(derive.pin(environment_raw)==C["environment"],"complete current fixed215 environment")
 environment=json.loads(environment_raw);package=Path(environment["root"]).parent/"fixed_torch_ci_v2"
 need,pin=binding.need,derive.pin
 for path,want in C["fixed215_source_files"].items():need(binding.identity(path)==want,"all complete original current215 custody/observer/process sources")
 original=binding.load(package/"run.py","broadcast168_unchanged_original_fixed215_coordinator_reader")
 T=original.common;pins=T.load_pins(package)
 fixed_sources=T.source_manifest(package,environment["source_manifest_sha256"])
 source_raw=T.read(source/"source-index.json");index=json.loads(source_raw)
 need(pin(source_raw)==C["reference_source_manifest"] and index["files"]==C["reference_source_files"],"entire executed48-file source package")
 need(set(p.name for p in source.iterdir())==set(index["files"])|{"source-index.json"},"exact complete actual reference source set")
 for name,want in index["files"].items():need(pin(T.read(source/name))==want,"all whole actual reference source bytes")
 source_admission=binding.load(source/"source-proof.py","broadcast168_readonly_entire_reference_source_inverse").verify(source)
 source_report=json.loads(binding.read(reference/"source-admission.json"))
 restored_four=source_admission["original_four_rows_restored"]
 need(type(restored_four) is dict and set(restored_four)=={84,85,90,91} and all(type(k) is int for k in restored_four),"complete original four integer-key row provenance before JSON serialization")
 source_admission_raw=(json.dumps(source_admission,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 need(pin(source_admission_raw)==C["reference_files"]["source-admission.json"] and source_admission_raw==binding.read(reference/"source-admission.json"),"entire regenerated proof JSON bytes equal the complete frozen original admission")
 source_admission=json.loads(source_admission_raw)
 need(source_report==source_admission,"entire regenerated source admission matches actual original proof")
 inherited=source_report["inherited_complete_source_report"]
 need(source_report["status"]=="PASS_COMPLETE_ORIGINAL46_SOURCES_AND_ALL168_LITERAL_CASES"
  and source_report["original_parent_source_files"]==46
  and inherited["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"
  and inherited["all_literal_geometry_bits_and_original_lifetimes_preserved"] and inherited["only_declared_operation_and_unsaved_dependency_action_changed"]
  and source_report["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"]
  and inherited["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"]
  and not inherited["expected_numeric_values_Versions_or_layouts_generated"]
  and [source_report[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[168,480,444,15,24,12]
  and source_report["collector"]["complete_original_collect_inverse"]
  and not source_report["expected_numeric_values_Versions_or_layouts_generated"],"whole original reference source inverses and complete new literal broadcast population")
 derivation=binding.load(source/"driver.py","broadcast168_whole_original_actual_collector_reader").DERIVATION
 receipt=json.loads(T.read(out/"process/runner.json"));intent=json.loads(T.read(out/"process/request-intent.json"))
 prefix=Path(environment["private_prefix"]).resolve(strict=True);repository=Path(environment["reference_repository"]).resolve(strict=True)
 a=argparse.Namespace(environment=environment_path,environment_sha256=C["environment"]["sha256"])
 command=[str(prefix/pins["python"]["path"]),"-B",str(source/"worker.py"),"--environment",str(environment_path),
  "--environment-sha256",a.environment_sha256,"--output",str(out/"actual-provenance")]
 need(intent==dict(argv=command,cwd=str(repository),timeout_seconds=1200),"complete original actual command and reference cwd")
 result={};inputs=outer["inputs"];directory=out/"process"
 scope=dict(need=need,pin=pin,T=T,Path=Path,json=json,receipt=receipt,result=result,command=command,directory=directory,
  intent=intent,out=out,prefix=prefix,pins=pins,repository=repository,environment_raw=environment_raw,source_raw=source_raw,
  derivation=derivation,HERE=source,load=binding.load,fixed_sources=fixed_sources,inputs=inputs,a=a)
 exec(compile(validation,str(source/"run.py")+":unchanged-complete-readonly-validation","exec",dont_inherit=True,optimize=0),scope)
 verified=scope["result"]
 need(all(verified[k]==v for k,v in outer.items() if k in verified),"every regenerated original current215 validation result")
 normalized=scope["normalized"];provenance=scope["provenance"];data=scope["data"]
 need(normalized["schema"]=="heptatorch.f64-broadcast168.actual-fixed-reference.r158.v1"
  and provenance["oracle_provenance"]["status"]=="PASS"
  and len(provenance["oracle_provenance"]["checks"])==11 and all(v is True for v in provenance["oracle_provenance"]["checks"].values())
  and provenance["actual_cpu_capability"]==data["actual_cpu_capability"]=="AVX2"
  and provenance["torch_threads"]==data["torch_threads"]==1
  and normalized["host_expected_numeric_values_computed"] is False and normalized["actual_PyTorch_reference_executed"] is True
  and normalized["native_executed"] is False and data["error"] is None,"all unchanged original11 and literal actual168 records")
 before=T.read(out/"complete-private-before.json");after=T.read(out/"complete-private-after.json")
 need(before==after and pin(before)==C["custody"],"both entire original17467/12567 custody files byte-identical")
 custody=json.loads(before)
 need(custody["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"
  and custody["files"]==len(custody["whole_private_installation"])==17467
  and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567
  and custody["logical_bytes"]==1143467578 and custody["all_complete_inputs_unchanged"]
  and custody["original_file_modes_and_all_single_links_checked"]
  and custody["config_path"]==str(environment_path) and custody["config_sha256"]==a.environment_sha256
  and custody["private_prefix"]==str(prefix) and custody["reference_repository"]==str(repository)
  and custody["processes_started"]==0 and not custody["Torch_executed"] and not custody["native_executed"],
  "complete parsed physical custody census and same current prefix")
 rows=cases.cases();observed=normalized["rows"];counts=validate_rows(rows,observed)
 for name,want in complete.items():need(binding.identity(name)==want,"all whole reference inputs reread unchanged")
 return rows,observed,dict(status="PASS_COMPLETE_ACTUAL_BROADCAST168_CURRENT_FIXED215_REFERENCE",
  cases=168,events=counts["events"],backwards=counts["backwards"],errors=counts["errors"],mutations=counts["mutations"],
  whole_actual_files=complete,all_original11_predicates=True,whole_current_validation_derivation=proof,
  original_custody_records=17467,official_member_comparisons=12567,custody=C["custody"],
  source_manifest=C["reference_source_manifest"],same_actual_pid=receipt["pid"],
  process=receipt,original_environment=C["environment"],all_reference_inputs_reread_unchanged=True,
  whole_actual_before_after_private_custody_reread=True,current_private_installation_rescanned_here=False,
  reference_or_native_executed_here=False,host_expected_values_versions_or_layouts_computed=False)
