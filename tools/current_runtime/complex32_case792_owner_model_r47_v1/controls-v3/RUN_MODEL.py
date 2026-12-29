"""Bounded original case792 C32 aggregate/Owner model; no compiler or native."""
import ast,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(180)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def same(p):return{k:p[k]for k in("bytes","sha256")}
Q=json.loads(Path(sys.argv[1]).read_bytes());D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
started=time.monotonic();started_ns=time.time_ns();inputs={};phase="initial";NM=None;proofs={}
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input "+str(p))
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole input "+str(p))
 finally:os.close(fd)
 need(pin(b)==same(q),"whole input pin "+str(p));inputs[str(p)]=pin(b);return b
def put(name,b):
 p=D/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback "+name);return dict(path=str(p),**pin(b))
def mark(name):
 global phase
 phase=name;print(json.dumps(dict(phase=name,elapsed_seconds=time.monotonic()-started),sort_keys=True),flush=True)
def module(name,q):
 b=read(q);m=types.ModuleType(name);m.__file__=q["path"];exec(compile(b,m.__file__,"exec"),m.__dict__);return m,b
def whole_inverse(x,before_key="whole_before_utf8",after_key="whole_after_utf8",edits_key="exact_edits",before_span_key="before",after_span_key="after"):
 a=x[before_key];b=x[after_key];need(pin(a.encode())==same(x["before"])and pin(b.encode())==same(x["after"]),"whole exact endpoints")
 s=a
 for e in x[edits_key]:need(e.get("count",1)==1 and s.count(e[before_span_key])==1,"unique forward span");s=s.replace(e[before_span_key],e[after_span_key],1)
 need(s==b,"whole forward")
 for e in reversed(x[edits_key]):need(e.get("count",1)==1 and s.count(e[after_span_key])==1,"unique inverse span");s=s.replace(e[after_span_key],e[before_span_key],1)
 need(s==a,"whole inverse");return a,b
put("RUN_MODEL.py",Path(__file__).read_bytes());put("INPUTS.json",Path(sys.argv[1]).read_bytes())
put("OBSERVED_BUDGET.json",enc(dict(pid=os.getpid(),cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=180,cgroup_limit_claimed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)))
try:
 mark("complete original parent110 inputs")
 ir=read(Q["source_index"]);I=json.loads(ir);mapping_raw=read(Q["physical_inputs"]);mapping=json.loads(mapping_raw)
 need(set(mapping)=={"source82","client14","canonical_client14"},"exact three groups")
 raws={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(set(mapping[g])==set(I[g])and len(mapping[g])==count,"whole original group population "+g)
  raws[g]={}
  for n,q in mapping[g].items():
   need(same(q)==same(I[g][n]),"unchanged original member identity "+g+"/"+n);raws[g][n]=read(q)
 br=raws["source82"]["tools/current_runtime/build.py"];M=types.ModuleType("original_complete_builder");M.__file__=mapping["source82"]["tools/current_runtime/build.py"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
 product_raw=read(Q["product"]);P=json.loads(product_raw);need(same(P["parent_index"])==pin(ir),"whole original index relation")
 rr=raws["source82"]["tools/current_runtime/source/runtime.hepta"];need(pin(rr)==P["parent_runtime"],"whole parent runtime")
 R=M.parse_source(rr);need((R["functions"],R["blocks"],R["instructions"])==(4460,44254,211151),"fixed current c6d8 physical aggregate")
 original=dict(R["definitions"]);defs=dict(original);changes=[]
 mark("exact root dependencies and C32 full-function composition")
 def replace_function(name,before,after,label):
  nonlocal_unused=None
  need(name in defs and defs[name]==before.encode(),"exact current complete function "+label+"/"+name)
  defs[name]=after.encode();changes.append(dict(name=name,before=before,after=after,label=label))
 for name,X in [("cast_public_to_copy_r48_v1",P["public_dispatch_dependency"])]+[(n,row["whole_inverse"])for n,row in P["root_dependencies"].items()]:
  a,b=whole_inverse(X,edits_key="edits",before_span_key="before_utf8",after_span_key="after_utf8");replace_function(name,a,b,"root frozen dependency")
 for name,x in P["functions"].items():
  X=dict(before=same(x["before"]),after=same(x["after"]),whole_before_utf8=x["before"]["whole_utf8"],whole_after_utf8=x["after"]["whole_utf8"],exact_edits=x["exact_edits"])
  a,b=whole_inverse(X);replace_function(name,a,b,"isolated C32 component")
 for name,row in P["new_helpers"].items():
  need(name not in defs and pin(row["whole_utf8"].encode())==same(row),"fresh complete strict helper")
  defs[name]=row["whole_utf8"].encode()
 revised=rr
 for x in changes:
  a=x["before"].encode();b=x["after"].encode();need(revised.count(a)==1,"whole aggregate unique forward");revised=revised.replace(a,b,1)
 for name,row in P["new_helpers"].items():revised+=row["whole_utf8"].encode()
 final=M.parse_source(revised);need(final["definitions"]==defs and final["functions"]==4461,"complete candidate aggregate parsing")
 restored=revised
 for name,row in reversed(list(P["new_helpers"].items())):
  b=row["whole_utf8"].encode();need(restored.endswith(b),"whole helper inverse at exact appended tail");restored=restored[:-len(b)]
 for x in reversed(changes):
  a=x["before"].encode();b=x["after"].encode();need(restored.count(b)==1,"whole aggregate unique inverse");restored=restored.replace(b,a,1)
 need(restored==rr,"all original aggregate bytes restored")
 altered={n for n in original if defs[n]!=original[n]};need(altered==set(P["functions"])|set(P["root_dependencies"]),"exact changed body set")
 runtime_product=put("CANDIDATE_RUNTIME.hepta",revised)
 proofs["composition"]=dict(parent=pin(rr),candidate=runtime_product,original_counts={k:R[k]for k in("functions","blocks","instructions")},candidate_counts={k:final[k]for k in("functions","blocks","instructions")},complete_existing_functions_changed=sorted(altered),new_functions=sorted(P["new_helpers"]),unchanged_existing_functions=len(original)-len(altered),complete_aggregate_forward_inverse=True,complete_ordered_changes=[dict(name=x["name"],label=x["label"],before=pin(x["before"].encode()),after=pin(x["after"].encode()))for x in changes],whole_product_spec=pin(product_raw),physical_units_built=False,full_source_admission=None)
 mark("complete support namespace with whole-body inverse")
 contexts={"runtime":dict(R,definitions=defs)};exports={}
 for tag in("owners","rng03"):
  b=raws["source82"]["tools/current_runtime/source/units/"+tag+".hepta"]
  U=M.parse_source(b,unit=True);contexts[tag]=U
  for name in U["exports"]:need(name not in exports,"unique support export");exports[name]=tag
 def resolve(c,n):
  if n in contexts[c]["definitions"]:return c
  if n in exports:return exports[n]
  if n in defs:return"runtime"
  raise AssertionError(("unresolved original complete callee",c,n))
 def alias(c,n):return c+"__"+n
 fs={};relations=[]
 pattern=re.compile(r'(\{"function"\s*:\s*")([A-Za-z_][A-Za-z_0-9]*)("\})')
 for c,U in contexts.items():
  for name,b in U["definitions"].items():
   before=b.decode();edges={n.decode():resolve(c,n.decode())for n in M.CALL.findall(b)}
   # Preserve every original byte except exact function names.
   after=re.sub(r"^fn "+re.escape(name)+r"\(","fn "+alias(c,name)+"(",before,count=1)
   after=pattern.sub(lambda m:m[1]+alias(edges[m[2]],m[2])+m[3],after)
   reverse={alias(p,n):n for n,p in edges.items()}
   undo=re.sub(r"^fn "+re.escape(alias(c,name))+r"\(","fn "+name+"(",after,count=1)
   undo=pattern.sub(lambda m:m[1]+reverse[m[2]]+m[3],undo)
   need(undo==before and alias(c,name)not in fs,"complete namespace inverse")
   fs[alias(c,name)]=after;relations.append(dict(alias=alias(c,name),context=c,name=name,before=pin(b),after=pin(after.encode()),whole_before_utf8=before,calls=[dict(context=edges[n],name=n)for n in sorted(edges)]))
 need(len(fs)==len(defs)+28,"complete original two support populations")
 proofs["namespace_inverse"]=[{k:v for k,v in r.items()if k!="whole_before_utf8"}for r in relations]
 mark("whole original interpreter and exact buffer adapter")
 X=json.loads(read(Q["vm_adapter"]));a,b=whole_inverse(X);original_vm=read(Q["original_vm"]);derived_vm=read(Q["derived_vm"])
 need(a.encode()==original_vm and b.encode()==derived_vm,"complete fixed VM and four exact adapter edits")
 need(len(X["exact_edits"])==4,"only three buffer instruction families and explicit buffer mapping")
 Y=json.loads(read(Q["lexical_inverse"]));a,b=whole_inverse(Y);lexical=read(Q["lexical"]);need(b.encode()==lexical,"exact lexical pin update only")
 V,vr=module("OWNER_VM_DERIVED",Q["derived_vm"]);C,_=module("OWNER_LEXICAL",Q["lexical"]);NM,_=module("OWNER_CASE792",Q["model"])
 proofs["vm_adapter"]=X;proofs["lexical_inverse"]=Y
 mark("original lexical boundary controls")
 boundary=C.boundary(vr);C.install(V,vr,"C32-case792-full-owner")
 mark("real constructor cast three backward Owner model")
 model=NM.verify(V,fs,relations,read(Q["case792"]))
 mark("original lexical reparse and exact inverse")
 lexical_proof=C.finish();proofs["lexical"]=dict(boundary=boundary,complete=lexical_proof)
 mark("all110 original input final readback")
 for g in mapping:
  for n,q in mapping[g].items():need(read(q)==raws[g][n],"all110 original bytes still exact")
 need(read(Q["source_index"])==ir and read(Q["physical_inputs"])==mapping_raw,"original index and physical mapping unchanged")
 payload=enc(dict(schema="r47.complex32.original-case792.complete-owner-proof.v1",composition=proofs["composition"],complete_namespace_inverse=proofs["namespace_inverse"],vm_adapter=X,lexical=proofs["lexical"],model=model,inputs=inputs,all110_parent_inputs_rechecked=True,source_gate_executed=False,compiler_executed=False,native_executed=False))
 packed=zlib.compress(payload,1);need(zlib.decompress(packed)==payload,"complete exact proof codec inverse")
 packed_pin=put("COMPLETE_PROOF.json.zlib",packed)
 report=dict(schema="r47.complex32.original-case792.owner-model-report.v1",status=model["status"],case_id=792,counts=model["counts"],elapsed_seconds=time.monotonic()-started,started_ns=started_ns,finished_ns=time.time_ns(),controller=Q["runner"],source_index=Q["source_index"],physical_inputs=Q["physical_inputs"],product=Q["product"],runtime=runtime_product,proof=dict(compressed=packed_pin,decoded=pin(payload)),composition=proofs["composition"],inputs=inputs,observed_limits=dict(cpu_seconds=resource.getrlimit(resource.RLIMIT_CPU),address_space_bytes=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=180,cgroup_claimed=False),source_gate_executed=False,compiler_executed=False,native_executed=False)
 result=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=result,proof=report["proof"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
except BaseException as error:
 failure=dict(schema="r47.complex32.original-case792.owner-model-failure.v1",phase=phase,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),elapsed_seconds=time.monotonic()-started,started_ns=started_ns,finished_ns=time.time_ns(),inputs=inputs,composition=proofs.get("composition"),model_failure=None if NM is None else NM.failure(),source_gate_executed=False,compiler_executed=False,native_executed=False)
 raw=enc(failure);packed=zlib.compress(raw,1);need(zlib.decompress(packed)==raw,"complete failure codec inverse");fp=put("COMPLETE_FAILURE.json.zlib",packed)
 summary={k:v for k,v in failure.items()if k!="model_failure"};summary["model_failure_summary"]=None if NM is None else dict(phase=NM.STATE["phase"],snapshots=NM.STATE["records"],last_hia_stack=None if NM.STATE["vm"]is None else getattr(NM.STATE["vm"],"failed_stack",None),current_calls=None if NM.STATE["vm"]is None else NM.STATE["vm"].calls)
 summary["whole_failure"]=dict(compressed=fp,decoded=pin(raw));rp=put("FAILURE.json",enc(summary))
 print(json.dumps(dict(status="FAIL_C32_OWNER_MODEL",phase=phase,error=summary["error"],report=rp,whole_failure=summary["whole_failure"]),sort_keys=True),flush=True)
 raise
