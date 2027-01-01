def verify_core_collection_current4483(S,r,I,current,B,actual_argv,source_pid):
 """Pure whole-reader replay after one real SOURCE terminal; never construct a task."""
 T=B.core["modules"]["CoreTask"];P=B.Parent
 PHYSICAL=P.PHYSICAL;SEMANTIC=P.SEMANTIC35;COUNTS=P.COUNTS
 need(B.q["unit"]==UNIT==T.CURRENT4483_TASK_UNIT and type(source_pid)is int and source_pid>0,
      "same fixed current unit and actually observed SOURCE PID")
 need(ident(r["controller"])==ident(B.source)
      and S.read(r["controller"]["path"],r["controller"])==S.read(B.source["path"],B.source),
      "whole actual executed SOURCE and complete copied controller")
 ci=dict(current["q"]);ci["core_assets"]=B.q["CoreManifest"];ci["source"]=B.source
 ci["modules"]=dict(core=B.q["CoreModules"]["Core"],core_task=B.q["CoreModules"]["CoreTask"])
 expected_reference=dict(schema="r47.current47.core-control-binding.v1",
  manifest=current["q"]["core_assets"],source=B.reference_source,
  core=current["q"]["modules"]["core"],source_unit=T.UNIT)
 early=read_json(S,r["core_group_actual"]);a=read_json(S,early["actual"]);waited=read_json(S,early["wait4"])
 invocation=read_json(S,early["input"]);grant=read_json(S,early["gate"]);collection=read_json(S,early["ordered_collection_readback"])
 manifest_raw=S.read(ci["core_assets"]["path"],ci["core_assets"]);assets=parse(manifest_raw)
 expected_controls=dict(schema="heptatorch.current4483.full-source.core-control-binding.v1",manifest=ci["core_assets"],source=ci["source"],core=ci["modules"]["core"],source_unit=UNIT)
 reference_controls,reference_manifest,reference_manifest_raw,current_assets=T.current4483_task_assets(
  dict(current_reference_controls=expected_reference),expected_controls,assets,S.read)
 need(reference_controls==expected_reference and len(current_assets)==71
      and invocation["reference_controls"]==reference_controls
      and invocation["reference_asset_manifest"]==pin(reference_manifest_raw),
      "all53 original,16 current and both manifests with distinct fixed reference controls")
 need(invocation["schema"]=="heptatorch.current4483.early-core-gate-inputs.v1"
      and invocation["operation"]=="fork_prepare_then_wait_actual_physical_gate"
      and invocation["preparation_is_not_gate_authorization"]is True
      and invocation["original_four_callables_unchanged"]is True
      and invocation["current_client_derived_callable_explicit"]is True,
      "one actual original preparation and later one-way authority boundary")
 need(invocation["env"]==dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",MALLOC_ARENA_MAX="1"),
      "whole actual allocator environment at the unchanged exec boundary")
 need(invocation["controller"]==ci["modules"]["core_task"]and invocation["source"]==ci["source"]and invocation["core"]==ci["modules"]["core"]
      and invocation["current_controls"]==expected_controls and invocation["all_current_inputs"]==current_assets,"whole actual Core invocation and every current control")
 need(invocation["physical_all110"]==all110(I)and invocation["expected_counts"]==COUNTS and invocation["original14_limits"]==LIMITS
      and invocation["expected_semantic_runtime"]==SEMANTIC and invocation["core_physical_runtime"]==invocation["current_physical_runtime"]==PHYSICAL
      and invocation["outer_resource"]==RESOURCE and invocation["parent_argv"]==actual_argv,"complete actual current physical and semantic endpoints")
 need(a["pid"]==a["process_group"]==waited["pid"]and waited["exit_code"]==0 and waited["direct_child_reaped"]is True
      and waited["both_streams_EOF"]is True and waited["descendants_at_child_exit"]==waited["live_descendants_after_cleanup"]==[],"entire Core process group terminal and descendant collection")
 need(a["ppid"]==invocation["parent_pid"]==source_pid and a["initial_cgroup"]==a["final_cgroup"]==invocation["parent_cgroup"]
      and a["initial_cgroup"]["path"].endswith("/"+UNIT)and a["initial_cgroup"]["memory_max"].strip()=="2147483648","exact original shared SOURCE cgroup")
 need(grant["input"]==early["input"]and grant["launch"]==early["launch"]and grant["source"]==ci["source"]
      and grant["current_controls"]==expected_controls and grant["current_asset_manifest"]==pin(manifest_raw)
      and grant["reference_controls"]==reference_controls and grant["reference_asset_manifest"]==pin(reference_manifest_raw)
      and grant["parent_pid"]==invocation["parent_pid"]and grant["child_pid"]==grant["child_process_group"]==a["pid"]
      and grant["parent_cgroup"]==a["initial_cgroup"]and grant["outer_resource"]==RESOURCE,"complete actual gate invocation and exact process identities")
 for name in("stdout","stderr"):
  need(waited[name]["path"]==str(Path(early["actual"]["path"]).parent/(name+".log")),"exact Core stream path")
  S.read(waited[name]["path"],waited[name])
 config=parse(S.read(LEGACY/"FULL_SEMANTIC_INPUTS.json",current["legacy_manifest"]["files"]["FULL_SEMANTIC_INPUTS.json"]))
 expected_fixed={n:dict(path=str(LEGACY/"semantic_core"/n),**p)for n,p in config["files"].items()}
 need(invocation["all35_original_inputs"]==expected_fixed and len(expected_fixed)==35,"all original35 input locators and bytes")
 fixed={n:S.read(row["path"],row)for n,row in expected_fixed.items()}
 holder=types.SimpleNamespace(root=Path(early["actual"]["path"]).parent,read=S.read,wait=lambda:waited,authorized=True,
  pid=a["pid"],parent_pid=invocation["parent_pid"],input_pin=early["input"],launch_pin=early["launch"],
  cg=invocation["parent_cgroup"],grant=early["gate"],grant_raw=S.read(early["gate"]["path"],early["gate"]),
  controls=expected_controls,manifest_raw=manifest_raw,manifest=assets,current_inputs=current_assets,
  reference_controls=reference_controls,reference_manifest=reference_manifest,reference_manifest_raw=reference_manifest_raw,
  expected_semantic=SEMANTIC,expected_core_physical=PHYSICAL,fixed=fixed,fixed_root=LEGACY/"semantic_core",
  controller_path=Path(ci["modules"]["core_task"]["path"]),controller_raw=S.read(ci["modules"]["core_task"]["path"],ci["modules"]["core_task"]),
  core_path=Path(ci["modules"]["core"]["path"]),core_raw=S.read(ci["modules"]["core"]["path"],ci["modules"]["core"]),
  source_path=Path(ci["source"]["path"]),source_raw=S.read(ci["source"]["path"],ci["source"]),
  qraw=S.read(early["input"]["path"],early["input"]),wait_pin=early["wait4"],receipt=None)
 jobs,original_jobs=T.CoreGroupTaskCurrent4483.collection_plan(holder)
 keys=[T.collection_key(tuple(x))for x in jobs];old_keys=[T.collection_key(tuple(x))for x in original_jobs]
 need(collection["schema"]=="r47.current47.complete-core-collection-readback.v1"
      and collection["status"]=="PASS_ALL_ORIGINAL77_AND_CURRENT_TERMINAL_COLLECTION_READS"
      and collection["logical_reads"]==len(keys)==85+len(holder.current_inputs)==156 and collection["original_logical_roles"]==len(old_keys)==77
      and collection["max_workers"]==collection["maximum_pending"]==4,"complete current156 with all original77 logical roles and all71 exact current/reference assets")
 for k in("all_workers_joined","original_reader_unchanged","all_original_collector_predicates_retained","no_input_or_result_cache","all_logical_roles_retained"):need(collection[k]is True,"original Core collection obligation "+k)
 need([x["index"]for x in collection["rows"]]==list(range(156))
      and [x["call"]for x in collection["rows"]]==keys,"every actual current collection call and argument")
 indices=[];at=0
 for key in old_keys:
  while at<len(keys)and keys[at]!=key:at+=1
  need(at<len(keys),"every original Core role occurs in original relative order")
  indices.append(at);at+=1
 need(collection["original_role_indices"]==indices
      and collection["total_read_bytes"]==sum(x["result"]["bytes"]for x in collection["rows"]),"independently derived original77 subsequence and complete byte sum")
 cursor=0
 def replay_read(*args):
  nonlocal cursor
  need(cursor<156 and T.collection_key(args)==keys[cursor],"same complete original collector read call")
  raw=S.read(*args);need(pin(raw)==collection["rows"][cursor]["result"],"every actual collection result independently read in full")
  cursor+=1;return raw
 holder.read=replay_read
 core,projection=T.CoreGroupTaskCurrent4483._complete_original(holder)
 need(cursor==156 and holder.receipt=={k:v for k,v in early.items()if k!="ordered_collection_readback"},"entire frozen pure collector reproduced with no task construction or model execution")
 need(core==read_json(S,r["historical_semantic_core"])and core["schema"]=="heptatorch.current4483.five-complete-original-populations.v1"
      and core["original_Owner_baseline_function_count"]==4456 and core["root_component_scope"]=="Historical e09, prior47 and complete original130/132/134/147 relations retained; current157+27 reconstructs all4483 semantic definitions with the explicit35 physical source projection.","entire original result fields and explicit legacy reference")
 need(projection==r["full_source_inverse"]==r["proofs"]["COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib"],"one complete current35 and157plus27 construction; old P8 and prior47 proofs remain separately named")
 need(core["compiler_executed"]is False and core["native_executed"]is False and core["prior_qualification_transferred"]is False,"no later or inherited Core qualification")
 need(grant["all110"]==all110(I)and grant["counts"]==COUNTS and grant["physical_gate_proof"]==r["proofs"]["PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib"]
      and grant["parent_gate_returned"]is True and early["gate"]==r["actual_physical_gate_grant"],"entire actual current physical gate authority")
 need(grant["gate_context_fields"]==list(T.GATE_FIELDS)and grant["all_seven_context_outputs_retained_in_parent"]is True
      and r["all_seven_original_context_outputs_retained"]is True,"all seven complete original physical context outputs")
 proof=T.unpack_gate(S.read,grant["physical_gate_proof"]);shape=proof["physical"]
 need(shape["counts"]==COUNTS and shape["original_limits"]==LIMITS and len(shape["unit_comparisons"])==64
      and shape["all64_original14"]is True and shape["original_native_ssa_limit"]==2047
      and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True,"all current64 original native predicates")
 need(proof["original_SSA"]["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and proof["original_SSA"]["maximum_highest_slot"]<=2047
      and proof["original_SSA"]["aggregate_functions"]==4483 and proof["original_SSA"]["unit_function_instances"]==4513
      and proof["full_declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"
      and proof["full_CFG"]["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and proof["full_CFG"]["aggregate_functions"]==4483
      and proof["full_CFG"]["unit_function_instances"]==4513,"entire current SSA, declaration and CFG populations")
 need(type(projection)is dict and set(projection)=={"compressed","decoded"}
      and projection["decoded"]==P.PROJECTION and 0<P.PROJECTION["bytes"]<=134217728,
      "same whole original35 construction result and original128MiB packed bound")
 complete_projection=S.read(projection["compressed"]["path"],projection["compressed"])
 d=zlib.decompressobj();decoded=d.decompress(complete_projection,P.PROJECTION["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==P.PROJECTION,
      "entire actual13,158,910-byte proof, original two-field packed contract and EOF")
 expected_rows=P.constructor_rows(B.core["modules"]["Model35"],B.q["constructor"])
 construction_path=Path(B.source_output)/"current-static"/"construction"/"CURRENT4483_COMPLETE_CONSTRUCTION_INPUTS.json"
 construction_raw=S.read(construction_path);construction=parse(construction_raw)
 need(construction["schema"]=="heptatorch.current4483.original35-construction-source-child.v1"
      and construction["inputs"]==expected_rows and construction["physical"]==P.PHYSICAL
      and construction["semantic"]==P.SEMANTIC35 and construction["owner_union"]==P.UNION157
      and construction["proof"]==projection and construction["actual_complete_original_derive_returned"]is True
      and construction["original8_and24_and8_and12_and14_retained"]is True
      and construction["no_new_resource_allowance"]is True
      and construction["Core_gate_grant_issued"]is False and construction["full_SOURCE_admission"]is None,
      "actual complete original construction remains input preparation without authority")
 for row in expected_rows.values():need(pin(S.read(row["path"],row))==ident(row),"all original construction inputs unchanged")
 S.read(construction["refusals"]["path"],construction["refusals"])
 for role,row in B.core["rows"].items():need(pin(S.read(row["path"],row))==P.MODULES[role],"all parent controls unchanged")
 return core,a,proof,dict(logical_reads=156,original_logical_roles=77,original_role_indices=indices,
  all_complete_call_arguments_and_results_rechecked=True,frozen_complete_collector_reexecuted_as_pure_reader=True,new_process_or_model_started=False)