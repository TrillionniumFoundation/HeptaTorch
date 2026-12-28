"""Verify a lossless archive of original matching196 overlay records. Does not execute native code."""
import ast,base64,hashlib,json,struct,sys,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INDEX_PIN={'bytes': 88486, 'sha256': 'd282563a9e5819b91c4cca75fe76c2c78f719df6562bbadce2665911b50123ee'}
QUALIFICATION_PIN={'bytes': 7061, 'sha256': 'cfb27dd069a747233d4032e7c17538ff1501946f9f5a43f689a230a8e64fa593'}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def readfile(name,p):
 q=Path(name);assert not q.is_absolute()and ".."not in q.parts
 b=(ROOT/q).read_bytes();assert pin(b)==p,name;return b
def prohibit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record verification only")
sys.addaudithook(prohibit)
idx=json.loads(readfile("RECORDS_INDEX.json",INDEX_PIN));qual=json.loads(readfile("QUALIFICATION.json",QUALIFICATION_PIN))
parts=[]
for e in idx["parts"]:
 text=readfile(e["file"],e["file_pin"]);assert text.endswith(b"\n")
 part=base64.b64decode(text[:-1],validate=True);assert pin(part)==e["decoded_pin"];parts.append(part)
packed=b"".join(parts);assert pin(packed)==idx["compressed"]
dz=zlib.decompressobj();raw=dz.decompress(packed)+dz.flush();assert dz.eof and not dz.unused_data and not dz.unconsumed_tail and pin(raw)==idx["decoded"]
assert raw[:8]==b"R47REC02";at=8;payloads={}
for e in idx["payloads"]:
 size=struct.unpack_from("<Q",raw,at)[0];at+=8;value=raw[at:at+size];at+=size
 assert size==e["bytes"]and pin(value)==e and e["sha256"]not in payloads
 payloads[e["sha256"]]=value
assert at==len(raw)and set(payloads)=={e["sha256"]for e in idx["members"].values()}
def member(name):
 e=idx["members"][name];b=payloads[e["sha256"]];assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
for name,e in idx["members"].items():member(name)
assert len(idx["members"])==idx["member_count"]
r=json.loads(member(qual["native_report"]["path"]));obs=json.loads(member(r["observations"]["path"]));diffraw=member(r["differences"]["path"])
reference=json.loads(member(qual["selected_reference"]["path"]));population=json.loads(member(qual["population"]["path"]))
custody=json.loads(member(qual["custody"]["path"]));source=custody["whole_original_diff"];tree=ast.parse(source);assert len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef)and tree.body[0].name=="diff"
ns={};exec(compile(source,"original_strict_diff","exec"),ns)
ids=population["original_case_ids"];assert len(ids)==196 and [x["case_id"]for x in obs]==[x["case_id"]for x in reference]==ids
cases=json.loads(member(qual["selected_cases"]["path"]));assert [x["id"]for x in cases]==ids
differences=[]
for case,want,got in zip(cases,reference,obs):
 fields=ns["diff"](want,got)
 if fields:differences.append(dict(case=case,fields=fields,expected=want,actual=got))
assert enc(differences)==diffraw and not differences and r["counts"]==qual["counts"]
assert r["counts"]["observed"]==r["counts"]["matched"]==196 and r["status"]==qual["behavioral_status"]
assert len(r["actual_children"])==4 and len(r["batches"])==2 and all(x["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for x in r["batches"])
receipt=json.loads(member(qual["native_receipt"]["path"]));assert receipt["exit_code"]==0 and receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None
readback=json.loads(member(qual["complete_readback"]["path"]));assert readback["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and readback["native_executed"]is False
actual=json.loads(member(qual["readback_actual"]["path"]));assert actual["exit_code"]==0 and actual["output_complete"]and not actual["timed_out"]and actual["error"]is None
assert not qual["raw_owner_wire_uploaded"]and qual["raw_owner_wire_retained_at_original_paths"]

# The canonical comparer above is preserved. The following checks bind only the
# newly recorded matching execution and its explicit, complete client overlay.
def get(e):
 b=member(e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def getj(e):return json.loads(get(e))
def identity(e):return {k:e[k]for k in("bytes","sha256")}
def method(raw,owner,name):
 tree=ast.parse(raw)
 classes=[x for x in tree.body if isinstance(x,ast.ClassDef)and x.name==owner];assert len(classes)==1
 found=[x for x in classes[0].body if isinstance(x,ast.FunctionDef)and x.name==name];assert len(found)==1
 x=found[0];return b"".join(raw.splitlines(keepends=True)[x.lineno-1:x.end_lineno])
def properties(raw):
 out={}
 for line in raw.splitlines():
  if "="in line:
   k,v=line.split("=",1);assert k not in out;out[k]=v
 return out
assert qual["client_kind"]=="matching"and qual["canonical_overlay_native_qualification"]is None
assert qual["new_native_executed_by_archive"]is False
parent=getj(qual["parent_source_index"]);current=getj(qual["source_index"])
assert pin(get(qual["source_index"]))==identity(r["source_index"])
assert current["parent_index"]==qual["parent_source_index"]
assert current["source82"]==parent["source82"]and len(current["source82"])==82
for k in("functions","blocks","instructions","external_calls","unit_count","limits"):assert current[k]==parent[k]
client_h=getj(qual["client_handoff"]);client_r=getj(client_h["report"]);inverse=getj(client_h["whole_file_inverse"]);patch=getj(qual["patch_spec"])
assert client_h["status"]==client_r["status"]=="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_CORRECTION"
assert client_h["actual_native"]is None and client_r["native_executed"]is False
assert client_h["clients"]==client_r["client_files"]
assert set(inverse["files"])=={"client14","canonical_client14"}and inverse["original_other26_files_byte_identical"]
before_method=patch["whole_before_utf8"].encode();after_method=patch["whole_after_utf8"].encode()
assert pin(before_method)==patch["before"]and pin(after_method)==patch["after"]
changed=[]
for group in("client14","canonical_client14"):
 a=parent[group];b=current[group];assert len(a)==len(b)==14 and set(a)==set(b)
 assert b==client_h["clients"][group]
 for name in a:
  got=get(b[name]);ast.parse(got,name)
  if name=="heptatorch/_tensor.py":
   row=inverse["files"][group];old=row["whole_before_utf8"].encode()
   assert row["member"]==name and row["whole_after_utf8"].encode()==got
   assert pin(old)==row["before"]==identity(a[name])and pin(got)==row["after"]
   assert old.count(before_method)==got.count(after_method)==1
   assert old.replace(before_method,after_method,1)==got and got.replace(after_method,before_method,1)==old
   assert method(old,"_OwnedGraphNativeSession","request")==before_method
   assert method(got,"_OwnedGraphNativeSession","request")==after_method
   for owner,fn in(("_OwnedGraphNativeSession","_observed"),("_OwnedGraphNativeSession","exchange"),("_OwnedGraphNativeSession","_graph_probe"),("TensorSession","_sync_native_graph_owners"),("TensorSession","_clear_native_graph_owners")):
    assert method(old,owner,fn)==method(got,owner,fn)
   changed.append((group,name))
  else:assert pin(got)==identity(a[name])
assert changed==[("client14","heptatorch/_tensor.py"),("canonical_client14","heptatorch/_tensor.py")]
overlay=readback["explicit_complete_client_overlay"]
assert overlay["source_index"]==qual["source_index"]and overlay["parent_source_index"]==qual["parent_source_index"]
assert overlay["all28_whole_files_checked"]and overlay["all82_native_source_descriptors_unchanged"]and overlay["whole_two_file_forward_inverse"]
assert overlay["original_per_frame_sync_unchanged"]and overlay["original_transport_and_graph_probe_unchanged"]
assert overlay["new196_qualification"]is None
roles=readback["roles"];assert set(roles)=={"original196-matching"};rr=roles["original196-matching"]
assert rr["counts"]==r["counts"]and rr["full_original_strict_comparer_recomputed"]
assert rr["frames"]==156668 and rr["owner_reads"]==1964 and rr["checkpoints"]==1372
assert rr["artifact_count"]==3489 and rr["artifact_bytes"]==200899921
assert rr["report"]==qual["native_report"]and rr["differences"]==r["differences"]and rr["observations"]==r["observations"]
assert sum(x["frames"]for x in rr["batches"])==rr["frames"]and sum(x["owner_reads"]for x in rr["batches"])==rr["owner_reads"]
assert all(x["all_owner_tables_and_descriptors_recomputed"]and x["all_raw_wire_equal"]for x in rr["batches"])
assert r["counts"]==dict(cases=196,errors=0,fields=0,matched=196,mismatched=0,observed=196,values=196)and json.loads(get(receipt["stdout"]).splitlines()[-1])["failure"]is None
assert r["native"]==qual["native"]
assert len(r["artifacts"])==3489 and sum(e["bytes"]for e in r["artifacts"].values())==200899921
assert qual["complete_physical_read_index"]==readback["physical_file_index"]and qual["complete_decoded_owner_index"]==readback["decoded_owner_index"]
get(readback["physical_file_index"]);get(readback["decoded_owner_index"])
rq=getj(receipt["request"]);observed=getj(receipt["observed_cgroup"]);launch=getj(receipt["launch"])
for field in("stdin","stdout","stderr","unit_before","unit_after"):get(receipt[field])
assert receipt["command"]==rq["command"]==observed["actual_command"]
assert receipt["command"][1:4]==["-I","-S","-B"]and receipt["command"][4]==qual["native_controller"]["path"]
assert get(rq["controller"])==get(qual["native_controller"])
assert rq["env"]=={"PYTHONHASHSEED":"0"}and rq["task_kind"]==receipt["task_kind"]==observed["task_kind"]=="native196"
assert rq["timeout_seconds"]==observed["runtime_max_seconds"]==1200
assert rq["memory_max_bytes"]==4294967296 and observed["memory_max"]=="4294967296"
assert rq["unit"]==receipt["unit"]==observed["unit"]and rq["cwd"]==receipt["cwd"]==observed["cwd"]
assert rq["uid"]==rq["gid"]==observed["uid"]==observed["gid"]==1000
assert observed["request"]==identity(receipt["request"])
assert isinstance(observed["observed_time_ns"],int)and observed["observed_time_ns"]>0
assert rq["interpreter"]==observed["resolved_interpreter"]and rq["interpreter_invocation_path"]==receipt["command"][0]
assert observed["stdin_delivery"]==rq["stdin_delivery"]=="verified-original-regular-file-fd0"
assert pin(get(receipt["stdin"]))==identity(rq["stdin"])==identity(observed["stdin"])
assert get(receipt["stdin"])==get(qual["native_request"])
stdin=getj(qual["native_request"]);assert stdin["client_kind"]=="matching"
assert stdin["endpoint"]==qual["overlay_endpoint"]and stdin["current_binding"]==qual["overlay_binding"]
assert get(observed["original_launch"])==get(rq["original_launch"])
assert receipt["observation_check"]and observed["new_local_execution"]and rq["new_local_execution"]
assert not observed["old_H_job_replayed"]and not rq["historical_H_job_restarted"]and not observed["GitHub_execution"]
sp=observed["systemd_properties"];assert properties(observed["systemd_query_stdout"])==sp
assert sp["LoadState"]=="loaded"and sp["MemoryMax"]=="4294967296"and sp["RuntimeMaxUSec"]=="20min"
assert sp["Nice"]=="0"and sp["CPUQuotaPerSecUSec"]=="infinity"and int(sp["MainPID"])==observed["pid"]
assert sp["ControlGroup"]==observed["cgroup_path"]and observed["unit"]in observed["cgroup_path"]
anc=observed["ancestor_cgroups"];assert anc[0]["memory.max"]=="4294967296"and anc[0]["cpu.max"]=="max 100000"
for e in anc[1:]:
 if "memory.max"in e:assert e["memory.max"]=="max"or int(e["memory.max"])>=4294967296
 if "cpu.max"in e:assert e["cpu.max"]=="max 100000"
assert all(t in observed["flags"]for t in("optimize=0","dont_write_bytecode=1","no_site=1","isolated=1"))
assert 0<receipt["elapsed_seconds"]<1200 and not get(receipt["stderr"])
stdout=[json.loads(x)for x in get(receipt["stdout"]).splitlines()];assert len(stdout)==3
assert [x["observed"]for x in stdout[:2]]==[128,196]and stdout[-1]["counts"]==r["counts"]and stdout[-1]["failure"]is None
assert stdout[-1]["report"]==qual["native_report"]and stdout[-1]["status"]==r["status"]
fact=readback["actual_operator_checks"]["original196-matching"]
assert fact["receipt"]==qual["native_receipt"]and fact["actual_exit_code"]==0 and fact["original_task_passed"]and fact["complete_raw_records_read"]
assert readback["original65"]["processes"]==65 and readback["original65"]["all_exit_zero"]is True
old=getj(qual["old_timeout_receipt"]);old_after=getj(old["unit_after"])
assert old["timeout_seconds"]==1200 and old["memory_max_bytes"]==4294967296 and old["exit_code"]==1
assert old["output_complete"]and properties(old_after["stdout"])["Result"]=="timeout"
assert properties(old_after["stdout"])["ExecMainStatus"]=="15"and properties(old_after["stdout"])["ExecMainCode"]=="2"
assert get(old["stdout"])==get(old["stderr"])==b""and old["unit"]!=receipt["unit"]
old_stdin=getj(old["stdin"]);assert old_stdin["client_kind"]=="matching"
assert old_stdin["worker"]==stdin["worker"]==qual["native_controller"]
assert old_stdin["original_resources"]==stdin["original_resources"]==dict(batch_size=128,cwd=rq["cwd"],env=rq["env"],memory_max_bytes=4294967296,native_timeout_seconds=30,replay_timeout_seconds=10,timeout_seconds=1200)
assert old_stdin["original196_selection"]==stdin["original196_selection"]==qual["population"]
assert old_stdin["original_request"]==stdin["original_request"]and old_stdin["original_worker"]==stdin["original_worker"]
get(stdin["original_request"]);get(stdin["original_worker"])
assert qual["old_timeout_not_replaced"]is True and qual["same_native_old_and_new"]is True
assert pin(get(qual["selected_reference"]))==population["selected_reference_identity"]
assert pin(get(qual["selected_cases"]))==population["selected_cases_identity"]
assert [x["id"]for x in getj(population["original_population"])["cases"]]==ids

print(json.dumps(dict(status="PASS_LOSSLESS_ORIGINAL_MATCHING196_OVERLAY_RECORDS_ONLY",original_count=196,original_matched=196,members=idx["member_count"],unique_payloads=len(payloads),original_native_report=qual["native_report"],source=qual["source_index"],native=qual["native"],archived_original_bytes=sum(e["bytes"]for e in idx["members"].values()),whole_archive=idx["decoded"],native_executed=False,Torch_executed=False,raw_owner_wire_uploaded=False),sort_keys=True),flush=True)
