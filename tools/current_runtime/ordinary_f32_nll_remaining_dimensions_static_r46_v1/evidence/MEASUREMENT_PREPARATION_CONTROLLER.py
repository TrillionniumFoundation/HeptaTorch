import ast,copy,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
q=json.loads(sys.stdin.buffer.read());O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def audit(event,args):
 if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.posix_spawn"):raise AssertionError(("preparation only",event))
 if event=="open":
  p,m,f=args;writing=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),(event,p)
 if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O),(event,args[0])
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F}and pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;return e
def outj(rel,x):return put(rel,enc(x))
def module(raw,path):
 tr=ast.parse(raw.decode())
 assert all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))for n in tr.body)
 for n in tr.body:
  if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
 m=types.ModuleType("finite_static_module");m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def whole_difference(a,b):
 edits=[]
 def walk(x,y,k):
  if type(x)is type(y)and isinstance(x,dict)and x.keys()==y.keys():
   for z in x:walk(x[z],y[z],k+[z])
  elif type(x)is type(y)and isinstance(x,list)and len(x)==len(y):
   for i,(u,v)in enumerate(zip(x,y)):walk(u,v,k+[i])
  elif x!=y:edits.append(dict(key_path=k,whole_before=x,whole_after=y))
 walk(a,b,[])
 def apply(base,forward):
  v=copy.deepcopy(base)
  for e in edits:
   old,new=(e["whole_before"],e["whole_after"])if forward else(e["whole_after"],e["whole_before"])
   if not e["key_path"]:assert v==old;v=copy.deepcopy(new);continue
   z=v
   for k in e["key_path"][:-1]:z=z[k]
   k=e["key_path"][-1];assert z[k]==old;z[k]=copy.deepcopy(new)
  return v
 assert apply(a,True)==b and apply(b,False)==a
 return edits
def preserve_preparation_failure(cp,qp):
 f=q["prior_preparation_failure"];oldc=read(f["controller"]);oldqr=read(f["request"]);oldm=read(f["measurement_controller"]);bad=read(f["failure"])
 s=f["status"];r=f["read"];assert s["exit_code"]==1 and s["job_id"]==f["job_id"]and s["launch_nonce"]==f["nonce"]
 assert all(s[k]for k in("output_complete","output_durable","terminal_publication_confirmed"))and not s["timed_out"]and not s["cancelled"]
 records={};raws={}
 for name in("exit.json","exit.witness.json","request.json","stderr.log","stdin.bin","stdout.log"):
  path=Path(f["directory"])/name;raw=path.read_bytes();raw=read(dict(path=str(path),**pin(raw)));raws[name]=raw
  records[name]=put("preserved-first-preparation/"+name,raw)
 assert raws["stdout.log"]==bytes.fromhex(r["stdout"]["bytes_hex"])and raws["stderr.log"]==bytes.fromhex(r["stderr"]["bytes_hex"])
 assert len(raws["stdout.log"])==0 and len(raws["stderr.log"])==1237 and r["stdout"]["eof"]and r["stderr"]["eof"]
 ex=json.loads(raws["exit.json"]);wit=json.loads(raws["exit.witness.json"])
 assert ex["exit_code"]==1 and ex["job_id"]==wit["job_id"]==f["job_id"]and ex["launch_nonce"]==wit["launch_nonce"]==f["nonce"]
 assert wit["exit_sha256"]==pin(raws["exit.json"])["sha256"]
 original_input=json.loads(raws["stdin.bin"])
 assert original_input["program"].encode()==oldc and original_input["measurement_code"].encode()==oldm
 assert {k:v for k,v in original_input.items()if k not in("program","measurement_code")}==json.loads(oldqr)
 newc=q["program"].encode();newm=q["measurement_code"].encode();edits=q["preparation_repair_edits"]
 t=oldc
 for e in edits:
  a=e["before"].encode();b=e["after"].encode();assert t.count(a)==1;t=t.replace(a,b,1)
 assert t==newc
 for e in reversed(edits):
  a=e["after"].encode();b=e["before"].encode();assert t.count(a)==1;t=t.replace(a,b,1)
 assert t==oldc
 me=q["measurement_schema_repair"];assert oldm.count(me["before"].encode())==newm.count(me["after"].encode())==1
 assert oldm.replace(me["before"].encode(),me["after"].encode(),1)==newm and newm.replace(me["after"].encode(),me["before"].encode(),1)==oldm
 failure=json.loads(bad);assert failure["error"]=="TypeError('Object of type set is not JSON serializable')"
 return outj("PRESERVED_PREPARATION_FAILURE_AND_COMPLETE_REPAIR.json",dict(
  reason="Only parser call-set serialization to a sorted, set-reversible list; candidate HIA, complete effects, original utilities and all limits unchanged.",
  job_id=f["job_id"],nonce=f["nonce"],status=s,read=r,all_six_original_records=records,
  original_failure=put("preserved-first-preparation/FAILURE.json",bad),
  controller=dict(original=f["controller"],current=cp,whole_original=oldc.decode(),whole_current=newc.decode(),edits=edits),
  request=dict(original=f["request"],current=qp,whole_original=oldqr.decode(),whole_current=read(qp).decode(),edits=whole_difference(json.loads(oldqr),json.loads(read(qp)))),
  measurement_controller=dict(original=f["measurement_controller"],whole_original=oldm.decode(),whole_current=newm.decode(),edit=me),
  no_compiler_started=True,original_proposal_unchanged=q["proof_report"]))

def main():
 cp=put("CONTROLLER.py",q["program"].encode());qp=outj("REQUEST.json",{k:v for k,v in q.items()if k not in("program","measurement_code")})
 prior_failure=preserve_preparation_failure(cp,qp)
 oldc=read(q["templates"]["controller"]);oldqr=read(q["templates"]["request"]);oldkr=read(q["templates"]["contract"]);oldlr=read(q["templates"]["launch"])
 oldq=json.loads(oldqr);oldk=json.loads(oldkr);oldl=json.loads(oldlr)
 assert oldl["stdin"].encode()==oldqr and oldq["controller"]==q["templates"]["controller"]and oldq["source_contract"]==q["templates"]["contract"]
 nc=q["measurement_code"].encode();compile(nc,"candidate-measurement-controller","exec")
 forward=oldc;edits=[]
 for e in q["measurement_edits"]:
  before=e["before"].encode();after=e["after"].encode();assert forward.count(before)==1
  at=forward.index(before);forward=forward[:at]+after+forward[at+len(before):]
  edits.append(dict(old_offset=at,whole_before=e["before"],whole_after=e["after"]))
 assert forward==nc
 reverse=nc
 for e in reversed(edits):
  a=e["whole_after"].encode();b=e["whole_before"].encode();at=e["old_offset"];assert reverse[at:at+len(a)]==a
  reverse=reverse[:at]+b+reverse[at+len(a):]
 assert reverse==oldc and len(edits)==9
 oldtree=ast.parse(oldc.decode());newtree=ast.parse(nc.decode())
 oldfunc={n.name:ast.get_source_segment(oldc.decode(),n)for n in oldtree.body if isinstance(n,ast.FunctionDef)}
 newfunc={n.name:ast.get_source_segment(nc.decode(),n)for n in newtree.body if isinstance(n,ast.FunctionDef)}
 assert oldfunc==newfunc and len(oldfunc)==11 and {"run","audit","elf_section_symbols","read","finish_watch"}<=set(oldfunc)
 mcp=put("MEASUREMENT_CONTROLLER.py",nc)
 pr=read(q["proof_report"]);proof=json.loads(pr);assert proof["status"]=="PASS_FINITE_TWO_NLL_THREE_EXISTING_DIMENSION_SITES"
 assert proof["instruction_delta"]==-30 and proof["source_byte_delta"]==-1168 and proof["external_call_site_delta"]==-3
 owner=json.loads(read(proof["full_owner_inverse"]));scope=json.loads(read(proof["scope"]));fninv=json.loads(read(proof["full_function_inverse"]));effectsraw=read(proof["full_effects"])
 targets=["classnll3410_forward_none","classweight3471_forward_reduced"];helper="capacity_f32_nll_dimensions_r46_v1"
 assert proof["changed_whole_functions"]==targets and proof["owner"]=="scan3920v1_19"
 bodies={side:read(proof["unit_"+side])for side in("before","after")}
 B=read(oldq["builder"]);M=types.ModuleType("original_builder_parser");M.__file__=oldq["builder"]["path"];exec(compile(B,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==oldq["limits"]==owner["all14_limits"]==oldk["limits"]and M.LIMITS["parameters"]==16
 assert M.COMPILER==oldq["compiler"]["sha256"];read(oldq["compiler"])
 parsed={side:M.parse_source(raw,unit=True)for side,raw in bodies.items()};a,b=parsed["before"],parsed["after"]
 assert a["signatures"]==b["signatures"]and list(a["signatures"])==list(b["signatures"])
 assert a["imports"]==b["imports"]and list(a["imports"])==list(b["imports"])and a["exports"]==b["exports"]
 assert set(a["definitions"])==set(b["definitions"])and {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}==set(targets)
 assert all(b["calls"].get(n,[])==v for n,v in a["calls"].items()if n not in targets)
 existing=read(proof["existing_helper"]);assert a["definitions"][helper]==b["definitions"][helper]==existing
 I=module(read(proof["typed_parser"]),proof["typed_parser"]["path"]);T=module(read(proof["transform"]),proof["transform"]["path"]);V=module(read(proof["verifier"]),proof["verifier"]["path"])
 effects={};forward=bodies["before"]
 for name in targets:
  before=read(proof["before"][name]);after=read(proof["after"][name])
  assert a["definitions"][name]==before and b["definitions"][name]==after
  transformed,delta=T.transform(I,name,before.decode())
  assert transformed.encode()==after and delta==fninv[name]
  effects[name]=V.verify(I,name,before.decode(),after.decode(),existing.decode(),a["signatures"])
  assert set(b["calls"][name])-set(a["calls"][name])=={helper}
  assert forward.count(before)==1;forward=forward.replace(before,after,1)
 assert enc(effects)==effectsraw and forward==bodies["after"]
 reverse=bodies["after"]
 for name in reversed(targets):
  after=b["definitions"][name];before=a["definitions"][name];assert reverse.count(after)==1;reverse=reverse.replace(after,before,1)
 assert reverse==bodies["before"]and owner["whole_before"].encode()==bodies["before"]and owner["whole_after"].encode()==bodies["after"]
 scb={n:read(e).decode()for n,e in proof["complete_scope_functions"].items()}
 expectedsc=V.scope(I,scb,scope["complete_all_actual_callers"],scope["accepted_original_guard_receipt"])
 for k,v in expectedsc.items():assert json.loads(enc(v))==scope[k],k
 read(proof["accepted_guard"]);read(proof["prior_failure"])
 calls={side:sum(n.decode()in parsed[side]["imports"]for n in re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',raw))for side,raw in bodies.items()}
 assert calls["after"]-calls["before"]==-3
 counts={side:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[side]))for side,p in parsed.items()}
 assert counts["before"]==dict(functions=113,signatures=225,blocks=1029,instructions=4820,source_bytes=419478)
 assert counts["after"]==dict(functions=113,signatures=225,blocks=1029,instructions=4790,source_bytes=418310)
 ex={side:re.findall(rb'^exports\([^\n]*\)\n',raw,re.M)for side,raw in bodies.items()}
 assert len(ex["before"])==len(ex["after"])==1 and ex["before"]==ex["after"]
 slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
 contract=dict(status="FIXED_TWO_NLL_EXISTING_DIMENSION_HELPER_OWNER19_MEASUREMENT_CONTRACT",owner="scan3920v1_19",targets=targets,helper=helper,existing_helper=proof["existing_helper"],
  before=dict(whole=pin(bodies["before"]),counts=counts["before"],target_calls={n:sorted(a["calls"][n])for n in targets}),
  after=dict(whole=pin(bodies["after"]),counts=counts["after"],target_calls={n:sorted(b["calls"][n])for n in targets}),
  exports_before=ex["before"][0].decode(),exports_after=ex["after"][0].decode(),external_call_sites=calls,
  unchanged_external_import_slots=slots,limits=M.LIMITS,proof_report=q["proof_report"],scope=proof["scope"],
  complete_effect=proof["full_effects"],whole_delta=proof["full_owner_inverse"],full_functions_delta=proof["full_function_inverse"],
  all_old_signature_ordinals_unchanged=True,old_ABIs_imports_DAG_unchanged=True,no_new_helper=True,no_actual_source_or_cold=True)
 assert all(set(contract[side]["target_calls"][n])==parsed[side]["calls"][n]for side in("before","after")for n in targets)
 kp=outj("SOURCE_CONTRACT.json",contract)
 nq=copy.deepcopy(oldq);nq.update(controller=mcp,source_contract=kp,proof_report=q["proof_report"],output=q["measurement_output"])
 for e in nq["requests"]:
  side=e["label"];e.update(argv=[str(Path(q["measurement_output"])/"toolchain"/"stack-module-compiler")],cwd=q["measurement_output"],stdin=proof["unit_"+side])
 assert nq["compiler"]==oldq["compiler"]and nq["builder"]==oldq["builder"]and nq["limits"]==oldq["limits"]
 assert [e["label"]for e in nq["requests"]]==["before","after"]and all(e["timeout_seconds"]==120 and e["env"]=={"PATH":""}for e in nq["requests"])
 nqr=enc(nq);nqp=put("MEASUREMENT_REQUEST.json",nqr)
 launch=copy.deepcopy(oldl);launch.update(args=["-I","-B","-S",mcp["path"]],stdin=nqr.decode(),idempotency_key=q["measurement_idempotency_key"])
 assert launch["host"]=="HST01"and launch["executable"]=="/usr/bin/python3"and launch["cwd"]=="/PUBHOME/HeptaTorch-work"
 assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296
 assert not Path(q["measurement_output"]).exists()
 lp=outj("PREPARED_MEASUREMENT_LAUNCH.json",launch)
 inv=outj("COMPLETE_CONTROLLER_REQUEST_CONTRACT_LAUNCH_INVERSES.json",dict(
  controller=dict(original=q["templates"]["controller"],current=mcp,whole_original=oldc.decode(),whole_current=nc.decode(),edits=edits),
  request=dict(original=q["templates"]["request"],current=nqp,whole_original=oldqr.decode(),whole_current=nqr.decode(),edits=whole_difference(oldq,nq)),
  contract=dict(original=q["templates"]["contract"],current=kp,whole_original=oldkr.decode(),whole_current=enc(contract).decode(),edits=whole_difference(oldk,contract)),
  launch=dict(original=q["templates"]["launch"],current=lp,whole_original=oldlr.decode(),whole_current=enc(launch).decode(),edits=whole_difference(oldl,launch)),
  unchanged_whole_functions={n:dict(**pin(text.encode()),whole_original=text,whole_current=newfunc[n])for n,text in oldfunc.items()},
  original_run_audit_FIFO_ELF_and_all14_limits_unchanged=True,whole_forward_and_reverse=True))
 for p,e in list(watch.items()):read(dict(path=p,bytes=e["bytes"],sha256=e["sha256"]))
 ip=outj("ALL_INPUTS.json",watch)
 rp=outj("REPORT.json",dict(status="PREPARED_ONLY_TWO_OWNER19_NLL_DIMENSION_OBJECTS",controller=cp,request=qp,
  measurement_controller=mcp,measurement_request=nqp,prepared_launch=lp,source_contract=kp,complete_inverses=inv,
  proof_report=q["proof_report"],prior_preparation_failure=prior_failure,all_inputs=ip,controller_literal_edits=len(edits),original_utility_function_count=len(oldfunc),
  unchanged_utilities=list(oldfunc),unit_before=proof["unit_before"],unit_after=proof["unit_after"],
  all_arbitrary_u64_full_effect_bytes_reproduced=proof["full_effects"],caller_scope_replayed=proof["scope"],
  counts=counts,external_relocations_expected=calls,compiler=oldq["compiler"],builder=oldq["builder"],limits=M.LIMITS,
  resources=dict(outer_timeout_seconds=330,outer_memory_max_bytes=4294967296,per_compiler_timeout_seconds=120,compiler_processes=2),
  actual_measurement_output_absent=True,no_compiler_source_cold_link_native_Torch_execution=True,
  no_image_gain_or_behavior_claim=True,original4402_running_outputs_untouched=True))
 hp=outj("HANDOFF.json",dict(status="PREPARED_ONLY_TWO_OWNER19_NLL_DIMENSION_OBJECTS",report=rp,controller=cp,request=qp,
  measurement_controller=mcp,measurement_request=nqp,prepared_launch=lp,source_contract=kp,complete_inverses=inv,
  proof_report=q["proof_report"],original_templates=q["templates"],unit_before=proof["unit_before"],unit_after=proof["unit_after"],
  compiler=oldq["compiler"],all_inputs=ip,prior_preparation_failure=prior_failure,no_execution=True,common_deficit_bytes_still=86016))
 print(json.dumps(dict(status="PREPARED_ONLY_TWO_OWNER19_NLL_DIMENSION_OBJECTS",handoff=hp,report=rp,controller=cp,request=qp,
  measurement_controller=mcp,measurement_request=nqp,prepared_launch=lp,source_contract=kp,complete_inverses=inv,
  external_relocations_expected=calls,counts=counts,no_compiler_execution=True),sort_keys=True),flush=True)
try:main()
except BaseException as e:
 outj("FAILURE.json",dict(error=repr(e),traceback=traceback.format_exc(),all_inputs=watch));raise
