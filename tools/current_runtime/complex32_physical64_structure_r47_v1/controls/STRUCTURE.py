"""Original complete SSA/CFG structural guards on the frozen physical C32 component.
No semantic model, compiler, or native execution. Original controls remain byte-identical.
"""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def same(q):return{k:q[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
start=time.monotonic();qr=Path(sys.argv[1]).read_bytes();need(pin(qr)["sha256"]==sys.argv[2],"exact frozen INPUTS");Q=json.loads(qr);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False);inputs={};phase="inputs"
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole input")
 finally:os.close(fd)
 need(pin(b)==same(q),"complete pin "+str(p));inputs[str(p)]=pin(b);return b
def put(n,b):
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush()
 need(p.read_bytes()==b,"whole output readback");return dict(path=str(p),**pin(b))
def zput(n,x):
 raw=enc(x);packed=zlib.compress(raw,1);need(zlib.decompress(packed)==raw,"exact proof stream");return dict(compressed=put(n,packed),decoded=pin(raw))
def module(n,q):
 b=read(q);m=types.ModuleType(n);m.__file__=q["path"];exec(compile(b,m.__file__,"exec"),m.__dict__);return m,b
def mark(s):
 global phase
 phase=s;print(json.dumps(dict(phase=s,elapsed_seconds=time.monotonic()-start),sort_keys=True),flush=True)
try:
 read(Q["controller"]);read(dict(path=sys.argv[1],**pin(qr)))
 put("OBSERVED_BUDGET.json",enc(dict(pid=os.getpid(),cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=180,cgroup_limit_claimed=False)))
 ir=read(Q["component_index"]);I=json.loads(ir);R=json.loads(read(Q["component_report"]));parent_index=json.loads(read(Q["parent_index"]))
 need(R["status"]=="PASS_C32_PHYSICAL110_EXACT_BODY_LAYOUT_AND_ORIGINAL64_CHECKS_COMPONENT_ONLY"and R["source_index"]==Q["component_index"],"exact component actual")
 mark("whole110 and complete inverse")
 packed=read(R["full_source_inverse"]["compressed"]);decoded=zlib.decompress(packed);need(pin(decoded)==R["full_source_inverse"]["decoded"],"complete original inverse pin")
 inverse=json.loads(decoded);need(inverse["before_index"]==parent_index and inverse["after_index"]==I,"complete original index endpoints")
 need(set(inverse["groups"])=={"source82","client14","canonical_client14"},"exact inverse groups")
 raws={};oldraws={};changed=[]
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[g])==count and set(I[g])==set(parent_index[g])==set(inverse["groups"][g]),"complete group")
  raws[g]={};oldraws[g]={}
  for n,q in I[g].items():
   row=inverse["groups"][g][n];a=row["before_utf8"].encode();b=row["after_utf8"].encode()
   need(pin(a)==same(parent_index[g][n])==row["before"]and pin(b)==same(q)==row["after"],"complete inverse member identity")
   actual=read(q);need(actual==b,"whole actual member");raws[g][n]=actual;oldraws[g][n]=a
   if a!=b:changed.append(g+"/"+n)
 need(changed==inverse["changed_members"]and len(changed)==12,"exact physical/component changed members")
 del packed,decoded,inverse
 prefix="tools/current_runtime/source/";builderraw=raws["source82"]["tools/current_runtime/build.py"];need(pin(builderraw)==Q["builder_pin"],"whole original builder")
 B=types.ModuleType("original_complete_builder");B.__file__=I["source82"]["tools/current_runtime/build.py"]["path"];exec(compile(builderraw,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==Q["original_limits"]and len(B.LIMITS)==14,"all14 unchanged")
 parent_manifest=json.loads(oldraws["source82"][prefix+"manifest.json"]);manifest=json.loads(raws["source82"][prefix+"manifest.json"]);SROOT=Path(I["source82"][prefix+"manifest.json"]["path"]).parent
 def bound(group,p,sha):
  n=prefix+str(Path(p).relative_to(SROOT));b=group["source82"][n];need(pin(b)["sha256"]==sha,"complete builder source identity");return b
 parent,original_units,old_summary=B.check_sources(parent_manifest,SROOT,lambda p,s:bound(oldraws,p,s))
 runtime,units,summary=B.check_sources(manifest,SROOT,lambda p,s:bound(raws,p,s))
 need(len(units)==64 and summary["functions"]==4461,"all64 and entire aggregate")
 old=B.parse_source(parent);new=B.parse_source(runtime)
 need(set(new["definitions"])-set(old["definitions"])=={"normalization_cast_complex32_leaf_r47_v1"}and set(old["definitions"])<=set(new["definitions"]),"one exact helper")
 need(all(new["signatures"][n]==s for n,s in old["signatures"].items()),"all existing aggregate ABIs unchanged")
 support_instances=sum(u["functions"]for e,r,u in units if e["name"]in B.SUPPORT);need(support_instances==28,"same two support instances")
 external_calls=sum(sum(t.decode()in u["imports"]for t in B.CALL.findall(body))for e,r,u in units for body in u["definitions"].values())
 original_external_calls=sum(sum(t.decode()in u["imports"]for t in B.CALL.findall(body))for e,r,u in original_units for body in u["definitions"].values())
 need(original_external_calls==parent_index["external_calls"]==25245 and external_calls==26467,"same all64 imported-call occurrence metric")
 SG,_=module("original_native_ssa_capacity",Q["guards"]["NATIVE_SSA_CAPACITY_GUARD.py"]);DU,_=module("original_declaration_uniqueness",Q["guards"]["SSA_DECLARATION_UNIQUENESS.py"]);CFG,_=module("original_native_cfg",Q["guards"]["CFG_EQUIVALENCE.py"])
 checker=read(Q["guards"]["SSA_CHECK.original.py"]);profile=read(Q["guards"]["SSA_PROFILE.json"]);spec=json.loads(read(Q["guards"]["SPEC.original.json"]))
 mark("original negative controls")
 negative_decl=DU.negative_controls();negative_cfg=CFG.negative_controls(spec)
 mark("all4461 aggregate and4489 physical declarations and SSA")
 ssa=SG.verify(B,runtime,units,checker,profile);declarations=DU.scan(B,runtime,units)
 mark("all8950 complete physical and aggregate CFGs")
 cfg=CFG.all_cfg(B,runtime,units)
 proof=zput("COMPLETE_ORIGINAL_SSA_DECLARATION_CFG_PROOF.json.zlib",dict(ssa=ssa,declarations=declarations,cfg=cfg,negative_declarations=negative_decl,negative_cfg=negative_cfg))
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["aggregate_functions"]==4461 and ssa["unit_function_instances"]==4489 and ssa["maximum_highest_slot"]<=2047,"all original SSA2047")
 need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4461 and declarations["unit_function_instances"]==4489,"all original declaration uniqueness")
 need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4461 and cfg["unit_function_instances"]==4489,"all complete CFGs reachable")
 for g in raws:
  for n,q in I[g].items():need(read(q)==raws[g][n],"complete110 final readback")
 out=dict(schema="r47.complex32.physical64.original-ssa-cfg-report.v1",status="PASS_C32_PHYSICAL110_ORIGINAL64_14_SSA2047_UNIQUE_DECLARATIONS_AND_ALL_CFGS_STRUCTURE_ONLY",component_index=Q["component_index"],component_report=Q["component_report"],parent_index=Q["parent_index"],counts={k:summary[k]for k in("functions","blocks","instructions")},unit_function_instances=4489,all64_units=64,original14limits=B.LIMITS,maximum_ssa_slot=ssa["maximum_highest_slot"],whole110_inverse_checked=True,existing_aggregate_ABIs_unchanged=True,guard_inputs=Q["guards"],full_proof=proof,negative_controls=dict(declaration=negative_decl,cfg=negative_cfg),call_metric=dict(definition="Call occurrences targeting an imported declaration, summed across all64 units including support",parent=original_external_calls,candidate=external_calls,original_component_index_value=I["external_calls"],original_component_index_not_modified=True),inputs=inputs,elapsed_seconds=time.monotonic()-start,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=180,cgroup_claimed=False),full_SOURCE_gate_executed=False,semantic_models_executed=False,client_methods_executed=False,compiler_executed=False,native_executed=False)
 report=put("REPORT.json",enc(out));handoff=put("HANDOFF.json",enc(dict(schema="r47.complex32.physical64.original-ssa-cfg-handoff.v1",status=out["status"],report=report,source_index=Q["component_index"],assembly=str(SROOT.parents[3]),full_proof=proof,full_SOURCE_admission=None,compiler=None,native=None)))
 print(json.dumps(dict(status=out["status"],elapsed_seconds=out["elapsed_seconds"],report=report,handoff=handoff,maximum_ssa_slot=out["maximum_ssa_slot"]),sort_keys=True),flush=True)
except BaseException as e:
 failure=put("FAILURE.json",enc(dict(phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=inputs,elapsed_seconds=time.monotonic()-start,source_gate=False,compiler=False,native=False)))
 print(json.dumps(dict(status="FAIL_C32_STRUCTURE_ONLY",phase=phase,failure=failure),sort_keys=True),flush=True);raise
