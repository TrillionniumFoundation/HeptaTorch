"""Verify the complete recorded request-sync patch without executing clients, models or native code."""
import ast,hashlib,json,os,pathlib,stat,struct,sys
P=pathlib.Path
NS="tools/current_runtime/graph_owner_request_sync_r47_v1"
BASE="/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1"
ROLES=("client14","canonical_client14")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k] for k in("bytes","sha256")}
def pairs(rows):
 out={}
 for key,value in rows:
  need(key not in out,"duplicate JSON key "+str(key));out[key]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite JSON")))
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe_name(name):
 p=P(name);need(isinstance(name,str)and name and not p.is_absolute()and ".."not in p.parts and "."not in p.parts and "\\"not in name,"relative member")
 return p
def read_file(path):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"symlink "+str(path))
 with path.open("rb")as stream:
  before=os.fstat(stream.fileno());need(stat.S_ISREG(before.st_mode),"regular file")
  raw=stream.read();after=os.fstat(stream.fileno())
 latest=path.stat()
 need(all(getattr(before,k)==getattr(after,k)==getattr(latest,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read "+str(path))
 return raw
def body(raw,cls,name):
 tree=ast.parse(raw);scope=tree.body
 if cls:
  found=[n for n in scope if isinstance(n,ast.ClassDef)and n.name==cls];need(len(found)==1,"one class "+cls);scope=found[0].body
 found=[n for n in scope if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))and n.name==name]
 need(len(found)==1,"one definition "+name);n=found[0]
 return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def props(raw):
 out={}
 for line in raw.splitlines():
  if "="in line:
   k,v=line.split("=",1);need(k not in out,"duplicate systemd property");out[k]=v
 return out
def flags_guard(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.remove","os.unlink","os.rename","os.mkdir","os.rmdir")or event.startswith(("socket.","os.exec","os.spawn")):
  raise RuntimeError("archive verifier forbids processes, network and mutation")
 if event=="open":
  mode=args[1];flags=args[2]
  need(not isinstance(mode,str)or not any(c in mode for c in"wax+"),"read-only open")
  need(not isinstance(flags,int)or not flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND),"read-only flags")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use python3 -I -S -B")
 need(len(sys.argv)==1,"the default verifier takes no arguments and only writes stdout")
 sys.addaudithook(flags_guard)
 root=P(__file__).absolute().parent
 lock=parse(read_file(root/"LOCK"))
 manifest_raw=read_file(root/"MANIFEST.json")
 need(pin(manifest_raw)==lock["manifest"],"manifest lock")
 manifest=parse(manifest_raw);need(manifest["namespace"]==NS and lock["namespace"]==NS,"namespace")
 need(set(manifest["files"]).isdisjoint({"MANIFEST.json","LOCK"}),"acyclic manifest")
 actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 need(actual==set(manifest["files"])|{"MANIFEST.json","LOCK"},"complete package membership")
 members={}
 for name,e in manifest["files"].items():
  raw=read_file(root/safe_name(name));need(pin(raw)==ident(e),"member pin "+name);members[name]=raw
 J=lambda name:parse(members[name])
 index=J("ARCHIVE_INDEX.json");need(index["schema"]=="r47.graph-owner-request-sync.archive-index.v1","archive schema")
 originals={}
 for original,e in index["original_files"].items():
  need(P(original).is_absolute(),"original absolute locator")
  raw=members[e["member"]];need(pin(raw)==ident(e),"original bytes "+original);originals[original]=raw
 def get(e):
  raw=originals[e["path"]];need(pin(raw)==ident(e),"original declared pin "+e["path"]);return raw
 def getj(e):return parse(get(e))
 def M(e):
  raw=members[e];ast.parse(raw,e);compile(raw,e,"exec");return pin(raw)
 # No archived Python module is imported or executed.
 for name in members:
  if name.endswith(".py"):M(name)
 cfg=J("controls-v1/INPUTS.json");spec=J("controls-v1/PATCH_SPEC.json")
 need(pin(members["controls-v1/PATCH_SPEC.json"])==cfg["patch_spec"],"exact patch config")
 old_method=spec["whole_before_utf8"].encode();new_method=spec["whole_after_utf8"].encode()
 need(pin(old_method)==spec["before"]and pin(new_method)==spec["after"],"whole request bodies")
 need(spec["actual_native"]is None,"patch native remains unqualified")
 report=J("client-proposal-v1/REPORT.json");handoff=J("client-proposal-v1/HANDOFF.json")
 need(report["status"]==handoff["status"]=="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_CORRECTION","materialization status")
 need(getj(handoff["report"])==report and handoff["clients"]==report["client_files"],"materialization handoff")
 parent=getj(report["source_parent_index"])
 need(pin(get(report["source_parent_index"]))in cfg["allowed_parent_indexes"],"exact parent index")
 need(report["files"]==28 and report["other26_byte_identical"]and report["original_native_transport_unchanged"]and report["original_graph_probe_and_sync_unchanged"]and report["every_actual_frame_retains_original_graph_observation"],"client scope")
 need(report["compiler_executed"]is False and report["native_executed"]is False and handoff["actual_native"]is None,"materialization scope")
 inverse=getj(report["whole_file_inverse"])
 need(inverse["schema"]=="r47.graph-owner-request-sync.two-client-inverse.v1"and set(inverse["files"])==set(ROLES)and inverse["original_other26_files_byte_identical"],"complete inverse")
 changed=[]
 for role in ROLES:
  a=parent[role];b=report["client_files"][role]
  need(len(a)==len(b)==14 and set(a)==set(b),"same full fourteen "+role)
  need(report["changed_members"][role]==["heptatorch/_tensor.py"],"one changed member")
  for name in a:
   new=get(b[name]);ast.parse(new,name)
   if name=="heptatorch/_tensor.py":
    x=inverse["files"][role];old=x["whole_before_utf8"].encode()
    need(x["whole_after_utf8"].encode()==new and x["member"]==name,"full inverse contents")
    need(pin(old)==x["before"]==ident(a[name])==cfg["original_tensor_files"][role]and pin(new)==x["after"],"complete file endpoints")
    need(body(old,"_OwnedGraphNativeSession","request")==old_method and body(new,"_OwnedGraphNativeSession","request")==new_method,"exact method boundaries")
    need(old.count(old_method)==new.count(new_method)==1,"unique complete method")
    need(old.replace(old_method,new_method,1)==new and new.replace(new_method,old_method,1)==old,"whole-file forward and inverse")
    for owner,name2 in(("_OwnedGraphNativeSession","_observed"),("_OwnedGraphNativeSession","exchange"),("_OwnedGraphNativeSession","_graph_probe"),("TensorSession","_sync_native_graph_owners"),("TensorSession","_clear_native_graph_owners")):
     need(body(old,owner,name2)==body(new,owner,name2),"preserved lifecycle method")
    originals[a[name]["path"]]=old
    changed.append(dict(role=role,before=pin(old),after=pin(new)))
   else:
    need(ident(a[name])==pin(new),"other26 whole bytes unchanged")
    originals[a[name]["path"]]=new
  transport=get(a["heptatorch/_native.py"])
  for method in("request","exchange","command"):body(transport,"NativeSession",method)
 need(len(changed)==2,"exact two changed files")
 model=J("lifecycle-model-v1/REPORT.json");mh=J("lifecycle-model-v1/HANDOFF.json")
 proof=getj(model["proof"])
 need(model["status"]==mh["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and getj(mh["report"])==model and mh["actual_native"]is None,"lifecycle handoff")
 need(proof["schema"]=="r47.graph-owner-request-sync.lifecycle-model-proof.v1"and proof["model_transport"]is True and proof["native_executed"]is False,"model boundary")
 names=["retained_"+str(n)for n in(0,1,2,16,128)]+["direct","no_grad","drop_finalizers","drop_finalizers_no_grad","acquire","acquire_no_grad","live_error","closed_error","close_success","bad_probe","bad_disable","bad_restore","invalid_before_wire","orphan_owner","direct_no_grad"]
 cases=proof["cases"];need(len(cases)==model["comparison_count"]==40,"all forty comparisons")
 need([(x["role"],x["case"]["name"])for x in cases]==[(r,n)for r in ROLES for n in names],"complete ordered cases")
 for x in cases:
  need(x["all_final_owner_and_lifecycle_states_equal"]is True and x["all_application_and_grad_mode_wire_equal"]is True,"exact comparison recorded")
  a,b=x["before_probes"],x["after_probes"];n=x["case"]["nodes"];name=x["case"]["name"]
  need(isinstance(a,int)and isinstance(b,int)and 0<=b<=a and x["result"]["sync_guard"]is False,"model probe and final guard")
  if name.startswith("retained_"):need(a==2*n and b==n,"retained counts")
  if name=="no_grad":need(a==4*n and b==3*n,"all three no-grad frames")
  if name.startswith("direct"):need(a==b,"direct exchange unchanged")
  for rawhex in x["result"]["public_and_mode_wire"]:
   wire=bytes.fromhex(rawhex);need(len(wire)>=32,"modeled complete frame")
   count,length,_=struct.unpack_from("<3Q",wire,8)
   need(length==len(wire)==32+64*count,"modeled full frame length")
 need(sum(x["before_probes"]for x in cases)==model["before_probes"]==704 and sum(x["after_probes"]for x in cases)==model["after_probes"]==392,"complete probe totals")
 neg=proof["negative_controls"]
 expected_mutations=[(r,m)for r in ROLES for m in("remove outer closed-error cleanup","remove request Session gate")]
 need([(x["role"],x["mutation"])for x in neg]==expected_mutations,"four actual mutations")
 for x in neg:
  need(x["rejected"]is True and x["expected"]!=x["actual"],"mutation distinguishes lifecycle")
  if x["mutation"]=="remove request Session gate":need(x["actual"]["error"]==dict(type="AssertionError",text="request transport before Session gate"),"lock-order mutation")
 need([{k:v for k,v in x.items()if k not in("expected","actual")}for x in neg]==model["negative_controls"],"negative report complete")
 need(all(model[k]is True for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used","transport_modeled","native_equivalence_not_yet_qualified")),"model predicates")
 need(all(model[k]is False for k in("native_executed","compiler_executed","Torch_executed")),"model qualification boundary")
 def receipt(directory,name,controller_dir,script):
  prefix=directory+"/receipts/"+name+"/"
  r=J(prefix+"RECEIPT.json");q=getj(r["request"]);launch=getj(r["launch"]);o=getj(r["observed_cgroup"])
  for key in("unit_before","unit_after","stdout","stderr"):get(r[key])
  need(r["schema"]=="r47.c188.actual-local-source-stage.v1"and q["schema"]=="r47.c188.local-source-stage-request.v1","original record schemas")
  need(r["exit_code"]==0 and r["error"]is None and r["supervisor_timeout"]is False and r["output_complete"]is True and r["observation_check"]is True,"actual completion")
  need(0<r["elapsed_seconds"]<=180 and r["timeout_seconds"]==q["timeout_seconds"]==180 and r["memory_max_bytes"]==q["memory_max_bytes"]==2147483648,"original resource profile")
  need(r["stdin"]is None and q["stdin"]is None and launch["stdin"]is None,"original no stdin")
  need(r["command"]==q["command"]==o["actual_command"] and r["command"][:4]==["/usr/bin/python3","-I","-S","-B"]and r["command"][4]==BASE+"/"+script,"complete command")
  need(q["source_script"]==pin(members[script])and get(q["source_script"]|{"path":r["command"][4]})==members[script],"controller identity")
  need(r["cwd"]==q["cwd"]==o["cwd"]==launch["cwd"]and r["unit"]==q["unit"]==o["unit"],"cwd and unit")
  need(q["env"]=={"LC_ALL":"C.UTF-8","PATH":"/usr/bin:/bin","PYTHONHASHSEED":"0"},"source environment")
  need(r["new_local_execution"]is True and r["old_H_job_replayed"]is False and r["GitHub_execution"]is False and q["historical_H_job_restarted"]is False,"new local execution identity")
  need(o["request"]==ident(r["request"])and o["memory_max"]=="2147483648"and o["runtime_max_seconds"]==180 and o["uid"]==q["uid"]==1000 and o["gid"]==q["gid"]==1000,"observed exact limits")
  need(isinstance(o["observed_time_ns"],int)and o["observed_time_ns"]>0,"exact integer nanoseconds")
  sp=o["systemd_properties"]
  need(sp["LoadState"]=="loaded"and sp["MemoryMax"]=="2147483648"and sp["RuntimeMaxUSec"]=="3min"and sp["Nice"]=="0"and sp["CPUQuotaPerSecUSec"]=="infinity"and int(sp["MainPID"])==o["pid"],"live systemd properties")
  need(sp==props(o["systemd_query_stdout"]),"full systemd output")
  need(sp["ControlGroup"]==o["cgroup_path"]and o["unit"]in o["cgroup_path"],"same live cgroup")
  ancestors=o["ancestor_cgroups"]
  need(ancestors[0]["memory.max"]=="2147483648"and ancestors[0]["cpu.max"]=="max 100000","actual cgroup files")
  for ancestor in ancestors[1:]:
   if "cpu.max"in ancestor:need(ancestor["cpu.max"]=="max 100000","unlimited parent CPU")
   if "memory.max"in ancestor:need(ancestor["memory.max"]=="max"or int(ancestor["memory.max"])>=2147483648,"parent memory budget")
  need("optimize=0"in o["flags"]and "dont_write_bytecode=1"in o["flags"]and "no_site=1"in o["flags"]and "isolated=1"in o["flags"],"observed interpreter flags")
  entry=BASE+"/"+controller_dir+"/LOCAL_STAGE_ENTRY.py"
  expected_launch=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--service-type=exec","--unit="+r["unit"],"--working-directory="+r["cwd"],"--property=MemoryAccounting=yes","--property=MemoryMax=2147483648","--property=RuntimeMaxSec=180","--property=Nice=0","--property=KillMode=control-group","--property=TimeoutStopSec=15s","--property=OOMPolicy=stop","--setenv=XDG_RUNTIME_DIR=/run/user/1000","--setenv=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus","/usr/bin/python3","-I","-S","-B",entry,r["request"]["path"],r["observed_cgroup"]["path"]]
  need(launch["argv"]==expected_launch,"complete original launch")
  need(launch["environment"]==dict(q["env"],XDG_RUNTIME_DIR="/run/user/1000",DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/1000/bus"),"launch environment")
  for key in("unit_before","unit_after"):
   unit=getj(r[key]);need(unit["exit_code"]==0 and unit["stderr"]=="","unit query completion")
   p=props(unit["stdout"])
   need(p==dict(Id=r["unit"],LoadState="not-found",ActiveState="inactive",SubState="dead",RuntimeMaxUSec="infinity",MainPID="0",Result="success",ExecMainCode="0",ExecMainStatus="0",ControlGroup="",MemoryMax="infinity"),"completed unloaded unit")
  need(not get(r["stderr"]),"empty actual stderr")
  final=J(directory+"/FINAL_REPORT.json")
  need(getj(final["receipt"])==r and final["native_executed"]is False and final["compiler_executed"]is False,"outer actual report")
  out=parse(get(r["stdout"]));need(out["status"]==getj(final["handoff"])["status"]and out["handoff"]==final["handoff"],"full actual stdout")
  cm=J(controller_dir+"/CONTROL_MANIFEST.json")
  for name2,e in cm["files"].items():need(pin(members[controller_dir+"/"+name2])==ident(e),"original execution controls")
  return dict(name=r["name"],receipt=pin(members[prefix+"RECEIPT.json"]),elapsed_seconds=r["elapsed_seconds"],observed_time_ns=o["observed_time_ns"],command=r["command"],timeout_seconds=180,memory_max_bytes=2147483648)
 actual_receipts=[
  receipt("actual-materialize-v1","graph-request-sync-materialize-c210-v1","execution-v1","controls-v1/APPLY_CLIENTS.py"),
  receipt("actual-model-v1","graph-request-sync-lifecycle-c210-v1","model-execution-v1","model-controls-v1/MODEL.py")]
 endpoint=J("overlay-prepared/ENDPOINT.json");overlay_index=getj(endpoint["source_index"])
 need(getj(endpoint["cold_source_index"])==parent and endpoint["cold_source_index"]==report["source_parent_index"],"same cold source endpoint")
 expected=dict(parent,schema="r47.graph-owner-request-sync.static-source-index.v1",status="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_SOURCE_ONLY",parent_index=endpoint["cold_source_index"],**report["client_files"])
 need(overlay_index==expected and len(overlay_index["source82"])==82 and overlay_index["source82"]==parent["source82"],"only exact client overlay")
 need(pin(members["parent/SOURCE_COLD_BINDING.py"])=={"bytes":95932,"sha256":"4e2a66a1182b120d2b9048b22f80589fc53598deca64610ce149afc73aae36df"},"complete unchanged parent binding")
 need(get(endpoint["parent_binding"])==members["parent/SOURCE_COLD_BINDING.py"],"parent binding declaration")
 parent_endpoint=getj(endpoint["parent_endpoint"])
 need(parent_endpoint["source_index"]==endpoint["cold_source_index"]and parent_endpoint["native"]==endpoint["native"]and parent_endpoint["cold_report"]==endpoint["cold_report"],"native parent declarations preserved")
 bind=ast.parse(members["overlay-prepared/SOURCE_COLD_CLIENT_BINDING.py"])
 frozen=[n for n in bind.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="FROZEN_ENDPOINT"for t in n.targets)]
 need(len(frozen)==1 and isinstance(frozen[0].value,ast.Call),"one frozen endpoint")
 need(parse(ast.literal_eval(frozen[0].value.args[0]))==endpoint,"binding literal exact endpoint")
 preparation=J("overlay-prepared/PREPARATION_REPORT.json")
 need(preparation["status"]=="PASS_EXACT_CLIENT_OVERLAY_AND_UNCHANGED196_CONTROLS_ONLY"and preparation["source_index"]==endpoint["source_index"]and preparation["matching196_qualification"]is None,"preparation scope")
 need(preparation["source82_full_read"]is True and preparation["original14functions_unchanged"]is True and preparation["full_original_cold_binding_deferred_to_unchanged_native_worker"]is True,"original preparation predicates")
 need(preparation["native_executed"]is False and preparation["compiler_executed"]is False and preparation["Torch_executed"]is False,"preparation not native")
 for e in preparation["read_inputs"].values():
  if e["path"]in originals:need(pin(originals[e["path"]])==ident(e),"preparation archived input")
 for e in parent["source82"].values():need(preparation["read_inputs"][e["path"]]==e,"recorded complete source read")
 q=getj(preparation["request"]);launch=getj(preparation["launch"]);inverse=J("overlay-prepared/COMPLETE_REQUEST_LAUNCH_INVERSE.json")
 for kind,new,raw,allowed in(("request",q,get(preparation["request"]),{"current_binding","endpoint","output","purpose"}),("launch",launch,get(preparation["launch"]),{"stdin","idempotency_key"})):
  row=inverse[kind];need(row["whole_after_utf8"].encode()==raw,"whole after controls")
  old=parse(row["whole_before_utf8"]);changes={k for k in set(old)|set(new)if old.get(k)!=new.get(k)}
  need(changes==set(row["changed_keys"])==allowed,"exact controlled fields")
  need({**new,**{k:old[k]for k in changes}}==old,"whole control inverse")
 need(launch["stdin"].encode()==get(preparation["request"])and launch["args"]==["-I","-S","-B",q["worker"]["path"]],"original worker argv and exact stdin")
 need(launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={"PYTHONHASHSEED":"0"},"unchanged native task limits")
 need(q["original_resources"]==dict(timeout_seconds=1200,memory_max_bytes=4294967296,cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},batch_size=128,native_timeout_seconds=30,replay_timeout_seconds=10),"all original resources")
 ci=getj(q["controller_inverse"]);worker=get(q["worker"]);original=get(q["original_worker"])
 need(worker==ci["whole_after_utf8"].encode()and original==ci["whole_before_utf8"].encode()and len(ci["original_functions"])==14,"complete old worker inverse")
 need(pin(worker)=={"bytes":26367,"sha256":"1b404250e4dee7d0a144ac5dd87601d95e27bea71f8ccedde12a3c028727dd62"},"original unchanged196 worker")
 current=original
 for e in ci["exact_edits"]:
  need(current.count(e["before"].encode())==1,"unique prior worker edit");current=current.replace(e["before"].encode(),e["after"].encode(),1)
 need(current==worker,"complete original worker forward")
 for e in reversed(ci["exact_edits"]):
  need(current.count(e["after"].encode())==1,"unique reverse worker edit");current=current.replace(e["after"].encode(),e["before"].encode(),1)
 need(current==original,"complete worker reverse")
 for name,e in ci["original_functions"].items():need(body(worker,None,name)==body(original,None,name)and pin(body(worker,None,name))==ident(e),"original fourteen functions")
 selection=getj(q["original196_selection"])
 need(len(selection["original_case_ids"])==selection["selected_count"]==196 and len(set(selection["original_case_ids"]))==196,"full original196 identities")
 need(q["client_kind"]=="matching"and getj(q["endpoint"])==endpoint and get(q["current_binding"])==members["overlay-prepared/SOURCE_COLD_CLIENT_BINDING.py"],"explicit matching overlay binding")
 pty=J("overlay-prepared/PREPARATION_PTY.json")
 need(pty["output_complete"]is True and pty["status"]["exit_code"]==0 and pty["status"]["state"]=="exited"and pty["status"]["capture_error"]is None,"actual preparation terminal")
 raw=bytes.fromhex(pty["bytes_hex"])
 need(hashlib.sha256(raw).hexdigest()==pty["chunk_sha256"]and raw.decode()==pty["text"]and len(raw)==pty["status"]["bytes_seen"]==pty["status"]["bytes_stored"],"complete original terminal stream")
 need(parse(raw)["report"]==dict(path=BASE+"/overlay-prepared-v1/PREPARATION_REPORT.json",**pin(members["overlay-prepared/PREPARATION_REPORT.json"])),"actual preparation terminal result")
 result=dict(schema="r47.graph-owner-request-sync.default-readonly-verification.v1",status="PASS_COMPLETE_RECORDED_REQUEST_SYNC_PATCH_AND_MODEL_ONLY",namespace=NS,package_members=len(actual),payload_bytes=sum(len(x)for x in members.values()),original_members=len(index["original_files"]),two_complete_file_inverses=True,all28_candidate_files_read=True,other26_byte_identical=True,all82_source_descriptors_unchanged=True,model_comparisons=40,model_negative_controls=4,before_probes=704,after_probes=392,actual_receipts=actual_receipts,overlay_preparation_checked=True,original196_worker_and_fourteen_functions_unchanged=True,original196_resources_unchanged=True,parent_native_binary_and_all65_records_read_by_this_verifier=False,models_reexecuted=False,clients_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,new196_qualification=None,whole_pytorch_rewrite_complete=False)
 print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
