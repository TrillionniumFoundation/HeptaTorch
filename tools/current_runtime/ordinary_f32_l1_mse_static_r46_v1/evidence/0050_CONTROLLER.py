import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import io,re,itertools,contextlib
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
oid=(O.stat().st_dev,O.stat().st_ino)
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static independent review only",event))
 if event=="open":
  path,mode,flags=args;writeflag=bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(mode,str)and any(c in mode for c in"wax+")
  if writeflag:assert isinstance(path,(str,bytes,os.PathLike))and Path(os.fsdecode(path)).absolute().is_relative_to(O)and Path(os.fsdecode(path)).absolute()!=O
 elif event=="os.mkdir":
  p=Path(os.fsdecode(args[0])).absolute()
  if p==O:assert p.is_dir()and(p.stat().st_dev,p.stat().st_ino)==oid
  else:assert p.is_relative_to(O)
 elif event in("os.remove","os.unlink","os.rmdir","os.rename","os.link","os.symlink","os.chmod","os.chown","os.truncate"):raise AssertionError(("frozen mutation forbidden",event))
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
H=j(q["handoff"]);R=j(H["original_proof_report"]);D=j(H["full_delta"]);DP=j(H["complete_double_parent_inverse"]);scope=j(H["complete_scope"]);CQ=j(H["request"]);C=read(H["controller"]["path"],H["controller"]).decode();A=j(H["authorities"])
assert H["status"]=="PASS_SEALED_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_SHARING"
assert R["status"]==D["status"]=="PASS_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_SHARING"
assert (R["functions"],R["units"],R["external_calls"])==(4395,64,24184)
assert D["no_candidate_source_tree_written"]and D["new_machine_image"]is None and D["current_common_prior_deficit_bytes"]==86016
assert R["controller"]==q["controller"]and H["original_proof_report"]==q["report"]
assert CQ["transform"].encode()==read(H["transform"]["path"],H["transform"])and CQ["verifier"].encode()==read(H["independent_verifier"]["path"],H["independent_verifier"])
outputs=j(H["all_static_outputs"]);assert set(outputs)=={"proof_v1","proof_v2"}
for label,rows in outputs.items():
 for rel,e in rows.items():assert e["path"]==str(Path(H["controller"]["path"]).parent.parent/label.replace("_","-")/rel);read(e["path"],e)
assert len(outputs["proof_v2"])==23 and len(outputs["proof_v1"])==9
history=j(H["failed_review_history"]);assert history["complete"]==j(history["failure"])and history["complete"]["error"]=="invalid HIA source header"
repair=j(H["reviewer_whole_inverse"]);rq=j(H["request_whole_inverse"]);x=repair["whole_before"]
for e in repair["edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
assert x==repair["whole_after"]==C
for e in reversed(repair["edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
assert x==repair["whole_before"]==read(outputs["proof_v1"]["CONTROLLER.py"]["path"],outputs["proof_v1"]["CONTROLLER.py"]).decode()
assert rq["after"]==CQ
rqback={k:v for k,v in CQ.items()if k!="reviewer_repair"};rqback["output"]=rq["before"]["output"];assert rqback==rq["before"]==j(outputs["proof_v1"]["REQUEST.json"])
for name in("TRANSFORM.py","INDEPENDENT_VERIFIER.py"):
 assert read(outputs["proof_v1"][name]["path"],outputs["proof_v1"][name])==read(outputs["proof_v2"][name]["path"],outputs["proof_v2"][name])
rawjobs={};auth={}
for label,live in q["live"].items():
 s=live["status"];pages=live["pages"];job=s["job_id"];nonce=s["launch_nonce"]
 expected=A[label]if label in A else dict(job_id=q["seal_job"],nonce=q["seal_nonce"],exit_code=0)
 assert (job,nonce,s["exit_code"])==(expected["job_id"],expected["nonce"],expected["exit_code"])
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 launch=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);w=json.loads(raw["exit.witness.json"])
 assert launch["job_id"]==ex["job_id"]==w["job_id"]==job and launch["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"]==nonce
 assert ex["exit_code"]==s["exit_code"]and w["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 if label in A:
  for n,e in A[label]["runtime_files"].items():assert raw[n]==read(e["path"],e)
 pos={"stdout":0,"stderr":0};logs={"stdout":b"","stderr":b""}
 for page in pages:
  assert page["job_id"]==job
  for name in logs:
   t=page[name];b=bytes.fromhex(t["bytes_hex"]);assert b==t["text"].encode()and t["offset"]==pos[name]and t["next_offset"]==pos[name]+len(b)
   logs[name]+=b;pos[name]=t["next_offset"]
 for name,b in logs.items():
  assert pages[-1][name]["eof"]and b==raw[name+".log"]and len(b)==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
  assert not s["log_truncated"][name]and s["log_synced"][name]and s["log_errors"][name]is None
 assert launch["args"][3]=="-c";code=launch["args"][4].encode();lq=json.loads(raw["stdin.bin"]);assert lq["program"].encode()==code
 if label=="proof_v2":assert code==C.encode()and {k:v for k,v in lq.items()if k!="program"}==CQ and json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==q["report"]
 if label=="proof_v1":assert code==repair["whole_before"].encode()and {k:v for k,v in lq.items()if k!="program"}==rq["before"]and b"invalid HIA source header"in raw["stderr.log"]
 if label=="seal":assert code==read(H["seal_controller"]["path"],H["seal_controller"])and json.loads(raw["stdout.log"])["handoff"]==q["handoff"]
 copies={n:put(O/"original-authorities"/label/n,b)for n,b in raw.items()}
 auth[label]=dict(job_id=job,launch_nonce=nonce,exit_code=s["exit_code"],status=put(O/"original-authorities"/label/"STATUS.json",enc(s)),pages=put(O/"original-authorities"/label/"PAGES.json",enc(pages)),complete_durable_files=copies,full_terminal=True)
 rawjobs[label]=raw
assert len(auth)==4 and sum(a["exit_code"]==1 for a in auth.values())==1
ap=put(O/"ORIGINAL_FOUR_AUTHORITIES.json",enc(auth));fp=put(O/"ORIGINAL_FAILURE_AND_READ_TIMEOUTS.json",enc(dict(original_parser_failure=history,independent_read_tool_timeouts=q["read_timeouts"],no_job_restarted=True)))
# Replay the complete original controller, changing only its two output IO operations.
oldput=C[C.index("def put(p,b):"):C.index("def finish_watch():")]
newput='def put(p,b):\n assert read(p)==b,("read-only original output",str(p))\n replay_outputs[str(p)]=pin(b)\n return dict(path=str(p),**pin(b))\n'
oldmkdir='O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);'
newmkdir='O=Path(q["output"]);assert O.is_dir();'
edits=[dict(before=oldput,after=newput),dict(before=oldmkdir,after=newmkdir)];adapt=C
for e in edits:assert adapt.count(e["before"])==1;adapt=adapt.replace(e["before"],e["after"],1)
rev=adapt
for e in reversed(edits):assert rev.count(e["after"])==1;rev=rev.replace(e["after"],e["before"],1)
assert rev==C
adapter=put(O/"READ_ONLY_FULL_CONTROLLER_ADAPTER_INVERSE.json",enc(dict(original=H["controller"],whole_before=C,whole_after=adapt,edits=edits,whole_inverse_exact=True)))
ns={"__name__":"independent_static_l1_mse_readback","replay_outputs":{}}
saved_stdin=sys.stdin;so=io.StringIO();se=io.StringIO();begin=time.monotonic()
try:
 sys.stdin=io.StringIO(enc(dict(CQ,program=C)).decode())
 with contextlib.redirect_stdout(so),contextlib.redirect_stderr(se):exec(compile(adapt,"<whole-original-static-replay>","exec"),ns)
finally:sys.stdin=saved_stdin
duration=time.monotonic()-begin
assert so.getvalue().encode()==rawjobs["proof_v2"]["stdout.log"]and se.getvalue().encode()==rawjobs["proof_v2"]["stderr.log"]
assert ns["replay_outputs"]=={e["path"]:{k:e[k]for k in("bytes","sha256")}for e in outputs["proof_v2"].values()}
for p,e in ns["watch"].items():read(p,e);assert watch[p]==e
replay=put(O/"ORIGINAL_COMPLETE_REPLAY.json",enc(dict(verified_original_outputs=ns["replay_outputs"],exact_stdout=pin(so.getvalue().encode()),exact_stderr=pin(se.getvalue().encode()),adapter=adapter,elapsed_seconds=duration,all_original_proof_logic_replayed=True,no_frozen_writes=True)))
print(json.dumps(dict(progress="whole_original_controller_replayed",outputs=len(ns["replay_outputs"]),stdout_bytes=len(so.getvalue().encode())),sort_keys=True),flush=True)

# Independently reconstruct both complete source parents and the proposed tree.
RR="tools/current_runtime/source/runtime.hepta";PRE="tools/current_runtime/source/";MR=PRE+"manifest.json";BR="tools/current_runtime/build.py"
VP=j(CQ["v8_plan"]);CS=j(H["actual_common4392"])
common={r:read(Path(CS["candidate"])/r,e)for r,e in CS["after"].items()}
clients={r:read(Path(CS["client14"])/r,e)for r,e in CS["client_after"].items()}
assert len(common)==82 and len(clients)==14 and pin(common[BR])==CQ["builder"]
M=types.ModuleType("independent_fixed_HIA_syntax");M.__file__=str(Path(CS["candidate"])/BR)
exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
assert M.LIMITS==CQ["limits"]==R["all_original_14_limits"]==CS["limits"]and len(M.LIMITS)==14
def independent_tree(files):
 assert len(files)==82
 mf=json.loads(files[MR]);rp=M.parse_source(files[RR]);units={};owner={};providers={};imports={}
 assert pin(files[RR])["sha256"]==mf["runtime"]["sha256"]
 assert all(rp[k]==mf["runtime"][k]for k in("functions","blocks","instructions"))
 assert len(mf["units"])==64 and mf["units"][0]["name"]=="rng03"and mf["units"][-1]["name"]=="owners"
 for entry in mf["units"]:
  name=entry["name"];assert name not in units
  rel=PRE+entry["path"];raw=files[rel];assert pin(raw)["sha256"]==entry["sha256"]
  up=M.parse_source(raw,unit=True);units[name]=dict(entry=entry,rel=rel,raw=raw,parsed=up)
  if name in M.SUPPORT:assert pin(raw)["sha256"]==M.SUPPORT[name]
  else:
   assert set(up["exports"])==set(up["definitions"])
   for fn,b in up["definitions"].items():assert fn not in owner and rp["definitions"][fn]==b;owner[fn]=name
  for fn in up["exports"]:assert fn not in providers;providers[fn]=(name,up["signatures"][fn])
  imports[name]=up["imports"]
 assert set(owner)==set(rp["definitions"])
 edges={}
 for name,u in units.items():
  dep=set()
  for fn,sig in imports[name].items():
   assert fn in providers;provider,actual=providers[fn];assert provider!=name and sig==actual;dep.add(provider)
  edges[name]=dep
 seen=set();visiting=set()
 def visit(name):
  assert name not in visiting,("module cycle",name)
  if name in seen:return
  visiting.add(name)
  for dep in sorted(edges[name]):visit(dep)
  visiting.remove(name);seen.add(name)
 for name in units:visit(name)
 external=sum(t.decode()in u["parsed"]["imports"]for u in units.values()for b in u["parsed"]["definitions"].values()for t in M.CALL.findall(b))
 return dict(runtime=rp,units=units,owners=owner,edges={n:sorted(v)for n,v in edges.items()},external_calls=external)

def pins(files):return {r:pin(b)for r,b in files.items()}
def swap_once(raw,old,new):
 assert old and raw.count(old)==1
 at=raw.index(old);return raw[:at]+new+raw[at+len(old):]
v8,vc,vd=ns["mapped_forward"](M,common,clients,VP["additional_six_parent_full_inverse_records"]["actual_common4392"],RR,PRE)
assert vc==clients and pins(v8)==VP["final82"]and pins(vc)==VP["clients14"]
base=independent_tree(v8);assert base["runtime"]["functions"]==4394 and base["external_calls"]==24193 and vd==base["runtime"]["definitions"]
stage=D["stage"];assert pins(v8)==stage["source82_before"]and v8[MR]==stage["before_manifest"].encode()
names=("l1loss3595_binary","mse3608_raw_binary");helper_name="capacity_f32_l1_mse_binary_body_r46_v1";owner="scan3920v1_05"
assert set(stage["changed_functions"])==set(names)and set(stage["added_functions"])=={helper_name}and stage["changed_units"]==[owner]
before={n:read(e["path"],e).decode()for n,e in H["whole_functions"]["before"].items()}
after={n:read(e["path"],e).decode()for n,e in H["whole_functions"]["after"].items()}
helper=read(H["whole_functions"]["new"][helper_name]["path"],H["whole_functions"]["new"][helper_name]).decode()
now=dict(v8);unitrel=base["units"][owner]["rel"]
for n in names:
 row=stage["changed_functions"][n]
 assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["owner"]==base["owners"][n]==owner
 assert row["before"]==pin(before[n].encode())and row["after"]==pin(after[n].encode())
 assert base["runtime"]["definitions"][n]==before[n].encode()and row["typed_ABI"]==repr(base["runtime"]["signatures"][n])
 assert stage["unit_paths"][n]==unitrel
 for p in(RR,unitrel):now[p]=swap_once(now[p],before[n].encode(),after[n].encode())
newrow=stage["added_functions"][helper_name]
assert newrow["owner"]==owner and newrow["whole"]==helper and newrow["pin"]==pin(helper.encode())and helper_name not in base["runtime"]["definitions"]
assert stage["unit_paths"][helper_name]==unitrel
for p in(RR,unitrel):now[p]+=helper.encode()
eb="exports("+",".join(base["units"][owner]["parsed"]["exports"])+")";ea=eb[:-1]+","+helper_name+")"
assert stage["exports"]=={owner:dict(before=eb,after=ea)};now[unitrel]=swap_once(now[unitrel],eb.encode(),ea.encode())
mf=json.loads(v8[MR]);mf.pop("expected_native_sha256",None);np=M.parse_source(now[RR])
mf["runtime"].update({k:np[k]for k in("functions","blocks","instructions")});mf["runtime"]["sha256"]=pin(now[RR])["sha256"]
for e in mf["units"]:
 if e["name"]==owner:e["sha256"]=pin(now[PRE+e["path"]])["sha256"];e.pop("expected_object_sha256",None)
now[MR]=enc(mf);assert now[MR]==stage["after_manifest"].encode()and pins(now)==stage["source82_after"]==D["final82"]
final=independent_tree(now)
assert final["runtime"]["functions"]==4395 and final["external_calls"]==24184 and final["edges"]==base["edges"]
assert final["owners"]==dict(base["owners"],**{helper_name:owner})
assert {n for n,b in base["runtime"]["definitions"].items()if final["runtime"]["definitions"][n]!=b}==set(names)
assert set(final["runtime"]["definitions"])==set(base["runtime"]["definitions"])|{helper_name}
for n,sig in base["runtime"]["signatures"].items():assert sig==final["runtime"]["signatures"][n]
unchanged_units=[];caps={}
for n,u in base["units"].items():
 z=final["units"][n];up=u["parsed"];zp=z["parsed"]
 assert zp["imports"]==up["imports"]and zp["exports"]==up["exports"]+([helper_name]if n==owner else[])
 assert all(zp["signatures"][fn]==sig for fn,sig in up["signatures"].items())
 assert set(zp["signatures"])==set(up["signatures"])|({helper_name}if n==owner else set())
 if n!=owner:assert z["raw"]==u["raw"];unchanged_units.append(n)
 assert len(z["raw"])<=M.LIMITS["source_bytes"]and len(zp["signatures"])<=M.LIMITS["functions"]
 assert zp["blocks"]<=M.LIMITS["blocks"]and zp["instructions"]<=M.LIMITS["instructions"]
 for fn,b in zp["definitions"].items():
  assert b.count(b"\nblock ")<=M.LIMITS["blocks_per_function"]
  sig=zp["signatures"][fn];assert len(sig[0])<=M.LIMITS["parameters"]and len(sig[1])<=M.LIMITS["results"]
 caps[n]=dict(functions=zp["functions"],signatures=len(zp["signatures"]),blocks=zp["blocks"],instructions=zp["instructions"],source_bytes=len(z["raw"]),whole=pin(z["raw"]))
assert caps==D["unit_capacities"]==stage["unit_capacities"]and caps[owner]==R["owner_after"]and len(unchanged_units)==63
assert pins(clients)==D["client14"]==stage["client14"]
rev=dict(now)
for p in(RR,unitrel):assert rev[p].endswith(helper.encode());rev[p]=rev[p][:-len(helper.encode())]
rev[unitrel]=swap_once(rev[unitrel],ea.encode(),eb.encode())
for n in reversed(names):
 for p in(RR,unitrel):rev[p]=swap_once(rev[p],after[n].encode(),before[n].encode())
rev[MR]=v8[MR];assert rev==v8
parents={}
for label,basis in(("V8",v8),("actual_common4392",common)):
 record=DP[label]
 rb,rc,rd=ns["mapped_inverse"](M,now,clients,record,RR,PRE)
 assert rb==basis and rc==clients and rd==M.parse_source(basis[RR])["definitions"]
 fb,fc,fd=ns["mapped_forward"](M,basis,clients,record,RR,PRE)
 assert fb==now and fc==clients and fd==final["runtime"]["definitions"]
 assert record["source82"]==pins(basis)and record["client14"]==pins(clients)and not record["client_deltas"]
 bt=independent_tree(basis)
 for n,sig in bt["runtime"]["signatures"].items():assert final["runtime"]["signatures"][n]==sig and final["owners"][n]==bt["owners"][n]
 parents[label]=dict(source=record["source"],functions=bt["runtime"]["functions"],external_calls=bt["external_calls"],source82=pins(basis),clients14=pins(clients),all82_and14_forward_reverse_exact=True,old_ABI_owners_preserved=True)
assert DP["inherited_V8_full_plan"]==CQ["v8_plan"]and DP["prior_22_parent_records_preserved_as_original_evidence_not_reexecuted"]
whole=put(O/"INDEPENDENT_COMPLETE_TREES_AND_DOUBLE_INVERSE.json",enc(dict(parents=parents,after82=pins(now),client14=pins(clients),complete_stage=stage,all_owner_ABI_imports_DAG_verified=True,module_DAG=final["edges"],unit_capacities=caps,unchanged_units=unchanged_units,limits=M.LIMITS,no_candidate_written=True)))
print(json.dumps(dict(progress="independent_whole_tree_inverse_complete",functions=4395,units=64,external_calls=24184,complete_parent_inverses=2),sort_keys=True),flush=True)

# Independent relational proof. Reuse only the frozen grammar parser, not its
# expression interpreter, transforms, or either creator verifier.
syntax_raw=read(CQ["original_typed_parser"]["path"],CQ["original_typed_parser"]).decode()
grammar_names={"pnames","arguments","one_instruction","one_term","parse_whole"}
grammar_ast=ast.parse(syntax_raw);grammar_defs=[n for n in grammar_ast.body if isinstance(n,ast.FunctionDef)and n.name in grammar_names]
assert {n.name for n in grammar_defs}==grammar_names
grammar_code="\n".join(ast.get_source_segment(syntax_raw,n)for n in grammar_defs)+"\n"
syntax={"re":re,"json":json,"copy":copy};exec(compile(grammar_code,"<grammar-only-frozen-parser>","exec"),syntax)
parse=syntax["parse_whole"]
parsed_before={n:parse(before[n])for n in names};parsed_after={n:parse(after[n])for n in names};hp=parse(helper)
cutpoints=("b4","b5","b6","b8","b10","b11","b12","b13","b3")
carry={"b4","b6","b8","b10","b11","b12","b13"}
assert hp["order"]==list(cutpoints)+["scalar_l1","scalar_mse","record_l1","result_mse"]
assert hp["name"]==helper_name and hp["entry"]=="b4"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
PUREOPS={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"}
def typecheck(parsed):
 for block in parsed["blocks"].values():
  env=dict(block["params"])
  for op in block["ops"]:
   types_in=[env[a]for a in op["args"]];ty=op["type"];kind=op["op"]
   if kind=="call":
    sig=final["runtime"]["signatures"][op["attrs"]["function"]]
    assert tuple(t.encode()for t in types_in)==sig[0]and(ty.encode(),)==sig[1]
   elif kind=="const":assert not types_in and set(op["attrs"])=={"value"}
   elif kind.startswith("compare."):assert kind in PUREOPS and ty=="bool"and types_in==["u64","u64"]
   elif kind=="select":assert types_in==["bool",ty,ty]
   elif kind.startswith(("int.","bit.")):assert kind in PUREOPS and ty=="u64"and types_in==["u64","u64"]
   elif kind in("bool.and","bool.or"):assert ty=="bool"and types_in==["bool","bool"]
   elif kind=="bool.not":assert ty=="bool"and types_in==["bool"]
   else:raise AssertionError(("unexpected operation",kind))
   if kind!="call":assert op["attrs"]==({"value":op["attrs"]["value"]}if kind=="const"else{})
   env[op["dst"]]=ty
 return dict(complete_called_signatures=True,all_instruction_types=True,all_edge_and_return_types=True)
def lit(ty,v):return("literal",ty,v)
def symbolic_pure(op,aa,class_zero):
 kind=op["op"];ty=op["type"]
 if kind=="const":return lit(ty,op["attrs"]["value"])
 if kind in("compare.eq","compare.ne")and len(aa)==2:
  token=aa[0]if aa[1]==lit("u64",0)else aa[1]if aa[0]==lit("u64",0)else None
  if token in class_zero:return lit("bool",class_zero[token]if kind=="compare.eq"else not class_zero[token])
 if kind=="select"and aa[0][0:2]==("literal","bool"):return aa[1]if aa[0][2]else aa[2]
 # Leave all other operations structurally uninterpreted. Equality of these
 # typed expression trees proves equal values without sampling arithmetic.
 return("pure-expression",kind,ty,tuple(aa),op["rawattrs"])
def execute_to_boundary(parsed,start,entry,classes,mode=None):
 at=start;env=dict(entry);events=[];walk=[];operation_records=[];visited=set()
 while True:
  assert at not in visited,("interior cycle",at);visited.add(at);walk.append(at)
  block=parsed["blocks"][at];assert set(env)=={n for n,t in block["params"]}
  for op in block["ops"]:
   aa=[env[n]for n in op["args"]]
   if op["op"]=="call":
    event=dict(operation=op["op"],result_type=op["type"],arguments=aa,attributes=op["attrs"],raw_attributes=op["rawattrs"])
    events.append(event);val=("opaque-call-return",len(events)-1,op["type"])
   else:
    assert op["op"]=="const"or op["op"]in PUREOPS
    val=symbolic_pure(op,aa,classes)
   env[op["dst"]]=val;operation_records.append(dict(block=at,line=op["line"],arguments=aa,result=val))
  term=block["term"]
  if term["kind"]=="ret":return dict(events=events,boundary=dict(kind="ret",values=[env[n]for n in term["values"]]),visited=walk,all_operations=operation_records)
  edges=[(dest,[env[a]for a in actuals])for dest,actuals in term["edges"]]
  condition=env[term["condition"]]if term["kind"]=="branch"else None
  decided=term["kind"]=="jump"or condition[0:2]==("literal","bool")
  if decided:
   dest,args=edges[0 if term["kind"]=="jump"or condition[2]else 1]
   if dest not in cutpoints:
    at=dest;params=parsed["blocks"][at]["params"];assert len(params)==len(args)
    env={n:v for(n,t),v in zip(params,args)};continue
   selected=[(dest,args)];outkind="jump"
  else:selected=edges;outkind="branch"
  normalized=[]
  for dest,args in selected:
   assert dest in cutpoints
   if parsed["name"]==helper_name and dest in carry:
    assert args[-1]==mode,("mode changed on edge",at,dest);args=args[:-1]
   normalized.append((dest,args))
  boundary=dict(kind=outkind,edges=normalized)
  if outkind=="branch":boundary["condition"]=condition
  return dict(events=events,boundary=boundary,visited=walk,all_operations=operation_records)
def prefix_path(parsed,left_zero,right_zero):
 entry={n:("function-argument",i,t)for i,(n,t)in enumerate(parsed["params"])}
 left=entry[parsed["params"][2][0]];right=entry[parsed["params"][3][0]];env=dict(entry);at=parsed["entry"];classes={};events=[];trace=[]
 while at!="b4":
  assert at in("b0","b1","b2","b3")and at not in trace;trace.append(at);block=parsed["blocks"][at]
  for op in block["ops"]:
   aa=[env[n]for n in op["args"]]
   if op["op"]=="call":
    assert op["attrs"]=={"function":"valid_f32"}and aa[0]==entry[parsed["params"][0][0]]
    assert aa[1]in(left,right)
    val=("arbitrary-valid-return",len(events),"u64")
    classes[val]=left_zero if aa[1]==left else right_zero
    events.append(dict(operation=op["op"],attributes=op["attrs"],raw_attributes=op["rawattrs"],arguments=aa,result=val,equals_zero=classes[val]))
   else:val=symbolic_pure(op,aa,classes)
   env[op["dst"]]=val
  term=block["term"]
  if term["kind"]=="ret":
   values=[env[n]for n in term["values"]];assert values==[lit("u64",0)]
   return dict(left_zero=left_zero,right_zero=right_zero,events=events,trace=trace,reaches_helper=False,return_values=values)
  if term["kind"]=="jump":dest,args=term["edges"][0]
  else:
   c=env[term["condition"]];assert c[0:2]==("literal","bool");dest,args=term["edges"][0 if c[2]else 1]
  values=[env[n]for n in args];env={n:v for(n,t),v in zip(parsed["blocks"][dest]["params"],values)};at=dest
 return dict(left_zero=left_zero,right_zero=right_zero,events=events,trace=trace+["b4"],reaches_helper=True,body_arguments=list(env.values()))
model={};covered=set()
for name,iszero in zip(names,(True,False)):
 old=parsed_before[name];wrap=parsed_after[name]
 assert old["header"]==wrap["header"]and wrap["order"]==["b0","b1","b2","b3","b4"]
 assert old["order"]==["b0","b1","b2","b3","b4","b5","b6","b8","b10","b11","b12","b13"]
 for block in("b0","b1","b2","b3"):assert old["blocks"][block]["raw"]==wrap["blocks"][block]["raw"]
 w=wrap["blocks"]["b4"];ops=w["ops"];literal_mode=0 if iszero else 1
 assert w["params"]==old["blocks"]["b4"]["params"]and len(ops)==2
 assert ops[0]["op"]=="const"and ops[0]["attrs"]=={"value":literal_mode}and ops[0]["type"]=="u64"
 assert ops[1]["op"]=="call"and ops[1]["attrs"]=={"function":helper_name}
 assert ops[1]["args"]==[n for n,t in w["params"]]+[ops[0]["dst"]]and w["term"]==dict(kind="ret",values=[ops[1]["dst"]])
 mode=("arbitrary-mode-u64","equal-zero"if iszero else"not-equal-zero");blocks={}
 for bn in cutpoints:
  ob=old["blocks"][bn];hb=hp["blocks"][bn]
  assert hb["params"]==ob["params"]+([("loss_mode_"+bn,"u64")]if bn in carry else[])
  env={n:("arbitrary-cutpoint-parameter",bn,i,t)for i,(n,t)in enumerate(ob["params"])}
  newenv=dict(env)
  if bn in carry:newenv["loss_mode_"+bn]=mode
  a=execute_to_boundary(old,bn,env,{})
  b=execute_to_boundary(hp,bn,newenv,{mode:iszero},mode)
  assert a["events"]==b["events"]and a["boundary"]==b["boundary"],(name,bn,"complete symbolic event/state mismatch")
  covered.update(b["visited"])
  blocks[bn]=dict(original_block=ob["raw"],old=a,shared=b,all_cutpoint_arguments_and_opaque_returns_arbitrary=True)
 cases=[]
 for left_zero,right_zero in itertools.product((False,True),repeat=2):
  p=prefix_path(old,left_zero,right_zero);z=prefix_path(wrap,left_zero,right_zero);assert p==z
  assert p["reaches_helper"]==(not left_zero and not right_zero)
  assert [e["arguments"][1][1]for e in p["events"]]==([2]if left_zero else[2,3])
  cases.append(p)
 model[name]=dict(all_u64_mode_class="zero"if iszero else"nonzero",wrapper_literal=literal_mode,whole_original=before[name],whole_wrapper=after[name],complete_blocks=blocks,prefix_zero_partitions=cases,type_checks=dict(before=typecheck(old),after=typecheck(wrap)))
assert covered==set(hp["blocks"])and len(covered)==13
helper_types=typecheck(hp)
assert len(hp["params"])==5 and hp["params"][-1]==("loss_mode_b4","u64")
def callee_list(parsed,bn):return[o["attrs"]["function"]for o in parsed["blocks"][bn]["ops"]if o["op"]=="call"]
assert callee_list(hp,"b6")==["bshape","dptr","r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05","tnew"]
assert callee_list(hp,"b10")==["dptr","r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05"]
assert callee_list(hp,"b12")==["bindex","bindex","tget","tget","taddr"]
assert callee_list(hp,"scalar_l1")==["l1loss3595_scalar_binary","put4"]and callee_list(hp,"scalar_mse")==["mse3602_scalar_binary","put4"]
assert callee_list(hp,"record_l1")==["record"]and not callee_list(hp,"result_mse")
assert any(o["dst"]=="v52"and o["op"]=="bit.or"and o["args"]==["v48","v51"]for o in hp["blocks"]["b6"]["ops"])
assert any(o["dst"]=="v97"and o["op"]=="call"for o in hp["blocks"]["b10"]["ops"])
independent_effect=put(O/"INDEPENDENT_ALL_U64_CUTPOINT_BISIMULATION.json",enc(dict(grammar_only_reused=CQ["original_typed_parser"],grammar_functions=sorted(grammar_names),grammar_whole=grammar_code,functions=model,helper_whole=helper,helper_types=helper_types,all_helper_blocks_covered=sorted(covered),all_mode_values_partitioned_by_zero_not_zero=True,all_calls_including_unused_reads_kept_as_ordered_opaque_events=True,loop_argument_state_and_mode_invariant_preserved=True,proof="For each original body cutpoint, every typed input and every ordered opaque return is arbitrary. Equality of complete ordered events and outgoing typed states gives a pathwise bisimulation, including every backedge, finite prefix, failure, trap, and termination. Additional branches depend solely on zero versus nonzero mode; no numeric representative is substituted for a nonzero mode.",no_float_arithmetic_or_runtime_samples=True)))
print(json.dumps(dict(progress="independent_all_u64_two_mode_bisimulation_complete",cutpoints=18,helper_blocks=13,prefix_cases=8),sort_keys=True),flush=True)

# Enumerate every actual call site over the complete 64 owning units.
def callers(tree,target):
 found={}
 for u,entry in tree["units"].items():
  p=entry["parsed"]
  for n,b in p["definitions"].items():
   count=M.CALL.findall(b).count(target.encode())
   if count:found[u+"::"+n]=dict(whole=pin(b),typed_ABI=repr(p["signatures"][n]),call_count=count)
 return found
observed_callers={}
for n in names:
 a=callers(base,n);b=callers(final,n)
 assert a==b==scope["complete_callers"][n]["before"]==scope["complete_callers"][n]["after"]
 expected={"integration3941_partition_r40_v1::l1loss3595_tensor":1}if n==names[0]else{"scan3920v1_28::mse3602_tensor":2}
 assert {key:row["call_count"]for key,row in a.items()}==expected
 for key,row in a.items():
  unit,fn=key.split("::");body=base["units"][unit]["parsed"]["definitions"][fn]
  assert body==final["units"][unit]["parsed"]["definitions"][fn]==scope["complete_callers"][n]["complete_actual_callers"][key]["whole_body"].encode()
  assert pin(body)==row["whole"]
 observed_callers[n]=dict(before=a,after=b,all_complete_caller_bodies_unchanged=True)
hc=callers(final,helper_name);assert not callers(base,helper_name)
assert hc==scope["complete_callers"][helper_name]["after"]and set(hc)=={owner+"::"+n for n in names}
assert all(r["call_count"]==1 for r in hc.values())
observed_callers[helper_name]=dict(before={},after=hc,only_two_literal_mode_F32_prefix_wrappers=True)
guard_wholes={}
for name,row in scope["whole_guards_and_scalar_callees"].items():
 body=row["whole_body"].encode()
 assert base["runtime"]["definitions"][name]==body==final["runtime"]["definitions"][name]
 assert base["owners"][name]==final["owners"][name]==row["owner"]and repr(base["runtime"]["signatures"][name])==row["typed_ABI"]
 if"original"in row:assert read(row["original"]["path"],row["original"])==body
 if"whole"in row:assert pin(body)==row["whole"]
 guard_wholes[name]=dict(row,full_current_bytes_match=True)
assert set(guard_wholes)=={"valid_f32","valid","tensor_dtype","l1loss3595_scalar_binary","mse3602_scalar_binary","r43_local_getw_scan3920v1_05"}
vf=parse(guard_wholes["valid_f32"]["whole_body"]);va=parse(guard_wholes["valid"]["whole_body"]);dt=parse(guard_wholes["tensor_dtype"]["whole_body"])
assert vf["blocks"]["b0"]["ops"][0]["attrs"]=={"function":"valid"}
assert vf["blocks"]["b0"]["ops"][2]["op"]=="compare.eq"and vf["blocks"]["b0"]["ops"][1]["attrs"]=={"value":0}
assert vf["blocks"]["b2"]["ops"][0]["attrs"]=={"function":"tensor_dtype"}
assert vf["blocks"]["b2"]["ops"][1]["attrs"]=={"value":0}and vf["blocks"]["b2"]["ops"][2]["op"]=="compare.ne"
assert vf["blocks"]["b4"]["ops"][0]["attrs"]=={"value":1}
assert va["blocks"]["inspect"]["ops"][1]["attrs"]=={"function":"f64selection_state_word_v1"}
assert va["blocks"]["inspect"]["ops"][2]["attrs"]=={"value":4}and va["blocks"]["inspect"]["ops"][3]["op"]=="compare.gt"
assert va["blocks"]["inspect"]["term"]["edges"][0][0]=="refuse"
assert dt["blocks"]["b0"]["ops"][1]["attrs"]=={"value":576}
assert scope["existing_full_scope"]["all_14_limits_unchanged"]==M.LIMITS
assert scope["mixed_MSE_upper_caller_F64_prefix_untouched"]and scope["no_other_dtype_or_high_rank_region_changed"]
scopeproof=put(O/"INDEPENDENT_COMPLETE_CALLERS_AND_BOUNDARY.json",enc(dict(actual_callers=observed_callers,complete_unchanged_guards_and_callees=guard_wholes,whole_b0_b3_exact=True,valid_f32_zero_nonzero_partition_proven_for_all_u64=True,existing_dtype0_rank0_to4_success_contract_kept=True,mixed_upper_MSE_caller_preserved_in_full=True,only_original_two_targets_changed=True,existing_scope_source=H["complete_scope"],stopped_F64_highrank_geometry_VM_routes_not_modified_or_executed=True)))
# Re-check every complete original input and directory member snapshot.
for root,rows in list(ns["directory_watch"].items()):
 ns["members"](root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
assert ns["directory_watch"]==j(H["directory_membership"])
for p,e in ns["watch"].items():read(p,e);assert watch[p]==e
membership=put(O/"ORIGINAL_COMPLETE_DIRECTORY_MEMBERSHIP_RECHECK.json",enc(ns["directory_watch"]))
finish_watch();count=len(watch);inputs=put(O/"ALL_INPUTS.json",enc(watch))
report=dict(status="PASS_INDEPENDENT_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_REVIEW",controller=cp,request=qp,original_handoff=q["handoff"],original_controller=H["controller"],original_request=H["request"],original_report=H["original_proof_report"],original_transform=H["transform"],original_verifier=H["independent_verifier"],all_four_original_authorities=ap,original_failure_history=fp,original_full_controller_replay=replay,whole_controller_adapter=adapter,whole_source_double_inverse=whole,independent_all_u64_effects=independent_effect,complete_scope=scopeproof,all_inputs=inputs,input_count=count,directory_membership=membership,functions=4395,units=64,external_calls=24184,source_files=82,clients=14,parent_trees=2,old_ABI_and_owners_preserved=4394,other_old_whole_functions_unchanged=4392,unchanged_other_units=63,owner=owner,owner_before=R["owner_before"],owner_after=caps[owner],new_helpers=1,old_changed=2,all_14_limits=M.LIMITS,arbitrary_mode_zero_nonzero_partition=True,cutpoint_comparisons=18,helper_blocks_covered=13,prefix_cases=8,all_opaque_returns_and_input_parameters_arbitrary=True,all_unused_reads_kept=True,all_original_failures_preserved=True,no_original_process_restarted=True,no_candidate_tree_written=True,no_source_gate_ancestor_admission_cold_compiler_linker_native_or_Torch_execution=True,no_machine_capacity_or_behavioral_qualification=True,current_common_deficit_bytes_still=86016)
rp=put(O/"REPORT.json",enc(report))
print(json.dumps(dict(report=rp,all_inputs=inputs,controller=cp,request=qp,original_handoff=q["handoff"],functions=4395,external_calls=24184,independent_static_only=True),sort_keys=True),flush=True)
