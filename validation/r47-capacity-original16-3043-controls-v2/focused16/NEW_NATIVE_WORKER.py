"""Sixteen unchanged complex identity cases from fixed3043; complete original observations and replay."""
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
allowed_changed={"binding","binding_request","client_root","cold_authority","cold_report","native","output","purpose","schema","source_index","worker","saved_axes_binding_contract"}
added_fields={"original_case_controller","original_case_request","current_control_projection","current_request_projection","current_source_contract","new_execution_contract"}
assert set(q)==set(recorded_q)|added_fields
for original_key,original_value in recorded_q.items():
 if original_key not in allowed_changed:assert q[original_key]==original_value,original_key
fresh_contract=json.loads("{\"schema\":\"r47.cast-autograd.independent-new-execution-contract.v1\",\"kind\":\"focused16\",\"original_controller\":{\"bytes\":16785,\"sha256\":\"7f89d9cba394c8a457aa7348f839906e1b2bbd94716596a15df781a335a4e6a7\"},\"original_requests\":{\"matching\":{\"bytes\":31889,\"sha256\":\"6c5a1e0c51a45b63ff5ee5ba4bb89d9c762524669359a1a9ba4c24978c559d1e\"},\"canonical\":{\"bytes\":31902,\"sha256\":\"c5ec911a81973e2e12710b7fb363c53a0203de2c1852ab52eeda3cea85253909\"}},\"unchanged_original_functions_and_classes\":13,\"unchanged_whole_numerical_owner_tail\":{\"bytes\":9739,\"sha256\":\"deb681d1af7d26ea0e8c5263f565d0ee77a1ca43ccdad1d1f08dcdabe2e99d13\"},\"reference_population\":3043,\"selected_population\":16,\"missing_historical_proofs_at_preparation\":[{\"bytes\":53054,\"path\":\"/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/lowrank-permute-bound-controls-v1/ORIGINAL_NUMERICAL_CONTROLLER_PROJECTION.json\",\"sha256\":\"cf660f77442ff1985efcac7ebff2c27d19d701408a21730d26c7ed446fcf5cd3\"},{\"bytes\":172971,\"path\":\"/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/lowrank-permute-bound-controls-v1/BASELINE_CONTROLLER_REQUEST_EXACT_INVERSE.json\",\"sha256\":\"b9d4593843a228c325da2687f0a695e2ccfffb294f83903a88a61301e889f6f5\"}],\"old_pending_handoff\":{\"path\":\"/home/qq/HeptaTorch-work/r47-complex-leaf-version-current-precision-v1/native-controls-pending-v1/HANDOFF.json\",\"bytes\":6507,\"sha256\":\"3b34cdc4f2019cb29eeb3ae53477308366cd3a9b249be78c2fc8a712dce9b2d4\"},\"old_pending_contract_preserved\":true,\"historical_archives_restored\":false,\"historical_execution_qualification_transferred\":false,\"original_jobs_restarted\":false,\"independent_new_native_execution_requested\":true,\"original_reference_authority_required\":true,\"original_watched_terminal_recheck_required\":true,\"timeout_seconds\":1200,\"memory_max_bytes\":4294967296}")
assert q["new_execution_contract"]==fresh_contract
assert control_projection["schema"]=="r47.cast-autograd.independent-new-controller-inverse.v1"and control_projection["contract"]==fresh_contract
assert pin(recorded_controller)==fresh_contract["original_controller"]
assert pin(recorded_request_bytes)==fresh_contract["original_requests"][q["client_kind"]]
assert q["schema"]=="r47.capacity.independent-focused16.request.v1"
assert q["purpose"]=="Independent new focused16 execution; original observations and Owner preserved; historical archive recovery and qualification are not claimed."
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
frozen_request=read(q["previous_full_request"]);frozen_q=json.loads(frozen_request)
frozen_controller=read(q["previous_full_worker"])
control=json.loads(read(q["focused_control_inverse"]))
assert control["controller_before"].encode()==frozen_controller and control["controller_after"].encode()==recorded_controller
assert control["request_before"].encode()==frozen_request and control["request_after_without_inverse_pin"]=={k:v for k,v in recorded_q.items()if k!="focused_control_inverse"}
forward=frozen_controller.decode()
for edit in control["controller_edits"]:
 assert forward.count(edit["before"])==edit["count"];forward=forward.replace(edit["before"],edit["after"],edit["count"])
assert forward.encode()==recorded_controller
backward=forward
for edit in reversed(control["controller_edits"]):
 assert backward.count(edit["after"])==edit["count"];backward=backward.replace(edit["after"],edit["before"],edit["count"])
assert backward.encode()==frozen_controller
oldworker=read(q["original_worker"])
assert fresh_contract["missing_historical_proofs_at_preparation"]==[frozen_q["whole_control_projection"],frozen_q["cast_controller_request_inverse"]]
previous_controller=read(frozen_q["previous_cast_controller"]);previous_request=read(frozen_q["previous_cast_request"])
# These complete predecessor bytes remain inputs. The absent historical proofs are neither reconstructed nor treated as satisfied.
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
assert q["case_ids"]==[2268,2270,2271,2273,2274,2276,2277,2279,2286,2288,2289,2291,2292,2294,2295,2297]
full_population_plan=plan
selected_cases=[c for c in plan["cases"]if c["id"]in q["case_ids"]]
selected_expected=[r for r in expected if r["case_id"]in q["case_ids"]]
assert [c["id"]for c in selected_cases]==[r["case_id"]for r in selected_expected]==q["case_ids"]
selection=put(O/"EXACT_SIXTEEN_ORIGINAL_CASES_AND_EXPECTED.json",{"full_plan":q["plan"],"full_reference":q["reference"],"full_original_population":3043,"selected_cases":selected_cases,"selected_expected":selected_expected,"selection_ids":q["case_ids"],"projection_or_normalization":False})
plan=dict(plan,cases=selected_cases);expected=selected_expected

binding=types.ModuleType("rankn_to_bound_candidate");binding.__file__=q["binding"]["path"];exec(compile(read(q["binding"]),binding.__file__,"exec"),binding.__dict__)
bq=json.loads(read(q["binding_request"]));M,ix,bound_fact=binding.verify(read,bq)
assert bq["source_index"]==q["source_index"];assert ix==json.loads(read(q["source_index"]))
assert bq["native"]==q["native"]and bq["cold_report"]==q["cold_report"]and bq["cold_authority"]==q["cold_authority"]
cold=json.loads(read(q["cold_report"]));assert cold["native"]==q["native"]and cold["source_index"]==q["source_index"]
assert cold["status"]==q["current_source_contract"]["cold_status"]
read(q["native"]);client14=ix["canonical_client14"if q["client_kind"]=="canonical"else"client14"]
assert len(client14)==14 and bound_fact["status"]==q["current_source_contract"]["binding_status"]
client_overlay_fact={"status":"PASS_CURRENT_FINAL_CLIENT14_FROM_EXACT_SOURCE_INDEX","source_index":q["source_index"],"complete_candidate_binding":bound_fact,"additional_client_overlay_applied":False}
for rel,e in client14.items():
 assert e["path"]==str(Path(q["client_root"])/rel);read(e)
for e in q["owner_dependencies"].values():read(e)
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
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
report={"focused_selection":selection,"full_original_population":3043,"selected_case_ids":q["case_ids"],"schema":"heptatorch.cast-autograd-focused-native.r47.v1","status":"RUNNING","purpose":q["purpose"],"reference":q["reference"],"reference_authority":q["reference_authority"],"source_index":q["source_index"],"static_binding":bound_fact,"cold_report":q["cold_report"],"native":q["native"],"client_kind":q["client_kind"],"client14":client14,"client_overlay":client_overlay_fact,"plan":q["plan"],"common":q["common"],"strict_comparer":q["strict_comparer"],"counts":counts,"batches":batches,"batch_size":batch_size,"expected_native_sessions":expected_native_sessions,"Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,"full_PyTorch_qualification":False,"upstream_original_pass_count":None,"scope":plan["scope"]}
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
  if counts["observed"]%batch_size==0 or counts["observed"]==len(expected):
   close_batch();print(json.dumps({"stage":"batch_complete","batch":len(batches),"observed":counts["observed"],"matched":counts["matched"],"mismatched":counts["mismatched"]},sort_keys=True),flush=True)
 assert session is None and collector is None and len(batches)==expected_native_sessions and len(children)==2*expected_native_sessions
 assert all(b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for b in batches)
 assert counts["observed"]==counts["cases"]==len(q["case_ids"])==16
 report["status"]="PASS_NATIVE_COMPLEX_LEAF_SIXTEEN_ORIGINAL_CASES"if counts["mismatched"]==0 else"FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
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
raise SystemExit(0 if report["status"]=="PASS_NATIVE_COMPLEX_LEAF_SIXTEEN_ORIGINAL_CASES"else 1)
