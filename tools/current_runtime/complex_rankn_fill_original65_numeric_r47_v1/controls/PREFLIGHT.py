"""Fresh original65 build of the three-fill candidate on wide-integer physical110; complete SOURCE remains separate."""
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
stdin=sys.stdin.buffer.read();q=parse(stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert pin(index_raw)==dict(bytes=39023,sha256="bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452")
 parent_raw=read(q["parent_index"]);parent=parse(parent_raw)
 assert pin(parent_raw)==dict(bytes=37566,sha256="666e1227154444a3c0895daee52dfc838afaca19edb6b2dc692f69846c16ca6a")
 R=parse(read(q["component_report"]));H=parse(read(q["component_handoff"]))
 assert q["structure_report"]==q["component_report"]and q["structure_handoff"]==q["component_handoff"]
 S=parse(read(q["structure_report"]));SH=parse(read(q["structure_handoff"]))
 status="PASS_COMPLEX_RANKN_FILL_COMPLETE110_ORIGINAL64_14_SSA_DECLARATIONS_CFG_STRUCTURE_ONLY"
 assert R["status"]==H["status"]==S["status"]==SH["status"]==status
 assert R["source_index"]==H["source_index"]==S["source_index"]==q["source_index"]and H["report"]==q["component_report"]
 assert R["parent_index"]==H["parent_index"]==q["parent_index"]and SH["report"]==q["structure_report"]
 assert S["whole110_inverse_checked"]and S["all64_units"]==64 and len(S["original14limits"])==14
 assert S["counts"]==dict(functions=4461,blocks=44289,instructions=211698)and S["unit_function_instances"]==4489 and S["maximum_ssa_slot"]==2046
 assert S["changed_native_functions"]==["complex_fill_v1","native_f32_nograd_fill_admit_v1","native_half_cast_fill_audit_r47_v1"]
 assert S["compiler_executed"]is False and S["native_executed"]is False and S["semantic_models_executed"]is False and S["full_SOURCE_gate_executed"]is False
 assert S["original14limits"]==q["limits"]==parent["limits"]and S["all28_clients_unchanged"]and S["unchanged_members"]==106
 launch=parse(read(q["structure_execution"]["launch"]));beg=parse(read(q["structure_execution"]["start"]));fin=parse(read(q["structure_execution"]["status"]));streams=parse(read(q["structure_execution"]["streams"]))
 assert launch["timeout_seconds"]==180 and launch["memory_max_bytes"]==2147483648
 assert beg["reused"]is False and beg["job"]["args"]==launch["args"]and beg["job"]["idempotency_key"]==launch["idempotency_key"]
 assert fin["job_id"]==streams["job_id"]==beg["job"]["id"]and fin["exit_code"]==0 and fin["timed_out"]is False and fin["output_complete"]and fin["output_durable"]
 assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
 actual=parse(streams["stdout"]["text"].encode());assert actual["source_index"]==q["source_index"]and actual["report"]==q["component_report"]and actual["status"]==status
 integration=read(q["structure_execution"]["controller"]);assert launch["args"][3]==q["structure_execution"]["controller"]["path"]and pin(integration)==dict(bytes=18620,sha256="51dbda3c4b3aab4d2eefe6449e9c625c6eb18d26bf712d4da7c94fd2aa8e4cf2")
 packed=read(H["full_source_inverse"]["compressed"]);raw=zlib.decompress(packed)
 assert pin(raw)==H["full_source_inverse"]["decoded"]and H["full_source_inverse"]==R["full_source_inverse"]
 inv=parse(raw);assert inv["before_index"]==parent and inv["after_index"]==I
 assert set(inv["groups"])=={"source82","client14","canonical_client14"}
 rows={};groups={};changed=[]
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(I[g])==set(parent[g])==set(inv["groups"][g]);groups[g]={};rows[g]={}
  for n,e in I[g].items():
   relative(n);r=inv["groups"][g][n];before=r["before_utf8"].encode();after=r["after_utf8"].encode();actual=read(e)
   assert pin(before)==r["before"]=={k:parent[g][n][k]for k in("bytes","sha256")}
   assert pin(after)==r["after"]=={k:e[k]for k in("bytes","sha256")}and actual==after
   groups[g][n]=actual;rows[g][n]=dict(e)
   if before!=after:changed.append(g+"/"+n)
 assert changed==inv["changed_members"]and len(changed)==4 and all(n.startswith("source82/")for n in changed)
 assert sum(map(len,groups.values()))==110
 inverse_pin=dict(compressed=H["full_source_inverse"]["compressed"],decoded=pin(raw))
 del packed,raw,inv
 proof_packed=read(S["structure_proof"]["compressed"]);proof_raw=zlib.decompress(proof_packed)
 assert pin(proof_raw)==S["structure_proof"]["decoded"]and SH["structure_proof"]==S["structure_proof"]
 structure_proof_pin=dict(compressed=S["structure_proof"]["compressed"],decoded=pin(proof_raw))
 del proof_packed,proof_raw
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";patches={}
 assert pin(source[runtime])==dict(bytes=15685131,sha256="7214fc172750d5ad1521dbef62b682de9e75f82e522dd097e5a2860764b2fd93")
 manifest=parse(source[mr]);assert len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],functions=4461,blocks=44289,instructions=211698)
 for g in("client14","canonical_client14"):
  for n,b in groups[g].items():
   if n.endswith(".py"):ast.parse(b)
 composition=put(O/"FROZEN_PHYSICAL110_READBACK.json",dict(schema="r47.complex-rankn-fill.frozen-physical110-readback.v1",source_index=q["source_index"],parent_index=q["parent_index"],component_report=q["component_report"],component_handoff=q["component_handoff"],structure_report=q["structure_report"],structure_handoff=q["structure_handoff"],actual_structure_execution=q["structure_execution"],full_inverse=inverse_pin,full_structure_proof=structure_proof_pin,all110_inputs_fully_read=True,changed_from_parent=changed,changed_files=4,unchanged_files=106,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28,original_index_external_calls_field=26485,all64_imported_call_occurrences=26485,full_SOURCE_admission=None,qualification=None))
 si=put(O/"DIAGNOSTIC_SOURCE_INDEX.json",dict(schema="r47.complex-rankn-fill.frozen-physical110-diagnostic-source-index.v1",original_index=q["source_index"],parent_index=q["parent_index"],composition=composition,**rows,functions=4461,blocks=44289,instructions=211698,external_calls=26485,unit_count=64,limits=parent["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None))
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
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44289,instructions=211698)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==26485
 del checked_runtime,checked_units
 result.update(source_index=si,composition=composition,all110_source_pins_verified=True,all14_limits_unchanged=True,all64_original_source_checks=True,all64_imported_call_occurrences=imported_calls)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r47.complex-rankn-fill.original65-complete-input-prefix.v1",status="PASS_COMPLETE_PHYSICAL110_ORIGINAL64_COLD_PREFIX_ONLY"if error is None else"FAIL_COMPLETE_PHYSICAL110_ORIGINAL64_COLD_PREFIX_ONLY",**result,error=error,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,budget=dict(cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=120,cgroup_claimed=False),compiler_executed=False,native_executed=False,full_SOURCE_admission=None,qualification=None)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
