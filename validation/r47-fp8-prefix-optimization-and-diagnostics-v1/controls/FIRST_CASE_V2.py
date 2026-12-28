"""Performance observation of the first complete case in the unchanged four-case model.
The controller deliberately stops at the original first-case print boundary.
This is not a completed four-case model, SOURCE gate, compiler or native run."""
import hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(90)
profile_cpu_origin=time.process_time_ns();profile_phases=[]
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False);started=time.time_ns();inputs={}
def read(p,q):
 p=Path(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable input")
 finally:os.close(fd)
 need(pin(b)=={k:q[k]for k in("bytes","sha256")},"whole input pin "+str(p));inputs[str(p)]=pin(b);return b
def put(n,b):
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def module(name,row):
 b=read(row["path"],row)if"path"in row else row["whole_utf8"].encode();need(pin(b)==({k:row[k]for k in("bytes","sha256")}if"path"in row else row["pin"]),"complete exact module "+name)
 p=put(name+".py",b);m=types.ModuleType(name);m.__file__=p["path"];exec(compile(b,p["path"],"exec"),m.__dict__);return m,p,b
CP=put("RUN_MODEL.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());QP=put("INPUTS.json",enc(Q));phase="inputs"
need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30)and resource.getrlimit(resource.RLIMIT_AS)==(1073741824,1073741824),"actual unchanged original limits")
put("OBSERVED_BUDGET.json",enc(dict(pid=os.getpid(),cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),remaining_real_timer_seconds=signal.getitimer(signal.ITIMER_REAL),observed_ns=time.time_ns())))
def profile_mark(label):
 row=dict(phase=label,cpu_ns=time.process_time_ns()-profile_cpu_origin,wall_ns=time.time_ns()-started)
 profile_phases.append(row);print(json.dumps(dict(profile_phase=row),sort_keys=True),flush=True)
profile_mark("original input validation begins")
try:
 source_spec_raw=read(Q["source_spec"]["path"],Q["source_spec"]);S=json.loads(source_spec_raw)
 T,TP,_=module("EXACT_TRANSFORM",Q["transform"]);T.verify(S)
 Fraw=read(Q["constructor_proof"]["compressed"]["path"],Q["constructor_proof"]["compressed"])
 n=Q["constructor_proof"]["decoded"]["bytes"];need(0<n<=33554432,"bounded complete first proof")
 z=zlib.decompressobj();decoded=z.decompress(Fraw,n+1)
 need(len(decoded)==n and z.eof and not z.unused_data and not z.unconsumed_tail,"one exact bounded proof stream")
 need(pin(decoded)==Q["constructor_proof"]["decoded"],"complete decoded first proof")
 F=json.loads(decoded);need(enc(F)==decoded,"complete canonical JSON proof")
 ir=read(Q["source_index"]["path"],Q["source_index"]);I=json.loads(ir);need(F["source_index"]==Q["source_index"],"same actual constructor parent index")
 source_parent=S["parent_source_index"];locator=Q["source_index_locator_projection"]
 need(locator==dict(original=source_parent,physical=Q["source_index"]),"complete explicit parent index locator projection")
 need(set(source_parent)==set(Q["source_index"])=={"path","bytes","sha256"} and {k:source_parent[k]for k in("bytes","sha256")}=={k:Q["source_index"][k]for k in("bytes","sha256")},"unchanged full frozen parent index bytes")
 need(Path(source_parent["path"]).is_absolute()and Path(Q["source_index"]["path"]).is_absolute(),"absolute declared parent index locators")
 br=read(Q["builder"]["path"],Q["builder"]);M=types.ModuleType("original_fp8_repeat_builder");M.__file__=Q["builder"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
 rr=read(Q["runtime"]["path"],Q["runtime"]);R=M.parse_source(rr);need(F["runtime"]==Q["runtime"]and F["builder"]==Q["builder"],"original constructor exact runtime and builder")
 need((R["functions"],R["blocks"],R["instructions"])==(4459,44324,211201),"fixed ef9b source counts")
 defs=dict(R["definitions"])
 for row in S["functions"]:defs[row["name"]]=T.transform_function(defs[row["name"]],S,row["name"])
 for row in S["new_functions"]:
  need(row["name"]not in defs,"fresh helper identity");defs[row["name"]]=row["whole_after"].encode()
 contexts={"runtime":dict(R,definitions=defs)};exports={};support={}
 for logical,row in I["source82"].items():
  if logical.endswith(("/owners.hepta","/rng03.hepta")):
   path=Path(Q["source_root"])/logical;b=read(path,row);U=M.parse_source(b,unit=True);contexts[path.stem]=U;support[path.stem]=b
   for name in U["exports"]:need(name not in exports,"one support provider");exports[name]=path.stem
 def resolve(context,name):
  if name in contexts[context]["definitions"]:return context
  if name in exports:return exports[name]
  if name in defs:return"runtime"
  raise AssertionError(("missing complete actual callee",context,name))
 def alias(c,n):return c+"__"+n
 fs={};relations=[];rows={}
 for c,U in contexts.items():
  for name,b in U["definitions"].items():
   before=b.decode();calls=[x.decode()for x in re.findall(rb'"function":"([^"]+)"',b)];edges={n:resolve(c,n)for n in calls}
   after=re.sub(r"^fn "+re.escape(name)+r"\(","fn "+alias(c,name)+"(",before,count=1)
   after=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+alias(edges[m[1]],m[1])+'"',after)
   inverse={alias(p,n):n for n,p in edges.items()};undo=re.sub(r"^fn "+re.escape(alias(c,name))+r"\(","fn "+name+"(",after,count=1)
   undo=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+inverse[m[1]]+'"',undo)
   need(undo==before,"complete symbol alias inverse")
   fs[alias(c,name)]=after;relations.append(dict(context=c,name=name,before=pin(b),after=pin(after.encode())))
   rows[alias(c,name)]=dict(context=c,name=name,pin=pin(b),whole_utf8=before,calls=[dict(context=edges[n],name=n)for n in calls])
 need(relations==F["symbol_alias_inverse"],"complete universe equals first constructor model")
 for name,row in F["visited_functions"].items():need(rows[name]==row,"complete first model visited source "+name)
 refraw=read(Q["references"]["path"],Q["references"]);references=json.loads(refraw)
 V,VP,vr=module("VM_ORIGINAL",Q["vm"]);C,CPcache,_=module("TOKEN_CACHE",Q["lexical_cache"])
 E,EP,_=module("OWNER_ERROR_TRANSACTION",Q["transaction"]);N,NP,_=module("OWNER_REPEAT_NEGATIVE",Q["model"])
 phase="lexical boundary";profile_mark(phase);boundary=C.boundary(vr);profile_mark("original token-cache boundary complete");C.install(V,vr,"fp8-repeat-negative")
 P0,P0P,original_primitive_raw=module("NAMESPACE_PRIMITIVES_ORIGINAL",Q["primitive_projection_original"])
 need(pin(original_primitive_raw)=={k:F["primitive_projection"]["controller"][k]for k in("bytes","sha256")},"complete unchanged first-model primitive projection")
 inverse_raw=read(Q["primitive_projection_inverse"]["path"],Q["primitive_projection_inverse"])
 X=json.loads(inverse_raw);XP=put("NAMESPACE_PRIMITIVES_CONTROL_INVERSE.json",inverse_raw)
 P,PP,primitive_raw=module("NAMESPACE_PRIMITIVES",Q["primitive_projection"])
 need(X["whole_before"].encode()==original_primitive_raw and X["whole_after"].encode()==primitive_raw and X["before"]==pin(original_primitive_raw)and X["after"]==pin(primitive_raw),"complete old/new primitive control endpoints")
 a=X["whole_before"]
 for edit in X["exact_edits"]:need(a.count(edit["before"])==1,"unique primitive control edit");a=a.replace(edit["before"],edit["after"],1)
 need(a==X["whole_after"],"whole primitive control forward")
 for edit in reversed(X["exact_edits"]):need(a.count(edit["after"])==1,"unique primitive control inverse");a=a.replace(edit["after"],edit["before"],1)
 need(a==X["whole_before"],"whole primitive control restoration")
 profile_mark("primitive controls and whole inverse complete")
 original_primitive_bindings=P0.Engine(V,vr,fs,rows).finish()
 profile_mark("original primitive bindings complete")
 first_bindings=F["primitive_projection"]["complete_proof"]
 need(original_primitive_bindings["functions"]==first_bindings["functions"]and original_primitive_bindings["exact_name_table"]==first_bindings["exact_name_table"],"all original constructor source bindings retained")
 profile_mark("primitive boundary begins")
 primitive_boundary=P.boundary(V,vr,fs,rows);profile_mark("primitive boundary complete")
 primitive=P.Engine(V,vr,fs,rows);profile_mark("primitive main engine complete")
 LPLAN,LPLANP,_=module("REACHED_LINE_PLAN",Q["instruction_plan"]);plan_spec_raw=read(Q["instruction_plan_spec"]["path"],Q["instruction_plan_spec"]);plan_spec=json.loads(plan_spec_raw)
 identity_raw=read(Q["instruction_plan_original"]["path"],Q["instruction_plan_original"]);identity_current=identity_raw.decode();plan_lineage=[]
 for row in Q["instruction_plan_control_inverses"]:
  raw_inverse=read(row["path"],row);X=json.loads(raw_inverse)
  need(X["whole_before"]==identity_current and X["before"]==pin(identity_current.encode())and X["after"]==pin(X["whole_after"].encode()),"complete instruction-plan identity endpoints")
  a=identity_current
  for edit in X["exact_edits"]:need(a.count(edit["before"])==1,"unique exact identity control edit");a=a.replace(edit["before"],edit["after"],1)
  need(a==X["whole_after"],"whole exact identity control forward")
  for edit in reversed(X["exact_edits"]):need(a.count(edit["after"])==1,"unique identity control reverse");a=a.replace(edit["after"],edit["before"],1)
  need(a==identity_current,"whole original identity control restoration")
  identity_current=X["whole_after"];plan_lineage.append(dict(source=row,complete_whole_inverse=X))
 need(identity_current.encode()==read(Q["instruction_plan"]["path"],Q["instruction_plan"]),"all exact identity edits reach the actual controller")
 profile_mark("instruction-plan boundary begins")
 plan_boundary=LPLAN.boundary(vr,plan_spec);profile_mark("instruction-plan boundary complete")
 instruction_plan=LPLAN.Engine(V,vr,plan_spec);profile_mark("instruction-plan main engine complete")
 phase="original surviving mutation evidence";profile_mark(phase)
 redundancy_raw=read(Q["single_guard_diagnostic"]["path"],Q["single_guard_diagnostic"]);redundancy=json.loads(redundancy_raw)
 need(enc(redundancy)==redundancy_raw and redundancy["reference_case"]==1386 and redundancy["source_spec"]==Q["source_spec"] and redundancy["all_owner_bytes_unchanged"],"complete original diagnostic identity")
 need([r["label"]for r in redundancy["runs"]]==["original","one_deleted_check"]and[r["returned"]for r in redundancy["runs"]]==[0,0],"original one-guard mutant retained as actually rejected")
 need(redundancy["runs"][0]["whole_helper"]==pin(fs[N.HELPER].encode()),"same whole unmodified helper in original diagnostic")
 need(fs[N.HELPER].count(redundancy["exact_before_span"])==1 and redundancy["runs"][1]["whole_helper"]==pin(fs[N.HELPER].replace(redundancy["exact_before_span"],redundancy["exact_after_span"],1).encode()),"exact original surviving mutant")
 phase="first complete case performance observation";profile_mark(phase)
 class StopAfterFirstOriginalCase(BaseException):pass
 need("print"not in N.__dict__,"no preexisting model print override")
 original_plan_call=instruction_plan.call;ordinary_depth=0;timed_calls=[];observed_first_case={}
 def observe_ordinary_call(vm,name,args):
  global ordinary_depth
  outer=ordinary_depth==0
  if outer:begin=time.process_time_ns();steps=vm.steps;reads=vm.reads
  ordinary_depth+=1;answer=None;failure=None
  try:
   answer=original_plan_call(vm,name,args);return answer
  except BaseException as error:
   failure=dict(type=type(error).__name__,message=str(error));raise
  finally:
   ordinary_depth-=1
   if outer:timed_calls.append(dict(name=name,args=list(args),cpu_ns=time.process_time_ns()-begin,steps=vm.steps-steps,reads=vm.reads-reads,answer=answer,error=failure))
 def stop_at_original_print(*args,**kwargs):
  global observed_first_case
  need(len(args)==1 and kwargs==dict(flush=True),"original exact case completion print")
  progress=json.loads(args[0]);need(progress==dict(phase="complete_original_case",case_id=1386,negative_controls=46,mutations=4),"exact complete first original case boundary")
  frame=sys._getframe(1);need(frame.f_code is N.verify.__code__,"original unchanged model completion frame")
  local=frame.f_locals
  observed_first_case=dict(progress=progress,outputs=local["outputs"],negative_controls=local["negative"],helper_mutations=local["mutations"],capture_atomicity=local["captures"],per_vm_call_maps=local["call_maps"])
  need(len(observed_first_case["outputs"])==1 and len(observed_first_case["outputs"][0]["repeated"])==2,"both original repeated backward steps actually reached")
  print(*args,**kwargs);raise StopAfterFirstOriginalCase()
 instruction_plan.call=observe_ordinary_call;N.print=stop_at_original_print
 try:
  try:N.verify(V,fs,F,references["rows"],E,support["owners"],defs,primitive,instruction_plan)
  except StopAfterFirstOriginalCase:pass
  else:raise AssertionError("diagnostic did not stop at its declared first-case boundary")
 finally:
  instruction_plan.call=original_plan_call;del N.print
 need("print"not in N.__dict__ and instruction_plan.call is original_plan_call,"all observer hooks restored")
 profile_mark("first original case completed; remaining population intentionally unexecuted")
 instruction_plan_proof=instruction_plan.finish();primitive_proof=primitive.finish();lexical=C.finish()
 groups={}
 for row in timed_calls:
  g=groups.setdefault(row["name"],dict(calls=0,cpu_ns=0,steps=0,reads=0))
  for key in("cpu_ns","steps","reads"):g[key]+=row[key]
  g["calls"]+=1
 payload=enc(dict(schema="r47.fp8-first-case-hotspot-complete-observation.v1",controller=CP,inputs=QP,full_model_controller=NP,source_spec=Q["source_spec"],source_index=Q["source_index"],constructor_proof=Q["constructor_proof"],phases=profile_phases,observed_first_case=observed_first_case,complete_timed_top_level_calls=timed_calls,grouped_calls=groups,instruction_plan=dict(boundary=plan_boundary,complete_proof=instruction_plan_proof),primitive_projection=dict(boundary=primitive_boundary,complete_proof=primitive_proof),lexical_cache=dict(boundary=boundary,complete_proof=lexical),completed_four_case_model=False,diagnostic_stop_after_first_case=True,remaining_original_cases=[1584,1782,1980],full_rollback_population_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False))
 compressed=put("COMPLETE_PROFILE.json.zlib",zlib.compress(payload,1))
 report=dict(schema="r47.fp8-first-case-hotspot-report.v1",status="COMPLETED_DECLARED_PARTIAL_PERFORMANCE_OBSERVATION_ONLY",controller=CP,inputs=QP,started_ns=started,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-profile_cpu_origin,phase_measurements=profile_phases,groups=groups,completed_original_cases=1,original_case_target=4,completed_four_case_model=False,proof=dict(compressed=compressed,decoded=pin(payload)),source_gate_executed=False,compiler_executed=False,native_executed=False)
 result=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=result,proof=report["proof"],phases=profile_phases,grouped_calls=groups,cpu_ns=report["cpu_ns"]),sort_keys=True),flush=True)
except BaseException as error:
 failure=dict(schema="r47.fp8-repeat-owner-followup-failure.v1",controller=CP,inputs=QP,phase=phase,type=type(error).__name__,message=str(error),traceback=traceback.format_exc(),started_ns=started,finished_ns=time.time_ns(),full_inputs=inputs,source_gate_executed=False,compiler_executed=False,native_executed=False)
 put("FAILURE.json",enc(failure));raise
