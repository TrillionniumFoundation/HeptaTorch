"""Execute the isolated follow-up FP8 Owner model; never source/native."""
import hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(90)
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
 phase="lexical boundary";boundary=C.boundary(vr);C.install(V,vr,"fp8-repeat-negative")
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
 original_primitive_bindings=P0.Engine(V,vr,fs,rows).finish()
 first_bindings=F["primitive_projection"]["complete_proof"]
 need(original_primitive_bindings["functions"]==first_bindings["functions"]and original_primitive_bindings["exact_name_table"]==first_bindings["exact_name_table"],"all original constructor source bindings retained")
 primitive_boundary=P.boundary(V,vr,fs,rows);primitive=P.Engine(V,vr,fs,rows)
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
 plan_boundary=LPLAN.boundary(vr,plan_spec);instruction_plan=LPLAN.Engine(V,vr,plan_spec)
 phase="original surviving mutation evidence"
 redundancy_raw=read(Q["single_guard_diagnostic"]["path"],Q["single_guard_diagnostic"]);redundancy=json.loads(redundancy_raw)
 need(enc(redundancy)==redundancy_raw and redundancy["reference_case"]==1386 and redundancy["source_spec"]==Q["source_spec"] and redundancy["all_owner_bytes_unchanged"],"complete original diagnostic identity")
 need([r["label"]for r in redundancy["runs"]]==["original","one_deleted_check"]and[r["returned"]for r in redundancy["runs"]]==[0,0],"original one-guard mutant retained as actually rejected")
 need(redundancy["runs"][0]["whole_helper"]==pin(fs[N.HELPER].encode()),"same whole unmodified helper in original diagnostic")
 need(fs[N.HELPER].count(redundancy["exact_before_span"])==1 and redundancy["runs"][1]["whole_helper"]==pin(fs[N.HELPER].replace(redundancy["exact_before_span"],redundancy["exact_after_span"],1).encode()),"exact original surviving mutant")
 phase="full helpers and repeat Owner";proof=N.verify(V,fs,F,references["rows"],E,support["owners"],defs,primitive,instruction_plan)
 phase="complete lexical inverse";instruction_plan_proof=instruction_plan.finish();primitive_proof=primitive.finish()
 need(set(first_bindings["functions"])<=set(primitive_proof["functions"])and set(primitive_proof["functions"])-set(first_bindings["functions"])=={"runtime__selfmul_getw_capacity_pub4_v1"},"only one additional complete alias relation")
 for name,row in first_bindings["functions"].items():need(primitive_proof["functions"][name]==row,"complete same first-model namespace/source relation "+name)
 old_names=first_bindings["exact_name_table"];new_names=primitive_proof["exact_name_table"]
 need(set(old_names)<=set(new_names)and set(new_names)-set(old_names)=={"runtime__dptr","runtime__selfmul_getw_capacity_pub4_v1"},"only two explicitly named original approved primitive entries")
 for name,row in old_names.items():need(new_names[name]==row,"unchanged complete first-model read identity "+name)
 need(new_names["runtime__dptr"]==dict(name="dptr",canonical="dptr",source_pin=V.PRIMITIVES["dptr"])and new_names["runtime__selfmul_getw_capacity_pub4_v1"]==dict(name="selfmul_getw_capacity_pub4_v1",canonical="getw",source_pin=dict(bytes=820,sha256="0dc86a2518c2a6129f02995b8dbd86d16311efa1a80a0382be251877b3bc0a4b")),"full exact additional original source identities")
 lexical=C.finish()
 need(proof["counts"]==dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6),"complete fixed modeled population")
 allproof=dict(schema="r47.fp8-repeat-owner-followup-complete-proof.v1",model=proof,single_guard_redundancy=dict(source=Q["single_guard_diagnostic"],complete_original_diagnostic=redundancy),primitive_projection=dict(controller=PP,boundary=primitive_boundary,complete_proof=primitive_proof,control_lineage=dict(original_controller=P0P,whole_inverse=XP,original_source_bindings=original_primitive_bindings)),lexical_cache=dict(boundary=boundary,complete_proof=lexical),instruction_plan=dict(controller=LPLANP,source_spec=Q["instruction_plan_spec"],boundary=plan_boundary,complete_proof=instruction_plan_proof,identity_control_lineage=plan_lineage),source_spec=Q["source_spec"],source_spec_canonical=pin(enc(S)),source_index=Q["source_index"],constructor_proof=Q["constructor_proof"],inputs=inputs,controls=dict(transform=TP,vm=VP,lexical=CPcache,transaction=EP,model=NP,primitive_projection=PP),all_symbol_alias_relations=relations,source_gate_executed=False,compiler_executed=False,native_executed=False)
 payload=enc(allproof);compressed=put("COMPLETE_PROOF.json.zlib",zlib.compress(payload,6))
 report=dict(schema="r47.fp8-repeat-owner-followup-report.v1",status="PASS_FULL_HELPER_NEGATIVE_AND_BOUNDED_OWNER_ROLLBACK_MODEL_ONLY",controller=CP,inputs=QP,started_ns=started,finished_ns=time.time_ns(),counts=proof["counts"],proof=dict(compressed=compressed,decoded=pin(payload)),source_gate_executed=False,compiler_executed=False,native_executed=False)
 result=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=result,proof=report["proof"]),sort_keys=True),flush=True)
except BaseException as error:
 failure=dict(schema="r47.fp8-repeat-owner-followup-failure.v1",controller=CP,inputs=QP,phase=phase,type=type(error).__name__,message=str(error),traceback=traceback.format_exc(),started_ns=started,finished_ns=time.time_ns(),full_inputs=inputs,source_gate_executed=False,compiler_executed=False,native_executed=False)
 put("FAILURE.json",enc(failure));raise
