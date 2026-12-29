"""All 257 original complex32 cases through unchanged numerical observation methods; independent diagnostic, no Owner/replay qualification."""
import ast,base64,hashlib,json,math,os,stat,struct,sys,traceback,types,warnings
from pathlib import Path
import time
started=time.monotonic();cpu_started=time.process_time()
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
oldworker=read(q["original_worker"]);original_q=json.loads(read(q["original_request"]))
projection=json.loads(read(q["controller_inverse"]))
assert projection["schema"]=="r47.complex32.original257.numerical-controller-inverse.v1"
assert projection["before_utf8"].encode()==oldworker and projection["after_utf8"].encode()==Path(__file__).read_bytes()
forward=oldworker.decode()
for edit in projection["edits"]:
 assert forward.count(edit["before"])==edit["count"]==1
 assert len(forward[:forward.index(edit["before"])].encode())==edit["offset"]
 forward=forward.replace(edit["before"],edit["after"],1)
assert forward.encode()==Path(__file__).read_bytes()
for edit in reversed(projection["edits"]):
 assert forward.count(edit["after"])==1
 forward=forward.replace(edit["after"],edit["before"],1)
assert forward.encode()==oldworker
for name in("plan","reference","reference_authority","reference_controller","common","fixed_reference_controller","strict_comparer","python"):
 assert q[name]==original_q[name],name
assert q["python_execution_mapping"]==original_q["current_source_contract"]["python_execution_mapping"]
ra=authority(q["reference_authority"])
assert ra["timeout_seconds"]==300 and ra["memory_max_bytes"]==4294967296
assert ra["args"]==["-I","-S","-B",q["reference_controller"]["path"]]
ref=json.loads(read(q["reference"]));assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
assert ref["controller"]==q["reference_controller"]and ref["common"]==q["common"]and ref["plan"]==q["plan"]
assert len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())and not ref["native_executed"]
python_map=q["python_execution_mapping"]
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
assert q["cold_report"]==q["build_report"]
source_raw=read(q["source_index"]);I=json.loads(source_raw);read(q["native"])
B=json.loads(read(q["build_report"]));J=json.loads(read(B["build"]));read(B["product_readback"])
assert B["status"]=="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"and B["error"]is None and B["all65_children_completed"]and B["all65_products_fully_read"]
assert B["source_index"]==q["source_index"]and B["native"]==q["native"]and J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["objects_reused"]is False and len(J["processes"])==65
assert I["functions"]==4461 and I["blocks"]==44278 and I["instructions"]==211465 and I["external_calls"]==26467 and I["unit_count"]==64 and I["full_SOURCE_admission"]is None
assert J["limits"]==I["limits"]and q["native"]["bytes"]<=I["limits"]["image_bytes"]==16777216
for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
 assert len(I[g])==count
 for e in I[g].values():read(e)
assert q["clients"]=={"canonical":I["canonical_client14"],"matching":I["client14"]}
assert q["client_kind"]in("canonical","matching")
client14=q["clients"][q["client_kind"]]
assert q["client_root"]==str(Path(client14["heptatorch/__init__.py"]["path"]).parent.parent)
bound_fact={"all110_whole_files_checked":True,"original65_complete_records_bound":True,"native_whole_bytes_checked":True,"current_physical_source_only":True,"full_SOURCE_admission":None}
client_overlay_fact={"new_overlay_applied":False,"client_bytes_directly_bound_to_current110":True}
selection=json.loads(read(q["selection_report"]))
assert selection["status"]=="PASS_ORIGINAL257_CASES_AND_EXPECTED_RAW_SELECTION_ONLY"
assert selection["original_population"]==3043 and selection["selected_population"]==257
assert selection["selection_predicate"]=="case['source'] == 'complex32'"
assert selection["inputs"]["plan"]==q["plan"]and selection["inputs"]["expected"]==ref["observations"]
assert selection["cases"]==q["selected_cases"]and selection["expected"]==q["selected_expected"]and selection["member_ranges"]==q["member_ranges"]
case_raw=read(q["selected_cases"]);expected_raw=read(q["selected_expected"])
ranges=json.loads(read(q["member_ranges"]));parent_plan=read(q["plan"]);parent_expected=read(ref["observations"])
original_plan=json.loads(parent_plan)
assert len(original_plan["cases"])==original_plan["counts"]["cases"]==3043
assert [c["id"]for c in original_plan["cases"]]==list(range(3043))
cases=json.loads(case_raw);expected=json.loads(expected_raw)
assert cases==[c for c in original_plan["cases"]if c["source"]=="complex32"]
ids=[c["id"]for c in cases];assert ids==selection["ids"]==ranges["ids"]==[r["case_id"]for r in expected]and len(ids)==257
assert sum(len(c["backward"])for c in cases)==771
for group,parent,selected in(("plan",parent_plan,case_raw),("expected",parent_expected,expected_raw)):
 rows=ranges["members"][group];assert len(rows)==257 and [r["case_id"]for r in rows]==ids
 originals=[]
 for row in rows:
  b=parent[row["offset"]:row["offset"]+row["bytes"]]
  assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  originals.append(b)
 assert b"[\n"+b",\n".join(originals)+b"\n]\n"==selected
plan=dict(original_plan,cases=cases,counts=dict(original_plan["counts"],cases=257))
assert q["resource_contract"]=={"timeout_seconds":1200,"memory_max_bytes":4294967296,"batch_size":128,"frame_timeout_seconds":30,"numerical_population":257,"Owner_capture_executed":False,"wire_replay_executed":False}
for e in(q["fixed_reference_controller"],q["strict_comparer"],q["common"]):read(e)
put(O/"INPUT_BINDING.json",{"source_index":q["source_index"],"cold_report":q["cold_report"],"native":q["native"],"selection":q["selection_report"],"selected_ids":ids,"source":bound_fact,"python_execution_mapping":q["python_execution_mapping"],"resource_contract":q["resource_contract"],"all_original257_member_bytes_checked":True})
# BEGIN_ORIGINAL257_NATIVE_DIAGNOSTIC
reference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()
batch_size=128;expected_native_sessions=(len(plan["cases"])+batch_size-1)//batch_size
children=[]
def audit(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical fallback")
 if event=="subprocess.Popen":
  assert len(children)<expected_native_sessions and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]
  assert args[2]is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network execution")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as L
# The original replay helper below is retained verbatim as provenance and is not called.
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
  checkpoints.append({"case_id":case_id,"label":label,"owner":None,"Owner_capture_executed":False,"frame":session.native._completed})

api=NativeAPI();L.set_warn_always(True);assert L.is_warn_always_enabled() is True
put(O/"ORIGINAL_FUNCTION_CUSTODY.json",{"fixed_reference_controller":q["fixed_reference_controller"],"functions":functions,"strict_comparer":q["strict_comparer"],"whole_original_diff":strict_body,"whole_common":read(q["common"]).decode(),"original_native_worker":q["original_worker"],"original_owner_functions_as_provenance_only":{n:original_function(oldworker.decode(),n)for n in("terminal","replay","release_since","open_batch","close_batch")},"numeric_fallback":False,"numeric_or_diagnostic_normalization":False})
observations=[];differences=[];evidence=[];batches=[];checkpoints=[];held=[];session=collector=None;batch_root=None
counts={"cases":len(plan["cases"]),"observed":0,"matched":0,"mismatched":0,"fields":0,"values":0,"errors":0}
report={"schema":"r47.complex32.original257.native-numerical-diagnostic.v1","status":"RUNNING","purpose":q["purpose"],"reference":q["reference"],"reference_authority":q["reference_authority"],"source_index":q["source_index"],"static_binding":bound_fact,"cold_report":q["cold_report"],"native":q["native"],"client_kind":q["client_kind"],"client14":client14,"client_overlay":client_overlay_fact,"plan":q["plan"],"common":q["common"],"strict_comparer":q["strict_comparer"],"counts":counts,"batches":batches,"batch_size":batch_size,"expected_native_sessions":expected_native_sessions,"Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,"full_PyTorch_qualification":False,"upstream_original_pass_count":None,"scope":plan["scope"],"selected_original_population":257,"original_population":3043,"Owner_capture_executed":False,"wire_replay_executed":False,"original_replay_helper_retained_unexecuted":True,"full3043_qualification":False,"resource_contract":q["resource_contract"]}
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
 root=session.tensor(1.0,dtype=L.float32)
 batches.append(dict(index=len(batches),label=label,root=str(batch_root),first_child=len(children)-1,status="RUNNING"))
def close_batch():
 global session,collector
 release_since(0);r=batches[-1];r["audit_after_release"]=session.audit();session.close()
 r["native_terminal"]=terminal(batch_root/"native"/"transport.json");r["owner_summary"]=None;r["replay"]=None
 assert len(children)==r["first_child"]+1
 r["status"]="PASS_NATIVE_EOF_CAPTURE_ONLY";session=collector=None

try:
 for position,(c,want)in enumerate(zip(plan["cases"],expected)):
  if session is None:open_batch("case-"+str(c["id"]))
  mark=len(held);label="case-"+str(c["id"]);owner_before=None;first=session.native._completed
  got=observe_case(c,api);last=session.native._completed;owner_after=None
  release_since(mark);owner_release=None
  ds=diff(want,got);observations.append(got)
  if ds:differences.append({"case":c,"fields":ds,"expected":want,"actual":got})
  counts["observed"]+=1;counts["matched"if not ds else"mismatched"]+=1;counts["fields"]+=len(ds);counts["values"if got["kind"]=="value"else"errors"]+=1
  evidence.append({"case_id":c["id"],"owner_before":owner_before,"owner_after":owner_after,"owner_released":owner_release,"frames":{"start":first,"end":last},"matched":not ds})
  if (position+1)%batch_size==0 or position+1==len(expected):
   close_batch();print(json.dumps({"stage":"batch_complete","batch":len(batches),"observed":counts["observed"],"matched":counts["matched"],"mismatched":counts["mismatched"]},sort_keys=True),flush=True)
 assert session is None and collector is None and len(batches)==expected_native_sessions and len(children)==expected_native_sessions
 assert all(b["status"]=="PASS_NATIVE_EOF_CAPTURE_ONLY"for b in batches)
 assert counts["observed"]==counts["cases"]==257
 report["status"]="PASS_ORIGINAL257_C32_NUMERICAL_DIAGNOSTIC_ONLY"if counts["mismatched"]==0 else"FAIL_ORIGINAL257_C32_NUMERICAL_DIFFERENCES"
except BaseException as exc:report.update(status="FAIL_ORIGINAL257_C32_NUMERICAL_EXECUTION",failure=error(exc),traceback=traceback.format_exc())
finally:
 if session is not None and not session.closed:
  try:session.close()
  except Exception as exc:report["cleanup_failure"]=error(exc)
report["elapsed_seconds"]=time.monotonic()-started;report["cpu_seconds"]=time.process_time()-cpu_started;report["actual_children"]=children;report["observations"]=put(O/"OBSERVATIONS.json",observations);report["differences"]=put(O/"DIFFERENCES.json",differences);report["evidence"]=put(O/"EVIDENCE.json",evidence);report["autograd_owner_checkpoints"]=put(O/"AUTOGRAD_OWNER_CHECKPOINTS.json",checkpoints)
assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
for e in list(watched.values()):read(e)
report["watched_inputs"]=watched;report["artifacts"]={str(p.relative_to(O)):dict(path=str(p),**pin(p.read_bytes()))for p in sorted(O.rglob("*"))if p.is_file()and p.name!="REPORT.json"}
rp=put(O/"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":counts,"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_ORIGINAL257_C32_NUMERICAL_DIAGNOSTIC_ONLY"else 1)
