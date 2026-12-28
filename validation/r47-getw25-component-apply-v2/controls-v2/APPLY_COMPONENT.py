"""Apply only the frozen getw25 component to exact ef9b source110.
Complete envelopes/ABIs/DAG and typed forwarding are checked. This is not
a full SOURCE qualification, a compiler/native run, or a model execution.
"""
import argparse,ast,concurrent.futures,copy,hashlib,json,os,pathlib,re,resource,stat,sys,threading,time,traceback,types,zlib
P=pathlib.Path
FROZEN={"index":{"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"},"spec":{"bytes":53831,"sha256":"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"},"transform":{"bytes":5632,"sha256":"e9db23e70ad94d322df6e0ecc5bdfdfcc70f439db96582e22ca2c8ac964cbe23"},"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"counts":{"functions":4459,"blocks":44324,"instructions":211201,"external_calls":25193,"unit_count":64},"support":{"rng03":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865","owners":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}}
GROUPS={"source82":"source82","client14":"client14","canonical_client14":"canonical-client14"}
RUNTIME="tools/current_runtime/source/runtime.hepta"
MANIFEST="tools/current_runtime/source/manifest.json"
BUILDER="tools/current_runtime/build.py"
UNIT_PREFIX="tools/current_runtime/source/"
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def clean(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
 d={}
 for k,v in items:
  need(k not in d,"duplicate JSON key "+k);d[k]=v
 return d
def dec(raw):return json.loads(raw,object_pairs_hook=unique)
def plain(v):
 if isinstance(v,bytes):return v.decode("ascii")
 if isinstance(v,dict):return {k:plain(x)for k,x in sorted(v.items())}
 if isinstance(v,(set,frozenset)):return [plain(x)for x in sorted(v)]
 if isinstance(v,(tuple,list)):return [plain(x)for x in v]
 return v
def relative(name):
 q=pathlib.PurePosixPath(name)
 need(isinstance(name,str)and name and not q.is_absolute()and str(q)==name and ".."not in q.parts and "\\"not in name,"normalized relative member")
 return q
def path_ok(p):
 p=P(p);need(p.is_absolute()and str(p)==os.path.normpath(str(p)),"absolute normalized path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink in path "+str(p))
 return p
def identity(s):
 return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns,"mode":s.st_mode,"nlink":s.st_nlink}
def read(p,want=None,seen=None):
 p=path_ok(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input "+str(p))
  b=f.read();z=os.fstat(f.fileno())
 need(identity(a)==identity(z),"input changed while reading "+str(p))
 q=pin(b)
 if want is not None:need(q==clean(want),"complete bytes/SHA mismatch "+str(p))
 row={"path":str(p),**q,"physical":identity(z)}
 if seen is not None:
  if str(p)in seen:need(seen[str(p)]==row,"bound input changed "+str(p))
  else:seen[str(p)]=row
 return b
def write(p,b):
 p=path_ok(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p,pin(b))==b,"complete output readback")
 return {"path":str(p),**pin(b)}
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec"),m.__dict__)
 return m
def replacement(raw,a,b,label):
 need(a!=b and raw.count(a)==1,"unique whole edit "+label)
 value=raw.replace(a,b,1);need(value.count(b)==1 and value.replace(b,a,1)==raw,"whole edit inverse "+label)
 return value,{"label":label,"before_utf8":a.decode(),"after_utf8":b.decode(),"before":pin(a),"after":pin(b)}
def forbidden(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn","os.fork","os.forkpty","socket.connect","socket.connect_ex"):
  raise RuntimeError("component forbids process/network dispatch: "+event)
def source_function(raw,name):
 lines=raw.decode().splitlines(keepends=True)
 ns=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 need(len(ns)==1,"one complete builder function")
 n=ns[0];return "".join(lines[n.lineno-1:n.end_lineno]).encode()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--inputs",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 out=path_ok(a.output);need(not out.exists(),"fresh output required");out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();seen={};artifacts={};phase="inputs"
 progress_path=out/"PROGRESS.jsonl";progress_file=progress_path.open("xb",buffering=0);progress_lock=threading.Lock();progress_count=0
 def progress(event,**detail):
  nonlocal progress_count
  with progress_lock:
   usage=resource.getrusage(resource.RUSAGE_SELF);progress_count+=1
   row={"schema":"r47.getw25.component-progress.v2","sequence":progress_count,"event":event,"elapsed_seconds":time.monotonic()-start,"pid":os.getpid(),"process_user_cpu_seconds":usage.ru_utime,"process_system_cpu_seconds":usage.ru_stime,"maximum_rss":usage.ru_maxrss,"maximum_rss_unit":"KiB"if sys.platform=="linux"else"platform_native",**detail}
   raw=(json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode()
   need(progress_file.write(raw)==len(raw),"complete progress record write");progress_file.flush()
 def finish_progress():
  with progress_lock:
   if not progress_file.closed:progress_file.flush();os.fsync(progress_file.fileno());progress_file.close()
  raw=read(progress_path);need(raw.endswith(b"\n")and len(raw.splitlines())==progress_count,"complete progress readback")
  return {"path":str(progress_path),**pin(raw)}
 try:
  progress("phase_start",phase=phase)
  qraw=read(a.inputs,seen=seen);q=dec(qraw)
  need(q["schema"]=="r47.getw25.capacity-component-inputs.v1","input schema")
  need(q["budget"]=={"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False},"explicit component-only budget declaration")
  observed_process={"pid":os.getpid(),"session":os.getsid(0),"rlimit_as":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.getpriority(os.PRIO_PROCESS,0),"cwd":os.getcwd(),"env":dict(os.environ)}
  need(observed_process["rlimit_as"]==[2147483648,2147483648]and observed_process["nice"]==0 and observed_process["session"]==observed_process["pid"],"actual declared POSIX child limits/session")
  need(observed_process["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},"exact component child environment")
  need(clean(q["parent_index"])==FROZEN["index"]and clean(q["spec"])==FROZEN["spec"]and clean(q["transform"])==FROZEN["transform"],"frozen control identities")
  iraw=read(q["parent_index"]["path"],FROZEN["index"],seen);I=dec(iraw)
  need({k:I[k]for k in FROZEN["counts"]}==FROZEN["counts"]and I["limits"]==FROZEN["limits"],"exact ef9b counts/limits")
  base=path_ok(q["parent_assembly"]);before={}
  for group,folder in GROUPS.items():
   need(len(I[group])==(82 if group=="source82"else 14),"complete group population")
   before[group]={}
   for name,e in sorted(I[group].items()):
    relative(name);expected=base/folder/name;need(str(expected)==e["path"],"original absolute source binding "+name)
    before[group][name]=read(expected,e,seen)
  need(sum(map(len,before.values()))==110,"full source82/client28")
  sraw=read(q["spec"]["path"],FROZEN["spec"],seen);traw=read(q["transform"]["path"],FROZEN["transform"],seen)
  T=module("frozen_getw25_transform",traw,q["transform"]["path"]);s=T.validate_spec(sraw)
  need(s["parent_source_index"]==FROZEN["index"]and s["original_limits"]==FROZEN["limits"],"component parent and all fourteen limits")
  need(pin(before["source82"][BUILDER])==FROZEN["builder"],"original complete18797 builder")
  M=module("original_frozen_builder",before["source82"][BUILDER],I["source82"][BUILDER]["path"])
  need(M.SUPPORT==FROZEN["support"]and M.LIMITS==FROZEN["limits"]and q["support_sha256"]==FROZEN["support"],"only exact two original support bindings; no limit change")
  sys.addaudithook(forbidden)
  old_manifest=dec(before["source82"][MANIFEST]);source_root=base/"source82"/"tools/current_runtime/source"
  path_map={str(base/"source82"/n):b for n,b in before["source82"].items()}
  def old_bind(p,sha=None):
   need(str(p)in path_map,"original parser input outside exact82")
   b=path_map[str(p)];need(sha is None or pin(b)["sha256"]==sha,"original parser complete source hash");return b
  phase="original_all64_check";progress("phase_start",phase=phase)
  old_runtime,old_units,old_summary=M.check_sources(old_manifest,source_root,old_bind)
  need(old_runtime==before["source82"][RUNTIME]and old_summary["units_planned"]==64,"complete original source gate")
  old_parsed=M.parse_source(old_runtime)
  old_by={e["name"]:(e,b,p)for e,b,p in old_units}
  need(set(FROZEN["support"])<=set(old_by),"two current supports present")
  for name,sha in FROZEN["support"].items():need(pin(old_by[name][1])["sha256"]==sha,"unchanged support whole source "+name)
  phase="exact25_forwarding";progress("phase_start",phase=phase)
  after={g:dict(v)for g,v in before.items()};body_edits={}
  after["source82"][RUNTIME],body_edits["runtime"]=T.apply_bodies(old_runtime,s)
  canonical=s["canonical"]["whole_utf8"].encode()
  need(old_parsed["definitions"]["getw"]==canonical,"canonical whole runtime getw")
  getw_sig=old_parsed["signatures"]["getw"]
  need(old_by["scan3920v1_00"][2]["definitions"]["getw"]==canonical,"actual canonical provider")
  external=canonical.split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
  import_edits=[]
  for owner,e in sorted(s["owners"].items()):
   entry,raw,p=old_by[owner];key=UNIT_PREFIX+entry["path"]
   need(pin(raw)==e["before"]and before["source82"][key]==raw,"selected whole owner preimage "+owner)
   need(len(p["signatures"])==e["signatures_before"],"original signature count "+owner)
   need(("getw"in p["imports"])is e["already_declares_getw"],"exact original getw import membership")
   if e["already_declares_getw"]:need(p["imports"]["getw"]==getw_sig,"existing exact getw ABI")
   changed,body_edits[owner]=T.apply_bodies(raw,s,owner=owner)
   if e["append_getw_import"]:
    need("getw"not in p["signatures"],"no prior getw signature")
    changed+=external
    import_edits.append({"owner":owner,"member":key,"offset":len(changed)-len(external),"whole_added_utf8":external.decode(),"added":pin(external)})
   restored=changed
   if e["append_getw_import"]:
    need(restored.endswith(external)and restored.count(external)==1,"exact appended external inverse")
    restored=restored[:-len(external)]
   restored,_=T.apply_bodies(restored,s,owner=owner,reverse=True)
   need(restored==raw,"complete selected owner reverse "+owner);after["source82"][key]=changed
  need(len(import_edits)==16,"exact16 imports")
  new_parsed=M.parse_source(after["source82"][RUNTIME])
  need(set(new_parsed["definitions"])==set(old_parsed["definitions"])and new_parsed["signatures"]==old_parsed["signatures"],"all original aggregate definitions/ABIs")
  changed_functions={n for n in old_parsed["definitions"]if old_parsed["definitions"][n]!=new_parsed["definitions"][n]}
  need(changed_functions==set(s["functions"])and len(changed_functions)==25,"only exact25 whole functions")
  for name in changed_functions:
   need(new_parsed["calls"][name]=={"getw"}and new_parsed["definitions"][name]==s["functions"][name]["after_utf8"].encode(),"one canonical call")
   need(old_parsed["definitions"][name].split(b"\n",1)[0]==new_parsed["definitions"][name].split(b"\n",1)[0],"whole original prototype unchanged")
  for name in set(old_parsed["definitions"])-changed_functions:need(new_parsed["calls"][name]==old_parsed["calls"][name],"unselected calls unchanged")
  for key,delta in(("functions",0),("blocks",-75),("instructions",-325)):
   need(new_parsed[key]==old_parsed[key]+delta==I[key]+delta,"exact aggregate delta "+key)
  for e in s["kept_aliases"]:
   need(pin(old_parsed["definitions"][e["name"]])==e["before"]and old_parsed["definitions"][e["name"]]==new_parsed["definitions"][e["name"]],"complete refused alias retained")
   entry,raw,p=old_by[e["owner"]];key=UNIT_PREFIX+entry["path"]
   need(after["source82"][key]==raw and len(p["signatures"])==256 and "getw"not in p["signatures"]and e["conservative_signatures_after"]==257,"all seven257 owners byte unchanged")
  phase="manifest_exact_replacements";progress("phase_start",phase=phase)
  manifest_raw=before["source82"][MANIFEST];manifest_edits=[]
  a0=old_manifest["runtime"]["sha256"];b0=pin(after["source82"][RUNTIME])["sha256"]
  manifest_raw,ed=replacement(manifest_raw,('"'+a0+'"').encode(),('"'+b0+'"').encode(),"runtime complete SHA");manifest_edits.append(ed)
  for owner in sorted(s["owners"]):
   entry=old_by[owner][0];need("expected_object_sha256"not in entry,"no inherited object expectation for changed unit")
   a0=entry["sha256"];b0=pin(after["source82"][UNIT_PREFIX+entry["path"]])["sha256"]
   manifest_raw,ed=replacement(manifest_raw,('"'+a0+'"').encode(),('"'+b0+'"').encode(),"unit SHA "+owner);manifest_edits.append(ed)
  for key in("blocks","instructions"):
   matches=list(re.finditer(rb'("'+key.encode()+rb'"\s*:\s*)'+str(I[key]).encode()+rb'(?=[,\s}])',manifest_raw))
   need(len(matches)==1,"one manifest runtime count "+key)
   old=matches[0].group(0);new=matches[0].group(1)+str(new_parsed[key]).encode()
   manifest_raw,ed=replacement(manifest_raw,old,new,"runtime count "+key);manifest_edits.append(ed)
  old_again=manifest_raw
  for ed in reversed(manifest_edits):
   b=ed["after_utf8"].encode();a1=ed["before_utf8"].encode()
   need(old_again.count(b)==1,"manifest inverse uniqueness");old_again=old_again.replace(b,a1,1)
  need(old_again==before["source82"][MANIFEST],"complete raw manifest inverse")
  after["source82"][MANIFEST]=manifest_raw;new_manifest=dec(manifest_raw)
  wanted_manifest=copy.deepcopy(old_manifest)
  for key in("functions","blocks","instructions"):wanted_manifest["runtime"][key]=new_parsed[key]
  wanted_manifest["runtime"]["sha256"]=pin(after["source82"][RUNTIME])["sha256"]
  for entry in wanted_manifest["units"]:
   if entry["name"]in s["owners"]:entry["sha256"]=pin(after["source82"][UNIT_PREFIX+entry["path"]])["sha256"]
  need(new_manifest==wanted_manifest,"only exact original manifest fields changed")
  need("expected_native_sha256"not in new_manifest,"no inherited native expectation")
  all_changes={n for n in before["source82"]if before["source82"][n]!=after["source82"][n]}
  expected_changes={RUNTIME,MANIFEST}|{UNIT_PREFIX+old_by[n][0]["path"]for n in s["owners"]}
  need(all_changes==expected_changes and len(all_changes)==27,"exact27 changed source files")
  need(after["client14"]==before["client14"]and after["canonical_client14"]==before["canonical_client14"],"all28 clients byte unchanged")
  refinement=T.structural_proof(s,after["source82"][RUNTIME],old_runtime)
  need(refinement["model_inline_projection"]["model_executed"]is False,"explicit projection; no model qualification")
  phase="write110_and_original_all64_check";progress("phase_start",phase=phase)
  candidate=out/"candidate";written={};new_groups={group:{}for group in GROUPS};tasks=[]
  for group,folder in GROUPS.items():
   for name,b in sorted(after[group].items()):tasks.append((len(tasks),group,name,candidate/folder/name,b))
  target_paths=[str(task[3])for task in tasks]
  need(len(tasks)==110 and len(set(target_paths))==110,"exact110 unique independent output targets")
  def materialize_task(task):
   ordinal,group,name,target,raw=task;begin=time.monotonic();e=write(target,raw)
   progress("file_complete",task_ordinal=ordinal,group=group,member=name,output=e,write_fsync_readback_seconds=time.monotonic()-begin)
   return e
  progress("materialization_start",phase=phase,max_workers=4,task_count=len(tasks),aggregation_order="original group and sorted member order")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4,thread_name_prefix="getw25-output")as executor:
   futures=[executor.submit(materialize_task,task)for task in tasks]
   for task,future in zip(tasks,futures):
    e=future.result();ordinal,group,name,target,raw=task
    need(e["path"]==str(target),"task-order result target identity")
    new_groups[group][name]=e;written[e["path"]]=raw
  need(len(written)==110 and all(len(new_groups[g])==len(after[g])for g in GROUPS),"all110 parallel writes joined before serial checks")
  progress("materialization_complete",phase=phase,output_count=len(written))
  def final_bind(p,sha=None):
   need(str(p)in written,"final parser input outside complete candidate")
   b=read(p,pin(written[str(p)]));need(sha is None or pin(b)["sha256"]==sha,"final parser complete SHA")
   need(b==written[str(p)],"final parser whole output");return b
  progress("final_all64_check_start",phase=phase)
  final_runtime,new_units,new_summary=M.check_sources(new_manifest,candidate/"source82"/"tools/current_runtime/source",final_bind)
  need(final_runtime==after["source82"][RUNTIME]and new_summary["units_planned"]==64,"actual complete final64 envelope/ABI/DAG gate")
  need(M.SUPPORT==FROZEN["support"]and M.LIMITS==FROZEN["limits"],"original two supports and14 limits still unchanged")
  new_by={e["name"]:(e,b,p)for e,b,p in new_units};unit_proof={};new_edges=[]
  need(set(new_by)==set(old_by)and new_summary["global_exports"]==old_summary["global_exports"],"all64 owners/global exports unchanged")
  cross_before=cross_after=0
  for owner,(entry,old,p)in old_by.items():
   _,new,z=new_by[owner]
   need(p["exports"]==z["exports"]and set(p["definitions"])==set(z["definitions"]),"complete owner definitions/exports "+owner)
   added={"getw"}if owner in s["owners"]and s["owners"][owner]["append_getw_import"]else set()
   need(set(z["imports"])==set(p["imports"])|added,"exact external membership "+owner)
   need(all(z["signatures"][n]==sg for n,sg in p["signatures"].items()),"all original signatures retained "+owner)
   if added:need(z["imports"]["getw"]==getw_sig,"new import canonical ABI")
   old_deps=set(old_summary["module_dependencies"][owner]);new_deps=set(new_summary["module_dependencies"][owner])
   need(old_deps<=new_deps and new_deps-old_deps<=({"scan3920v1_00"}if added else set()),"only exact getter provider edge")
   new_edges += [[owner,x]for x in sorted(new_deps-old_deps)]
   if owner in s["owners"]:need(len(z["signatures"])==s["owners"][owner]["conservative_signatures_after"],"exact selected signature result")
   else:need(old==new,"every unselected unit byte unchanged")
   cross_before+=sum(1 for body in p["definitions"].values()for c in M.CALL.findall(body)if c.decode()in p["imports"])
   cross_after+=sum(1 for body in z["definitions"].values()for c in M.CALL.findall(body)if c.decode()in z["imports"])
   unit_proof[owner]={"before":pin(old),"after":pin(new),"definitions_before":{n:pin(b)for n,b in sorted(p["definitions"].items())},"definitions_after":{n:pin(b)for n,b in sorted(z["definitions"].items())},"exports":p["exports"],"original_signatures":plain(p["signatures"]),"final_signatures":plain(z["signatures"]),"imports_before":plain(p["imports"]),"imports_after":plain(z["imports"]),"counts_before":{k:p[k]for k in("functions","blocks","instructions")},"counts_after":{k:z[k]for k in("functions","blocks","instructions")}}
  need(cross_before==cross_after==I["external_calls"],"original exact cross-unit call count unchanged")
  for group in GROUPS:
   for name,b in after[group].items():need(read(new_groups[group][name]["path"],new_groups[group][name])==b,"complete110 final readback")
  phase="complete_proofs_and_input_recheck";progress("phase_start",phase=phase)
  counts={"functions":new_parsed["functions"],"blocks":new_parsed["blocks"],"instructions":new_parsed["instructions"],"external_calls":cross_after,"unit_count":64}
  J={"schema":"r47.getw25.capacity-component.static-source-index.v1","status":"PASS_GETW25_COMPONENT_APPLY_ONLY","parent_index":q["parent_index"],"component":q["spec"],"limits":M.LIMITS,**counts,**new_groups,"actual_component_apply":True,"actual_source":None,"actual_cold":None,"actual_native":None}
  jraw=enc(J);artifacts["source_index"]=write(out/"STATIC_SOURCE_INDEX.json",jraw)
  inverse={"schema":"r47.getw25.capacity-component.complete110-inverse.v1","before_index":I,"after_index":J,"before_index_utf8":iraw.decode(),"after_index_utf8":jraw.decode(),"groups":{},"whole_forward_inverse":True,"manifest_edits":manifest_edits,"body_edits":body_edits,"exact_external_additions":import_edits,"changed_source_files":sorted(all_changes),"unchanged_clients":28}
  for group in GROUPS:
   inverse["groups"][group]={}
   for name in before[group]:
    a1=before[group][name];b=after[group][name]
    inverse["groups"][group][name]={"before":pin(a1),"after":pin(b),"before_utf8":a1.decode(),"after_utf8":b.decode()}
  invraw=enc(inverse);packed=zlib.compress(invraw,9)
  dd=zlib.decompressobj();roundtrip=dd.decompress(packed)+dd.flush();need(dd.eof and not dd.unused_data and not dd.unconsumed_tail and roundtrip==invraw,"single complete whole110 inverse stream")
  decoded=dec(roundtrip);need(decoded["before_index"]==I and decoded["after_index"]==J,"complete inverse indexes")
  for group in GROUPS:
   for name,e in decoded["groups"][group].items():
    need(e["before_utf8"].encode()==before[group][name]and e["after_utf8"].encode()==after[group][name],"whole110 UTF8 round trip")
  artifacts["full_source_inverse"]={"codec":"zlib","file":write(out/"COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",packed),"decoded":pin(invraw)}
  artifacts["refinement"]=write(out/"COMPLETE_TYPED_FORWARDING_PROOF.json",enc(refinement))
  artifacts["model_projection"]=write(out/"MODEL_INLINE_PROJECTION.json",enc(refinement["model_inline_projection"]))
  abi={"schema":"r47.getw25.capacity-component.complete64-abi-dag.v1","before_summary":old_summary,"after_summary":new_summary,"all64":unit_proof,"new_edges":new_edges,"exact_two_support_units":{n:pin(old_by[n][1])for n in sorted(FROZEN["support"])},"all_original_exports_and_abis_preserved":True,"original_module_dag_check_executed":True,"original_limits":M.LIMITS}
  abiraw=enc(abi);artifacts["complete_unit_abi_dag_proof"]={"codec":"zlib","file":write(out/"COMPLETE64_ABI_DAG_PROOF.json.zlib",zlib.compress(abiraw,9)),"decoded":pin(abiraw)}
  for e in list(seen.values()):read(e["path"],e,seen)
  artifacts["input_readback"]=write(out/"COMPLETE_INPUT_READBACK.json",enc({"schema":"r47.getw25.component-input-readback.v1","status":"PASS_COMPLETE_INPUTS_RECHECKED","inputs":seen,"parent_members":110,"input_rechecked_after_all_transform_and_proofs":True}))
  progress("all_original_checks_complete",phase=phase,complete_output_members=110,changed_source_files=27,unchanged_members=83)
  artifacts["progress"]=finish_progress()
  status="PASS_GETW25_COMPONENT_APPLY_ONLY"
  report={"schema":"r47.getw25.capacity-component-apply-report.v1","status":status,"elapsed_seconds":time.monotonic()-start,"controller":{"path":str(P(__file__)),**pin(read(P(__file__)))},"inputs":{"path":str(a.inputs),**pin(qraw)},"parent_index":q["parent_index"],"builder":FROZEN["builder"],"builder_check_sources_complete_function":pin(source_function(before["source82"][BUILDER],"check_sources")),"spec":q["spec"],"transform":q["transform"],"before_counts":FROZEN["counts"],"after_counts":counts,"observed_process":observed_process,"complete_input_members":110,"complete_output_members":110,"changed_source_files":sorted(all_changes),"changed_source_file_count":27,"unchanged_source_files":55,"unchanged_clients":28,"selected_forwarders":25,"refused257_aliases_retained":s["kept_aliases"],"new_getw_imports":16,"existing_getw_imports":9,"complete_aggregate_signature_equality":True,"complete_original64_envelope_abi_dag_checks":True,"complete_typed_forwarding_proof":True,"complete_model_inline_projection_equals_parent_runtime":True,"actual_models_executed":False,"full_source_qualification":False,"compiler_executed":False,"linker_executed":False,"native_executed":False,"Torch_executed":False,"machine_bytes_saved":None,"native_stack_image_limits_pending":True,"limits":M.LIMITS,"source_before_summary":old_summary,"source_after_summary":new_summary,"artifacts":artifacts}
  artifacts["report"]=write(out/"REPORT.json",enc(report))
  h={"schema":"r47.getw25.capacity-component-handoff.v1","status":status,"assembly":str(candidate),**artifacts,"actual_source":None,"actual_cold":None,"actual_native":None,"machine_bytes_saved":None}
  he=write(out/"HANDOFF.json",enc(h));print(json.dumps({"handoff":he,"source_index":artifacts["source_index"],"report":artifacts["report"],"counts":counts,"status":status},sort_keys=True),flush=True);return 0
 except BaseException as e:
  if not progress_file.closed:progress("failure",phase=phase,error_type=type(e).__name__,error_text=str(e))
  artifacts["progress"]=finish_progress()
  failure={"schema":"r47.getw25.capacity-component-failure.v1","status":"FAIL_GETW25_COMPONENT_APPLY","phase":phase,"elapsed_seconds":time.monotonic()-start,"error":{"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()},"completed_artifacts":artifacts,"compiler_executed":False,"native_executed":False,"full_source_qualification":False}
  write(out/"FAILURE.json",enc(failure));raise
if __name__=="__main__":raise SystemExit(main())
