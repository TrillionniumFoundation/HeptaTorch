import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import base64,copy,re,stat,traceback,zlib
FIXED=json.loads("{\"schema\":\"r54.c8fd.original3043.client-factory-caller.v1\",\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1\",\"controls\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1\",\"driver\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/RUN_CLIENT_FACTORY.py\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-prepared-v1\",\"evidence\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-materialization-actual-v1\",\"factory\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING_FACTORY.py\",\"bytes\":23142,\"sha256\":\"f636ed5c95d4d20e6bfcc17d8919c395ede1e149ee87f7804d58e75201a3dea1\"},\"factory_template\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/FACTORY_REQUEST.unbound.json\",\"bytes\":3198,\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\"},\"guard\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_NO_EFFECTS.py\",\"bytes\":2346,\"sha256\":\"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9\"},\"original_driver\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_RUN_GENUINE_COLLECTOR.py\",\"bytes\":18446,\"sha256\":\"d0157aaf4889e4c9904cc4e6d9f0f92724d54e66d9fc82e7875464c4f87437d6\"},\"interface\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CLIENT_BINDING_INTERFACE.original.json\",\"bytes\":8093,\"sha256\":\"02d7e4f5ed2cb4b5f2d8960c5c62e98efa88ccefca3a73fd0753e6921a5bf97b\"},\"prepare\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-supervised-controls-v1/PREPARE_ORIGINAL3043_C8FD.v1.py\",\"bytes\":30725,\"sha256\":\"30d6cdfd22469fe0f546c92c1e064b4e0029d017c93cc2c1c9748a66684bb885\"},\"control_inputs\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-supervised-controls-v1/CONTROL_INPUTS.json\",\"bytes\":6902,\"sha256\":\"8b825ad642d1974ff9bad713921cd3afd1c03078e237ab3864e283d60d6ed2af\"},\"target\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-supervised-controls-v1/EXACT_TARGET.json\",\"bytes\":4560,\"sha256\":\"44ccf7c74ebed8abc255e0379a3c1e86bb4aa9a05dc08affc2ab8844f5c11faa\"},\"command\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL3043_QUALIFIED_COMMAND.unbound.json\",\"bytes\":1584,\"sha256\":\"d4387d9e01778a75140bc8cb6e5e83096d77b84bf6fd8fd6cf4848da5ea859a4\"},\"output_names\":[\"GENUINE_ORIGINAL32_POSITIVE.json.zlib\",\"CURRENT_SOURCE_COLD_REPORT.json\",\"SOURCE_COLD_ENDPOINT.json\",\"CLIENT_BINDING_REQUEST.json\",\"SOURCE_COLD_CLIENT_BINDING.py\",\"CLIENT_BINDING_COMPLETE_WHOLE_INVERSE.json\",\"CLIENT_BINDING_FINAL_DATA_INVERSE.json\",\"CLIENT_ENDPOINT_COMPLETE_RELATION.json\",\"FACTORY_PROOF.json\"],\"profiles\":{\"existing_collect_only\":{\"cpu_seconds\":15,\"alarm_seconds\":30,\"timeout_seconds\":35,\"memory_max_bytes\":536870912},\"original32_full_result\":{\"cpu_seconds\":900,\"alarm_seconds\":1200,\"timeout_seconds\":1210,\"memory_max_bytes\":2147483648}}}")
ROOT=Path(FIXED['root'])
OUTPUT=Path(FIXED['output'])
EVIDENCE=Path(FIXED['evidence'])
READS={}
READ_CALLS=0
ORDERED_READS=[]
FACTORY_READS={}
DERIVE_CALLS=0
FORBIDDEN_CALLS=[]
def full_row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"},"closed full input row")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and p.is_relative_to(ROOT),"input under the fixed H root")
 need(type(r["bytes"])is int and r["bytes"]>=0 and type(r["sha256"])is str and re.fullmatch("[0-9a-f]{64}",r["sha256"])is not None,"complete input identity")
 return r
def validate_request(q):
 keys={"schema","ready","driver","whole_inverse","factory","factory_template","factory_request","request_inverse","guard","original_driver","interface","prepare","control_inputs","target","command","output","evidence","resource_profile","resource"}
 need(type(q)is dict and set(q)==keys and q["schema"]==FIXED["schema"],"closed factory caller request")
 need(q["ready"]is True,"unbound request rejected before any input read, resource change or output")
 need(q["resource_profile"]in FIXED["profiles"]and q["resource"]==FIXED["profiles"][q["resource_profile"]],"explicit existing finite resource profile")
 for key in("driver","whole_inverse","factory","factory_template","factory_request","request_inverse","guard","original_driver","interface","prepare","control_inputs","target","command"):full_row(q[key])
 for key in("factory","factory_template","guard","original_driver","interface","prepare","control_inputs","target","command"):need(q[key]==FIXED[key],"frozen whole caller input "+key)
 need(q["driver"]["path"]==FIXED["driver"]and q["whole_inverse"]["path"]==FIXED["controls"]+"/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json","fixed driver and complete source inverse")
 need(q["factory_request"]["path"]==FIXED["controls"]+"/FACTORY_REQUEST.ready.json"and q["request_inverse"]["path"]==FIXED["controls"]+"/FACTORY_REQUEST_READY_WHOLE_INVERSE.json","explicit future bound request and whole inverse")
 need(q["output"]==FIXED["output"]and q["evidence"]==FIXED["evidence"],"two fixed isolated output roots")
 return q["resource"]

def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
def tracked_read(r):
 b=stable_read(r)
 ORDERED_READS.append(dict(ordinal=len(ORDERED_READS)+1,requested=parse(enc(r)),complete_result=pin(b)))
 return b
def alarm_handler(_signum,_frame):raise TimeoutError("finite client factory caller wall budget")
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def frozen_put(p,b):
 need(type(b)is bytes and not os.path.lexists(p),"create-only complete new evidence")
 row=put(p,b)
 fd=os.open(str(p),os.O_RDONLY|os.O_NOFOLLOW)
 try:os.fchmod(fd,0o400);os.fsync(fd);s=os.fstat(fd)
 finally:os.close(fd)
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o400 and p.read_bytes()==b,"whole readonly new evidence")
 return row
def same_helpers(before,after):
 names=("need","pin","ident","unique","parse","enc","whole","inverse","metadata","put","module","stable_read","tracked_read")
 def spans(raw):
  text=raw.decode();tree=ast.parse(text)
  return {n.name:ast.get_source_segment(text,n)for n in tree.body if isinstance(n,ast.FunctionDef)}
 a,b=spans(before),spans(after)
 for name in names:need(a[name]==b[name],"entire original helper preserved "+name)
 return list(names)
def literal_json(raw,key):
 tree=ast.parse(raw);found=[n.value for n in tree.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==key]
 need(len(found)==1,"one frozen JSON literal "+key);v=found[0]
 need(isinstance(v,ast.Call)and isinstance(v.func,ast.Attribute)and isinstance(v.func.value,ast.Name)and v.func.value.id=="json"and v.func.attr=="loads"and len(v.args)==1 and not v.keywords and isinstance(v.args[0],ast.Constant)and type(v.args[0].value)is str,"explicit frozen JSON literal")
 return parse(v.args[0].value)
def ready_relation(template,ready,relation):
 x=parse(relation);need(x["fields"]==["ready","original32_report"]and whole(x["before"])==template and whole(x["after"])==ready,"whole two-field ready factory request")
 a,b=parse(template),parse(ready);need(a["ready"]is False and a["original32_report"]is None and b["ready"]is True,"only actual successful report can bind")
 full_row(b["original32_report"]);restored=copy.deepcopy(b)
 for k in x["fields"]:restored[k]=a[k]
 need(restored==a and set(b)==set(a),"complete factory request data inverse")
 return b
def factory_read(r):
 full_row(r);raw=tracked_read(r);prior=FACTORY_READS.get(r["path"])
 need(prior is None or prior==r,"one exact factory input identity");FACTORY_READS[r["path"]]=dict(r)
 return raw
def monitor(frame,event,arg):
 global DERIVE_CALLS
 if event!="call":return
 owner=frame.f_globals.get("__name__");name=frame.f_code.co_name
 if owner=="_frozen_client_factory"and name=="derive":DERIVE_CALLS+=1
 if name in("verify","source","machine")and owner in("_frozen_client_factory","_fixed_current_client_wrapper_template","_recorded_original32_complete_source_binding","_r47_complete_current_source_cold_binding"):
  FORBIDDEN_CALLS.append(dict(module=owner,function=name));raise RuntimeError("pure factory cannot run fresh SOURCE or machine verification")
def validate_payloads(F,result,q,fq,target):
 need(type(result)is dict and set(result)=={"schema","files","proof"}and result["schema"]=="r54.c8fd.original3043.client-binding-factory-payloads.v1","complete original factory return")
 need(type(result["files"])is list and len(result["files"])==9,"all nine factory payloads")
 files={};rows={}
 for item in result["files"]:
  name=Path(item["path"]).name;need(name in FIXED["output_names"]and name not in files and item["path"]==str(OUTPUT/name),"exact closed nine output paths")
  expected={"path","bytes","sha256","encoding","data_base64"if name.endswith(".zlib")else"whole_utf8"}
  need(set(item)==expected,"whole payload fields")
  if name.endswith(".zlib"):
   need(item["encoding"]=="base64","original positive compressed encoding");raw=base64.b64decode(item["data_base64"],validate=True)
  else:
   need(item["encoding"]=="utf8"and type(item["whole_utf8"])is str,"whole text payload");raw=item["whole_utf8"].encode()
   if name.endswith(".py"):ast.parse(raw);compile(raw,item["path"],"exec")
   else:parse(raw)
  need(pin(raw)==ident(item),"whole emitted file bytes");files[name]=raw;rows[name]=dict(path=item["path"],**pin(raw))
 need(set(files)==set(FIXED["output_names"]),"exact nine-file output population")
 proof=result["proof"];need(enc(proof)==files["FACTORY_PROOF.json"]and parse(files["FACTORY_PROOF.json"])==proof,"whole factory proof bytes")
 need(proof["schema"]=="r54.c8fd.original3043.client-binding-factory-result.v1"and proof["status"]=="PREPARED_CURRENT_CLIENT_BINDING_FROM_COMPLETE_ORIGINAL32_ONLY","exact factory preparation scope")
 need(proof["complete_original32_recorded_controls"]==32 and len(proof["complete_original32_mutation_envelopes"])==32 and [x["id"]for x in proof["complete_original32_mutation_envelopes"]]==list(range(1,33)),"complete original32 population")
 for name in("complete_original32_result_canonical_bytes_equal","mutation_compressed_bytes_checked","positive_raw_bytes_preserved","positive_compressed_bytes_preserved_without_recompression","all_input_bytes_reread_unchanged","fresh_binding_required_by_emitted_wrapper","original110_client28_object64_stack_algorithms_retained"):
  need(proof[name]is True,"complete factory invariant "+name)
 for name in("mutation_proof_algorithms_reexecuted","fresh_SOURCE_and_machine_binding_reexecuted_by_factory","original32_reexecuted","compiler_executed","linker_executed","native_executed","resource_limits_changed","filesystem_writes_performed"):
  need(proof[name]is False,"pure factory scope "+name)
 need(proof["full3043_qualification"]is None and proof["full_PyTorch_qualification"]is None,"factory never transfers numerical qualification")
 need(proof["original32_mutable_input_MAX_DECODED_unchanged"]==134217728 and proof["complete_result_exact_decoded_bound"]==proof["original32_complete_result"]["decoded"]["bytes"],"original decoder and exact aggregate extent")
 need(proof["original32_report"]==fq["original32_report"]and proof["source_index"]==target["canonical_source_index"]and proof["native"]==target["native"],"same successful report and exact current target")
 for name in("source_binding","binding_request","source_contract","original_wrapper","original_endpoint","wrapper_template","endpoint_template"):need(proof[name]==fq[name],"fixed proof input "+name)
 need(proof["complete_input_rows"]==[FACTORY_READS[p]for p in sorted(FACTORY_READS)],"every actual factory input represented in complete proof")
 for field,name in(("client_endpoint","CLIENT_BINDING_REQUEST.json"),("client_wrapper","SOURCE_COLD_CLIENT_BINDING.py"),("source_cold_endpoint","SOURCE_COLD_ENDPOINT.json"),("cold_report","CURRENT_SOURCE_COLD_REPORT.json"),("complete_wrapper_inverse","CLIENT_BINDING_COMPLETE_WHOLE_INVERSE.json"),("final_wrapper_inverse","CLIENT_BINDING_FINAL_DATA_INVERSE.json"),("endpoint_relation","CLIENT_ENDPOINT_COMPLETE_RELATION.json")):need(proof[field]==rows[name],"whole payload reference "+field)
 need(proof["original32_genuine_positive"]["compressed"]==rows["GENUINE_ORIGINAL32_POSITIVE.json.zlib"],"original positive payload preserved")
 endpoint=parse(files["CLIENT_BINDING_REQUEST.json"]);bridge=parse(files["SOURCE_COLD_ENDPOINT.json"]);cold=parse(files["CURRENT_SOURCE_COLD_REPORT.json"])
 need(F.frozen_endpoint(files["SOURCE_COLD_CLIENT_BINDING.py"])==endpoint and endpoint["ready"]is True and bridge["ready"]is True,"final frozen wrapper and ready endpoint")
 need(endpoint["source_index"]==bridge["source_index"]==cold["source_index"]==target["canonical_source_index"]and endpoint["native"]==bridge["native"]==cold["native"]==target["native"],"same complete current SOURCE and native")
 need(endpoint["source_cold_endpoint"]==rows["SOURCE_COLD_ENDPOINT.json"]and endpoint["cold_report"]==bridge["cold_report"]==rows["CURRENT_SOURCE_COLD_REPORT.json"],"complete bridge cross references")
 need(bridge["original32_report"]==fq["original32_report"]and bridge["original32_complete_result"]==proof["original32_complete_result"]and bridge["original32_positive"]==proof["original32_genuine_positive"],"whole original32 bridge")
 cumulative=inverse(parse(files["CLIENT_BINDING_COMPLETE_WHOLE_INVERSE.json"]),files["SOURCE_COLD_CLIENT_BINDING.py"])
 final=inverse(parse(files["CLIENT_BINDING_FINAL_DATA_INVERSE.json"]),files["SOURCE_COLD_CLIENT_BINDING.py"])
 need(cumulative["before"]==ident(fq["original_wrapper"])and cumulative["edits"]==14 and final["before"]==ident(fq["wrapper_template"])and final["edits"]==1,"all original thirteen edits plus one actual-data edit")
 need(cold["status"]=="PASS_CURRENT_C8FD_COMPLETE_SOURCE_ORIGINAL65_BINDING_ONLY","current cold bridge status")
 return files,rows,proof
def complete_endpoint(target,rows):
 return dict(schema="r47.current47.full3043.complete-endpoint.v1",ready=True,full_SOURCE_admission=True,historical_qualification_transferred=False,
  current_frozen_target=target,source_index=target["canonical_source_index"],native=target["native"],client_roots=target["client_roots"],
  binding_status="PASS_CURRENT_C8FD_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY",cold_status="PASS_CURRENT_C8FD_COMPLETE_SOURCE_ORIGINAL65_BINDING_ONLY",
  binding=rows["SOURCE_COLD_CLIENT_BINDING.py"],binding_request=rows["CLIENT_BINDING_REQUEST.json"],cold_report=rows["CURRENT_SOURCE_COLD_REPORT.json"])
def qualified_command(original,endpoint):
 q=parse(original);need(q["endpoint_ready"]is False and q["selected_for_execution"]is False and q["no_H_process_started"]is True,"original unbound qualified preparation command")
 need(q["controller"]==FIXED["prepare"]and q["control_inputs"]==FIXED["control_inputs"]and q["args"][:7]==["-I","-S","-B",FIXED["prepare"]["path"],"--control-inputs",FIXED["control_inputs"]["path"],"--endpoint"]and len(q["args"])==8,"exact unchanged root PREPARE invocation")
 after=copy.deepcopy(q);after["args"][7]=endpoint["path"];after["endpoint_ready"]=True;after["status"]="PREPARED_FROM_COMPLETE_ORIGINAL32_FACTORY_REQUIRES_FRESH_PREPARE"
 restored=copy.deepcopy(after);restored["args"][7]=q["args"][7];restored["endpoint_ready"]=q["endpoint_ready"];restored["status"]=q["status"]
 need(restored==q,"only endpoint locator readiness and status change")
 inverse_value=dict(schema="r54.c8fd.original3043.qualified-command-whole-inverse.v1",before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(enc(after)),whole_utf8=enc(after).decode()),fields=["args/7","endpoint_ready","status"],whole_forward_equal=True,whole_reverse_equal=True)
 return enc(after),enc(inverse_value)
def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized caller")
 raw=sys.stdin.buffer.read(65537);need(len(raw)<=65536,"bounded complete caller request")
 q=parse(raw);budget=validate_request(q)
 need(Path(__file__)==Path(q["driver"]["path"]),"exact installed factory caller")
 resource.setrlimit(resource.RLIMIT_CPU,(budget["cpu_seconds"],budget["cpu_seconds"]))
 resource.setrlimit(resource.RLIMIT_AS,(budget["memory_max_bytes"],budget["memory_max_bytes"]))
 signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(budget["alarm_seconds"])
 need(ROOT.is_dir()and all(not p.is_symlink()for p in(ROOT,*ROOT.parents))and not os.path.lexists(OUTPUT)and not os.path.lexists(EVIDENCE),"ordinary root and two absent fresh outputs")
 keys=("driver","whole_inverse","factory","factory_template","factory_request","request_inverse","guard","original_driver","interface","prepare","control_inputs","target","command")
 originals={k:tracked_read(q[k])for k in keys}
 driver_inverse=inverse(parse(originals["whole_inverse"]),originals["driver"])
 need(whole(parse(originals["whole_inverse"])["before"])==originals["original_driver"],"entire original actual collector caller inverse")
 helpers=same_helpers(originals["original_driver"],originals["driver"])
 fq=ready_relation(originals["factory_template"],originals["factory_request"],originals["request_inverse"])
 target=parse(originals["target"]);controls=parse(originals["control_inputs"]);interface=parse(originals["interface"])
 need(literal_json(originals["prepare"],"FROZEN_CURRENT")==target,"entire current target equals original30725 frozen target")
 need(controls["target_index"]==target["canonical_source_index"]and controls["target_native"]==target["native"]and controls["target_source_handoff"]==target["source_success"]["handoff"]and controls["target_source_final_report"]==target["source_success"]["final_report"],"current SOURCE and supervised native control binding")
 need(controls["prepared_output"]==str(ROOT/"r54-c8fd-original3043-preparation-v1"/"qualified-requests")and controls["native_output"]==str(ROOT/"r54-c8fd-original3043-preparation-v1"/"native"),"original3043 qualified and native output paths preserved")
 need(interface["output_files"]==FIXED["output_names"]and interface["output"]==str(OUTPUT)and {k:interface["factory"][k]for k in("path","bytes","sha256")}==q["factory"]and {k:interface["factory_request"][k]for k in("path","bytes","sha256")}==q["factory_template"],"exact frozen numeric interface")
 F=module("_frozen_client_factory",originals["factory"]);G=module("_original_factory_no_effects_guard",originals["guard"])
 need(F.FROZEN_REQUEST==parse(originals["factory_template"])and callable(F.derive)and callable(G.NoEffects),"unchanged factory API and original guard")
 guard=G.NoEffects();profile_before=sys.getprofile();fixed={};artifacts={};materialized={};created=False
 try:
  EVIDENCE.mkdir(mode=0o700);created=True;fsync_dir(EVIDENCE.parent)
  fixed["CALLER_REQUEST.json"]=frozen_put(EVIDENCE/"CALLER_REQUEST.json",raw)
  for name,content in originals.items():
   suffix=".py"if name in("driver","factory","guard","original_driver","prepare")else".json"
   fixed[name]=frozen_put(EVIDENCE/("INPUT_"+name+suffix),content)
  with guard:
   sys.setprofile(monitor)
   try:
    request_before=enc(fq);result=F.derive(factory_read,fq)
    need(enc(fq)==request_before and DERIVE_CALLS==1 and not FORBIDDEN_CALLS,"one pure factory invocation and unchanged bound request")
    files,rows,proof=validate_payloads(F,result,q,fq,target)
    final_before_outputs=[READS[p]["row"]for p in sorted(READS)]
    for row in final_before_outputs:tracked_read(row)
   finally:sys.setprofile(profile_before)
  need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=="","no factory writes/processes or redirected output")
  need(not guard.active and sys.getprofile()is profile_before,"guard and profile restored")
  for name,function in guard.saved_os.items():need(getattr(os,name)is function,"complete original OS callable restored")
  need(not os.path.lexists(OUTPUT),"factory destination remains absent")
  OUTPUT.mkdir(mode=0o700);fsync_dir(OUTPUT.parent)
  order=sorted(set(files)-{"FACTORY_PROOF.json"})+["FACTORY_PROOF.json"]
  for name in order:
   materialized[name]=frozen_put(OUTPUT/name,files[name]);need(materialized[name]==rows[name],"complete materialized payload row")
  need({p.name for p in OUTPUT.iterdir()}==set(FIXED["output_names"]),"factory directory contains exactly nine complete outputs")
  fsync_dir(OUTPUT)
  final_after_outputs=[READS[p]["row"]for p in sorted(READS)]
  for row in final_after_outputs:tracked_read(row)
  for name,content in files.items():
   p=OUTPUT/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o400 and p.read_bytes()==content,"terminal whole nine-output readback")
  endpoint_raw=enc(complete_endpoint(target,rows));endpoint=dict(path=str(EVIDENCE/"FULL_SOURCE_COLD_ENDPOINT.ready.json"),**pin(endpoint_raw))
  command_raw,command_inverse=qualified_command(originals["command"],endpoint)
  ledger=dict(schema="r54.c8fd.original3043.client-factory-complete-input-readback.v1",rows=[READS[p]for p in sorted(READS)],read_calls=READ_CALLS,ordered_read_calls=ORDERED_READS,factory_unique_input_rows=proof["complete_input_rows"],final_before_outputs=final_before_outputs,final_after_outputs=final_after_outputs,all_inputs_reread_unchanged=True,original_nine_stat_fields_and_directory_entry_checked=True)
  artifacts["COMPLETE_INPUT_READBACK.json"]=frozen_put(EVIDENCE/"COMPLETE_INPUT_READBACK.json",enc(ledger))
  artifacts["QUALIFIED_COMMAND.ready.json"]=frozen_put(EVIDENCE/"QUALIFIED_COMMAND.ready.json",command_raw)
  artifacts["QUALIFIED_COMMAND_WHOLE_INVERSE.json"]=frozen_put(EVIDENCE/"QUALIFIED_COMMAND_WHOLE_INVERSE.json",command_inverse)
  artifacts["FULL_SOURCE_COLD_ENDPOINT.ready.json"]=frozen_put(EVIDENCE/"FULL_SOURCE_COLD_ENDPOINT.ready.json",endpoint_raw)
  report=dict(schema="r54.c8fd.original3043.client-factory-materialization-actual.v1",status="PASS_COMPLETE_NINE_FACTORY_PAYLOADS_MATERIALIZED_ONLY",
   factory=q["factory"],factory_request=q["factory_request"],original32_report=fq["original32_report"],original32_complete_result=proof["original32_complete_result"],
   factory_invocations=DERIVE_CALLS,whole_driver_inverse=driver_inverse,unchanged_original_helpers=helpers,
   fixed_artifacts=fixed,artifacts=artifacts,materialized_nine=materialized,whole_factory_proof=proof,
   resource_profile=q["resource_profile"],resource=budget,cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),
   elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   guard_events=guard.events,original_guard_restored=True,all_inputs_reread_unchanged=True,all_nine_output_bytes_readback=True,
   input_files_modified=False,partial_new_outputs_retained_on_failure=True,completion_requires_zero_exit_and_complete_handoff=True,
   endpoint=endpoint,root_original30725_prepare=q["prepare"],root_prepare_executed=False,qualified_command_selected_for_execution=False,
   fresh_SOURCE_or_machine_binding_reexecuted=False,original32_reexecuted=False,compiler_or_linker_or_native_started=False,
   original_SOURCE_32_3043_limits_changed=False,full3043_qualification=None,full_PyTorch_qualification=None)
  rr=frozen_put(EVIDENCE/"REPORT.json",enc(report))
  handoff=dict(schema="r54.c8fd.original3043.client-factory-materialization-handoff.v1",status=report["status"],report=rr,endpoint=endpoint,root_prepare=q["prepare"],root_control_inputs=q["control_inputs"],qualified_command=artifacts["QUALIFIED_COMMAND.ready.json"],factory_outputs=materialized,fresh_root_prepare_still_required=True,full3043_qualification=None,full_PyTorch_qualification=None)
  expected={Path(r["path"]).name for r in list(fixed.values())+list(artifacts.values())+[rr]}|{"HANDOFF.json"}
  need({p.name for p in EVIDENCE.iterdir()}==expected-{"HANDOFF.json"},"closed evidence before terminal handoff")
  for row in list(fixed.values())+list(artifacts.values())+[rr]:
   saved=Path(row["path"]).read_bytes();need(pin(saved)==ident(row),"complete evidence final byte verification")
  fsync_dir(EVIDENCE);hh=frozen_put(EVIDENCE/"HANDOFF.json",enc(handoff))
  need({p.name for p in EVIDENCE.iterdir()}==expected,"closed final evidence population")
  fsync_dir(EVIDENCE);fsync_dir(EVIDENCE.parent);signal.alarm(0)
  print(json.dumps(dict(status=report["status"],report=rr,handoff=hh,endpoint=endpoint,qualified_command=artifacts["QUALIFIED_COMMAND.ready.json"]),sort_keys=True),flush=True)
  return 0
 except BaseException as error:
  signal.alarm(0);sys.setprofile(profile_before)
  failure=dict(schema="r54.c8fd.original3043.client-factory-materialization-failure.v1",status="FAIL_FACTORY_MATERIALIZATION_NO_USABLE_HANDOFF",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__),
   resource_profile=q["resource_profile"],resource=budget,original_inputs_untouched=True,partial_new_files_preserved=True,no_ready_endpoint_may_be_used=True,
   factory_invocations=DERIVE_CALLS,forbidden_calls=FORBIDDEN_CALLS,guard_events=guard.events,fixed_artifacts=fixed,artifacts=artifacts,materialized=materialized,
   read_calls=READ_CALLS,complete_input_rows=[READS[p]for p in sorted(READS)],ordered_read_calls=ORDERED_READS,
   elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full3043_qualification=None,full_PyTorch_qualification=None)
  if created and not os.path.lexists(EVIDENCE/"FAILURE.json"):
   try:failure_row=frozen_put(EVIDENCE/"FAILURE.json",enc(failure));fsync_dir(EVIDENCE)
   except BaseException:failure_row=None
  else:failure_row=None
  print(json.dumps(dict(status=failure["status"],failure=failure_row,error_type=failure["error_type"],error=failure["error"]),sort_keys=True),flush=True)
  return 2
if __name__=="__main__":raise SystemExit(main())
