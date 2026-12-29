"""Fresh original65 build after the two distinct float8 diagnostic client fixes; complete SOURCE remains separate."""
import ast,hashlib,json,os,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
import resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
def no_process(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("prefix cannot launch a process")
sys.addaudithook(no_process)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
WATCH={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def relative(n):
 p=Path(n);assert str(p)==n and not p.is_absolute()and ".."not in p.parts;return p
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
stdin=sys.stdin.buffer.read();q=parse(stdin)
assert q["ready"]is True and q["schema"]=="r47.combined47.float8-seed-diagnostic.original65-request.v1"
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert I["schema"]=="r47.combined47.float8-seed-diagnostic-distinct-clients.index.v1"and I["parent_index"]==q["parent_index"]
 parent_raw=read(q["parent_index"]);parent=parse(parent_raw)
 assert pin(parent_raw)==dict(bytes=39289,sha256="45e70aa7b1cf695c61a01e69e3c50ca9c5f86e28cdce843c8eb929435699cf1f")
 R=parse(read(q["component_report"]));H=parse(read(q["component_handoff"]))
 assert q["structure_report"]==q["component_report"]and q["structure_handoff"]==q["component_handoff"]
 S=parse(read(q["structure_report"]));SH=parse(read(q["structure_handoff"]))
 status="PASS_FLOAT8_SEED_DIAGNOSTIC_COMPLETE110_ORIGINAL64_14_STRUCTURE_ONLY"
 assert R["status"]==H["status"]==S["status"]==SH["status"]==status
 assert R["source_index"]==H["source_index"]==S["source_index"]==q["source_index"]and H["report"]==q["component_report"]
 assert R["parent_index"]==H["parent_index"]==q["parent_index"]and SH["report"]==q["structure_report"]
 assert S["whole_client_inverse_checked"]and S["all110_input_output_readback"]and S["all82_source_bytes_unchanged"]and S["all64_units"]==64 and len(S["original14limits"])==14
 assert S["counts"]==dict(functions=4461,blocks=44269,instructions=211637)and S["unit_function_instances"]==4489 and S["maximum_ssa_slot"]==2046
 assert S["changed_native_functions"]==[]
 assert S["changed_physical_owners"]==[]
 assert S["compiler_executed"]is False and S["native_executed"]is False and S["semantic_models_executed"]is False and S["full_SOURCE_gate_executed"]is False
 assert S["original14limits"]==q["limits"]==parent["limits"]and S["all28_clients_unchanged"]is False and S["unchanged_members"]==108
 assert S["selected_client_changes"]==["canonical_client14/heptatorch/_tensor.py","client14/heptatorch/_tensor.py"]and S["unchanged_selected_group_clients"]==26
 assert S["source82_historical_rankn_client_unchanged"]is True and S["source82_historical_tensor_client_unchanged"]is True and S["source_deltas"]==dict(assignments=0,blocks=0,runtime_text_bytes=0)
 assert S["external_calls_before"]==parent["external_calls"]==26485 and S["external_calls_after"]==I["external_calls"]==26485
 launch=parse(read(q["structure_execution"]["launch"]));beg=parse(read(q["structure_execution"]["start"]));fin=parse(read(q["structure_execution"]["status"]));streams=parse(read(q["structure_execution"]["streams"]))
 assert launch["timeout_seconds"]==180 and launch["memory_max_bytes"]==2147483648
 assert beg["reused"]is False and beg["job"]["args"]==launch["args"]and beg["job"]["idempotency_key"]==launch["idempotency_key"]
 assert fin["job_id"]==streams["job_id"]==beg["job"]["id"]and fin["exit_code"]==0 and fin["timed_out"]is False and fin["output_complete"]and fin["output_durable"]
 assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
 actual=parse(streams["stdout"]["text"].encode());assert actual["source_index"]==q["source_index"]and actual["report"]==q["component_report"]and actual["status"]==status
 integration=read(q["structure_execution"]["controller"]);assert launch["args"][3]==q["structure_execution"]["controller"]["path"]and pin(integration)==dict(bytes=16779,sha256="d498178d6d3b2b103ed5f5e0fbfeddaf959bdcddc2dff2818277ac9ced9fdabe")
 binding_raw=read(H["complete110_binding"]);binding=parse(binding_raw)
 assert H["complete110_binding"]==S["complete110_binding"]and binding["parent_index"]==q["parent_index"]
 assert binding["all110_inputs_and_outputs_fully_read"]and binding["all82_source_bytes_equal"]and binding["all64_native_unit_bytes_equal"]
 assert binding["unchanged_members"]==108 and binding["unchanged_selected_group_clients"]==26 and len(binding["members"])==110
 binding_members={(r["group"],r["name"]):r for r in binding["members"]};assert len(binding_members)==110
 spec=parse(read(q["patch_spec"]));assert S["patch_spec"]==q["patch_spec"]and len(spec["changes"])==2 and spec["source_index"]==q["parent_index"]
 rows={};groups={};changed=[];before_groups={};inverse_records={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(I[g])==set(parent[g]);groups[g]={};rows[g]={};before_groups[g]={}
  for n,e in I[g].items():
   relative(n);record=binding_members[(g,n)]
   assert record["before"]==parent[g][n]and record["after"]==e
   before=read(parent[g][n]);after=read(e)
   assert record["whole_bytes_equal"]==(before==after)
   groups[g][n]=after;before_groups[g][n]=before;rows[g][n]=dict(e)
   if before!=after:
    changed.append(g+"/"+n);inverse_records[g+"/"+n]=record["complete_inverse"]
   else:assert record["complete_inverse"]is None
 assert sorted(changed)==["canonical_client14/heptatorch/_tensor.py","client14/heptatorch/_tensor.py"]and len(changed)==2
 assert sorted(x["group"]+"/"+x["name"]for x in S["changed_members"])==sorted(changed)
 for change in spec["changes"]:
  g,n=change["group"],change["name"];key=g+"/"+n
  assert change["before"]==parent[g][n]and change["whole_inverse"]==inverse_records[key]
  inv=parse(read(change["whole_inverse"]));before=before_groups[g][n];after=groups[g][n]
  assert inv["before_utf8"].encode()==before and inv["after_utf8"].encode()==after and inv["edits"]==change["edits"]and len(inv["edits"])==3
  assert read(change["after"])==after
  current=before
  for edit in inv["edits"]:
   a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert current.count(a)==1;current=current.replace(a,b)
  assert current==after
  for edit in reversed(inv["edits"]):
   a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert current.count(b)==1;current=current.replace(b,a)
  assert current==before
  current=before
  for fn in inv["whole_functions"]:
   a,b=fn["before_utf8"].encode(),fn["after_utf8"].encode()
   assert pin(a)==fn["before_pin"]and pin(b)==fn["after_pin"]and current.count(a)==1;current=current.replace(a,b)
  assert current==after and len(inv["whole_functions"])==2
  for fn in reversed(inv["whole_functions"]):
   a,b=fn["before_utf8"].encode(),fn["after_utf8"].encode();assert current.count(b)==1;current=current.replace(b,a)
  assert current==before
 changed_clients=sorted(changed)
 assert changed_clients==S["selected_client_changes"]and len(changed_clients)==2
 assert sum(groups[g][n]==before_groups[g][n]for g in("client14","canonical_client14")for n in groups[g])==26
 assert groups["source82"]==before_groups["source82"]and sum(map(len,groups.values()))==110
 assert groups["source82"]["client/heptatorch/_tensor.py"]==before_groups["source82"]["client/heptatorch/_tensor.py"]
 assert groups["source82"]["client/heptatorch/_rankn.py"]==before_groups["source82"]["client/heptatorch/_rankn.py"]
 inverse_pin=dict(complete110_binding=H["complete110_binding"],whole_distinct_client_inverses=inverse_records,all110_actual_before_after_bytes_checked=True)
 del binding_raw,binding,binding_members,before_groups
 proof_packed=read(S["structure_proof"]["compressed"]);proof_raw=zlib.decompress(proof_packed)
 assert pin(proof_raw)==S["structure_proof"]["decoded"]and SH["structure_proof"]==S["structure_proof"]
 structure_proof_pin=dict(compressed=S["structure_proof"]["compressed"],decoded=pin(proof_raw))
 del proof_packed,proof_raw
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";patches={}
 assert pin(source[runtime])==dict(bytes=15691888,sha256="43f021a8e770ce7741d5e7a473975915ef4b2e539cc3a31d4a46b4244fa3083a")
 manifest=parse(source[mr]);assert len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],functions=4461,blocks=44269,instructions=211637)
 for g in("client14","canonical_client14"):
  for n,b in groups[g].items():
   if n.endswith(".py"):ast.parse(b)
 composition=put(O/"FROZEN_PHYSICAL110_READBACK.json",dict(schema="r47.combined47.float8-seed-diagnostic.frozen-physical110-readback.v1",source_index=q["source_index"],parent_index=q["parent_index"],component_report=q["component_report"],component_handoff=q["component_handoff"],structure_report=q["structure_report"],structure_handoff=q["structure_handoff"],actual_structure_execution=q["structure_execution"],full_inverse=inverse_pin,full_structure_proof=structure_proof_pin,all110_inputs_fully_read=True,changed_from_parent=changed,changed_files=2,unchanged_files=108,all28_clients_bound=True,changed_client_files=2,unchanged_client_files=26,original_index_external_calls_field=I["external_calls"],all64_imported_call_occurrences=I["external_calls"],selected_client_changes=changed_clients,source82_historical_rankn_client_unchanged=True,full_SOURCE_admission=None,qualification=None))
 si=put(O/"DIAGNOSTIC_SOURCE_INDEX.json",dict(schema="r47.combined47.float8-seed-diagnostic.frozen-physical110-diagnostic-source-index.v1",original_index=q["source_index"],parent_index=q["parent_index"],composition=composition,**rows,functions=4461,blocks=44269,instructions=211637,external_calls=I["external_calls"],unit_count=64,limits=parent["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None))
 builder_raw=source["tools/current_runtime/build.py"];assert pin(builder_raw)==q["builder"]
 builder_path=Path(rows["source82"]["tools/current_runtime/build.py"]["path"])
 M=types.ModuleType("unchanged_original_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LIMITS==parent["limits"]==q["limits"]and len(M.LIMITS)==14
 read(q["compiler"]);read(q["linker"])
 source_root=Path(rows["source82"][mr]["path"]).parent
 def bound(p,sha):
  n="tools/current_runtime/source/"+str(Path(p).relative_to(source_root));b=source[n];assert pin(b)["sha256"]==sha;return b
 checked_runtime,checked_units,checked_summary=M.check_sources(manifest,source_root,bound)
 assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4461
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44269,instructions=211637)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==I["external_calls"]==S["external_calls_after"]==26485
 del checked_runtime,checked_units
 result.update(source_index=si,composition=composition,all110_source_pins_verified=True,all14_limits_unchanged=True,all64_original_source_checks=True,all64_imported_call_occurrences=imported_calls)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r47.combined47.float8-seed-diagnostic.original65-complete-input-prefix.v1",status="PASS_COMPLETE_PHYSICAL110_ORIGINAL64_COLD_PREFIX_ONLY"if error is None else"FAIL_COMPLETE_PHYSICAL110_ORIGINAL64_COLD_PREFIX_ONLY",**result,error=error,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,budget=dict(cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=120,cgroup_claimed=False),compiler_executed=False,native_executed=False,full_SOURCE_admission=None,qualification=None)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
