"""Exact 318-case low-rank half/bfloat16 subset of the fixed3043 population; no numerical fallback."""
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


raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert read(q["worker"])==Path(__file__).read_bytes()
float8_parent_worker=read(q["float8_parent_worker"])
float8_parent_request_raw=read(q["float8_parent_request"])
float8_parent_request=json.loads(float8_parent_request_raw)
float8_derivation=json.loads(read(q["float8_control_inverse"]))
assert float8_derivation["controller"]["whole_before_utf8"].encode()==float8_parent_worker
assert float8_derivation["controller"]["whole_after_utf8"].encode()==Path(__file__).read_bytes()
float8_forward=float8_parent_worker.decode()
for change in float8_derivation["controller"]["exact_edits"]:
 assert float8_forward.count(change["before"])==1
 float8_forward=float8_forward.replace(change["before"],change["after"],1)
assert float8_forward.encode()==Path(__file__).read_bytes()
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

assert pin(Path(sys.executable).read_bytes())=={k:q["python"][k]for k in("bytes","sha256")}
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
binding=types.ModuleType("rankn_to_bound_candidate");binding.__file__=q["binding"]["path"];exec(compile(read(q["binding"]),binding.__file__,"exec"),binding.__dict__)
bq=json.loads(read(q["binding_request"]));M,ix,bound_fact=binding.verify(read_restored_header,bq)
assert bq["source_index"]==q["source_index"];assert ix==json.loads(read(q["source_index"]))
assert bq["native"]==q["native"]and bq["cold_report"]==q["cold_report"]and bq["cold_authority"]==q["cold_authority"]
cold=json.loads(read(q["cold_report"]));assert cold["native"]==q["native"]and cold["source_index"]==q["source_index"]
assert cold["status"]=="PASS_LOW_RANK_PERMUTE_ORIGINAL64_COLD_BUILD_ONLY"
read(q["native"]);client14=ix["canonical_client14"if q["client_kind"]=="canonical"else"client14"]
assert len(client14)==14 and bound_fact["status"]=="PASS_RECORDED_LOW_RANK_PERMUTE_AFTER_DA2D_COMPLETE_BINDING_ONLY"
client_overlay_fact={"status":"PASS_EXPLICIT_LOW_RANK_PERMUTE_CLIENT_AFTER_COMPLETE_DA2D_FULL14","source_index":q["source_index"],"original_memory_format_parent":bound_fact["parent_fact"]["client_parent_overlays"][q["client_kind"]],"whole_inverse":bound_fact["whole_client"],"canonical_client14_unchanged":bound_fact["canonical_client14_unchanged"],"matching_owned_transport_lifetime_saved_metadata_seven_fragments":bound_fact["matching_owned_transport_lifetime_saved_metadata_seven_fragments"],"verified_da2d_parent":bound_fact["verified_da2d_parent"],"low_rank_permute_one_native_body_and_three_client_fragments":bound_fact["low_rank_permute_one_native_body_and_three_client_fragments"]}
literal_overlay=json.loads(read(q["byte_import_integer_grad_overlay"]))
assert literal_overlay["parent_source_index"]==q["source_index"]and literal_overlay["native"]==q["native"]
assert literal_overlay["before"]==client14 and len(literal_overlay["after"])==14
assert literal_overlay["integer_codes"]==[1,2,9,10,11,12]and literal_overlay["relative_path"]=="heptatorch/_tensor.py"
literal_before=literal_overlay["before_function"].encode();literal_after=literal_overlay["after_function"].encode()
for rel,entry in client14.items():
 original_client=read(entry);updated_client=read(literal_overlay["after"][rel]);ast.parse(updated_client)
 if rel==literal_overlay["relative_path"]:
  assert pin(original_client)==literal_overlay["before_client"]and pin(updated_client)==literal_overlay["after_client"]
  assert original_client.count(literal_before)==updated_client.count(literal_after)==1
  assert original_client.replace(literal_before,literal_after,1)==updated_client
  assert updated_client.replace(literal_after,literal_before,1)==original_client
 else:assert original_client==updated_client
client14=literal_overlay["after"]
client_overlay_fact["byte_import_integer_requires_grad_errors"]={"overlay":q["byte_import_integer_grad_overlay"],"whole_client_inverse":True,"native_unchanged":True,"source82_unchanged":True,"only_method":"Session.from_bytes"}
half_overlay=json.loads(read(q["half_admission_overlay"]))
assert half_overlay["before14"]==client14 and half_overlay["native"]==q["native"]and half_overlay["source_index"]==q["source_index"]
half_spec=json.loads(read(half_overlay["spec"]))
half_t=types.ModuleType("half_admission_original_transform");exec(compile(read(half_overlay["transform"]),half_overlay["transform"]["path"],"exec"),half_t.__dict__)
half_v=types.ModuleType("half_admission_independent_verifier");exec(compile(read(half_overlay["verifier"]),half_overlay["verifier"]["path"],"exec"),half_v.__dict__)
half_before={rel:read(e)for rel,e in client14.items()};half_after={rel:read(e)for rel,e in half_overlay["after14"].items()}
half_inverse=json.loads(read(half_overlay["whole14_inverse"]))
assert len(half_inverse["members"])==14
for rel in half_before:
 rec=half_inverse["members"][rel]
 assert rec["whole_before_utf8"].encode()==half_before[rel]and rec["whole_after_utf8"].encode()==half_after[rel]
 assert rec["before"]==pin(half_before[rel])and rec["after"]==pin(half_after[rel])
 if rel==half_spec["relative_path"]:
  assert half_t.transform(half_before[rel],half_spec)==half_after[rel]
  assert half_t.inverse(half_after[rel],half_spec)==half_before[rel]
 else:assert half_before[rel]==half_after[rel]
half_verified=half_v.verify(half_before,half_after,half_spec)
client14=half_overlay["after14"]
client_overlay_fact["lowrank_half_bfloat16_admission"]={"overlay":q["half_admission_overlay"],"verification":half_verified,"whole14_inverse":half_overlay["whole14_inverse"],"actual_scope":q["half_subset_population"]}
historical_380a_execution={"source_index":q["source_index"],"native":q["native"],"cold_report":q["cold_report"],"client_root":q["client_root"],"source_cold_binding":bound_fact}
candidate_binding=types.ModuleType("half_real_cast_source_cold");candidate_binding.__file__=q["half_real_cast_binding"]["path"]
exec(compile(read(q["half_real_cast_binding"]),candidate_binding.__file__,"exec"),candidate_binding.__dict__)
candidate_binding_request=json.loads(read(q["half_real_cast_binding_request"]))
candidate_index,candidate_fact=candidate_binding.verify(read,candidate_binding_request)
assert candidate_fact["parent_index"]==q["source_index"] and candidate_fact["status"]=="PASS_RECORDED_HALF_REAL_CAST_SOURCE_AND_ORIGINAL64_BINDING_ONLY"
assert set(candidate_index["client14"])==set(client14)and len(client14)==14
owned_graph_client=json.loads(read(q["half_owned_graph_client_inverse"]))
for rel,entry in candidate_index["client14"].items():
 new_client=read(entry);old_client=read(client14[rel])
 if rel=="heptatorch/_tensor.py":
  assert new_client==owned_graph_client["after"].encode() and old_client==owned_graph_client["before"].encode()
  assert pin(new_client)==owned_graph_client["after_pin"] and pin(old_client)==owned_graph_client["before_pin"]
  recovered=new_client.decode()
  for ed in reversed(owned_graph_client["edits"]):
   assert recovered.count(ed["after"])==1
   recovered=recovered.replace(ed["after"],ed["before"],1)
  assert recovered.encode()==old_client
 else:
  assert new_client==old_client
client14=candidate_index["client14"]
q={**q,"native":candidate_binding_request["native"],"source_index":candidate_fact["source_index"],"cold_report":candidate_binding_request["cold_report"],"client_root":str(Path(client14["heptatorch/_tensor.py"]["path"]).parents[1])}
bound_fact={"historical_380a_execution":historical_380a_execution,"current_exact_source_and_cold":candidate_fact,"inherited_native_passes":False}
client_overlay_fact["half_real_cast_native"]={"binding":q["half_real_cast_binding_request"],"same_literal_and_from_bytes_client_bytes":True,"owned_half_graph_transport_inverse":q["half_owned_graph_client_inverse"],"actual318":None}
historical_half17_execution={"source_index":q["source_index"],"native":q["native"],"cold_report":q["cold_report"],"client_root":q["client_root"],"source_cold_binding":bound_fact}
float8_binding=types.ModuleType("half17_to_float8_source_cold")
float8_binding.__file__=q["float8_binding"]["path"]
exec(compile(read(q["float8_binding"]),float8_binding.__file__,"exec"),float8_binding.__dict__)
float8_execution=json.loads(read(q["float8_binding_request"]))
float8_index,float8_fact=float8_binding.verify(read,float8_execution)
assert float8_fact["parent_index"]==q["source_index"]and float8_fact["status"]=="PASS_RECORDED_HALF_FLOAT8_CAST_SOURCE_AND_ORIGINAL64_BINDING_ONLY"
assert float8_fact["source_index"]==q["float8_source_index"]and float8_fact["native"]==float8_execution["native"]
assert len(float8_index["client14"])==len(client14)==14 and set(float8_index["client14"])==set(client14)
float8_sq=json.loads(read(q["float8_static_request"]))
float8_client_inverse=json.loads(read(float8_fact["whole_client_inverse"]))
assert len(float8_sq["client_fragments"])==2 and float8_client_inverse["relative_path"]=="heptatorch/_tensor.py"
for rel,entry in float8_index["client14"].items():
 previous_client=read(client14[rel]);current_client=read(entry)
 if rel==float8_client_inverse["relative_path"]:
  assert base64.b64decode(float8_client_inverse["whole_before_base64"],validate=True)==previous_client
  assert base64.b64decode(float8_client_inverse["whole_after_base64"],validate=True)==current_client
  assert pin(previous_client)==float8_client_inverse["before"]and pin(current_client)==float8_client_inverse["after"]
  rebuilt=previous_client.decode()
  for change in float8_sq["client_fragments"]:
   assert rebuilt.count(change["before"])==1
   rebuilt=rebuilt.replace(change["before"],change["after"],1)
  assert rebuilt.encode()==current_client
  for change in reversed(float8_sq["client_fragments"]):
   assert rebuilt.count(change["after"])==1
   rebuilt=rebuilt.replace(change["after"],change["before"],1)
  assert rebuilt.encode()==previous_client
 else:assert current_client==previous_client
assert set(float8_index["canonical_client14"])==set(candidate_index["canonical_client14"])
for rel,entry in float8_index["canonical_client14"].items():
 assert read(entry)==read(candidate_index["canonical_client14"][rel])
client14=float8_index["client14"]
q={**q,"native":float8_execution["native"],"source_index":float8_fact["source_index"],"cold_report":float8_execution["cold_report"],"client_root":str(Path(client14["heptatorch/_tensor.py"]["path"]).parents[1])}
bound_fact={"historical_half17_execution":historical_half17_execution,"current_exact_source_and_cold":float8_fact,"inherited_native_passes":False}
client_overlay_fact["half_to_float8_native"]={"binding":q["float8_binding_request"],"whole_client_inverse":float8_fact["whole_client_inverse"],"only_matching_owned_transport_guards_changed":True,"canonical14_unchanged":True,"actual318":None}
for rel,e in client14.items():
 assert e["path"]==str(Path(q["client_root"])/rel);read(e)
for e in q["owner_dependencies"].values():read(e)
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
batch_size=128;expected_native_sessions=(len(selected_cases)+batch_size-1)//batch_size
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
counts={"cases":len(selected_cases),"observed":0,"matched":0,"mismatched":0,"fields":0,"values":0,"errors":0}
report={"schema":"heptatorch.cast-autograd-native.r46.v1","status":"RUNNING","purpose":q["purpose"],"reference":q["reference"],"reference_authority":q["reference_authority"],"source_index":q["source_index"],"static_binding":bound_fact,"fixed_header_relocation":q["fixed_header_relocation"],"cold_report":q["cold_report"],"native":q["native"],"client_kind":q["client_kind"],"client14":client14,"client_overlay":client_overlay_fact,"plan":q["plan"],"common":q["common"],"strict_comparer":q["strict_comparer"],"counts":counts,"batches":batches,"batch_size":batch_size,"expected_native_sessions":expected_native_sessions,"Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,"full_PyTorch_qualification":False,"upstream_original_pass_count":None,"scope":{"selected_population":q["half_subset_population"],"selected_cases":318,"parent_population":3043,"parent_scope":plan["scope"]}}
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
 for case_index,(c,want) in enumerate(zip(selected_cases,selected_expected)):
  if session is None:open_batch("case-"+str(c["id"]))
  mark=len(held);label="case-"+str(c["id"]);owner_before=collector.capture(label+"-before")["record"];first=session.native._completed
  got=observe_case(c,api);last=session.native._completed;owner_after=collector.capture(label+"-after")["record"]
  release_since(mark);owner_release=collector.capture(label+"-released")["record"]
  ds=diff(want,got);observations.append(got)
  if ds:differences.append({"case":c,"fields":ds,"expected":want,"actual":got})
  counts["observed"]+=1;counts["matched"if not ds else"mismatched"]+=1;counts["fields"]+=len(ds);counts["values"if got["kind"]=="value"else"errors"]+=1
  evidence.append({"case_id":c["id"],"owner_before":owner_before,"owner_after":owner_after,"owner_released":owner_release,"frames":{"start":first,"end":last},"matched":not ds})
  if (case_index+1)%batch_size==0 or case_index+1==len(selected_expected):
   close_batch();print(json.dumps({"stage":"batch_complete","batch":len(batches),"observed":counts["observed"],"matched":counts["matched"],"mismatched":counts["mismatched"]},sort_keys=True),flush=True)
 assert session is None and collector is None and len(batches)==expected_native_sessions and len(children)==2*expected_native_sessions
 assert all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for b in batches)
 assert counts["observed"]==counts["cases"]==318
 report["status"]="PASS_NATIVE_CAST_AUTOGRAD_LOW_RANK_HALF_BFLOAT16_318"if counts["mismatched"]==0 else"FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
except BaseException as exc:report.update(status="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION",failure=error(exc),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as exc:report["cleanup_failure"]=error(exc)
report["actual_children"]=children;report["observations"]=put(O/"OBSERVATIONS.json",observations);report["differences"]=put(O/"DIFFERENCES.json",differences);report["evidence"]=put(O/"EVIDENCE.json",evidence);report["autograd_owner_checkpoints"]=put(O/"AUTOGRAD_OWNER_CHECKPOINTS.json",checkpoints)
assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched;report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":counts,"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_NATIVE_CAST_AUTOGRAD_LOW_RANK_HALF_BFLOAT16_318"else 1)
