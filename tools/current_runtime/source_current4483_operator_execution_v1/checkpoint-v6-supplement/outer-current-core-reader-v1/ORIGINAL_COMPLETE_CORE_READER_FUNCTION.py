def verify_core_collection(S,r,I,current):
 T=current["modules"]["core_task"];ci=current["q"]
 early=read_json(S,r["core_group_actual"]);a=read_json(S,early["actual"]);waited=read_json(S,early["wait4"])
 invocation=read_json(S,early["input"]);grant=read_json(S,early["gate"]);collection=read_json(S,early["ordered_collection_readback"])
 manifest_raw=S.read(ci["core_assets"]["path"],ci["core_assets"]);assets=parse(manifest_raw)
 expected_controls=dict(schema="r47.current47.core-control-binding.v1",manifest=ci["core_assets"],source=ci["source"],core=ci["modules"]["core"],source_unit=UNIT)
 need(invocation["controller"]==ci["modules"]["core_task"]and invocation["source"]==ci["source"]and invocation["core"]==ci["modules"]["core"]
      and invocation["current_controls"]==expected_controls and invocation["all_current_inputs"]==T.current_asset_rows(assets),"whole actual Core invocation and every current control")
 need(invocation["physical_all110"]==all110(I)and invocation["expected_counts"]==COUNTS and invocation["original14_limits"]==LIMITS
      and invocation["expected_semantic_runtime"]==SEMANTIC and invocation["core_physical_runtime"]==invocation["current_physical_runtime"]==PHYSICAL
      and invocation["outer_resource"]==RESOURCE and invocation["parent_argv"]==current["expected_source_argv"],"complete actual current physical and semantic endpoints")
 need(a["pid"]==a["process_group"]==waited["pid"]and waited["exit_code"]==0 and waited["direct_child_reaped"]is True
      and waited["both_streams_EOF"]is True and waited["descendants_at_child_exit"]==waited["live_descendants_after_cleanup"]==[],"entire Core process group terminal and descendant collection")
 need(a["ppid"]==invocation["parent_pid"]and a["initial_cgroup"]==a["final_cgroup"]==invocation["parent_cgroup"]
      and a["initial_cgroup"]["path"].endswith("/"+UNIT)and a["initial_cgroup"]["memory_max"].strip()=="2147483648","exact original shared SOURCE cgroup")
 need(grant["input"]==early["input"]and grant["launch"]==early["launch"]and grant["source"]==ci["source"]
      and grant["current_controls"]==expected_controls and grant["current_asset_manifest"]==pin(manifest_raw)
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
  controls=expected_controls,manifest_raw=manifest_raw,manifest=assets,current_inputs=T.current_asset_rows(assets),
  expected_semantic=SEMANTIC,expected_core_physical=PHYSICAL,fixed=fixed,fixed_root=LEGACY/"semantic_core",
  controller_path=Path(ci["modules"]["core_task"]["path"]),controller_raw=S.read(ci["modules"]["core_task"]["path"],ci["modules"]["core_task"]),
  core_path=Path(ci["modules"]["core"]["path"]),core_raw=S.read(ci["modules"]["core"]["path"],ci["modules"]["core"]),
  source_path=Path(ci["source"]["path"]),source_raw=S.read(ci["source"]["path"],ci["source"]),
  qraw=S.read(early["input"]["path"],early["input"]),wait_pin=early["wait4"],receipt=None)
 jobs,original_jobs=T.CoreGroupTask.collection_plan(holder)
 keys=[T.collection_key(tuple(x))for x in jobs];old_keys=[T.collection_key(tuple(x))for x in original_jobs]
 need(collection["schema"]=="r47.current47.complete-core-collection-readback.v1"
      and collection["status"]=="PASS_ALL_ORIGINAL77_AND_CURRENT_TERMINAL_COLLECTION_READS"
      and collection["logical_reads"]==len(keys)==85+len(holder.current_inputs)==138 and collection["original_logical_roles"]==len(old_keys)==77
      and collection["max_workers"]==collection["maximum_pending"]==4,"complete current138 with all original77 logical roles and two exact current getter proof reads")
 for k in("all_workers_joined","original_reader_unchanged","all_original_collector_predicates_retained","no_input_or_result_cache","all_logical_roles_retained"):need(collection[k]is True,"original Core collection obligation "+k)
 need([x["index"]for x in collection["rows"]]==list(range(138))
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
  need(cursor<138 and T.collection_key(args)==keys[cursor],"same complete original collector read call")
  raw=S.read(*args);need(pin(raw)==collection["rows"][cursor]["result"],"every actual collection result independently read in full")
  cursor+=1;return raw
 holder.read=replay_read
 core,projection=T.CoreGroupTask._complete_original(holder)
 need(cursor==138 and holder.receipt=={k:v for k,v in early.items()if k!="ordered_collection_readback"},"entire frozen pure collector reproduced with no task construction or model execution")
 need(core==read_json(S,r["historical_semantic_core"])and core["schema"]=="r47.current47.five-complete-original-populations.v1"
      and core["original_Owner_baseline_function_count"]==4456 and core["root_component_scope"]=="Historical e09, prior47 and original130/132/134 complete relations retained; current147+14 reconstructs all4470 semantic definitions.","entire40-field current result and explicit legacy reference")
 need(projection==r["full_source_inverse"]==r["proofs"]["COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib"],"one complete current33 and147plus14 construction; old P8 and prior47 proofs remain separately named")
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
      and proof["original_SSA"]["aggregate_functions"]==4470 and proof["original_SSA"]["unit_function_instances"]==4498
      and proof["full_declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"
      and proof["full_CFG"]["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and proof["full_CFG"]["aggregate_functions"]==4470
      and proof["full_CFG"]["unit_function_instances"]==4498,"entire current SSA, declaration and CFG populations")
 return core,a,proof,dict(logical_reads=138,original_logical_roles=77,original_role_indices=indices,
  all_complete_call_arguments_and_results_rechecked=True,frozen_complete_collector_reexecuted_as_pure_reader=True,new_process_or_model_started=False)