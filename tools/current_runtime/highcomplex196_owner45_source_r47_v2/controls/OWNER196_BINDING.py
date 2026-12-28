"""Bind the completed original196 Owner gate to the exact physical45 image.
Read every original record and compressed proof; never rerun or borrow native results.
The earlier archive's complete decompression check is retained as separate evidence.
"""
import hashlib,json
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
CONFIG={"bytes":67489,"sha256":"c6e379e1bdd85a64e28215e2643b37f3ce88485c08324bcda5af714139331126"}
ARCHIVE_REPORT={"bytes":8828,"sha256":"a28f23647b7268a6a1735a87856991a13045e5ec71b41f8a3e6b6018dd2e2ca6"}
def verify(context,config_raw,map_raw,archive_report_raw,read):
 need(pin(config_raw)==CONFIG and pin(archive_report_raw)==ARCHIVE_REPORT,"complete frozen original record configuration and archive report")
 Q=json.loads(config_raw);mapping=json.loads(map_raw);A=json.loads(archive_report_raw)
 need(Q["schema"]=="r47.owner196.parallel45-v3.complete-original-records-archive-inputs.v1"and Q["file_count"]==190 and len(Q["files"])==190,"all190 frozen actual records")
 need(mapping["schema"]=="r47.owner45.actual196.physical-record-map.v1"and mapping["original_archive_inputs"]==pin(config_raw),"explicit complete original record locator map")
 need(set(mapping["files"])==set(Q["files"])and len({r["path"]for r in mapping["files"].values()})==190,"exact190 distinct physical original records")
 data={};physical={};by_original={}
 for name,row in Q["files"].items():
  chosen=mapping["files"][name];need(ident(chosen)==ident(row),"record locator only projection")
  value=read(chosen["path"],row);data[name]=value;physical[chosen["path"]]=pin(value)
  need(row["path"]not in by_original,"one original record location");by_original[row["path"]]=name
 need(sum(len(b)for b in data.values())==Q["total_original_bytes"]==31268808,"all literal original190 extents")
 need(A["status"]=="PASS_COMPLETE190_ORIGINAL_RECORDS_ARCHIVE_ONLY"and A["all_originals_unchanged"]is True and A["input"]==pin(config_raw),"separate complete original archive verification")
 av=A["verification"]
 need(av["original_files"]==190 and av["original_workers"]==42 and av["all_literal_originals_preserved"]is True,"full archive original membership")
 need(av["decoded_zlib_originals"]==Q["decoded_zlib_originals"]and len(Q["decoded_zlib_originals"])==43 and av["complete_decoded_bytes"]==Q["decoded_bytes"]==671676225,"all43 earlier complete decoded proof identities")
 need(all(n in data and n.endswith(".zlib")for n in Q["decoded_zlib_originals"]),"every compressed original is physically read here")
 def linked(row):
  need(row["path"]in by_original,"actual record references frozen file")
  name=by_original[row["path"]];need(pin(data[name])==ident(row)==ident(Q["files"][name]),"complete linked actual record identity")
  return data[name]
 R=json.loads(data["model/REPORT.json"]);H=json.loads(data["model/HANDOFF.json"])
 need(pin(data["model/REPORT.json"])==ident(Q["model_report"]),"complete frozen model report")
 need(R["status"]=="PASS_HIGHCOMPLEX196_OWNER_SOURCE_MODEL_ONLY"and R["model_status"]=="PASS_COMPLETE_HIGHCOMPLEX_OWNER_GRAPH_ADDRESS_SCATTER_AND_FILL_MODEL"and R["controls"]==4885,"all original Owner predicates completed")
 need(R["all_inputs_unchanged"]is True and R["changed_inputs"]==[] and all(R[k]is False for k in("Torch_executed","compiler_executed","native_executed")),"actual model only with unchanged inputs")
 need(R["original196_qualification"]is None and R["source_gate_qualification"]is None,"no original native or physical SOURCE result inherited")
 need(linked(H["report"])==data["model/REPORT.json"]and H["status"]==R["status"],"complete original model handoff/report")
 spec=context["composition"]["physical_runtime"];need(spec==pin(context["after"]["source82"]["tools/current_runtime/source/runtime.hepta"]),"actual physical runtime bound")
 four=R["explicit_four_resource_refinements"];three=R["explicit_HIA_refinement"]
 need(four["logical_runtime"]==spec and four["specification"]==context["composition"]["specification"]and four["whole_inverse"]is True and four["original41_and_two_clients_unchanged"]is True,"same complete45 functions and both clients")
 need(three["original_feature38_specification"]==context["composition"]["original38_specification"]and three["original38_functions_and_two_clients_unchanged"]is True and three["primitive_whitelist_unchanged"]is True,"same complete original38 and primitive whitelist")
 prefix="actual/receipts/highcomplex196-desktop-owner-parallel45-v3/"
 receipt=json.loads(data[prefix+"RECEIPT.json"]);request=json.loads(linked(receipt["request"]));launch=json.loads(linked(receipt["launch"]));observed=json.loads(linked(receipt["observed_cgroup"]))
 need(pin(data[prefix+"RECEIPT.json"])==ident(Q["actual_receipt"]),"whole frozen actual196 receipt")
 need(receipt["exit_code"]==0 and receipt["error"]is None and receipt["supervisor_timeout"]is False and receipt["output_complete"]is True and receipt["observation_check"]is True,"actual completed original gate")
 need(receipt["timeout_seconds"]==request["timeout_seconds"]==180 and receipt["memory_max_bytes"]==request["memory_max_bytes"]==2147483648,"one original180s/2GiB total model budget")
 need(receipt["elapsed_seconds"]==178.40304332898813 and receipt["elapsed_seconds"]<180,"exact original completed total wall time")
 need(receipt["command"]==request["command"]==observed["actual_command"]and receipt["cwd"]==request["cwd"]==observed["cwd"],"actual original requested command and working directory")
 need(request["unit"]==receipt["unit"]==observed["unit"]and "--unit="+receipt["unit"]in launch["argv"],"exact actual original model unit")
 need(observed["runtime_max_seconds"]==180 and observed["memory_max"]=="2147483648"and observed["systemd_properties"]["RuntimeMaxUSec"]=="3min"and observed["systemd_properties"]["MemoryMax"]=="2147483648","live original resource envelope")
 need("--property=RuntimeMaxSec=180"in launch["argv"]and "--property=MemoryMax=2147483648"in launch["argv"]and "--property=KillMode=control-group"in launch["argv"],"original one whole-process-group resource command")
 for field in("stdout","stderr","unit_before","unit_after"):linked(receipt[field])
 need(len(linked(receipt["stderr"]))==0,"complete actual model stderr")
 execution=R["parallel_execution"];wait=json.loads(linked(execution["wait4"]));jobs=R["parallel_control_relation"]["jobs"];wl=json.loads(linked(execution["launch"]))
 need(execution["completed"]==42 and execution["errors"]==[]and len(execution["receipts"])==len(wait["waits"])==len(jobs)==42,"all42 complete original jobs")
 for key in("all42_tasks_and_all_predicates_retained","all_hia_and_model_result_cache_forbidden","each_fixture_body_and_internal_state_order_unchanged","original_all196_retained","primitive_whitelist_unchanged","stable_original_result_order"):need(execution[key]is True,"original complete model property "+key)
 need(execution["max_workers"]==execution["max_simultaneous_workers"]==wait["max_simultaneous_workers"]==4,"same original maximum four workers")
 need(execution["final_stream_lengths"]["results"]==4885 and execution["final_stream_lengths"]["fixtures"]==42,"all original complete ordered predicate outputs")
 worker_rows=[]
 for ordinal,(j,r,w)in enumerate(zip(jobs,execution["receipts"],wait["waits"])):
  need(j["ordinal"]==r["ordinal"]==w["ordinal"]==ordinal and r["phase"]==j["phase"]and r["arguments"]==j["arguments"]and r["wait4"]==w,"exact original42 ordered fixtures and waits")
  actual=json.loads(linked(r["actual"]));compressed=linked(r["result"]["file"])
  need(actual["ordinal"]==ordinal and actual["phase"]==j["phase"]and actual["arguments"]==j["arguments"]and actual["pid"]==w["pid"]and actual["ppid"]==observed["pid"],"exact original actual fixture/parent identity")
  need(actual["exit_code"]==w["exit_code"]==0 and actual["error"]is None and actual["same_total_resource_scope"]is True and actual["original_interpreter_restored"]is True and w["both_streams_EOF"]is True,"every whole original worker completed and restored")
  need(actual["initial_cgroup"]==actual["final_cgroup"]and actual["initial_cgroup"]["path"]==observed["cgroup_path"]and actual["initial_cgroup"]["memory_max"]=="2147483648","all42 original workers in the same actual total cgroup")
  need(actual["result"]==r["result"]and actual["model"]==R["parallel_control_relation"]["actual_model"],"complete original worker result and model")
  name=by_original[r["result"]["file"]["path"]];need(r["result"]["decoded"]==Q["decoded_zlib_originals"][name]and r["result"]["encoding"]=="zlib-json-utf8","all42 exact full compressed and decoded original proofs")
  linked(actual["launch"]);linked(w["stdout"]);need(linked(w["stderr"])==b"","each complete original worker stderr")
  worker_rows.append(dict(ordinal=ordinal,phase=j["phase"],arguments=j["arguments"],actual=pin(linked(r["actual"])),compressed=pin(compressed),decoded=r["result"]["decoded"],exit_code=0))
 need(linked(R["proof"]["file"])==data["model/COMPLETE_MODEL_PROOF.json.zlib"]and R["proof"]["decoded"]==Q["decoded_zlib_originals"]["model/COMPLETE_MODEL_PROOF.json.zlib"],"whole original combined proof")
 return dict(schema="r47.owner45.bound-original196-model.v1",status="PASS_BOUND_EXISTING_COMPLETE_OWNER196_MODEL_SAME45",model_report=pin(data["model/REPORT.json"]),actual_receipt=pin(data[prefix+"RECEIPT.json"]),original_archive_inputs=pin(config_raw),original_archive_verification=pin(archive_report_raw),physical_locator_map=pin(map_raw),all190_original_files=physical,original_workers=worker_rows,all43_compressed_originals_read=True,previous_all43_full_decoded_verification=Q["decoded_zlib_originals"],full_decompression_reexecuted_here=False,model_reexecuted_here=False,complete_runtime=spec,complete45_specification=four["specification"],complete38_specification=three["original_feature38_specification"],all196_original_case_members_retained=True,all4885_original_predicates_completed=True,one_original_total_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648,elapsed_seconds=receipt["elapsed_seconds"]),separate_model_gate_not_added_to_SOURCE_budget=True,original_196_native_qualification=None,cold_qualification=None,native_qualification=None)
