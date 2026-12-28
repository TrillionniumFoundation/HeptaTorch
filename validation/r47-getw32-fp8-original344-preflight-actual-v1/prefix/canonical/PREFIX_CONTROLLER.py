"""Original 344-case tracked real-source cast subset of fixed3043; original numerical and Owner functions preserved."""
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
def read_restored_header(e):
 row=restored_header_map["members"].get(e["path"])
 if row is None:return read(e)
 assert {k:e[k]for k in("path","bytes","sha256")}==row["original"]
 return read(row["current"])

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


raw=sys.stdin.buffer.read();execution=json.loads(raw);O=Path(execution["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert execution["schema"]=="r47.real344-complex-original344-native-request.v1"
assert execution["client_kind"]in("canonical","matching")
assert execution["original_resources"]=={"timeout_seconds":1200,"memory_max_bytes":4294967296,"cwd":"/home/qq/HeptaTorch-work","env":{"PYTHONHASHSEED":"0"},"batch_size":128,"native_timeout_seconds":30,"replay_timeout_seconds":10}
original_read=read
input_rebindings=execution["read_rebindings"]
for original_path,row in input_rebindings.items():
 assert row["original"]["path"]==original_path
 assert {k:row["original"][k]for k in("bytes","sha256")}=={k:row["current"][k]for k in("bytes","sha256")}
def read_current_exact(e):
 row=input_rebindings.get(e["path"])
 if row is None:return original_read(e)
 assert {k:e[k]for k in("path","bytes","sha256")}==row["original"]
 return original_read(row["current"])
read=read_current_exact
current_controller=read(execution["worker"])
assert current_controller==Path(__file__).read_bytes()
frozen_controller=read(execution["original_worker"])
frozen_request_raw=read(execution["original_request"]);q=json.loads(frozen_request_raw)
control_inverse=json.loads(read(execution["controller_inverse"]))
assert control_inverse["whole_before_utf8"].encode()==frozen_controller
assert control_inverse["whole_after_utf8"].encode()==current_controller
assert pin(frozen_controller)=={k:control_inverse["before"][k]for k in("bytes","sha256")}
assert pin(current_controller)=={k:control_inverse["after"][k]for k in("bytes","sha256")}
restored=frozen_controller.decode()
for change in control_inverse["exact_edits"]:
 assert restored.count(change["before"])==1
 restored=restored.replace(change["before"],change["after"],1)
assert restored.encode()==current_controller
for change in reversed(control_inverse["exact_edits"]):
 assert restored.count(change["after"])==1
 restored=restored.replace(change["after"],change["before"],1)
assert restored.encode()==frozen_controller
assert pin(frozen_controller)=={"bytes":29306,"sha256":"f9b5c6b16150d4a929f886c90785907472c52edd2fe6ace92689d9bae9e6f14e"}
assert pin(frozen_request_raw)=={"bytes":67821,"sha256":"3ca08e3e066c1c0334948471cc6669f94874a6e35493953b3bc61c46c066fe58"}
for name,expected_pin in control_inverse["original_functions"].items():
 def exact_definition(raw,name):
  nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
  assert len(nodes)==1
  n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 a=exact_definition(frozen_controller,name);b=exact_definition(current_controller,name)
 assert a==b and pin(a)==expected_pin
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert read(q["worker"])==frozen_controller
float8_parent_worker=read(q["float8_parent_worker"])
float8_parent_request_raw=read(q["float8_parent_request"])
float8_parent_request=json.loads(float8_parent_request_raw)
float8_derivation=json.loads(read(q["float8_control_inverse"]))
assert float8_derivation["controller"]["whole_before_utf8"].encode()==float8_parent_worker
assert float8_derivation["controller"]["whole_after_utf8"].encode()==frozen_controller
float8_forward=float8_parent_worker.decode()
for change in float8_derivation["controller"]["exact_edits"]:
 assert float8_forward.count(change["before"])==1
 float8_forward=float8_forward.replace(change["before"],change["after"],1)
assert float8_forward.encode()==frozen_controller
for change in reversed(float8_derivation["controller"]["exact_edits"]):
 assert float8_forward.count(change["after"])==1
 float8_forward=float8_forward.replace(change["after"],change["before"],1)
assert float8_forward.encode()==float8_parent_worker
assert float8_derivation["request"]["whole_before_utf8"].encode()==float8_parent_request_raw
assert float8_derivation["request"]["after_without_inverse_pin"]=={k:v for k,v in q.items()if k!="float8_control_inverse"}
candidate_parent_worker=read(q["half_real_cast_parent_worker"])
candidate_parent_request_raw=read(q["half_real_cast_parent_request"])
candidate_parent_request=json.loads(candidate_parent_request_raw)
candidate_derivation=json.loads(read(q["half_real_cast_control_inverse"]))
assert candidate_derivation["controller"]["whole_before_utf8"].encode()==candidate_parent_worker
assert candidate_derivation["controller"]["whole_after_utf8"].encode()==float8_parent_worker
candidate_forward=candidate_parent_worker.decode()
for change in candidate_derivation["controller"]["exact_edits"]:
 assert candidate_forward.count(change["before"])==1
 candidate_forward=candidate_forward.replace(change["before"],change["after"],1)
assert candidate_forward.encode()==float8_parent_worker
for change in reversed(candidate_derivation["controller"]["exact_edits"]):
 assert candidate_forward.count(change["after"])==1
 candidate_forward=candidate_forward.replace(change["after"],change["before"],1)
assert candidate_forward.encode()==candidate_parent_worker
assert candidate_derivation["request"]["whole_before_utf8"].encode()==candidate_parent_request_raw
assert candidate_derivation["request"]["after_without_inverse_pin"]=={k:v for k,v in float8_parent_request.items()if k!="half_real_cast_control_inverse"}

assert q["python"]==json.loads("{\"bytes\":31062600,\"path\":\"/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/complete-prefix-v2/prefix/bin/python3.12\",\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"}")
assert execution["current_runtime"]==json.loads("{\"host\":\"desktop\",\"python\":{\"path\":\"/usr/bin/python3.12\",\"bytes\":8014048,\"sha256\":\"665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a\"},\"invocation_path\":\"/usr/bin/python3\",\"version\":[3,12,3],\"implementation\":\"cpython\",\"cwd\":\"/home/qian-qi/HeptaTorch-work\",\"env\":{\"PYTHONHASHSEED\":\"0\"}}")
current_runtime=execution["current_runtime"]
assert pin(Path(sys.executable).read_bytes())=={k:current_runtime["python"][k]for k in("bytes","sha256")}
assert str(Path(sys.executable).resolve())==current_runtime["python"]["path"]and sys.executable==current_runtime["invocation_path"]
assert list(sys.version_info[:3])==current_runtime["version"]and sys.implementation.name==current_runtime["implementation"]
assert str(Path.cwd())==current_runtime["cwd"]
half_parent_worker=read(q["half_subset_parent_worker"]);half_parent_request_raw=read(q["half_subset_parent_request"]);half_parent_request=json.loads(half_parent_request_raw)
half_derivation=json.loads(read(q["half_subset_derivation"]))
assert half_derivation["controller"]["whole_before_utf8"].encode()==half_parent_worker
assert half_derivation["controller"]["whole_after_utf8"].encode()==candidate_parent_worker
half_forward=half_parent_worker.decode()
for change in half_derivation["controller"]["exact_edits"]:
 assert half_forward.count(change["before"])==1
 half_forward=half_forward.replace(change["before"],change["after"],1)
assert half_forward.encode()==candidate_parent_worker
for change in reversed(half_derivation["controller"]["exact_edits"]):
 assert half_forward.count(change["after"])==1
 half_forward=half_forward.replace(change["after"],change["before"],1)
assert half_forward.encode()==half_parent_worker
assert half_derivation["request"]["whole_before_utf8"].encode()==half_parent_request_raw
assert half_derivation["request"]["after_without_derivation_pin"]=={k:v for k,v in candidate_parent_request.items()if k!="half_subset_derivation"}
oldworker=read(q["original_worker"]);projection=json.loads(read(q["whole_control_projection"]))
assert projection["controller"]["whole_before_utf8"].encode()==oldworker and projection["controller"]["whole_after_utf8"].encode()==half_parent_worker
previous_controller=read(q["previous_cast_controller"]);previous_request=read(q["previous_cast_request"]);inverse=json.loads(read(q["cast_controller_request_inverse"]))
assert inverse["controller"]["whole_before_utf8"].encode()==previous_controller and inverse["controller"]["whole_after_utf8"].encode()==half_parent_worker
assert inverse["request"]["whole_before_utf8"].encode()==previous_request
assert inverse["request"]["after_without_inverse_pin"]=={k:v for k,v in half_parent_request.items()if k!="cast_controller_request_inverse"}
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
population=json.loads(read(q["half_subset_population"]))
selected_cases=[c for c in plan["cases"]if c["source"]in("float16","bfloat16")and len(c["base_shape"])<=4 and c["requires_grad"]is True]
selected_ids=[c["id"]for c in selected_cases]
assert len(selected_cases)==318 and selected_ids==population["original_case_ids"]
assert population["parent_plan"]==q["plan"]and population["parent_reference_report"]==q["reference"]
selected_expected=[expected[i]for i in selected_ids]
assert [r["case_id"]for r in selected_expected]==selected_ids
assert pin(enc(selected_cases))==population["selected_cases_identity"]and pin(enc(selected_expected))==population["selected_reference_identity"]
assert all(r["kind"]=="value"for r in selected_expected)
# Preserve the historical318 checks above; execute only the frozen original344 identities below.
population344=json.loads(read(execution["original344_selection"]))
fixed344=json.loads(read(population344["original_population"]))
census344=json.loads(read(population344["original_failure_census"]))["exact_cluster"]
reference344=json.loads(read(population344["complete_reference_projection"]))
assert fixed344["schema"]=="r47.real344.original-population.v1"and fixed344["population_unchanged"]is True
assert fixed344["plan"]==population344["parent_plan"]==q["plan"]
assert population344["parent_reference_report"]==q["reference"]and population344["reference_observations"]==ref["observations"]
assert population344["selected_count"]==344 and population344["parent_count"]==3043 and population344["reference_rerun"]is False
selected_ids=fixed344["original_case_ids"]
assert len(selected_ids)==len(set(selected_ids))==344 and selected_ids==sorted(selected_ids)==census344["case_ids"]==population344["original_case_ids"]
assert census344["count"]==344 and census344["name"]=="float32_64_to_status7"
selected_cases=[plan["cases"][i]for i in selected_ids]
assert selected_cases==fixed344["cases"]and [c["id"]for c in selected_cases]==selected_ids
assert all(c["source"]in("float32","float64")and c["requires_grad"]is True and 1<=len(c["base_shape"])<=6 for c in selected_cases)
low_ids=[c["id"]for c in selected_cases if len(c["base_shape"])<=4]
high_ids=[c["id"]for c in selected_cases if len(c["base_shape"])in(5,6)]
assert len(low_ids)==224 and len(high_ids)==120
assert low_ids==fixed344["low224_ids"]==population344["low224_ids"]and high_ids==fixed344["high120_ids"]==population344["high120_ids"]
selected_expected=[expected[i]for i in selected_ids]
assert [r["case_id"]for r in selected_expected]==selected_ids
assert pin(enc(selected_cases))==population344["selected_cases_identity"]and pin(enc(selected_expected))==population344["selected_reference_identity"]
assert all(r["kind"]=="value"for r in selected_expected)
assert len(reference344["rows"])==344 and [r["case"]["id"]for r in reference344["rows"]]==selected_ids
for c,w,row in zip(selected_cases,selected_expected,reference344["rows"]):
 assert row["case"]==c and row["expected"]==w
 assert pin(enc(w))==census344["observation_identities"][str(c["id"])]["expected"]
restored_header_map=json.loads(read(q["fixed_header_relocation"]))
restored_header_archive=json.loads(read(restored_header_map["archive"]))
assert set(restored_header_archive)=={"ATen/core/TensorBase.h","c10/core/MemoryFormat.h","c10/core/TensorImpl.h"}
assert set(restored_header_map["members"])=={r["pin"]["path"]for r in restored_header_archive.values()}
assert set(restored_header_map["missing_original_paths"])==set(restored_header_map["members"])
assert restored_header_map["all_inputs_checked"]==71 and restored_header_map["existing_inputs_checked"]==68
for rel,archive_row in restored_header_archive.items():
 original=archive_row["pin"];current=restored_header_map["members"][original["path"]]
 assert current["relative"]==rel and current["original"]==original and current["original_path_observed_missing"]is True
 original_bytes=archive_row["whole_utf8"].encode()
 assert pin(original_bytes)=={k:original[k]for k in("bytes","sha256")}
 assert read(current["current"])==original_bytes
# The historical source-selection block is preserved whole in controller_inverse.
# This new run admits only the explicitly bound current source/cold/native endpoint.
endpoint=json.loads(read(execution["endpoint"]))
binding=types.ModuleType("current_original344_complete_source_cold")
binding.__file__=execution["current_binding"]["path"]
exec(compile(read(execution["current_binding"]),binding.__file__,"exec"),binding.__dict__)
current_index,current_fact=binding.verify(read,endpoint)
assert current_index==json.loads(read(endpoint["source_index"]))
assert {k:endpoint["source_index"][k]for k in("bytes","sha256")}=={"bytes":43784,"sha256":"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"}
assert endpoint["cold_source_index"]==endpoint["source_index"]and current_fact["cold_source_index"]==endpoint["cold_source_index"]
assert current_fact["complete_current_clients"]["source_index"]==endpoint["source_index"]and current_fact["complete_current_clients"]["separate_post_cold_overlay"]is False
assert current_fact.get("new344_qualification")is None and current_fact.get("prior344_qualification_inherited",False)is False
assert current_fact["status"]=="PASS_GETW32_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"
assert current_fact["source82_and_both14_full_read"]and current_fact["all65_record_bytes_checked"]and current_fact["all_stack_paths_recomputed"]
assert current_fact["native"]==endpoint["native"]and current_fact["new318_qualification"]is None and current_fact["prior318_qualification_inherited"]is False
assert current_fact["new196_qualification"]is None and current_fact["prior196_qualification_inherited"]is False
role=execution["client_kind"];client14=current_index["canonical_client14"if role=="canonical"else"client14"]
assert len(client14)==14
assert set(execution["owner_dependencies"])==set(q["owner_dependencies"])
for name,e in execution["owner_dependencies"].items():
 assert {k:e[k]for k in("bytes","sha256")}=={k:q["owner_dependencies"][name][k]for k in("bytes","sha256")}
 assert read(e)==read(q["owner_dependencies"][name])
q={**q,"owner_dependencies":execution["owner_dependencies"],"native":endpoint["native"],"source_index":endpoint["source_index"],"cold_report":endpoint["cold_report"],"client_kind":role,"client_root":str(Path(client14["heptatorch/_tensor.py"]["path"]).parents[1]),"output":execution["output"],"purpose":execution["purpose"]}
bound_fact={"current_exact_source_and_cold":current_fact,"historical_original_request":execution["original_request"],"historical_source_selection_block_executed":False,"historical_block_preserved_in_full_inverse":True,"inherited_native_passes":False}
client_overlay_fact={"current_complete_two_client14":endpoint["source_index"],"selected_role":role,"complete_current_source_clients":current_fact["complete_current_clients"],"original344_actual_result":None}
current_binding_record=put(O/"CURRENT_SOURCE_COLD_CLIENT_BINDING.json",{"endpoint":execution["endpoint"],"binding":execution["current_binding"],"fact":current_fact,"original_request":execution["original_request"],"controller_inverse":execution["controller_inverse"],"read_rebindings":input_rebindings,"current_runtime":current_runtime,"current_owner_dependencies":execution["owner_dependencies"]})
for rel,e in client14.items():
 assert e["path"]==str(Path(q["client_root"])/rel);read(e)
for e in q["owner_dependencies"].values():read(e)
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
