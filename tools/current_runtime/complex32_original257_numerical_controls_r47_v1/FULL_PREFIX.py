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
