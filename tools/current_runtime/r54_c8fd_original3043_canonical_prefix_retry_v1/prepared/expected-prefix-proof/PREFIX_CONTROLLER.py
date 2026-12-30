"""Fixed 3043-case cast/autograd observations through native HIA; no numerical fallback."""
import ast,base64,hashlib,json,math,os,stat,struct,sys,traceback,types,warnings
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watched={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
  physical=lambda v:tuple(getattr(v,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
  before=physical(s);b=f.read();assert before==physical(os.fstat(f.fileno()))==physical(p.stat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watched[str(p)]=e;return b
def put(p,x):
 p=Path(p);b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))

def authority(a):
 six={n:read(e)for n,e in a["six"].items()};e=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
 assert e["job_id"]==a["job_id"]and e["launch_nonce"]==a["nonce"]and e["exit_code"]==0
 assert e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"]and not six["stderr.log"]
 assert w["exit_sha256"]==pin(six["exit.json"])["sha256"]
 assert all(b==a["whole_six_utf8"][n].encode()for n,b in six.items())
 assert json.loads(six["stdout.log"].splitlines()[-1])["report"]==a["report"]
 return json.loads(six["request.json"])


raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert read(q["worker"])==Path(__file__).read_bytes()
recorded_controller=read(q["original_case_controller"])
recorded_request_bytes=read(q["original_case_request"]);recorded_q=json.loads(recorded_request_bytes)
control_projection=json.loads(read(q["current_control_projection"]))
actual544=control_projection["actual_544_execution"]
assert actual544["schema"]=="r47.getw32.full3043.prior-actual-cql-custody.v1"
assert actual544["new_roles"]==["canonical","matching"]and actual544["historical_client_kind"]=="matching"
assert actual544["prior_numerical_qualification_inherited"]is False
actual544_index=json.loads(read(actual544["archive_index"]))
assert pin(read(actual544["archive_index"]))=={"bytes":212524,"sha256":"63d46010c39848ff41775c723e47fc1cdc6b5f46cef518d610e6d7a5a325f957"}
actual544_raw={name:read(row["frozen_copy"])for name,row in actual544["records"].items()}
assert set(actual544_raw)=={"controller","request","launch"}
for actual544_name,actual544_row in actual544["records"].items():
 assert actual544_index["original_files"][actual544_row["original_path"]]==dict(path=actual544_row["original_path"],**pin(actual544_raw[actual544_name]))
assert pin(actual544_raw["controller"])=={"bytes":24741,"sha256":"f9864de3db5761a89838bf8f2909bde965a77069a288b58c1585d6db1db7e0f7"}
assert pin(actual544_raw["request"])=={"bytes":38844,"sha256":"54c8f3e04412619ba37d51829f5818ffcf7abb66e73cbe027d04a8e0d9ef8661"}
assert pin(actual544_raw["launch"])=={"bytes":43078,"sha256":"3fbd58d5b8d53870274c3858044c8c759f5b4cc55b098a04e35e975ff5b8133d"}
actual544_q=json.loads(actual544_raw["request"]);actual544_launch=json.loads(actual544_raw["launch"])
assert actual544_q["client_kind"]=="matching"and actual544_launch["stdin"].encode()==actual544_raw["request"]
assert actual544_launch["args"]==["-I","-S","-B",actual544_q["worker"]["path"]]
assert actual544_launch["executable"]==actual544_q["current_source_contract"]["python_execution_mapping"]["physical"]["path"]
assert actual544_launch["timeout_seconds"]==1200 and actual544_launch["memory_max_bytes"]==4294967296
assert actual544_launch["cwd"]=="/home/qq/HeptaTorch-work"and actual544_launch["env"]=={"PYTHONHASHSEED":"0"}
assert actual544_launch["nice"]==0 and actual544_launch["cpu_quota_percent"]is None
actual544_derived=actual544_raw["controller"].decode()
for actual544_edit in control_projection["actual_544_to_current_edits"]:
 assert actual544_derived.count(actual544_edit["before"])==actual544_edit["count"]==1
 actual544_derived=actual544_derived.replace(actual544_edit["before"],actual544_edit["after"],1)
assert actual544_derived.encode()==Path(__file__).read_bytes()
for actual544_edit in reversed(control_projection["actual_544_to_current_edits"]):
 assert actual544_derived.count(actual544_edit["after"])==actual544_edit["count"]==1
 actual544_derived=actual544_derived.replace(actual544_edit["after"],actual544_edit["before"],1)
assert actual544_derived.encode()==actual544_raw["controller"]
assert control_projection["whole_before_utf8"].encode()==recorded_controller and control_projection["whole_after_utf8"].encode()==Path(__file__).read_bytes()
projected_controller=recorded_controller.decode()
for change in control_projection["edits"]:
 assert projected_controller.count(change["before"])==change["count"]
 projected_controller=projected_controller.replace(change["before"],change["after"],change["count"])
assert projected_controller.encode()==Path(__file__).read_bytes()
for change in reversed(control_projection["edits"]):
 assert projected_controller.count(change["after"])==change["count"]
 projected_controller=projected_controller.replace(change["after"],change["before"],change["count"])
assert projected_controller.encode()==recorded_controller
request_projection=json.loads(read(q["current_request_projection"]))
assert request_projection["whole_before_utf8"].encode()==recorded_request_bytes
assert request_projection["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
allowed_changed={"binding","binding_request","client_kind","client_root","cold_authority","cold_report","native","output","purpose","schema","source_index","worker","saved_axes_binding_contract"}
added_fields={"original_case_controller","original_case_request","current_control_projection","current_request_projection","current_source_contract","new_execution_contract"}
assert set(q)==set(recorded_q)|added_fields
for original_key,original_value in recorded_q.items():
 if original_key not in allowed_changed:assert q[original_key]==original_value,original_key
fresh_contract=json.loads("{\"schema\":\"r47.cast-autograd.independent-new-execution-contract.v1\",\"kind\":\"full3043\",\"original_controller\":{\"bytes\":14916,\"sha256\":\"86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e\"},\"original_requests\":{\"matching\":{\"bytes\":33784,\"sha256\":\"2406e578c72dac395e8dc2b99ec9b6001fe8c1db14812cdba976ca596d26a283\"}},\"unchanged_original_functions_and_classes\":13,\"unchanged_whole_numerical_owner_tail\":{\"bytes\":9567,\"sha256\":\"fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5\"},\"reference_population\":3043,\"selected_population\":3043,\"missing_historical_proofs_at_preparation\":[{\"bytes\":104297,\"path\":\"/home/qq/HeptaTorch-work/r47-complex-identity-grad-version-precision-v1/full3043-controls-v1/COMPLETE_CONTROL_FORWARD_INVERSE.json\",\"sha256\":\"9817bd1572483672140c961689c3dc2aa26b4c9fd413f917b1cae148b14526a6\"}],\"old_pending_handoff\":{\"path\":\"/home/qq/HeptaTorch-work/r47-complex-leaf-version-current-precision-v1/native-controls-pending-v1/HANDOFF.json\",\"bytes\":6507,\"sha256\":\"3b34cdc4f2019cb29eeb3ae53477308366cd3a9b249be78c2fc8a712dce9b2d4\"},\"old_pending_contract_preserved\":true,\"historical_archives_restored\":false,\"historical_execution_qualification_transferred\":false,\"original_jobs_restarted\":false,\"independent_new_native_execution_requested\":true,\"original_reference_authority_required\":true,\"original_watched_terminal_recheck_required\":true,\"timeout_seconds\":1200,\"memory_max_bytes\":4294967296}")
assert q["new_execution_contract"]==fresh_contract
assert control_projection["schema"]=="r47.cast-autograd.independent-new-controller-inverse.v1"and control_projection["contract"]==fresh_contract
assert pin(recorded_controller)==fresh_contract["original_controller"]
assert q["client_kind"]in("canonical","matching")
# Both new roles derive from the complete original matching request; no historical canonical execution is claimed.
assert pin(recorded_request_bytes)==fresh_contract["original_requests"]["matching"]
assert q["schema"]=="r47.capacity.independent-full3043.request.v1"
assert q["purpose"]=="Independent new full3043 execution; original observations and Owner preserved; historical archive recovery and qualification are not claimed."
read(fresh_contract["old_pending_handoff"])
original_lines=recorded_controller.decode().splitlines(keepends=True)
current_lines=Path(__file__).read_text().splitlines(keepends=True)
original_definitions={node.name:"".join(original_lines[node.lineno-1:node.end_lineno]) for node in ast.parse(recorded_controller).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
current_definitions={node.name:"".join(current_lines[node.lineno-1:node.end_lineno]) for node in ast.parse(Path(__file__).read_bytes()).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
assert len(original_definitions)==13 and current_definitions==original_definitions
tail_anchor=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
current_controller=Path(__file__).read_bytes()
assert recorded_controller.count(tail_anchor)==current_controller.count(tail_anchor)==1
original_tail=recorded_controller[recorded_controller.index(tail_anchor)+1:]
current_tail=current_controller[current_controller.index(tail_anchor)+1:]
assert current_tail==original_tail and pin(original_tail)==fresh_contract["unchanged_whole_numerical_owner_tail"]
assert request_projection["schema"]=="r47.cast-autograd.independent-new-request-inverse.v1"
assert request_projection["whole_after_without_projection_pin_utf8"].encode()==enc(request_projection["after_without_projection_pin"])
request_forward=dict(recorded_q)
for change in request_projection["field_changes"]:
 assert set(change)=={"key","before","after"}and change["key"]in allowed_changed
 assert request_forward[change["key"]]==change["before"]
 request_forward[change["key"]]=change["after"]
assert set(request_projection["added_fields"])==added_fields-{"current_request_projection"}
for name,value in request_projection["added_fields"].items():
 assert name not in request_forward;request_forward[name]=value
assert request_forward==request_projection["after_without_projection_pin"]
request_backward=dict(request_forward)
for name,value in request_projection["added_fields"].items():
 assert request_backward.pop(name)==value
for change in reversed(request_projection["field_changes"]):
 assert request_backward[change["key"]]==change["after"];request_backward[change["key"]]=change["before"]
assert request_backward==recorded_q
actual544_allowed={"binding","binding_request","client_kind","client_root","cold_authority","cold_report","current_control_projection","current_source_contract","native","original_case_controller","original_case_request","output","source_index","worker"}
assert request_projection["actual_544_request"]==actual544["records"]["request"]["frozen_copy"]
actual544_forward=dict(actual544_q);actual544_prior_projection=actual544_forward.pop("current_request_projection")
actual544_changes=request_projection["actual_544_field_changes"]
assert len({change["key"]for change in actual544_changes})==len(actual544_changes)
for change in actual544_changes:
 assert set(change)=={"key","before","after"}and change["key"]in actual544_allowed
 assert actual544_forward[change["key"]]==change["before"]
 actual544_forward[change["key"]]=change["after"]
assert actual544_forward=={k:v for k,v in q.items()if k!="current_request_projection"}
for change in reversed(actual544_changes):
 assert actual544_forward[change["key"]]==change["after"]
 actual544_forward[change["key"]]=change["before"]
actual544_forward["current_request_projection"]=actual544_prior_projection
assert actual544_forward==actual544_q
put(O/"NEW_EXECUTION_CONTRACT.json",dict(fresh_contract,original_case_controller=q["original_case_controller"],original_case_request=q["original_case_request"],current_controller=q["worker"],current_control_projection=q["current_control_projection"],current_request_projection=q["current_request_projection"],current_request=dict(path=str(O/"REQUEST.raw.json"),**pin(raw)),source_index=q["source_index"],cold_report=q["cold_report"],native=q["native"],reference=q["reference"],plan=q["plan"],whole_original_numerical_tail_equal=True,python_execution_mapping=q["current_source_contract"]["python_execution_mapping"]))
assert q["current_source_contract"]["ready"]is True
assert q["current_source_contract"]["operator_execution"]is True
assert q["current_source_contract"]["timeout_seconds"]==1200 and q["current_source_contract"]["memory_max_bytes"]==4294967296
assert q["current_source_contract"]["original_observations_comparison_owner_and_population_unchanged"]is True
python_map=q["current_source_contract"]["python_execution_mapping"]
assert python_map==json.loads("{\"schema\":\"r47.same-interpreter-explicit-physical-location.v1\",\"historical\":{\"bytes\":31062600,\"path\":\"/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/complete-prefix-v2/prefix/bin/python3.12\",\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"physical\":{\"bytes\":31062600,\"path\":\"/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12\",\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"stdlib_preflight_actual\":{\"path\":\"/home/qq/HeptaTorch-work/r47-post-generic-original318-numeric-v1/managed-python-stdlib-preflight-v1/ACTUAL.json\",\"bytes\":1115,\"sha256\":\"1abc6979d80c588bbead0b156098cbe2ba696aacea7a63a6145cc13612ee07e2\"},\"stdlib_preflight_report\":{\"bytes\":72588,\"path\":\"/home/qq/HeptaTorch-work/r47-post-generic-original318-numeric-v1/managed-python-stdlib-preflight-v1/stdout.log\",\"sha256\":\"85065b24f33fffbec02128e561a0dcbf9c7076330f0b62d337b0f6bf6b256295\"},\"interpreter_bytes_sha256_equal\":true,\"historical_launch_unchanged\":true,\"old_prefix_modified\":false}")
assert q["python"]==python_map["historical"]
assert {k:python_map["physical"][k]for k in("bytes","sha256")}=={k:q["python"][k]for k in("bytes","sha256")}
assert str(Path(sys.executable).absolute())==python_map["physical"]["path"]
read(python_map["physical"])
python_actual=json.loads(read(python_map["stdlib_preflight_actual"]))
python_stdlib=json.loads(read(python_map["stdlib_preflight_report"]))
assert python_actual["status"]=="PASS"and python_actual["exit_code"]==0 and python_actual["stdout"]==python_map["stdlib_preflight_report"]
assert python_actual["native_executed"]is False and python_actual["Torch_executed"]is False and read(python_actual["stderr"])==b""
python_probe_request=json.loads(read(python_actual["request"]))
assert python_probe_request["command"][:4]==[python_map["physical"]["path"],"-I","-S","-B"]and python_probe_request["env"]=={"PYTHONHASHSEED":"0"}
assert python_stdlib["status"]=="PASS_FIXED_PYTHON_REQUIRED_STDLIB_IMPORTS"and python_stdlib["python"]==python_map["physical"]
assert python_stdlib["all_existing_original_counterparts_exact"]is True and python_stdlib["original_missing_modules"]==[]
assert len(python_stdlib["requested_modules"])==32 and len(python_stdlib["loaded_module_files"])==75
assert python_stdlib["native_executed"]is False and python_stdlib["Torch_executed"]is False
for python_row in python_stdlib["loaded_module_files"]:
 assert python_row["original_counterparts"]and all({k:e[k]for k in("bytes","sha256")}==python_row["identity"]for e in python_row["original_counterparts"])
 read(dict(path=python_row["path"],**python_row["identity"]))
assert pin(Path(sys.executable).read_bytes())=={k:q["python"][k]for k in("bytes","sha256")}
oldworker=read(q["original_worker"]);projection=json.loads(read(q["whole_control_projection"]))
assert projection["controller"]["whole_before_utf8"].encode()==oldworker and projection["controller"]["whole_after_utf8"].encode()==recorded_controller
previous_controller=read(q["previous_cast_controller"]);previous_request=read(q["previous_cast_request"])
assert fresh_contract["missing_historical_proofs_at_preparation"]==[q["cast_controller_request_inverse"]]
# This new execution binds the complete original controller/request directly. The missing predecessor proof remains unverified.
original_run=json.loads(read(q["original_native_actual_request"]))
assert original_run["executable"]==q["python"]["path"]and original_run["args"]==["-I","-S","-B",q["original_worker"]["path"]]
assert original_run["timeout_seconds"]==1200 and original_run["memory_max_bytes"]==4294967296 and original_run["env"]=={"PYTHONHASHSEED":"0"}and original_run["cwd"]=="/home/qq/HeptaTorch-work"and original_run["nice"]==0 and original_run["cpu_quota_percent"]is None
ra=authority(q["reference_authority"]);assert ra["timeout_seconds"]==300 and ra["memory_max_bytes"]==4294967296
assert ra["args"]==["-I","-S","-B",q["reference_controller"]["path"]]
ref=json.loads(read(q["reference"]));assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
assert ref["controller"]==q["reference_controller"]and ref["common"]==q["common"]and ref["plan"]==q["plan"]
assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())and not ref["native_executed"]
plan=json.loads(read(q["plan"]));expected=json.loads(read(ref["observations"]))
assert len(plan["cases"])==len(expected)==plan["counts"]["cases"]==3043
assert [r["case_id"]for r in expected]==[c["id"]for c in plan["cases"]]==list(range(3043))
binding=types.ModuleType("rankn_to_bound_candidate");binding.__file__=q["binding"]["path"];exec(compile(read(q["binding"]),binding.__file__,"exec"),binding.__dict__)
bq=json.loads(read(q["binding_request"]));ix,bound_fact=binding.verify(read,bq)
assert bq["source_index"]==q["source_index"];assert ix==json.loads(read(q["source_index"]))
assert bq["native"]==q["native"]and bq["cold_report"]==q["cold_report"]
current_source_cold=json.loads(read(bq["source_cold_endpoint"]))
assert current_source_cold["cold_authority"]==q["cold_authority"]
assert bound_fact["all65_record_bytes_checked"]and bound_fact["all_stack_paths_recomputed"]
assert bound_fact["complete_current_clients"]["all28_whole_files_checked"]and bound_fact["complete_current_clients"]["separate_post_cold_overlay"]is False
cold=json.loads(read(q["cold_report"]));assert cold["native"]==q["native"]and cold["source_index"]==q["source_index"]
assert cold["status"]==q["current_source_contract"]["cold_status"]
read(q["native"]);client14=ix["canonical_client14"if q["client_kind"]=="canonical"else"client14"]
assert len(client14)==14 and bound_fact["status"]==q["current_source_contract"]["binding_status"]
assert q["client_kind"]in("canonical","matching"),"explicit current full3043 client role"
client_overlay_fact={"status":"PASS_CURRENT_FINAL_CLIENT14_FROM_EXACT_SOURCE_INDEX","source_index":q["source_index"],"complete_candidate_binding":bound_fact,"additional_client_overlay_applied":False}
for rel,e in client14.items():
 assert e["path"]==str(Path(q["client_root"])/rel);read(e)
for e in q["owner_dependencies"].values():read(e)
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
