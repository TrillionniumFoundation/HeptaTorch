"""Post-execution binding of the two original models to the fixed physical110."""
import hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated flags")
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(exist_ok=False);seen={};started=time.time_ns()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);ks=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns");need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in ks),"unchanged complete input")
 finally:os.close(fd)
 need(e is None or pin(b)==ident(e),"complete pinned input "+str(p));seen[str(p)]=dict(**pin(b),physical={k:getattr(z,k)for k in ks});return b
def put(n,b):
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback");return dict(path=str(p),**pin(b))
def unpack(row):
 zraw=read(row["compressed"]["path"],row["compressed"]);n=row["decoded"]["bytes"];need(0<n<=33554432,"bounded complete proof")
 z=zlib.decompressobj();b=z.decompress(zraw,n+1);need(len(b)==n and z.eof and not z.unconsumed_tail and not z.unused_data and pin(b)==row["decoded"],"whole one-stream proof")
 v=json.loads(b);need(enc(v)==b,"canonical complete proof JSON");return v
put("CHECK_MODELS.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());put("INPUTS.json",sys.argv[1].encode())
try:
 B=json.loads(read(Q["binding"]["path"],Q["binding"]));need(B["schema"]=="r47.getw32-fp8.full-physical-model-binding.v1","exact preparation schema")
 I=json.loads(read(B["physical_index"]["path"],B["physical_index"]))
 need(ident(B["physical_index"])==dict(bytes=38349,sha256="2a148553d4d925146e56cccc91a7ca5412483406753d17883c23fc85269cbf0f"),"fixed new physical index")
 groups={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[g])==count and set(I[g])==set(B["all110_physical_files"][g]),"all110 physical members")
  groups[g]={}
  for logical,row in I[g].items():
   need(ident(row)==B["all110_physical_files"][g][logical],"complete preparation identity");groups[g][logical]=read(row["path"],row)
 need(all(I[k]is None for k in("actual_model","actual_source","actual_cold","actual_native")),"no source qualification mutation")
 for path,e in B["complete_control_inputs"].items():
  read(path,e);need(seen[path]==e,"same physical inputs through both executions")
 controls={name:read(row["path"],row)for name,row in B["model_controls"].items()};execution={}
 for key in("getter7","fp8"):
  req=json.loads(read(B["observer_inputs"][key]["path"],B["observer_inputs"][key]));root=Path(req["output"])
  launch_raw=read(B["launches"][key]["path"],B["launches"][key]);L=json.loads(launch_raw);wait=json.loads(read(root/"WAIT4.json"));start=json.loads(read(root/"STARTED.json"))
  need(read(root/"LAUNCH.json")==launch_raw and wait["launch"]==B["launches"][key]and start["launch"]==pin(launch_raw),"exact executed full launch")
  observer_name="OBSERVE_GETTER7.py"if key=="getter7"else"OBSERVE_FP8.original.py"
  need(read(root/"OBSERVER.py")==controls[observer_name],"exact original or fully inverse-checked observer")
  need(wait["child_exit_code"]==0 and wait["signal"]is None and wait["raw_wait_status"]==0,"actual complete child success")
  need(wait["child_pid"]==start["child_pid"]and wait["observer_pid"]==start["observer_pid"]and wait["child_limits"]==start["child_limits"]==L["child_limits"],"same observed child and limits")
  need(L["env"]=={}and L["cwd"]=="/home/qian-qi/HeptaTorch-work"and L["executable"]=="/usr/bin/python3","original execution environment")
  reportrow=wait["child_artifacts"]["REPORT.json"];rr=json.loads(read(reportrow["path"],reportrow))
  child=Path(L["child_output"]);inputraw=read(child/"INPUTS.json");need(pin(inputraw)==L["model_inputs"]and inputraw==L["args"][5].encode(),"actual original input declaration")
  if key=="getter7":
   need(L["child_limits"]==dict(cpu_seconds=20,address_space_limit_bytes=536870912,alarm_seconds=60),"original getter7 budget")
   need(L["args"][:4]==["-I","-S","-B","-c"]and len(L["args"])==7 and L["args"][4].encode()==controls["GETTER7_MODEL.original.py"]and L["args"][6]==L["args"][4]and read(child/"MODEL.py")==controls["GETTER7_MODEL.original.py"],"unchanged original getter7 executable")
   need(rr["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and rr["total_controls"]==1302 and rr["mutation_controls"]==8 and rr["functions"]==7 and rr["cases_per_function"]==186,"all original1302+8")
   need(rr["resource_limits"]==dict(cpu_seconds=[20,20],address_space_bytes=[536870912,536870912],wall_alarm_seconds=60),"actual original getter7 limits")
   data=read(rr["controls"]["path"],rr["controls"]);need(pin(data)==dict(bytes=1292625,sha256="1c7a9d1c4e6ae4fd3a120113404ff9b39098db972df25bf12bcb729a24b12d74"),"all newly executed controls exactly equal original full1302+8")
   tests=json.loads(data);need(len(tests["controls"])==1302 and len(tests["mutation_controls"])==8 and all(x["detected"]for x in tests["mutation_controls"]),"complete actual physical HIA population")
  else:
   need(L["child_limits"]==dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),"original FP8 budget")
   need(L["args"][:4]==["-I","-S","-B","-c"]and len(L["args"])==6 and L["args"][4].encode()==controls["FP8_RUN_MODEL.original.py"]and read(child/"RUN_MODEL.py")==controls["FP8_RUN_MODEL.original.py"],"unchanged complete V10 executable")
   observed=json.loads(read(child/"OBSERVED_BUDGET.json"));need(observed["pid"]==wait["child_pid"]and observed["cpu_limit"]==[30,30]and observed["address_space_limit"]==[1073741824,1073741824],"actual original FP8 limits")
   need(rr["status"]=="PASS_FULL_HELPER_NEGATIVE_AND_BOUNDED_OWNER_ROLLBACK_MODEL_ONLY"and rr["counts"]==dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6),"complete original FP8 population")
   proof=unpack(rr["proof"]);old=unpack(Q["original_V10_proof"])
   need(enc(proof["model"])==enc(old["model"]),"all newly executed four/eight/130/four/32/six complete functional results equal original")
   need(proof["all_symbol_alias_relations"]==old["all_symbol_alias_relations"],"complete original HIA universe unchanged in exact32 view")
  execution[key]=dict(actual_wait4=dict(path=str(root/"WAIT4.json"),**pin(read(root/"WAIT4.json"))),report=reportrow,full_launch=B["launches"][key],cpu_user_seconds=wait["ru_utime_seconds"],cpu_system_seconds=wait["ru_stime_seconds"],maxrss_kib=wait["ru_maxrss_linux_kib"],child_limits=wait["child_limits"],exit_code=0)
 RP="tools/current_runtime/source/runtime.hepta";BP="tools/current_runtime/build.py";br=groups["source82"][BP]
 need(pin(br)==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"original builder")
 M=types.ModuleType("FINAL_PHYSICAL_BINDING_BUILDER");M.__file__=BP;exec(compile(br,BP,"exec"),M.__dict__)
 physical=M.parse_source(groups["source82"][RP]);semantic=read(B["model_reference_runtime"]["path"],B["model_reference_runtime"]);s=M.parse_source(semantic)
 getters={row["name"]:row for row in B["projection"]["whole32"]};need(len(getters)==32,"all fixed32")
 for n,row in getters.items():
  need(physical["definitions"][n]==row["whole_physical_utf8"].encode()and s["definitions"][n]==row["whole_semantic_utf8"].encode(),"every exact physical/semantic getter")
 for n,body in physical["definitions"].items():
  if n not in getters:need(s["definitions"][n]==body and s["calls"][n]==physical["calls"][n],"every4428 ordinary physical body/call preserved")
 contexts={"runtime":s};exports={}
 for logical,raw in groups["source82"].items():
  if logical.endswith(("/owners.hepta","/rng03.hepta")):
   owner=Path(logical).stem;u=M.parse_source(raw,unit=True);contexts[owner]=u
   for n in u["exports"]:need(n not in exports,"one support provider");exports[n]=owner
 def resolve(c,n):
  if n in contexts[c]["definitions"]:return c
  if n in exports:return exports[n]
  need(n in s["definitions"],"complete ordinary callee");return"runtime"
 relations=[];namespaced={}
 for c,u in contexts.items():
  for n,body in u["definitions"].items():
   original=body.decode();targets={x.decode():resolve(c,x.decode())for x in M.CALL.findall(body)}
   alias=c+"__"+n;after=re.sub(r"^fn "+re.escape(n)+r"\(","fn "+alias+"(",original,count=1)
   after=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+targets[m[1]]+"__"+m[1]+'"',after)
   inv={context+"__"+name:name for name,context in targets.items()}
   back=re.sub(r"^fn "+re.escape(alias)+r"\(","fn "+n+"(",after,count=1);back=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+inv[m[1]]+'"',back)
   need(back==original,"full namespace inverse")
   relations.append(dict(context=c,name=n,before=pin(body),after=pin(after.encode())));namespaced[alias]=after
 need(relations==proof["all_symbol_alias_relations"],"entire current physical-program view equals actually executed universe")
 for n,row in proof["model"]["complete_visited_function_bodies"].items():need(namespaced[n]==row["whole_utf8"]and pin(namespaced[n].encode())==row["pin"],"actual full visited body maps to fixed current program")
 for path,e in list(seen.items()):read(path,e)
 R=dict(schema="r47.getw32-fp8.bound-original-models-actual.v1",status="PASS_PHYSICAL_SEVEN_AND_EXACT32_PROJECTED_FP8_MODELS",physical_index=B["physical_index"],binding=Q["binding"],execution=execution,getter7_full1302_and8=True,FP8_original_counts=proof["model"]["counts"],all110_physical_files_unchanged=True,all4428_ordinary_bodies_calls_unchanged=True,all32_exact_complete_body_projection=True,original_P8_full36_table_unchanged=True,all_current_HIA_model_universe_bound=True,all_new_functional_results_equal_original=True,prior_model_qualification_transferred=False,source_gate_qualification=None,cold_qualification=None,native_qualification=None,model_semantic_scope="Exact complete32 projection plus newly replayed physical7 full-body models and fixed25 forwarding proofs; not direct execution of the physical aggregate by the original P8 VM.",started_ns=started,finished_ns=time.time_ns(),all_inputs=seen)
 raw=enc(R);rp=put("REPORT.json",raw);print(json.dumps(dict(status=R["status"],report=rp,counts=R["FP8_original_counts"],execution=execution),sort_keys=True),flush=True)
except BaseException as e:
 put("FAILURE.json",enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),started_ns=started,finished_ns=time.time_ns(),all_inputs=seen,source_gate_executed=False,native_executed=False)));raise
