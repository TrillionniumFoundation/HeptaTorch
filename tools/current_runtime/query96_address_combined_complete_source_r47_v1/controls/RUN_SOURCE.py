"""Run the complete address-combined SOURCE with the original observed180s/2GiB operator."""
import hashlib,json,os,sys,time,traceback,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 def need(v,m):
  if not v:raise ValueError(m)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 here=Path(__file__).absolute().parent;cfg=json.loads((here/"RUN_SOURCE_INPUTS.json").read_bytes())
 manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in manifest["files"].items():need(pin((here/n).read_bytes())==e,"whole control "+n)
 out=Path(cfg["actual_output"]);need(not out.exists(),"new actual output");out.mkdir(parents=True)
 def put(n,obj):
  raw=obj if isinstance(obj,bytes)else enc(obj);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"whole output readback");return dict(path=str(p),**pin(raw))
 def capacity():
  s=os.statvfs(out);return dict(available_bytes=s.f_bavail*s.f_frsize,available_inodes=s.f_favail)
 R=dict(schema="r47.query96.address-combined.complete-source.actual.v1",status="STARTING",started_time_ns=time.time_ns(),initial_capacity=capacity(),
  compiler_executed=False,native_executed=False,Torch_executed=False,historical_native_qualification_transferred=False)
 try:
  S=types.ModuleType("_frozen_source_operator");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  stage=cfg["stage"];R["stage"]=stage
  receipt,actual=S.run_bounded(stage,here,out,here,env,dict(repository_inputs={"SOURCE.py":manifest["files"]["SOURCE.py"]}))
  R["actual_receipt"]=receipt
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"source gate complete actual0")
  path=Path(cfg["proposal_output"])/"REPORT.json";report=json.loads(S.read(path))
  need(report["status"]=="PASS_QUERY96_ADDRESS_COMBINED_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY","exact new current address-reader complete SOURCE terminal")
  for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","other26_client_files_unchanged","all_original_owner_and_adjoint_models_replayed","all4459_and4487_CFGs_reachable","owner_and_adjoint_results_identical_except_exact_source_identities","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","all_original_client_model_outputs_identical","graph40_comparisons_and_four_mutations_passed","both_client_composition_orders_equal","all_inputs_unchanged"):
   need(report[key]is True,"complete original SOURCE predicate "+key)
  expected=json.loads((here/"QUERY96_ADDRESS_EXPECTED.json").read_bytes())
  need(report["original_native_ssa_limit"]==2047 and report["unchanged_function_count"]==expected["unchanged_function_count"]==4458 and report["changed_functions"]==expected["functions"]and len(expected["functions"])==1,"one exact complete body and original SSA bound")
  need(report["changed_owners"]==expected["owner_paths"]and sorted(report["changed_files"])==expected["changed_source_files"]and len(report["changed_files"])==3,"exact one owner and runtime/manifest members")
  need(report["counts_after"]==expected["counts"]=={"functions":4459,"blocks":44230,"instructions":210949,"external_calls":25195,"unit_count":64},"exact complete physical source counts")
  for key in("all_complete_original_model_helpers_bound_to_explicit_ef9b_projection","all32_full_bodies_explicitly_projected","original32_other4427_complete_bodies_unchanged","other4426_complete_bodies_unchanged_from_ef9b","entire_ef9b_runtime_reconstructed","all_physical110_64_ABI_DAG_SSA_CFG_checked_without_projection","all1302_full_HIA_controls_and8_mutants_reexecuted","original_VM_and_original_complete_semantic_core_unchanged","all28_clients_unchanged_from_ef9b"):
   need(report[key]is True,"complete explicit physical/model predicate "+key)
  prior_expected=json.loads((here/"GETW32_EXPECTED.json").read_bytes())
  need(report["original32_changed_functions"]==prior_expected["functions"]and report["original32_unchanged_function_count"]==4427 and sorted(report["original32_changed_files"])==prior_expected["changed_source_files"],"unchanged exact original32 construction")
  for key in("all110_parent_getw32_identities_reconstructed","all110_parent_unroll_identities_reconstructed","all128_parent_controls_reconstructed","one_unroll_whole_body_and_entire_runtime_inverse","one_query_whole_body_and_entire_runtime_inverse","other31_getter_bodies_unchanged","other4458_complete_bodies_unchanged","all202_full_HIA_controls_and5_mutants_reexecuted","all4_symbolic2304_concrete6_negative_loop_controls_reexecuted","loop_cut_call_arguments_order_and_trap_prefixes_preserved","all338_directory_full_HIA_controls_and6_mutants_reexecuted","all_directory_byte_reads_and_trap_prefixes_preserved","both_full110_query_component_orders_equal","both_full110_query_component_inverses_verified","original32_integration_and_model_predicates_unchanged","original_unroll_integration_and_model_predicates_unchanged"):
   need(report[key]is True,"explicit new physical/model predicate "+key)
  for key in("all166_parent_combined_controls_reconstructed","all110_parent_combined_identities_reconstructed","one_address_reader_whole_body_and_entire_runtime_inverse","all202_current_address_HIA_controls_and10_mutants_reexecuted","all338_current_address_directory_HIA_controls_and6_mutants_reexecuted","all_original_models_bound_to_explicit_whole_parent_reader_projection","all_new_models_bound_to_current_physical_reader","all_six_complete110_inverse_relations_verified","complete_original_address_proof_reproduced"):
   need(report[key]is True,"complete current address SOURCE predicate "+key)
  need(report["proof_compression_level"]==1 and report["proof_compression_whole_controller_inverse"]["whole_forward_inverse"]is True,"explicit proof-only lossless encoding control")
  ub=report["unroll_full_HIA_model"];raw=S.read(ub["path"]);need(pin(raw)=={k:ub[k]for k in("bytes","sha256")},"complete current202 binding")
  model=json.loads(raw)
  need(model["controls"]==202 and model["mutation_controls"]==5 and model["original202_full_proof_reexecuted"]is True and model["physical_runtime"]==expected["physical_runtime"]and model["complete_model"]==expected["full_HIA_model"],"actual202/5 exact proof and physical endpoint")
  need(model["outer_SOURCE_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and model["original_model_resource_qualification_transferred"]is False and model["native_qualification"]is None,"new overall budget without inherited qualification")
  need(model["projected_runtime"]==expected["projected_parent_runtime"]and model["modeled_reader_body"]==expected["parent_reader_body"]and model["physical_reader_body"]==expected["physical_reader_body"]and model["explicit_whole_reader_projection"]is True and model["all_projected_model_bodies_and_dependencies_identical"]is True and model["all_current_executed_bodies_and_dependencies_identical"]is False and model["current_address202_and10_required"]is True,"original202 executes the exact restored parent reader; current address reader requires independent full model")
  lb=report["loop_cut_model"];lraw=S.read(lb["path"]);need(pin(lraw)=={k:lb[k]for k in("bytes","sha256")},"complete current loop proof binding")
  loop=json.loads(lraw)
  need(loop["physical_runtime"]==expected["physical_runtime"]and loop["physical_owner"]==expected["physical_owner"]and loop["physical_query_body"]==expected["query_body"]and loop["original_whole_proof"]==expected["loop_original_whole_proof"],"exact current source and original complete component proof")
  need(loop["symbolic_assignments"]==4 and loop["concrete_controls"]==2304 and loop["negative_controls"]==6 and loop["all_current_controls_reexecuted"]is True and loop["all_call_arguments_order_and_trap_prefixes_equal"]is True,"all original loop populations and symbolic obligations")
  need(loop["outer_SOURCE_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and loop["original_standalone_resource_qualification_transferred"]is False and loop["native_qualification"]is None and loop["performance_qualification"]is None,"new SOURCE budget and no inherited component/native qualification")
  packed=loop["complete_model_file"];need(pin(S.read(packed["file"]["path"]))=={k:packed["file"][k]for k in("bytes","sha256")}and packed["decoded"]==loop["complete_model"],"whole newly reproduced complete loop proof")
  need(loop["modeled_query_body"]==expected["loop_modeled_query_body"]and loop["explicit_directory_whole_body_projection"]is True and loop["current_directory_full_HIA_replay_required"]is True,"explicit whole loop model projection")
  need(loop["projected_runtime"]==expected["projected_parent_runtime"]and loop["explicit_whole_reader_projection"]is True and loop["current_address202_and10_and_directory338_and6_required"]is True and loop["physical_callee_bodies"][expected["functions"][0]]==expected["physical_reader_body"]and loop["modeled_callee_bodies"][expected["functions"][0]]==expected["parent_reader_body"],"original opaque-call cut retains explicit whole address reader projection")
  db=report["directory_full_HIA_model"];draw=S.read(db["path"]);need(pin(draw)=={k:db[k]for k in("bytes","sha256")},"whole current directory binding")
  directory=json.loads(draw)
  need(directory["physical_runtime"]==expected["physical_runtime"]and directory["physical_owner"]==expected["physical_owner"]and directory["physical_query_body"]==expected["query_body"]and directory["original_whole_proof"]==expected["directory_original_whole_proof"],"exact physical directory proof endpoint")
  need(directory["cases"]==338 and directory["successful"]==192 and directory["trapping"]==146 and directory["negative_controls"]==6 and directory["all_current_controls_reexecuted"]is True and directory["all_full_memory_values_errors_and_byte_traces_equal"]is True and directory["original_VM_and_primitive_whitelist_unchanged"]is True and directory["complete_current202_and5_also_reexecuted"]is True,"complete original directory338/6 and202/5 semantics")
  need(directory["outer_SOURCE_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and directory["original_standalone_resource_qualification_transferred"]is False and directory["native_qualification"]is None and directory["performance_qualification"]is None,"original SOURCE budget with no directory native qualification")
  proof=directory["complete_model_file"];need(pin(S.read(proof["file"]["path"]))=={k:proof["file"][k]for k in("bytes","sha256")}and proof["decoded"]==directory["complete_model"],"whole newly reproduced directory proof")
  need(directory["projected_runtime"]==expected["projected_parent_runtime"]and directory["explicit_whole_reader_projection"]is True and directory["all_projected_model_bodies_and_dependencies_identical"]is True and directory["current_address_directory338_and6_required"]is True and directory["physical_bodies"][expected["functions"][0]]==expected["physical_reader_body"]and directory["modeled_bodies"][expected["functions"][0]]==expected["parent_reader_body"],"original338 executes the exact restored parent closure")
  ab=report["address_full_HIA_model"];araw=S.read(ab["path"]);need(pin(araw)=={k:ab[k]for k in("bytes","sha256")},"whole current address model binding")
  address=json.loads(araw)
  need(address["physical_runtime"]==expected["physical_runtime"]and address["physical_owner"]==expected["physical_owner"]and address["physical_reader_body"]==expected["physical_reader_body"]and address["physical_query_body"]==expected["query_body"]and address["original_combined_projection_runtime"]==expected["projected_parent_runtime"],"actual current address runtime owner reader and complete query")
  need(address["complete_model"]==address["original_whole_proof"]==expected["address_original_whole_proof"]and address["original_unroll_complete_model"]==model["complete_model"]and address["original_directory_complete_model"]==directory["complete_model"],"whole original/current proof with exact same SOURCE old model executions")
  need({k:address[k]for k in("original_reader_controls","original_reader_mutants","current_reader_controls","current_reader_mutants","original_directory_controls","original_directory_mutants","current_directory_controls","current_directory_mutants")}==dict(original_reader_controls=202,original_reader_mutants=5,current_reader_controls=202,current_reader_mutants=10,original_directory_controls=338,original_directory_mutants=6,current_directory_controls=338,current_directory_mutants=6),"all four original complete model populations")
  for key in("all_current_controls_reexecuted","complete_original_and_current_reader_directory_relations_equal","all_memory_values_errors_and_ordered_read_trap_prefixes_equal","original_VM_and_primitive_whitelist_unchanged","all_old_models_explicitly_bound_to_complete_parent_projection","all_new_reader_models_bound_to_current_physical_bodies"):
   need(address[key]is True,"whole current address model obligation "+key)
  need(address["outer_SOURCE_budget"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and address["original_component_resource_qualification_transferred"]is False and address["native_qualification"]is None and address["performance_qualification"]is None,"current SOURCE budget without component or native transfer")
  proof=address["complete_model_file"];packed=S.read(proof["file"]["path"]);need(pin(packed)=={k:proof["file"][k]for k in("bytes","sha256")}and proof["decoded"]==address["complete_model"],"whole current encoded proof")
  z=zlib.decompressobj();decoded=z.decompress(packed)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==address["complete_model"],"entire current decoded proof checked")
  need(report["changed_client_files"]==[],"all28 physical clients match frozen ef9b")
  need(report["parent_SOURCE_pass_preserved"]is True and report["parent_cold_and_native_records_unchanged"]is True and report["new_combination_requires_fresh_cold_and_native"]is True,"distinct new source qualification")
  for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(report[key]is False,"source-only boundary "+key)
  ix=report["source_index"];need(pin(S.read(ix["path"]))=={k:ix[k]for k in("bytes","sha256")},"whole source index")
  index=json.loads(S.read(ix["path"]));need(index["schema"]=="r47.query96.address-combined.complete-physical-semantic-source.static-source-index.v1"and index["unit_count"]==64 and len(index["limits"])==14,"explicit source endpoint")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[group])==count,"complete110 population")
   for row in index[group].values():need(pin(S.read(row["path"]))=={k:row[k]for k in("bytes","sha256")},"complete output bytes")
  need({k:index["source82"]["tools/current_runtime/source/runtime.hepta"][k]for k in("bytes","sha256")}==expected["physical_runtime"],"whole published physical32 aggregate")
  R.update(status="PASS_ACTUAL_QUERY96_ADDRESS_COMBINED_COMPLETE_SOURCE_ONLY",report=S.entry(path),source_index=ix,candidate_handoff=S.entry(Path(cfg["proposal_output"])/"HANDOFF.json"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_QUERY96_ADDRESS_COMBINED_COMPLETE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(r["bytes"]for r in entries.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),source_index=R.get("source_index"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_QUERY96_ADDRESS_COMBINED_COMPLETE_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
