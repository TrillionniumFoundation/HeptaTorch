"""Whole original reference custody, specialized to all actual F64 Saved observations."""
import gzip,json
from pathlib import Path
import binding,cases,model
def clean(value):
 binding.need(value is not None and set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},"whole actual raw reference value")
 binding.need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]==value["snapshot"]["version"]==value["identity"]["version"],"no observer-induced Version mutation")
 result={k:value[k] for k in ("snapshot","identity")};model.reference_value(result);return result
def validate_rows(rows,observed):
 binding.need(len(rows)==len(observed)==105,"whole ordered fixed population")
 errors=backwards=events=0
 for sample,row in zip(rows,observed):
  binding.need(row["id"]==sample["id"] and row["input_sha256"]==cases.digest(sample) and row["calls"]==len(sample["actions"]) and row["actual_Torch_executed"] is True and row["native_executed"] is False and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False,"whole actual-only recipe")
  binding.need([x["action"] for x in row["results"]]==sample["actions"] and row["actual_forward_calls"]==1 and row["actual_backward_calls"]==sum(a.startswith("backward") for a in sample["actions"]),"every actual ordered action")
  for name,value in row["initial"].items():
   if value is not None:clean(value)
   else:binding.need(name=="constant" and sample["operation"]!="mul","only absent declared constant")
  s=sample["recipe"];leaf=row["initial"]["leaf"]["snapshot"]
  binding.need(all(leaf[k]==s[k] for k in ("shape","strides","offset","numel","physical_hex")) and leaf["storage_bytes"]==8*s["storage_words"],"whole literal source recipe")
  target=row["initial"]["target"];binding.need(target["identity"]["grad_fn"]=={"neg":"NegBackward0","square":"PowBackward0","mul":"MulBackward0"}[sample["operation"]] and target["identity"]["retains_grad"]==sample["retained"] and target["identity"]["storage_impl"]!=row["initial"]["leaf"]["identity"]["storage_impl"],"actual graph kind and independent Storage")
  binding.need(row["held_seeds_before"]==row["held_seeds_after"] and len(row["held_seeds_before"])==(0 if sample["seed_mode"]=="implicit" else 3),"all externally held complete seeds unchanged")
  for values in ("held_seeds_before","held_seeds_after","held_gradients_after","constant_observations"):
   for value in row[values]:clean(value)
  previous=None;case_errors=0;successful_backward=0
  for event in row["results"]:
   binding.need(event["status"] in ("success","error"),"explicit actual event status")
   for side in ("before","after"):
    binding.need(set(event[side])=={"leaf","target","leaf_gradient","target_gradient"},"whole actual graph and gradients")
    for value in event[side].values():
     if value is not None:clean(value)
   if previous is not None:binding.need(event["before"]==previous,"complete cross-event actual continuity")
   binding.need(event["before"]["target"]==event["after"]["target"]==target,"original output graph and Storage remain unchanged")
   if event["action"].startswith("logical-not-"):
    expected_operand="left" if sample["mutation"]=="left" else "right"
    binding.need(event["status"]=="success" and event["mutated_operand"]==expected_operand,"actual declared in-place event")
    clean(event["operand_before"]);clean(event["operand_after"])
    binding.need(event["operand_after"]["snapshot"]["version"]==event["operand_before"]["snapshot"]["version"]+1 and event["operand_after"]["identity"]["tensor_impl"]==event["operand_before"]["identity"]["tensor_impl"],"real same object and Version increment")
    if expected_operand=="left":binding.need(event["after"]["leaf"]==event["operand_after"],"complete actual mutated leaf")
    else:binding.need(event["before"]["leaf"]==event["after"]["leaf"],"right mutation preserves entire left operand")
   else:binding.need(event["before"]["leaf"]==event["after"]["leaf"],"whole input unchanged by backward, clear or public release")
   if event["action"]=="clear":binding.need(event["after"]["leaf_gradient"] is None and event["after"]["target_gradient"] is None,"both actual bindings cleared")
   if event["status"]=="error":
    case_errors+=1
    binding.need(event["action"].startswith("backward") and event["exception_type"]=="RuntimeError" and event["before"]==event["after"] and not sample["retained"],"genuine single-path error with whole-state rollback")
    if event["error_kind"]=="saved-version":binding.need(event["native_status"]==6 and "modified by an inplace operation" in event["message"],"actual saved Version exception")
    else:binding.need(event["error_kind"]=="freed-saved" and event["native_status"]==5 and "backward through the graph a second time" in event["message"],"actual freed Saved exception")
   elif event["action"].startswith("backward"):
    successful_backward+=1
    binding.need(event["native_status"]==0 and event["retain_graph"]==(int(event["action"][8:])<2) and event["after"]["leaf_gradient"] is not None,"actual successful selected retain_graph")
    binding.need((event["after"]["target_gradient"] is not None)==sample["retained"],"actual nonleaf retains_grad contract")
   previous=event["after"]
  binding.need(case_errors==sample["error_events"] and row["final_surviving_graph"]==previous,"all actual errors and complete final graph survive releases")
  binding.need(len(row["held_gradients_after"])==successful_backward*(2 if sample["retained"] else 1),"every actual held gradient result retained")
  binding.need(row["constant_python_reference_released"]==(sample["operation"]=="mul") and row["parents_released_before_final_backwards"]==(sample["group"]=="lifetime"),"complete explicit lifetime actions")
  events+=len(row["results"]);errors+=case_errors;backwards+=row["actual_backward_calls"]
 binding.need((events,errors,backwards)==(438,24,321),"whole fixed observation aggregation")
ORIGINAL=binding.ROOT/"tests/f64_clone_autograd_smoke_v1/reader.py"
raw=binding.read(ORIGINAL,"436a047bf32fe716b37733e25fc5c3e745d79ae1f7b8f805c04669d22ce99d08");source=raw.decode()
start=source.index("    for sample,row in zip(rows,observed):")
end=source.index("    census=",start)
old_loop=source[start:end]
new_loop="    validate_rows(rows,observed)\n"
edits=[
 ('"heptatorch.f64-clone-smoke.reference.v1"','"heptatorch.f64-inplace-ad-saved.reference.v1"',1),
 ('==[2,8,8,0]','==[105,438,414,24]',1),
 ('len(lines)==2','len(lines)==105',1),
 (old_loop,new_loop,1),
 ('actual_cases=2,actual_events=8,actual_backward_calls=6','actual_cases=105,actual_events=438,actual_backward_calls=321',1)]
for a,b,count in edits:
 binding.need(source.count(a)==count and b not in source,"whole original reference-reader specialization")
 source=source.replace(a,b)
inverse=source
for a,b,count in reversed(edits):
 binding.need(inverse.count(b)==count,"whole original reader inverse cardinality");inverse=inverse.replace(b,a)
binding.need(inverse.encode()==raw and binding.read(ORIGINAL)==raw,"entire original custody, loaded members, gzip EOF and source checks restored")
DERIVATION=dict(original_sha256=binding.sha(raw),effective_sha256=binding.sha(source.encode()),complete_original_source_inverse=True,all_original_nonpopulation_custody_predicates_preserved=True)
scope=dict(__name__="f64_saved_original_complete_reference_reader",__file__=str(ORIGINAL),validate_rows=validate_rows)
exec(compile(source,str(ORIGINAL)+":105-row-specialization","exec",dont_inherit=True,optimize=0),scope)
original_read_reference=scope["read_reference"]
def full_capture_custody(directory):
 group=Path(directory).resolve().parent
 result=json.loads(binding.read(group/"report.json"))
 binding.need(result["status"]=="PASS_FRESH105_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY" and result["actual_cases"]==105 and result["actual_events"]==438 and result["actual_backwards"]==321 and result["actual_errors"]==24 and result["complete_original_Oracle_inputs_unchanged"] and result["all_producers_unchanged"] and not result["native_qualification"],"whole fresh actual reference and two original P8 readers")
 binding.need(binding.identity(Path(directory)/"report.json")==result["actual_reference"],"exact complete fresh reference result identity")
 before=json.loads(binding.read(group/"inputs-before.json"));after=json.loads(binding.read(group/"inputs-after.json"))
 binding.need(before==after,"every whole captured reference producer before/after")
 for path,pin in before.items():binding.need(binding.identity(path)==pin,"every exact actual source still present")
 for name,record in result["processes"].items():
  binding.need(name in ("oracle-before","actual-reference","oracle-after") and record["exit_code"]==0 and record["stdout_EOF"] and record["stderr_EOF"] and not record.get("resource_violation") and not record.get("timed_out") and not record.get("forced_cleanup") and not record.get("cleanup_errors") and not record.get("running_descendants_after_cleanup") and not record.get("execution_error"),"complete original exact-PID process success")
  process_dir=group/"processes"/name
  for stream in ("stdout","stderr"):
   binding.need(binding.identity(process_dir/("runner."+stream))==dict(bytes=record[stream+"_bytes"],sha256=record[stream+"_sha256"]),"whole full Oracle custody process stream")
  binding.need(record["stderr_bytes"]==0,"original strict empty stderr")
  resources=json.loads(binding.read(process_dir/"resource-report.json"))
  binding.need(resources["final_resource_violation"] is None and resources["actual_process_resource_violation"] is None and resources["complete_original_process_inverse"]["complete_original_file_inverse"],"whole original resource and process inverse")
  profile=resources["profile"]
  binding.need(profile["startup_disk_bytes"]==2<<30 and profile["startup_memory_bytes"]==2<<30 and profile["disk_reserve_bytes"]==512<<20 and profile["memory_reserve_bytes"]==2<<30 and profile["group_output_cap_bytes"]==64<<20 and profile["stop_before_group_bytes"]==60<<20 and profile["sample_interval_seconds"]==2,"exact explicit fresh capture resource profile")
 binding.need(set(result["processes"])=={"oracle-before","actual-reference","oracle-after"},"all complete actual stages")
 originals=[]
 for label in ("before","after"):
  proof=json.loads(binding.read(group/("oracle-"+label)/"report.json"))
  binding.need(proof["status"]=="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY" and proof["complete_installed_members"]==12567 and proof["complete_installed_bytes"]==751277549 and proof["original_wheel_members"]==13337 and proof["all_inputs_unchanged"] and proof["Torch_imports"]==0 and not proof["native_executed"],"whole original complete P8 readback")
  originals.append(proof)
 for key in ("inputs","loaded_members","whole_wheel","original_eleven_checks","actual_dependency_metadata_effects"):
  binding.need(originals[0][key]==originals[1][key],"complete immutable P8 lineage through actual reference")
 identity=binding.load(binding.ROOT/"tests/rankn_float_unary_v1/reference_identity.py","saved_full_P8_original_physical_identity")
 for path,pin in originals[0]["inputs"].items():
  actual=identity.file_identity(path)
  current=Path(path).lstat()
  binding.need(not Path(path).is_symlink() and all(actual.get(k)==pin[k] for k in ("bytes","sha256","mode","device","inode","mtime_ns")) and current.st_ctime_ns==pin["ctime_ns"],"all actual complete P8 sources and streams")
 root=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
 verification=json.loads(binding.read(root/"verification/report.json"))
 binding.need(verification["immutable_installed_members"]==12567 and verification["full_wheel_member_count"]==13337 and verification["full_wheel_crc_verified"] and all(v is True for v in verification["oracle_provenance"]["checks"].values()) and len(verification["oracle_provenance"]["checks"])==11,"original eleven predicates and full CRC scope")
 left=json.loads(binding.read(root/"verification/installed-before.json"));right=json.loads(binding.read(root/"verification/installed-after.json"))
 binding.need(left==right and len(left)==12567,"entire original installed identities")
 for pin in left.values():binding.need(identity.file_identity(pin["path"])==pin,"all12567 current exact physical files")
 wheel=originals[0]["whole_wheel"];binding.need(identity.file_identity(wheel["path"])==wheel,"whole exact fixed official wheel")
 for label in ("before","after"):
  source=binding.read(group/"producers"/("oracle-"+label+".py"))
  original=binding.read(group/"producers/external-P8-complete-readback.py","4895d17e2b1ecdb093ff63e36f4dc02f2232878480ca93cc0f012826d3f5193e")
  old='OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")'
  new="OUT=Path("+repr(str(group/("oracle-"+label)))+")"
  binding.need(source.decode().count(new)==1 and source.decode().replace(new,old).encode()==original,"whole original P8 reader, sole new output path")
 files={str(p.relative_to(group)):binding.identity(p) for p in sorted(group.rglob("*")) if p.is_file()}
 return dict(actual_capture=files,whole_original_P8_before_after=True,all12567_current_physical_members_checked=True,whole_fixed_wheel_checked=True,all_original_eleven_predicates=True)
def read_reference(directory):
 rows,observed,proof=original_read_reference(directory)
 proof["complete_P8_capture_and_current_readback"]=full_capture_custody(directory)
 return rows,observed,proof
