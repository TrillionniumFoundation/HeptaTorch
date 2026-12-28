"""Paired address-inline query original128 CPU diagnostic; original reference, observer, Owner and replay retained."""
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
fresh_contract=json.loads("{\"historical_archives_restored\":false,\"historical_execution_qualification_transferred\":false,\"independent_new_native_execution_requested\":true,\"kind\":\"diagnostic128\",\"memory_max_bytes\":4294967296,\"missing_historical_proofs_at_preparation\":[{\"bytes\":104297,\"path\":\"/home/qq/HeptaTorch-work/r47-complex-identity-grad-version-precision-v1/full3043-controls-v1/COMPLETE_CONTROL_FORWARD_INVERSE.json\",\"sha256\":\"9817bd1572483672140c961689c3dc2aa26b4c9fd413f917b1cae148b14526a6\"}],\"old_pending_contract_preserved\":true,\"old_pending_handoff\":{\"bytes\":6507,\"path\":\"/home/qq/HeptaTorch-work/r47-complex-leaf-version-current-precision-v1/native-controls-pending-v1/HANDOFF.json\",\"sha256\":\"3b34cdc4f2019cb29eeb3ae53477308366cd3a9b249be78c2fc8a712dce9b2d4\"},\"original_controller\":{\"bytes\":14916,\"sha256\":\"86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e\"},\"original_jobs_restarted\":false,\"original_reference_authority_required\":true,\"original_requests\":{\"matching\":{\"bytes\":33784,\"sha256\":\"2406e578c72dac395e8dc2b99ec9b6001fe8c1db14812cdba976ca596d26a283\"}},\"original_watched_terminal_recheck_required\":true,\"reference_population\":3043,\"schema\":\"r47.original3043.independent128-cpu-diagnostic-contract.v1\",\"selected_population\":128,\"timeout_seconds\":1200,\"unchanged_original_functions_and_classes\":13,\"unchanged_whole_numerical_owner_tail\":{\"bytes\":9567,\"sha256\":\"fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5\"},\"selected_case_ids\":[512,513,514,515,516,517,518,519,520,521,522,523,524,525,526,527,528,529,530,531,532,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,554,555,556,557,558,559,560,561,562,563,564,565,566,567,568,569,570,571,572,573,574,575,576,577,578,579,580,581,582,583,584,585,586,587,588,589,590,591,592,593,594,595,596,597,598,599,600,601,602,603,604,605,606,607,608,609,610,611,612,613,614,615,616,617,618,619,620,621,622,623,624,625,626,627,628,629,630,631,632,633,634,635,636,637,638,639],\"parent_full3043_result\":\"TIMEOUT\",\"full3043_qualification\":false,\"instrumentation\":\"external original base exchange /proc child ticks plus original Owner and graph synchronization wrappers\"}")
assert q["new_execution_contract"]==fresh_contract
assert control_projection["schema"]=="r47.cast-autograd.independent-new-controller-inverse.v1"and control_projection["contract"]==fresh_contract
assert pin(recorded_controller)==fresh_contract["original_controller"]
assert q["client_kind"]in("canonical","matching")
# Both new roles derive from the complete original matching request; no historical canonical execution is claimed.
assert pin(recorded_request_bytes)==fresh_contract["original_requests"]["matching"]
assert q["schema"]=="r47.original128.cpu-diagnostic.request.v1"
assert q["purpose"]=="Independent CPU diagnostic of original case IDs 512..639; full Owner and whole replay preserved; no full3043 qualification."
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
diagnostic_relation=control_projection["diagnostic_from_original3043"]
assert diagnostic_relation["schema"]=="r47.original128.complete-controller-diagnostic-inverse.v1"
diagnostic_parent=read(q["current_source_contract"]["diagnostic"]["parent_controller"])
assert pin(diagnostic_parent)=={"bytes":29175,"sha256":"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"}
assert diagnostic_relation["whole_before_utf8"].encode()==diagnostic_parent and diagnostic_relation["whole_after_utf8"].encode()==current_controller
diagnostic_reversed=current_controller.decode()
for diagnostic_change in reversed(diagnostic_relation["edits"]):
 assert diagnostic_change["count"]==1 and diagnostic_reversed.count(diagnostic_change["after"])==1
 diagnostic_reversed=diagnostic_reversed.replace(diagnostic_change["after"],diagnostic_change["before"],1)
assert diagnostic_reversed.encode()==diagnostic_parent
diagnostic_forward=diagnostic_parent.decode()
for diagnostic_change in diagnostic_relation["edits"]:
 assert diagnostic_forward.count(diagnostic_change["before"])==1
 diagnostic_forward=diagnostic_forward.replace(diagnostic_change["before"],diagnostic_change["after"],1)
assert diagnostic_forward.encode()==current_controller
physical_diagnostic_tail=current_tail
current_tail=diagnostic_parent[diagnostic_parent.index(tail_anchor)+1:]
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
actual544_allowed={"binding","binding_request","client_kind","client_root","cold_authority","cold_report","current_control_projection","current_source_contract","native","original_case_controller","original_case_request","output","source_index","worker","schema","purpose","new_execution_contract"}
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
put(O/"NEW_EXECUTION_CONTRACT.json",dict(fresh_contract,original_case_controller=q["original_case_controller"],original_case_request=q["original_case_request"],current_controller=q["worker"],current_control_projection=q["current_control_projection"],current_request_projection=q["current_request_projection"],current_request=dict(path=str(O/"REQUEST.raw.json"),**pin(raw)),source_index=q["source_index"],cold_report=q["cold_report"],native=q["native"],reference=q["reference"],plan=q["plan"],whole_original_numerical_tail_equal=False,whole_parent_numerical_tail_exactly_recovered=True,diagnostic_only=True,python_execution_mapping=q["current_source_contract"]["python_execution_mapping"]))
assert q["current_source_contract"]["ready"]is True
assert q["current_source_contract"]["operator_execution"]is True
assert q["current_source_contract"]["timeout_seconds"]==1200 and q["current_source_contract"]["memory_max_bytes"]==4294967296
assert q["current_source_contract"]["original_observations_comparison_owner_and_population_unchanged"]is False
assert q["current_source_contract"]["original_observations_comparer_owner_methods_unchanged"]is True
assert q["current_source_contract"]["complete_original3043_checked_before_selection"]is True
diagnostic_inputs=q["current_source_contract"]["diagnostic"]
assert diagnostic_inputs["schema"]=="r47.original128.frozen-diagnostic-inputs.v1"
assert diagnostic_inputs["selected_case_ids"]==fresh_contract["selected_case_ids"]==list(range(512,640))
assert diagnostic_inputs["native"]==q["native"]and diagnostic_inputs["source_index"]==q["source_index"]
assert diagnostic_inputs["physical_clients_unchanged"]is True and diagnostic_inputs["original_helper_definitions"]==13
assert diagnostic_inputs["original_capture_timeout_seconds"]==30 and diagnostic_inputs["original_replay_timeout_seconds"]==10
assert diagnostic_inputs["new_native_probes"]==0 and diagnostic_inputs["original_full3043_qualification"]is False
diagnostic_observer_raw=read(diagnostic_inputs["observer"])
assert pin(diagnostic_observer_raw)=={"bytes":14382,"sha256":"ec243eeb8fc9bab0376be082339301dcbf9ef1bc94ee5479788c360b74261d2f"}
assert diagnostic_inputs["original_capture_frames"]==91692 and set(diagnostic_inputs["original_capture"])=={"requests.frames.bin","responses.frames.bin"}
for diagnostic_wire in diagnostic_inputs["original_capture"].values():read(diagnostic_wire)
baseline_diagnostic_controller=read(diagnostic_inputs["baseline_controller"])
assert pin(baseline_diagnostic_controller)=={"bytes":35603,"sha256":"71fc38eb5348e34d32b12d4d26d15305668ebde10c21cf3f2c15f9f9d9b570ab"}
paired_controller_relation=control_projection["paired_from_original128"]
assert paired_controller_relation["whole_before_utf8"].encode()==baseline_diagnostic_controller and paired_controller_relation["whole_after_utf8"].encode()==current_controller
paired_controller_forward=baseline_diagnostic_controller.decode()
for paired_change in paired_controller_relation["edits"]:
 assert paired_change["count"]==1 and paired_controller_forward.count(paired_change["before"])==1
 paired_controller_forward=paired_controller_forward.replace(paired_change["before"],paired_change["after"],1)
assert paired_controller_forward.encode()==current_controller
for paired_change in reversed(paired_controller_relation["edits"]):
 assert paired_controller_forward.count(paired_change["after"])==1
 paired_controller_forward=paired_controller_forward.replace(paired_change["after"],paired_change["before"],1)
assert paired_controller_forward.encode()==baseline_diagnostic_controller
baseline_diagnostic_request_raw=read(diagnostic_inputs["baseline_request"])
assert pin(baseline_diagnostic_request_raw)=={"bytes":44177,"sha256":"f6b2c2a632343d8049d3ad414551154992e3a4c62cbe968e040975b7ea5e13fb"}
baseline_diagnostic_request=json.loads(baseline_diagnostic_request_raw)
paired_request_relation=request_projection["paired_from_original128"]
assert paired_request_relation["whole_before_utf8"].encode()==baseline_diagnostic_request_raw
assert paired_request_relation["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
paired_forward=dict(baseline_diagnostic_request);paired_original_projection=paired_forward.pop("current_request_projection")
assert len({x["key"]for x in paired_request_relation["changes"]})==len(paired_request_relation["changes"])
paired_allowed={"binding","binding_request","client_root","cold_authority","cold_report","current_control_projection","current_source_contract","native","output","source_index","worker"}
for paired_change in paired_request_relation["changes"]:
 assert set(paired_change)=={"key","before","after"}and paired_change["key"]in paired_allowed
 assert paired_forward[paired_change["key"]]==paired_change["before"];paired_forward[paired_change["key"]]=paired_change["after"]
assert paired_forward=={k:v for k,v in q.items()if k!="current_request_projection"}
for paired_change in reversed(paired_request_relation["changes"]):
 assert paired_forward[paired_change["key"]]==paired_change["after"];paired_forward[paired_change["key"]]=paired_change["before"]
paired_forward["current_request_projection"]=paired_original_projection
assert paired_forward==baseline_diagnostic_request
parent_diagnostic_request=json.loads(read(diagnostic_inputs["parent_request"]))
assert parent_diagnostic_request["source_index"]==baseline_diagnostic_request["source_index"]and parent_diagnostic_request["native"]==baseline_diagnostic_request["native"]
for diagnostic_unchanged in("client_kind","client_root","binding","binding_request","cold_report","cold_authority","plan","reference","reference_authority","owner_dependencies","fixed_reference_controller","strict_comparer","common","python"):
 assert parent_diagnostic_request[diagnostic_unchanged]==baseline_diagnostic_request[diagnostic_unchanged]
for paired_unchanged in set(baseline_diagnostic_request)-paired_allowed-{"current_request_projection"}:
 assert baseline_diagnostic_request[paired_unchanged]==q[paired_unchanged]
assert diagnostic_inputs["paired_candidate_schema"]=="r47.query96.address-combined.original128.paired-source-change.v1"
assert diagnostic_inputs["original128_baseline_qualification_transferred"]is False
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
paired_baseline_index=json.loads(read(diagnostic_inputs["baseline_source_index"]))
assert {k:diagnostic_inputs["baseline_source_index"][k]for k in("bytes","sha256")}=={k:baseline_diagnostic_request["source_index"][k]for k in("bytes","sha256")}
for paired_client_group in("client14","canonical_client14"):
 assert len(ix[paired_client_group])==len(paired_baseline_index[paired_client_group])==14
 assert {n:{k:e[k]for k in("bytes","sha256")}for n,e in ix[paired_client_group].items()}=={n:{k:e[k]for k in("bytes","sha256")}for n,e in paired_baseline_index[paired_client_group].items()}
assert q["source_index"]!=baseline_diagnostic_request["source_index"]and q["native"]!=baseline_diagnostic_request["native"]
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
full_original_plan=plan;full_original_expected=expected
plan=dict(full_original_plan,cases=full_original_plan["cases"][512:640],scope="Independent original128 CPU diagnostic, not full3043 qualification")
expected=full_original_expected[512:640]
assert [case["id"]for case in plan["cases"]]==[value["case_id"]for value in expected]==diagnostic_inputs["selected_case_ids"]
assert len(plan["cases"])==len(expected)==128
put(O/"DIAGNOSTIC_SELECTION.json",dict(schema="r47.original128.exact-selection.v1",ids=diagnostic_inputs["selected_case_ids"],original_plan=q["plan"],original_reference_observations=ref["observations"],cases=plan["cases"],expected=expected,original_order=True,original_population=3043,full3043_qualification=False))
batch_size=128;expected_native_sessions=(len(plan["cases"])+batch_size-1)//batch_size
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<2*expected_native_sessions and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]
  assert args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network execution")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as L
op=q["owner_dependencies"]["observer"];OWNER=types.ModuleType("rankn_to_original_owner");OWNER.__file__=op["path"];exec(compile(read(op),op["path"],"exec"),OWNER.__dict__)
DIAGNOSTIC=types.ModuleType("original128_external_cpu_observer");DIAGNOSTIC.__file__=diagnostic_inputs["observer"]["path"]
exec(compile(read(diagnostic_inputs["observer"]),DIAGNOSTIC.__file__,"exec"),DIAGNOSTIC.__dict__)
diagnostic_observer=DIAGNOSTIC.Observer(L,OWNER,O/"diagnostic")
def terminal(p):
 t=json.loads(p.read_bytes())
 assert t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[]
 assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
 return t
def replay():
 src=batch_root/"native";dst=batch_root/"replay";wire=(src/"requests.frames.bin").read_bytes();at=count=0
 with OWNER.replay_type(L.NativeSession)(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=dst,timeout=10)as s:
  while at<len(wire):
   magic,n=struct.unpack_from("<8sQ",wire,at);assert magic==b"HTOWNR01"and at+16+n<=len(wire)
   body=wire[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except L.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=count,owner_reads=r["reads"],all_wire_bytes_equal=True,owner=r,terminal=terminal(dst/"transport.json"))

def original_function(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(nodes)==1
 n=nodes[0];return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])

functions={n:original_function(reference_code,n)for n in("need","atom","scalar","error","warnrows","observe")}
strict_body=original_function(comparer_code,"diff")
for s in functions.values():exec(compile(s,q["fixed_reference_controller"]["path"],"exec"),globals())
exec(compile(strict_body,q["strict_comparer"]["path"],"exec"),globals())
exec(compile(read(q["common"]),q["common"]["path"],"exec"),globals())
class NativeAPI:
 def dtype(self,name):return getattr(L,name)
 def memory_format(self,name):return getattr(L,name)
 def no_grad(self):return L.no_grad()
 def is_tensor(self,v):return isinstance(v,L.Tensor)
 def option_text(self,v):return str(v)
 def source(self,c):
  root=session.from_bytes(bytes.fromhex(c["raw_hex"]),tuple(c["base_shape"]),dtype=self.dtype(c["source"]),requires_grad=c["requires_grad"])
  x=root
  if c["as_strided"]is not None:
   a=c["as_strided"];x=x.as_strided(tuple(a["shape"]),tuple(a["strides"]),a["offset"])
  elif c["permutation"]!=list(range(c["rank"])):x=x.permute(tuple(c["permutation"]))
  return root,x
 def seed(self,a):
  return session.from_bytes(bytes.fromhex(a["seed_raw_hex"]),tuple(a["seed_shape"]),dtype=self.dtype(a["seed_dtype"]))
 def snapshot(self,x):
  m=x.metadata()
  return {"dtype":"torch."+m.dtype.name,"shape":list(m.shape),"strides":list(m.strides),"requires_grad":bool(m.requires_grad),"is_leaf":bool(m.is_leaf),"version":m.version,"storage_offset":m.storage_offset_bytes//m.dtype.itemsize,"raw_hex":x.to_bytes().hex()}
 def shared_storage(self,x,y):return x.metadata().storage_id==y.metadata().storage_id
 def checkpoint(self,case_id,label):
  result=collector.capture("case-"+str(case_id)+"-"+label)["record"]
  checkpoints.append({"case_id":case_id,"label":label,"owner":result,"frame":session.native._completed})

api=NativeAPI();L.set_warn_always(True);assert L.is_warn_always_enabled() is True
put(O/"ORIGINAL_FUNCTION_CUSTODY.json",{"fixed_reference_controller":q["fixed_reference_controller"],"functions":functions,"strict_comparer":q["strict_comparer"],"whole_original_diff":strict_body,"whole_common":read(q["common"]).decode(),"original_native_worker":q["original_worker"],"unchanged_owner_functions":{n:original_function(oldworker.decode(),n)for n in("terminal","replay","release_since","open_batch","close_batch")},"numeric_fallback":False,"numeric_or_diagnostic_normalization":False})
observations=[];differences=[];evidence=[];batches=[];checkpoints=[];held=[];session=collector=None;batch_root=None
counts={"cases":len(plan["cases"]),"observed":0,"matched":0,"mismatched":0,"fields":0,"values":0,"errors":0}
report={"schema":"heptatorch.cast-autograd-native.r46.v1","status":"RUNNING","purpose":q["purpose"],"reference":q["reference"],"reference_authority":q["reference_authority"],"source_index":q["source_index"],"static_binding":bound_fact,"cold_report":q["cold_report"],"native":q["native"],"client_kind":q["client_kind"],"client14":client14,"client_overlay":client_overlay_fact,"plan":q["plan"],"common":q["common"],"strict_comparer":q["strict_comparer"],"counts":counts,"batches":batches,"batch_size":batch_size,"expected_native_sessions":expected_native_sessions,"Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,"full_PyTorch_qualification":False,"upstream_original_pass_count":None,"scope":plan["scope"]}
def release_since(mark):
 for t in reversed(held[mark:]):
  if not t._released:t.release()
def open_batch(label):
 global session,collector,held,batch_root
 assert session is None and collector is None
 held=[];batch_root=O/"batches"/("%04d"%len(batches))
 session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=batch_root/"native",timeout=30)
 wrap=session._wrap
 def traced_wrap(response,*,rankn=False):
  t=wrap(response,rankn=rankn);held.append(t);return t
 session._wrap=traced_wrap
 root=session.tensor(1.0,dtype=L.float32);collector=OWNER.Collector(session.native,batch_root/"native"/"owners");collector.bind_root(root._handle)
 batches.append(dict(index=len(batches),label=label,root=str(batch_root),first_child=len(children)-1,status="RUNNING"))
def close_batch():
 global session,collector
 release_since(0);r=batches[-1];r["audit_after_release"]=session.audit();r["owner_summary"]=collector.finish_after_release();session.close()
 r["native_terminal"]=terminal(batch_root/"native"/"transport.json");r["replay"]=replay()
 assert len(children)==r["first_child"]+2
 r["status"]="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY";session=collector=None

try:
 for c,want in zip(plan["cases"],expected):
  if session is None:open_batch("case-"+str(c["id"]))
  mark=len(held);label="case-"+str(c["id"]);owner_before=collector.capture(label+"-before")["record"];first=session.native._completed
  got=observe_case(c,api);last=session.native._completed;owner_after=collector.capture(label+"-after")["record"]
  release_since(mark);owner_release=collector.capture(label+"-released")["record"]
  ds=diff(want,got);observations.append(got)
  if ds:differences.append({"case":c,"fields":ds,"expected":want,"actual":got})
  counts["observed"]+=1;counts["matched"if not ds else"mismatched"]+=1;counts["fields"]+=len(ds);counts["values"if got["kind"]=="value"else"errors"]+=1
  evidence.append({"case_id":c["id"],"owner_before":owner_before,"owner_after":owner_after,"owner_released":owner_release,"frames":{"start":first,"end":last},"matched":not ds})
  if (c["id"]+1)%batch_size==0 or c["id"]+1==len(expected):
   close_batch();print(json.dumps({"stage":"batch_complete","batch":len(batches),"observed":counts["observed"],"matched":counts["matched"],"mismatched":counts["mismatched"]},sort_keys=True),flush=True)
 assert session is None and collector is None and len(batches)==expected_native_sessions and len(children)==2*expected_native_sessions
 assert all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for b in batches)
 assert counts["observed"]==counts["cases"]==128 and [row["case_id"]for row in observations]==list(range(512,640))
 report["status"]="PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY"if counts["mismatched"]==0 else"FAIL_ORIGINAL128_DIAGNOSTIC_DIFFERENCES"
except BaseException as exc:report.update(status="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION",failure=error(exc),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as exc:report["cleanup_failure"]=error(exc)
try:
 diagnostic_measurement=diagnostic_observer.finish()
 if report["status"]in("PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY","FAIL_ORIGINAL128_DIAGNOSTIC_DIFFERENCES"):
  assert len(batches)==1 and session is None and collector is None
  for diagnostic_name,diagnostic_wire in diagnostic_inputs["original_capture"].items():
   assert (Path(batches[0]["root"])/"native"/diagnostic_name).read_bytes()==read(diagnostic_wire),"instrumented capture must equal complete original fifth-batch wire"
  diagnostic_measurement["complete_original_fifth_batch_wire_equal"]=True
  diagnostic_measurement["original_wire"]=diagnostic_inputs["original_capture"]
 report["diagnostic_measurement"]=put(O/"DIAGNOSTIC_CPU_REPORT.json",diagnostic_measurement)
 if diagnostic_measurement["status"]!="PASS_DIAGNOSTIC_MEASUREMENT_COLLECTION_ONLY":
  report["numerical_status_before_measurement_failure"]=report["status"];report["status"]="FAIL_ORIGINAL128_DIAGNOSTIC_MEASUREMENT"
except BaseException as diagnostic_failure:
 report["diagnostic_failure"]=error(diagnostic_failure);report["numerical_status_before_measurement_failure"]=report["status"];report["status"]="FAIL_ORIGINAL128_DIAGNOSTIC_MEASUREMENT"
report.update(schema="r47.original128.diagnostic-result.v1",full3043_qualification=False,original_full3043_result="TIMEOUT",selected_original_case_ids=list(range(512,640)),instrumented_diagnostic_only=True)
report["actual_children"]=children;report["observations"]=put(O/"OBSERVATIONS.json",observations);report["differences"]=put(O/"DIFFERENCES.json",differences);report["evidence"]=put(O/"EVIDENCE.json",evidence);report["autograd_owner_checkpoints"]=put(O/"AUTOGRAD_OWNER_CHECKPOINTS.json",checkpoints)
assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched;report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":counts,"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY"else 1)
