def bind_actual_pair_and_current_machine(binding_path,machine_report_path,machine_terminal_path,old_cold,new_cold,proof):
 global ACTUAL_OLD_ROLES,PAIR_CONTEXT
 binding_raw=read(binding_path,(5496,"81e52674eb4d40d1ec9f4393911f24da152fc70406160843ac21744a5e47ada4"));binding=parse(binding_raw)
 need(binding["schema"]=="heptatorch.rel8-exact3c6.paired-fixed-inputs.v1"and binding["status"]=="PREPARED_FIXED_INPUTS_NO_PAIRED_RESULT","complete fixed input specification, not a result")
 need(strict(binding["original14_limits"],LIMITS)and strict(binding["source_counts"],COUNTS)and binding["imported_calls"]==27806,"entire current source counts and original limits")
 need(binding["source"]==dict(bytes=RUNTIME[0],sha256=RUNTIME[1])and binding["historical_recovery_mapping_used"]is False and binding["formal_D7_qualification_inherited"]is False,"new actual3c6 identity only")
 need(binding["old_actual_116_physical_inputs_must_still_match"]is True and binding["new_actual_116_physical_inputs_must_still_match"]is True,"both actual physical populations required")
 need(binding["old"]["cold"]==str(old_cold)and binding["new"]["cold"]==str(new_cold),"fixed exact two cold roots")
 need(binding["machine"]["report"]["path"]==str(machine_report_path)and binding["machine"]["terminal"]["path"]==str(machine_terminal_path),"fixed actual machine roles")
 actual_sides={}
 for side,cold in (("old",old_cold),("new",new_cold)):
  spec=binding[side]
  need(spec["report"]["path"]==str(cold.parent/"REPORT.json")and spec["build"]["path"]==str(cold/"build.json")and spec["image"]["path"]==str(cold/"heptatorch"),"entire exact role paths")
  need(tuple(identity(spec["report"]).values())==FIXED[side]["report"]and tuple(identity(spec["build"]).values())==FIXED[side]["build"]and tuple(identity(spec["image"]).values())==FIXED[side]["image"],"actual fixed content roles")
  report_raw=read(Path(spec["report"]["path"]),FIXED[side]["report"]);S=parse(report_raw)
  build_raw=read(Path(spec["build"]["path"]),FIXED[side]["build"]);J=parse(build_raw)
  need(pin(report_raw)["git_blob_sha"]==spec["report"]["git_blob_sha"]and pin(build_raw)["git_blob_sha"]==spec["build"]["git_blob_sha"],"whole original report/build Git identity")
  originals=S["whole_inputs_before"]
  need(len(originals)==116 and len(J["inputs"])==70 and S["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and S["whole_inputs_after_equal"]is True,"entire actual116/70 role populations")
  maps=[]
  for key,row in originals.items():
   need(key==row["path"],"one exact original input key")
   p=Path(key);raw=read(p,(row["bytes"],row["sha256"]))
   need(pin(raw)["git_blob_sha"]==row["git_blob_sha"],"whole actual input Git identity")
   v=physical(p)
   need([v[k]for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]==row["physical_fields"],"same actual compiler input nine physical fields")
   if side=="old":ACTUAL_OLD_ROLES[key]=p
   maps.append(dict(original_role=key,current_path=str(p),current_physical=v,content=pin(raw),same_original_physical_fields=True))
  need(len(maps)==116 and len({r["current_path"]for r in maps})==116,"all116 distinct current physical roles")
  for key,row in J["inputs"].items():
   need(key in originals and identity(row)==identity(originals[key]),"all70 actual builder inputs joined to original116 roles")
  profile=spec["profile"];read(Path(profile["path"]),(profile["bytes"],profile["sha256"]))
  need(profile["path"]in originals and identity(profile)==identity(originals[profile["path"]]),"exact current package profile role")
  need(S["build"]["path"]==str(cold/"build.json")and identity(S["build"])==identity(pin(build_raw)),"original current build role unchanged")
  if side=="old":ACTUAL_OLD_ROLES[S["build"]["path"]]=cold/"build.json"
  actual_sides[side]=dict(report=pin(report_raw),build=pin(build_raw),all116_physical_roles=maps,all70_inputs_joined=True)
 machine_spec=binding["machine"]
 machine_raw=read(machine_report_path,(machine_spec["report"]["bytes"],machine_spec["report"]["sha256"]));machine=parse(machine_raw)
 terminal_raw=read(machine_terminal_path,(machine_spec["terminal"]["bytes"],machine_spec["terminal"]["sha256"]));terminal=parse(terminal_raw)
 need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and machine["error"]is None and machine["all_inputs_unchanged"]is True,"entire actual new complete MACHINE64 report")
 need(identity(machine["native"])==identity(binding["new"]["image"])and machine["native"]["path"]==str(new_cold/"heptatorch"),"same new actual machine image")
 need(identity(machine["actual_local65_report"])==identity(binding["new"]["report"])and machine["actual_local65_report"]["path"]==str(new_cold.parent/"REPORT.json"),"same new65/MACHINE role")
 need(machine["complete_actual_header_HIA_model_replayed"]is True and machine["all64_call_matrices_recomputed"]is True and machine["all64_machine_frames_decoded"]is True and machine["all14_limits_unchanged"]is True,"actual complete HIA header and machine observations")
 need(machine["units_decoded"]==64 and machine["imported_call_occurrences"]==27806 and machine["expected_source_counts"]==dict(functions=4715,blocks=45700,instructions=217090,external_calls=27806,unit_count=64),"actual full machine population")
 need(strict(machine["original14_limits"],LIMITS)and machine["local_policy"]==dict(wall_seconds=600,RLIMIT_AS=4294967296,nice=19,aggregate_cgroup_unavailable=True)and machine["elapsed_seconds"]<=600,"same original machine resource policy")
 need(machine["hard_resource_qualification"]is False and machine["cgroup_qualification"]is None and machine["full_SOURCE_admission"]is None and machine["Core"]is False and machine["full_PyTorch"]is False,"same machine qualification boundaries")
 need(machine["observed_RLIMIT_AS"]==[4294967296,4294967296]and machine["observed_RLIMIT_CPU"]==[-1,-1]and machine["observed_nice"]==19,"whole actual machine limit observations")
 need(terminal["status"]=="PASS"and terminal["exit_code"]==0 and all(terminal[k]is True for k in("stdout_EOF","stderr_EOF","wait_returned","actual_resources_pass"))and terminal["timed_out"]is False and terminal["elapsed_seconds"]<=600,"actual MACHINE wait/EOF/elapsed terminal")
 request_path=Path(machine_spec["request"]["path"])
 need(request_path==machine_terminal_path.parent/"REQUEST.json","exact machine supervisor request path")
 request_raw=read(request_path,(machine_spec["request"]["bytes"],machine_spec["request"]["sha256"]));request=parse(request_raw)
 need(identity(pin(request_raw))==identity(terminal["request"]),"actual terminal binds entire original request")
 need(request["schema"]=="heptatorch.local.machine64-readback.resource-request.v1"and request["cpu_seconds"]is None and request["wall_seconds"]==600 and request["RLIMIT_AS_bytes"]==4294967296 and request["nice"]==19 and request["observed_RLIMIT_CPU"]==[-1,-1],"complete original wrapper resources")
 need(request["native_started"]is False and request["aggregate_cgroup_qualification"]is False and terminal["native_started"]is False and terminal["aggregate_cgroup_qualification"]is False,"wrapper scope remains source/machine readback only")
 controller=machine_spec["controller"];wrapper=machine_spec["wrapper"]
 need(request["argv"]==["/usr/bin/python3","-I","-S","-B",controller["path"]],"exact actual machine invocation")
 control_raw=read(Path(controller["path"]),(controller["bytes"],controller["sha256"]))
 wrapper_raw=read(Path(wrapper["path"]),(wrapper["bytes"],wrapper["sha256"]))
 need(identity(pin(wrapper_raw))==identity(request["wrapper"]),"whole original wrapper identity")
 stream_rows={}
 for role in("stdout","stderr"):
  raw=read(machine_terminal_path.parent/role,(terminal[role]["bytes"],terminal[role]["sha256"]));stream_rows[role]=pin(raw)
  if role=="stderr":need(not raw,"actual machine stderr empty")
  else:
   text=raw.decode();need(text.count("\n")==1 and text.endswith("\n"),"one whole actual machine stdout record")
   observed=parse(raw)
   need(observed["status"]==machine["status"]and observed["error"]is None and observed["units_decoded"]==64 and observed["report"]["path"]==str(machine_report_path)and identity(observed["report"])==identity(pin(machine_raw)),"actual stdout whole report role")
   need(strict(observed["stack"],machine["stack"]),"actual stdout complete stack")
 comp=machine["complete_machine_proof"]
 need(strict(comp,machine_spec["proof"])and comp["decoded"]["bytes"]==4207298,"entire fixed new machine proof role")
 compressed=read(Path(comp["compressed"]["path"]),(comp["compressed"]["bytes"],comp["compressed"]["sha256"]))
 d=zlib.decompressobj();decoded=d.decompress(compressed,comp["decoded"]["bytes"]+1)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and identity(pin(decoded))==identity(comp["decoded"]),"whole original machine proof exact decode/EOF")
 proof_doc=parse(decoded)
 need(proof_doc["all64_call_matrices_recomputed"]is True and proof_doc["all64_machine_frames_decoded"]is True and proof_doc["native_executed"]is False and proof_doc["hard_resource_qualification"]is False,"complete original proof observations and scope")
 need(identity(proof_doc["native"])==identity(binding["new"]["image"])and identity(proof_doc["actual_local65_report"])==identity(binding["new"]["report"])and identity(proof_doc["original_build"])==identity(binding["new"]["build"]),"entire proof bound to new actual original65")
 need(strict(proof_doc["original_processes"],parse(read(new_cold/"build.json",FIXED["new"]["build"]))["processes"]),"all65 actual process records in machine proof")
 for key,row in machine["watched_inputs"].items():
  need(key==row["path"],"one complete actual machine input role")
  read(Path(key),(row["bytes"],row["sha256"]))
 PAIR_CONTEXT=dict(binding=pin(binding_raw),actual_sides=actual_sides,
                   new_complete_machine_report=pin(machine_raw),new_machine_terminal=pin(terminal_raw),
                   new_machine_request=pin(request_raw),new_machine_controller=pin(control_raw),
                   original_machine_wrapper=pin(wrapper_raw),whole_machine_streams=stream_rows,
                   new_machine_complete_proof=dict(compressed=pin(compressed),decoded=pin(decoded)),
                   old_actual116_physical_identity_rechecked=True,new_actual116_physical_identity_rechecked=True,
                   historical_recovery_mapping_used=False,formal_D7_qualification_inherited=False,
                   new_machine_resource_scope="original local diagnostic; no transferred aggregate cgroup qualification")
 proof.add(dict(kind="actual-old-and-new3c6-machine-input-binding",**PAIR_CONTEXT))
 return PAIR_CONTEXT
