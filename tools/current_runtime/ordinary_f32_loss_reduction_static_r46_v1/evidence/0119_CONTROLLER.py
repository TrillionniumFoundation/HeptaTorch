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
repair_q=q["reviewer_repair"];previous=read(repair_q["before_controller"]).decode();previous_q=json.loads(read(repair_q["before_request"]))
assert previous==repair_q["whole_before"];work=previous
for edit in repair_q["edits"]:assert work.count(edit["before"])==1;work=work.replace(edit["before"],edit["after"],1)
assert work==q["program"]
for edit in reversed(repair_q["edits"]):assert work.count(edit["after"])==1;work=work.replace(edit["after"],edit["before"],1)
assert work==previous
back={k:v for k,v in q.items()if k not in("program","reviewer_repair")};back["output"]=previous_q["output"];assert back==previous_q
s=repair_q["live"]["status"];pages=repair_q["live"]["pages"];job=s["job_id"];nonce=s["launch_nonce"]
assert job=="public-job-0013"and s["exit_code"]==1 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"]
raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
rq=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);inp=json.loads(raw["stdin.bin"])
assert rq["job_id"]==ex["job_id"]==wi["job_id"]==job and rq["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce
assert ex["exit_code"]==1 and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
assert rq["args"][3]=="-c"and rq["args"][4]==inp["program"]==previous and {k:v for k,v in inp.items()if k!="program"}==previous_q
assert b"KeyError: 'typed_ABI'"in raw["stderr.log"]and len(raw["stdout.log"])==358
for name in("stdout","stderr"):
 pos=0;parts=[]
 for page in pages:
  assert page["job_id"]==job
  v=page[name];b=bytes.fromhex(v["bytes_hex"]);assert b.decode()==v["text"]and v["offset"]==pos and v["next_offset"]==pos+len(b)
  pos=v["next_offset"];parts.append(b)
 assert pages[-1][name]["eof"]and b"".join(parts)==raw[name+".log"]and pos==s["log_bytes"][name]["stored"]==s["log_bytes"][name]["seen"]
 assert not s["log_truncated"][name]and s["log_synced"][name]and s["log_errors"][name]is None
failed_files={}
for p in sorted(Path(previous_q["output"]).rglob("*")):
 assert not p.is_symlink()
 if p.is_file():b=read(p);failed_files[p.relative_to(previous_q["output"]).as_posix()]=dict(path=str(p),**pin(b),physical=watch[str(p)]["physical"])
copies={n:put(O/"reviewer-v1-failure"/n,b)for n,b in raw.items()}
reviewer_history_pin=put(O/"INDEPENDENT_REVIEWER_SCHEMA_REPAIR_AND_FAILURE.json",enc(dict(whole_before=previous,whole_after=q["program"],edits=repair_q["edits"],original_request=previous_q,current_request={k:v for k,v in q.items()if k!="program"},original_controller_pin=pin(previous.encode()),original_request_pin=pin(read(repair_q["before_request"])),failure_job=dict(job_id=job,launch_nonce=nonce,exit_code=1,complete_raw_files=copies,status=put(O/"reviewer-v1-failure"/"STATUS.json",enc(s)),pages=put(O/"reviewer-v1-failure"/"PAGES.json",enc(pages))),all_original_failed_review_files=failed_files,exact_correction="Read the two originally declared ABI fields by their exact existing names; every full ABI value and complete body remains required. No candidate, transform, verifier, or original product record changes.",all_original_successful_static_comparisons_preserved=True)))
H=j(q["handoff"]);R=j(H["original_proof_report"]);D=j(H["full_delta"]);DP=j(H["complete_double_parent_inverse"]);scope=j(H["complete_scope"]);CQ=j(H["request"]);C=read(H["controller"]["path"],H["controller"]).decode();A=j(H["authorities"])
assert H["status"]=="PASS_SEALED_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_SHARING"
assert R["status"]==D["status"]=="PASS_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_SHARING"
assert(R["functions"],R["units"],R["external_calls"],R["source_files"],R["clients"])==(4397,64,24160,82,14)
assert D["no_candidate_source_tree_written"]and D["new_machine_image"]is None and D["current_common_prior_deficit_bytes"]==86016
assert R["controller"]==q["controller"]and H["original_proof_report"]==q["report"]
for field in("transform","verifier","guard_verifier"):
 name={"transform":"transform","verifier":"independent_verifier","guard_verifier":"independent_guard_verifier"}[field]
 assert CQ[field].encode()==read(H[name]["path"],H[name])
outputs=j(H["all_artifacts"]);assert set(outputs)=={"screen","intake","proof_v1","proof_v2","context_v1","context_v2"}
assert {n:len(v)for n,v in outputs.items()}==dict(screen=20,intake=17,proof_v1=10,proof_v2=26,context_v1=2,context_v2=9)
for label,rows in outputs.items():
 for rel,e in rows.items():
  assert Path(e["path"]).as_posix().endswith("/"+rel)
  read(e["path"],e)
history=j(H["complete_failure_history"]);failure=j(history["proof_failure"])
assert failure["status"]=="FAIL_STATIC_LOSS_REDUCTION_SHARING_PROOF"and failure["error_type"]=="AssertionError"
repair=j(H["controller_request_repair"]);x=repair["whole_before"]
for e in repair["edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
assert x==repair["whole_after"]==C
for e in reversed(repair["edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
assert x==repair["whole_before"]==read(outputs["proof_v1"]["CONTROLLER.py"]["path"],outputs["proof_v1"]["CONTROLLER.py"]).decode()
assert repair["current_request"]==CQ
rqback={k:v for k,v in CQ.items()if k not in("reviewer_repair","existing_context")};rqback["output"]=repair["original_request"]["output"]
assert rqback==repair["original_request"]==j(outputs["proof_v1"]["REQUEST.json"])
for field in("transform","verifier","guard_verifier"):assert repair["original_request"][field]==CQ[field]
contextrepair=j(history["context_whole_inverse"]);x=contextrepair["whole_before"]
for e in contextrepair["edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
assert x==contextrepair["whole_after"]==read(outputs["context_v2"]["CONTROLLER.py"]["path"],outputs["context_v2"]["CONTROLLER.py"]).decode()
for e in reversed(contextrepair["edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
assert x==contextrepair["whole_before"]==read(outputs["context_v1"]["CONTROLLER.py"]["path"],outputs["context_v1"]["CONTROLLER.py"]).decode()
assert "Missing __file__"in contextrepair["failure"]
rawjobs={};auth={}
for label,live in q["live"].items():
 s=live["status"];pages=live["pages"];job=s["job_id"];nonce=s["launch_nonce"]
 expected=A[label]if label in A else dict(job_id=q["seal_job"],nonce=q["seal_nonce"],exit_code=0)
 assert(job,nonce,s["exit_code"])==(expected["job_id"],expected["nonce"],expected["exit_code"])
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 launch=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);w=json.loads(raw["exit.witness.json"])
 assert launch["job_id"]==ex["job_id"]==w["job_id"]==job and launch["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"]==nonce
 assert ex["exit_code"]==s["exit_code"]and w["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 if label in A:
  for n,e in A[label]["runtime_files"].items():assert raw[n]==read(e["path"],e)
  prior=j(A[label]["status"]);assert prior["job_id"]==job and prior["launch_nonce"]==nonce and prior["exit_code"]==s["exit_code"]
  for e in A[label]["pages"]:j(e)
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
 if label in outputs:
  assert code==read(outputs[label]["CONTROLLER.py"]["path"],outputs[label]["CONTROLLER.py"])
  assert {k:v for k,v in lq.items()if k!="program"}==j(outputs[label]["REQUEST.json"])
 if label=="proof_v2":
  assert code==C.encode()and {k:v for k,v in lq.items()if k!="program"}==CQ
  assert json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==q["report"]
 if label=="proof_v1":assert code==repair["whole_before"].encode()and b"AssertionError"in raw["stderr.log"]
 if label=="context_v1":assert b"NameError: name '__file__' is not defined"in raw["stderr.log"]and not raw["stdout.log"]
 if label=="seal":
  assert code==read(H["seal_controller"]["path"],H["seal_controller"])and json.loads(raw["stdout.log"])["handoff"]==q["handoff"]
  assert {k:v for k,v in lq.items()if k!="program"}==j(H["seal_request"])
 copies={n:put(O/"original-authorities"/label/n,b)for n,b in raw.items()}
 auth[label]=dict(job_id=job,launch_nonce=nonce,exit_code=s["exit_code"],status=put(O/"original-authorities"/label/"STATUS.json",enc(s)),pages=put(O/"original-authorities"/label/"PAGES.json",enc(pages)),complete_durable_files=copies,full_terminal=True)
 rawjobs[label]=raw
assert len(auth)==7 and {n for n,v in auth.items()if v["exit_code"]!=0}=={"proof_v1","context_v1"}
ap=put(O/"ORIGINAL_SEVEN_AUTHORITIES.json",enc(auth))
fp=put(O/"ORIGINAL_FAILURES_AND_COMPLETE_INVERSES.json",enc(dict(original_history=history,proof_controller_request_complete_repair=repair,context_controller_complete_repair=contextrepair,all_original_failures_and_six_jobs_plus_seal_preserved=True)))
# Replay the frozen proof controller with only output IO redirected to byte equality.
oldput=C[C.index("def put(p,b):"):C.index("def finish_watch():")]
newput='def put(p,b):\n assert read(p)==b,("read-only original output",str(p))\n replay_outputs[str(p)]=pin(b)\n return dict(path=str(p),**pin(b))\n'
edits=[dict(before=oldput,after=newput),dict(before='O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);',after='O=Path(q["output"]);assert O.is_dir();'),dict(before="sys.addaudithook(deny_external)",after="assert _independent_readonly_audit_active")]
adapt=C
for e in edits:assert adapt.count(e["before"])==1;adapt=adapt.replace(e["before"],e["after"],1)
rev=adapt
for e in reversed(edits):assert rev.count(e["after"])==1;rev=rev.replace(e["after"],e["before"],1)
assert rev==C
adapter=put(O/"READ_ONLY_FULL_CONTROLLER_ADAPTER_INVERSE.json",enc(dict(original=H["controller"],whole_before=C,whole_after=adapt,edits=edits,whole_inverse_exact=True,independent_audit_already_blocks_all_external_processes_and_all_frozen_input_writes=True)))
ns={"__name__":"independent_static_loss_reduction_readback","replay_outputs":{},"_independent_readonly_audit_active":True}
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
NP=j(H["base_plan"]);VP=j(NP["frozen_V8_plan"]);CS=j(NP["actual_common4392"])
common={r:read(Path(CS["candidate"])/r,e)for r,e in CS["after"].items()}
clients={r:read(Path(CS["client14"])/r,e)for r,e in CS["client_after"].items()}
assert len(common)==82 and len(clients)==14 and pin(common[BR])==CQ["builder"]
M=types.ModuleType("independent_fixed_HIA_syntax");M.__file__=str(Path(CS["candidate"])/BR)
exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
assert M.LIMITS==CQ["limits"]==R["all_original14_limits"]==CS["limits"]and len(M.LIMITS)==14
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
v8,vc,vd=ns["mapped_forward"](M,common,clients,NP["whole_actual_common_to_final_inverse"],RR,PRE)
assert vc==clients and pins(v8)==NP["final82"]and pins(vc)==NP["clients14"]
base=independent_tree(v8);assert base["runtime"]["functions"]==4396 and base["external_calls"]==24165 and vd==base["runtime"]["definitions"]
stage=D["stage"];assert pins(v8)==stage["source82_before"]and v8[MR]==stage["before_manifest"].encode()
names=("l1loss3595_reduce","mse_reduce_order_tensor");helper_name="capacity_f32_loss_reduce_body_r46_v1";owner="scan3920v1_05"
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
assert final["runtime"]["functions"]==4397 and final["external_calls"]==24160 and final["edges"]==base["edges"]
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
for label,basis in(("frozen_V8_NLL4396",v8),("actual_common4392",common)):
 record=DP[label]
 rb,rc,rd=ns["mapped_inverse"](M,now,clients,record,RR,PRE)
 assert rb==basis and rc==clients and rd==M.parse_source(basis[RR])["definitions"]
 fb,fc,fd=ns["mapped_forward"](M,basis,clients,record,RR,PRE)
 assert fb==now and fc==clients and fd==final["runtime"]["definitions"]
 assert record["source82"]==pins(basis)and record["client14"]==pins(clients)and not record["client_deltas"]
 bt=independent_tree(basis)
 for n,sig in bt["runtime"]["signatures"].items():assert final["runtime"]["signatures"][n]==sig and final["owners"][n]==bt["owners"][n]
 parents[label]=dict(source=record["source"],functions=bt["runtime"]["functions"],external_calls=bt["external_calls"],source82=pins(basis),clients14=pins(clients),all82_and14_forward_reverse_exact=True,old_ABI_owners_preserved=True)
assert DP["inherited_complete_plan"]==CQ["base_plan"]and DP["prior_static_and_actual_parent_maps_preserved_not_reexecuted"]
whole=put(O/"INDEPENDENT_COMPLETE_TREES_AND_DOUBLE_INVERSE.json",enc(dict(parents=parents,after82=pins(now),client14=pins(clients),complete_stage=stage,all_owner_ABI_imports_DAG_verified=True,module_DAG=final["edges"],unit_capacities=caps,unchanged_units=unchanged_units,limits=M.LIMITS,no_candidate_written=True)))
print(json.dumps(dict(progress="independent_whole_tree_inverse_complete",functions=4397,units=64,external_calls=24160,complete_parent_inverses=2),sort_keys=True),flush=True)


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
body_common=("b4","b6","b7","b8","b9","b10","b12","b1")
carry={"b4","b6"}
assert hp["order"]==["b4","b6","mse_dispatch","mse_ordered","b7","b8","b9","b10","b12","b1"]
assert hp["name"]==helper_name and hp["entry"]=="b4"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
PUREOPS={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"}
def typecheck(parsed):
 for block in parsed["blocks"].values():
  env=dict(block["params"])
  for op in block["ops"]:
   args=[env[a]for a in op["args"]];ty=op["type"];kind=op["op"]
   if kind=="call":
    sig=final["runtime"]["signatures"][op["attrs"]["function"]]
    assert tuple(t.encode()for t in args)==sig[0]and(ty.encode(),)==sig[1]
   elif kind=="const":assert not args and set(op["attrs"])=={"value"}
   elif kind.startswith("compare."):assert kind in PUREOPS and ty=="bool"and args==["u64","u64"]
   elif kind=="select":assert args==["bool",ty,ty]
   elif kind.startswith(("int.","bit.")):assert kind in PUREOPS and ty=="u64"and args==["u64","u64"]
   elif kind in("bool.and","bool.or"):assert ty=="bool"and args==["bool","bool"]
   elif kind=="bool.not":assert ty=="bool"and args==["bool"]
   else:raise AssertionError(("unexpected operation",kind))
   if kind!="call":assert op["attrs"]==({"value":op["attrs"]["value"]}if kind=="const"else{})
   env[op["dst"]]=ty
 return dict(complete_called_signatures=True,all_instruction_types=True,all_edge_and_return_types=True)
def lit(ty,value):return("literal",ty,value)
def is_lit(v,ty=None):return isinstance(v,tuple)and len(v)==3 and v[0]=="literal"and(ty is None or v[1]==ty)
def symbolic_pure(op,args,zero_classes):
 kind=op["op"];ty=op["type"]
 if kind=="const":return lit(ty,op["attrs"]["value"])
 if kind in("compare.eq","compare.ne"):
  tok=args[0]if args[1]==lit("u64",0)else args[1]if args[0]==lit("u64",0)else None
  if tok in zero_classes:return lit("bool",zero_classes[tok]if kind=="compare.eq"else not zero_classes[tok])
 if kind=="select"and is_lit(args[0],"bool"):return args[1]if args[0][2]else args[2]
 if kind in("bool.and","bool.or")and all(is_lit(v,"bool")for v in args):
  return lit("bool",args[0][2]and args[1][2]if kind=="bool.and"else args[0][2]or args[1][2])
 if kind=="bool.not"and is_lit(args[0],"bool"):return lit("bool",not args[0][2])
 if kind.startswith("compare.")and all(is_lit(v)for v in args):
  a,b=[v[2]for v in args]
  result={"compare.eq":lambda:a==b,"compare.ne":lambda:a!=b,"compare.lt":lambda:a<b,"compare.le":lambda:a<=b,"compare.gt":lambda:a>b,"compare.ge":lambda:a>=b}[kind]()
  return lit("bool",result)
 return("pure-expression",kind,ty,tuple(args),op["rawattrs"])
def execute_to_boundary(parsed,start,entry,classes,cutset,mode=None):
 at=start;env=dict(entry);events=[];walk=[];steps=[];visited=set()
 while True:
  assert at not in visited;visited.add(at);walk.append(at)
  block=parsed["blocks"][at];assert set(env)=={n for n,t in block["params"]}
  for op in block["ops"]:
   args=[env[n]for n in op["args"]]
   if op["op"]=="call":
    events.append(dict(operation=op["op"],result_type=op["type"],arguments=args,attributes=op["attrs"],raw_attributes=op["rawattrs"]))
    value=("opaque-call-return",len(events)-1,op["type"])
   else:
    assert op["op"]=="const"or op["op"]in PUREOPS
    value=symbolic_pure(op,args,classes)
   env[op["dst"]]=value;steps.append(dict(block=at,line=op["line"],arguments=args,result=value))
  term=block["term"]
  if term["kind"]=="ret":return dict(events=events,boundary=dict(kind="ret",values=[env[n]for n in term["values"]]),visited=walk,all_operations=steps)
  edges=[(dest,[env[n]for n in actuals])for dest,actuals in term["edges"]]
  condition=env[term["condition"]]if term["kind"]=="branch"else None
  known=term["kind"]=="jump"or is_lit(condition,"bool")
  if known:
   dest,args=edges[0 if term["kind"]=="jump"or condition[2]else 1]
   if dest not in cutset:
    at=dest;params=parsed["blocks"][at]["params"];assert len(params)==len(args)
    env={n:v for(n,t),v in zip(params,args)};continue
   selected=[(dest,args)];kind="jump"
  else:selected=edges;kind="branch"
  normalized=[]
  for dest,args in selected:
   assert dest in cutset,("non-cutpoint symbolic branch",parsed["name"],start,at,dest)
   if parsed["name"]==helper_name and dest in carry:
    assert args[-1]==mode;args=args[:-1]
   normalized.append((dest,args))
  boundary=dict(kind=kind,edges=normalized)
  if kind=="branch":boundary["condition"]=condition
  return dict(events=events,boundary=boundary,visited=walk,all_operations=steps)
def prefix_path(parsed,valid_zero,op_class):
 assert op_class in("equal7","equal8","other_u64")
 env={n:("function-argument",i,t)for i,(n,t)in enumerate(parsed["params"])}
 initial=dict(env);opvalue=env[parsed["params"][1][0]];node=env[parsed["params"][2][0]]
 at=parsed["entry"];zero_classes={};events=[];trace=[]
 while at!="b4":
  assert at in("b0","b1","b2","b3")and at not in[t["block"]for t in trace]
  block=parsed["blocks"][at];steps=[]
  for op in block["ops"]:
   args=[env[n]for n in op["args"]]
   if op["op"]=="call":
    callee=op["attrs"]["function"]
    if callee=="valid_f32":
     assert args==[initial[parsed["params"][0][0]],node]
     value=("arbitrary-valid-f32-return","u64");zero_classes[value]=valid_zero
    else:
     assert callee=="terror"and args==[initial[parsed["params"][0][0]],lit("u64",4)]
     value=("arbitrary-original-terror-return","u64")
    events.append(dict(operation=op["op"],attributes=op["attrs"],raw_attributes=op["rawattrs"],arguments=args,result=value))
   elif op["op"]in("compare.eq","compare.ne")and opvalue in args:
    other=args[1]if args[0]==opvalue else args[0]
    assert other in(lit("u64",7),lit("u64",8))
    same=op_class==("equal7"if other[2]==7 else"equal8")
    value=lit("bool",same if op["op"]=="compare.eq"else not same)
   else:value=symbolic_pure(op,args,zero_classes)
   env[op["dst"]]=value;steps.append(dict(line=op["line"],arguments=args,result=value))
  trace.append(dict(block=at,whole=block["raw"],steps=steps))
  term=block["term"]
  if term["kind"]=="ret":
   return dict(valid_return_zero=valid_zero,operation_class=op_class,events=events,trace=trace,reaches_helper=False,return_values=[env[n]for n in term["values"]])
  if term["kind"]=="jump":dest,args=term["edges"][0]
  else:
   condition=env[term["condition"]];assert is_lit(condition,"bool");dest,args=term["edges"][0 if condition[2]else 1]
  values=[env[n]for n in args];env={n:v for(n,t),v in zip(parsed["blocks"][dest]["params"],values)};at=dest
 return dict(valid_return_zero=valid_zero,operation_class=op_class,events=events,trace=trace,reaches_helper=True,body_arguments=list(env.values()))
model={};covered=set();comparisons=0
for name,iszero in zip(names,(True,False)):
 old=parsed_before[name];wrap=parsed_after[name]
 assert old["header"]==wrap["header"]and wrap["order"]==["b0","b1","b2","b3","b4"]
 assert old["order"]==["b0","b1","b2","b3","b4","b6"]+([]if iszero else["mse_ordered"])+["b7","b8","b9","b10","b12"]
 for bn in("b0","b1","b2","b3"):assert old["blocks"][bn]["raw"]==wrap["blocks"][bn]["raw"]
 w=wrap["blocks"]["b4"];ops=w["ops"];literal_mode=0 if iszero else 1
 assert w["params"]==old["blocks"]["b4"]["params"]and len(ops)==2
 assert ops[0]["op"]=="const"and ops[0]["attrs"]=={"value":literal_mode}and ops[0]["type"]=="u64"
 assert ops[1]["op"]=="call"and ops[1]["attrs"]=={"function":helper_name}
 assert ops[1]["args"]==[n for n,t in w["params"]]+[ops[0]["dst"]]and w["term"]==dict(kind="ret",values=[ops[1]["dst"]])
 mode=("all-u64-mode","equal-zero"if iszero else"not-equal-zero")
 body=list(body_common)+([]if iszero else["mse_ordered"]);blocks={}
 for bn in body:
  ob=old["blocks"][bn];hb=hp["blocks"][bn]
  assert hb["params"]==ob["params"]+([("reduce_mode_"+bn,"u64")]if bn in carry else[])
  env={n:("arbitrary-cutpoint-parameter",bn,i,t)for i,(n,t)in enumerate(ob["params"])}
  newenv=dict(env)
  if bn in carry:newenv["reduce_mode_"+bn]=mode
  a=execute_to_boundary(old,bn,env,{},set(body))
  b=execute_to_boundary(hp,bn,newenv,{mode:iszero},set(body),mode)
  assert a["events"]==b["events"]and a["boundary"]==b["boundary"],(name,bn,"complete symbolic event/state mismatch")
  covered.update(b["visited"]);comparisons+=1
  blocks[bn]=dict(original_block=ob["raw"],old=a,shared=b,all_cutpoint_arguments_and_opaque_returns_arbitrary=True)
 cases=[]
 for zero,operation in itertools.product((False,True),("equal7","equal8","other_u64")):
  a=prefix_path(old,zero,operation);b=prefix_path(wrap,zero,operation);assert a==b
  assert a["reaches_helper"]==(not zero and operation!="other_u64")
  assert [v["attributes"]["function"]for v in a["events"]]==["valid_f32"]+(["terror"]if not zero and operation=="other_u64"else[])
  cases.append(a)
 model[name]=dict(all_u64_mode_class="zero"if iszero else"nonzero",fixed_wrapper_mode=literal_mode,whole_original=before[name],whole_wrapper=after[name],complete_blocks=blocks,prefix_partitions=cases,types=dict(before=typecheck(old),wrapper=typecheck(wrap)))
assert comparisons==17 and covered==set(hp["blocks"])and len(covered)==10
assert hp["params"]==[("v21","mutbuf"),("v22","u64"),("v23","u64"),("reduce_mode_b4","u64")]
for bn in("b7","b8","b9","b10","b12","b1"):
 assert hp["blocks"][bn]["raw"]==parsed_before[names[0]]["blocks"][bn]["raw"]==parsed_before[names[1]]["blocks"][bn]["raw"]
assert hp["blocks"]["mse_ordered"]["raw"]==parsed_before[names[1]]["blocks"]["mse_ordered"]["raw"]
for bn,b in hp["blocks"].items():
 if bn not in carry:assert all("mode"not in n for n,t in b["params"])
def callee_list(p,bn):return[o["attrs"]["function"]for o in p["blocks"][bn]["ops"]if o["op"]=="call"]
expected_calls=dict(b4=["dptr","r43_local_getw_scan3920v1_05","tnew"],b6=["r43_local_getw_scan3920v1_05"],mse_dispatch=["is_dense"],mse_ordered=["mse_reduce_order_sum"],b7=[],b8=["tget","native_softmax_exact_add"],b9=[],b10=["fromu","native_softmax_exact_div"],b12=["dptr","r43_local_getw_scan3920v1_05","put4","record"],b1=[])
assert {bn:callee_list(hp,bn)for bn in hp["order"]}==expected_calls
helper_types=typecheck(hp)
independent_effect=put(O/"INDEPENDENT_ALL_U64_REDUCTION_CUTPOINT_BISIMULATION.json",enc(dict(grammar_only_reused=CQ["original_typed_parser"],grammar_functions=sorted(grammar_names),grammar_whole=grammar_code,functions=model,helper_whole=helper,helper_types=helper_types,all_helper_blocks_covered=sorted(covered),cutpoint_comparisons=comparisons,all_mode_values_partitioned_by_zero_not_zero=True,all_calls_and_opaque_returns_preserved=True,mode_absent_from_all_loop_backedges=True,original_MSE_dense_dispatch_and_ordered_sum_callee_preserved=True,proof="Every original body block is a cutpoint with arbitrary typed incoming values and arbitrary returns from each ordered opaque call. Original and shared paths have equal complete call traces and outgoing states. The added mode test uses only exhaustive zero/nonzero classes. The MSE dispatch is expanded inside b6; its original is_dense comparison and two outgoing complete states are preserved. Equality at all cutpoints establishes all loop iterations, finite execution prefixes, failures, traps, and termination without numerical samples.",no_float_arithmetic_or_runtime_samples=True)))
print(json.dumps(dict(progress="independent_all_u64_reduction_bisimulation_complete",cutpoints=17,helper_blocks=10,prefix_cases=12),sort_keys=True),flush=True)


# Enumerate all actual call sites and preserve complete upper callers.
def callers(tree,target):
 found={}
 for unit,row in tree["units"].items():
  p=row["parsed"]
  for name,body in p["definitions"].items():
   count=M.CALL.findall(body).count(target.encode())
   if count:found[unit+"::"+name]=dict(whole=pin(body),typed_ABI=repr(p["signatures"][name]),call_count=count)
 return found
observed={}
for n in names:
 a=callers(base,n);b=callers(final,n);r=scope["complete_actual_callers"][n]
 assert a==b==r["before"]==r["after"]
 expected={"integration3941_partition_r40_v1::l1loss3595_tensor":1}if n==names[0]else{"scan3920v1_28::mse3602_tensor":1}
 assert {key:row["call_count"]for key,row in a.items()}==expected
 for key,row in a.items():
  unit,fn=key.split("::");body=base["units"][unit]["parsed"]["definitions"][fn]
  assert body==final["units"][unit]["parsed"]["definitions"][fn]==r["complete_actual_callers"][key]["whole_body"].encode()
  assert pin(body)==row["whole"]
 observed[n]=dict(before=a,after=b,complete_callers=r["complete_actual_callers"])
hc=callers(final,helper_name);assert not callers(base,helper_name)
assert hc==scope["complete_actual_callers"][helper_name]["after"]and set(hc)=={owner+"::"+n for n in names}
assert all(r["call_count"]==1 for r in hc.values())
observed[helper_name]=dict(before={},after=hc,only_two_wrappers_reachable_after_unchanged_self_F32_and_op7_8_guards=True)
guard_wholes={}
for n,row in scope["whole_existing_guards_and_callers"].items():
 body=row["whole_body"].encode()
 assert body==base["runtime"]["definitions"][n]==final["runtime"]["definitions"][n]
 assert row["pin"]==pin(body)and row["owner"]==base["owners"][n]==final["owners"][n]
 assert row["typed_ABI"]==repr(base["runtime"]["signatures"][n])
 guard_wholes[n]=row
assert set(guard_wholes)=={"dptr","f64selection_state_word_v1","l1loss3595_tensor","mse3602_tensor","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_05","rankn_previous_valid","tensor_dtype","terror","valid","valid_f32"}
opaque={}
for n,row in scope["opaque_unchanged_boundaries"].items():
 body=base["runtime"]["definitions"][n];assert body==final["runtime"]["definitions"][n]
 abi_field="ABI"if n in("mse_reduce_order_sum","resize_inplace_geometry_admit_v1")else"typed_ABI"
 assert abi_field in row and not({"ABI","typed_ABI"}<=set(row))
 assert row["pin"]==pin(body)and row["owner"]==base["owners"][n]and row[abi_field]==repr(base["runtime"]["signatures"][n])
 opaque[n]=dict(row,whole_bytes_checked=True,no_body_execution_or_geometry_expansion=True)
for n in("reduce","mse_reduce_order_sum","l1loss3595_binary","mse3608_raw_binary"):
 assert base["runtime"]["definitions"][n]==final["runtime"]["definitions"][n]
assert "resize_inplace_geometry_admit_v1"in opaque
gp={n:parse(row["whole_body"])for n,row in guard_wholes.items()if n not in("l1loss3595_tensor","mse3602_tensor")}
guard_types={n:typecheck(gp[n])for n in("valid","valid_f32","terror","tensor_dtype","rankn_previous_valid")}
def guard_path(parsed,choices,known_terror_zero=False):
 env={n:("guard-input",parsed["name"],i,t)for i,(n,t)in enumerate(parsed["params"])}
 at=parsed["entry"];seen=set();properties={};events=[];trace=[]
 while True:
  assert at not in seen;seen.add(at);b=parsed["blocks"][at];steps=[]
  for op in b["ops"]:
   args=[env[n]for n in op["args"]];kind=op["op"]
   if kind=="call":
    fn=op["attrs"]["function"];value=("guard-opaque-return",fn,len(events),op["type"])
    if fn=="terror"and known_terror_zero:value=lit("u64",0)
    elif fn in choices:properties[value]=choices[fn]
    events.append(dict(callee=fn,whole=op["line"],arguments=args,result=value,partition=properties.get(value)))
   elif kind=="compare.gt"and args[1]==lit("u64",4)and args[0]in properties:
    assert "rank_gt4"in properties[args[0]];value=lit("bool",properties[args[0]]["rank_gt4"])
   else:
    zero={token:prop["zero"]for token,prop in properties.items()if"zero"in prop}
    value=symbolic_pure(op,args,zero)
   env[op["dst"]]=value;steps.append(dict(line=op["line"],arguments=args,result=value))
  trace.append(dict(block=at,whole=b["raw"],operations=steps));term=b["term"]
  if term["kind"]=="ret":
   assert len(term["values"])==1;value=env[term["values"][0]]
   if is_lit(value,"u64"):zero=value[2]==0
   else:assert value in properties and"zero"in properties[value];zero=properties[value]["zero"]
   return dict(partitions=choices,events=events,trace=trace,returned=value,return_is_zero=zero)
  if term["kind"]=="jump":dest,args=term["edges"][0]
  else:
   c=env[term["condition"]];assert is_lit(c,"bool");dest,args=term["edges"][0 if c[2]else 1]
  values=[env[n]for n in args];env={n:v for(n,t),v in zip(parsed["blocks"][dest]["params"],values)};at=dest
terror_rows=[]
for zero in(False,True):
 r=guard_path(gp["terror"],{"f64selection_low_state_word_r43_v1":{"zero":zero}})
 assert r["returned"]==lit("u64",0)
 assert [x["callee"]for x in r["events"]]==["f64selection_low_state_word_r43_v1"]+(["putw"]if zero else[])
 terror_rows.append(r)
valid_rows=[]
for prior_zero,rank_gt4,geometry_zero in itertools.product((False,True),repeat=3):
 r=guard_path(gp["valid"],{"rankn_previous_valid":{"zero":prior_zero},"f64selection_state_word_v1":{"rank_gt4":rank_gt4},"resize_inplace_geometry_admit_v1":{"zero":geometry_zero}},True)
 assert r["return_is_zero"]==(prior_zero or rank_gt4 or geometry_zero)
 assert [x["callee"]for x in r["events"]]==["rankn_previous_valid"]+([]if prior_zero else["dptr","f64selection_state_word_v1"]+(["terror"]if rank_gt4 else["resize_inplace_geometry_admit_v1"]))
 if not prior_zero:
  dptr_event,rank_event=r["events"][1:3]
  assert dptr_event["arguments"]==[("guard-input","valid",0,"mutbuf"),("guard-input","valid",1,"u64")]
  assert rank_event["arguments"]==[dptr_event["arguments"][0],dptr_event["result"]]
 if not r["return_is_zero"]:assert not prior_zero and not rank_gt4 and not geometry_zero
 valid_rows.append(r)
f32_rows=[]
for valid_zero,dtype_zero in itertools.product((False,True),repeat=2):
 r=guard_path(gp["valid_f32"],{"valid":{"zero":valid_zero},"tensor_dtype":{"zero":dtype_zero}},True)
 assert r["return_is_zero"]==(valid_zero or not dtype_zero)
 assert r["returned"]==lit("u64",0 if r["return_is_zero"]else 1)
 assert [x["callee"]for x in r["events"]]==["valid"]+([]if valid_zero else["tensor_dtype"]+([]if dtype_zero else["terror"]))
 if not valid_zero:assert r["events"][0]["arguments"]==r["events"][1]["arguments"]==[("guard-input","valid_f32",0,"mutbuf"),("guard-input","valid_f32",1,"u64")]
 f32_rows.append(r)
dtype=gp["tensor_dtype"];assert dtype["order"]==["b0"]
assert [(o["op"],o["args"],o["attrs"])for o in dtype["blocks"]["b0"]["ops"]]==[
 ("call",["v0","v1"],{"function":"dptr"}),("const",[],{"value":576}),("int.add.wrap",["v2","v3"],{}),("call",["v0","v4"],{"function":"r43_local_getw_alpha_f64_partition_r39_v1"})]
assert dtype["blocks"]["b0"]["term"]==dict(kind="ret",values=["v5"])


accessor_names=("f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_05")
normalized=[]
for n in accessor_names:
 body=guard_wholes[n]["whole_body"];assert body.count("fn "+n+"(")==1
 normalized.append(body.replace("fn "+n+"(","fn exact_unsigned_word(",1))
assert normalized[0]==normalized[1]==normalized[2]
rp=gp[accessor_names[0]];assert rp["order"]==["b0","b1","b2","b3"]
assert [(o["op"],o["args"],o["attrs"])for o in rp["blocks"]["b0"]["ops"]]==[("call",["v0","v1"],{"function":"object_address"}),("const",[],{"value":0})]
assert rp["blocks"]["b0"]["term"]==dict(kind="jump",edges=[("b1",["v0","v2","v3","v3"])])
assert [(o["op"],o["args"],o["attrs"])for o in rp["blocks"]["b1"]["ops"]]==[("const",[],{"value":8}),("compare.lt",["v7","v8"],{})]
assert rp["blocks"]["b1"]["term"]==dict(kind="branch",condition="v9",edges=[("b2",["v4","v5","v6","v7"]),("b3",["v4","v6"])])
assert [(o["type"],o["op"],o["args"],o["attrs"])for o in rp["blocks"]["b2"]["ops"]]==[
 ("u64","int.add.wrap",["v11","v13"],{}),("usize","int.cast",["v18"],{"mode":"wrap"}),("u8","buffer.load",["v10","v19"],{}),("u64","int.cast",["v20"],{"mode":"wrap"}),("u64","const",[],{"value":8}),("u64","int.mul.wrap",["v13","v22"],{}),("u64","int.shl.checked",["v21","v23"],{}),("u64","bit.or",["v12","v24"],{}),("u64","const",[],{"value":1}),("u64","int.add.wrap",["v13","v26"],{})]
assert rp["blocks"]["b2"]["term"]==dict(kind="jump",edges=[("b1",["v10","v11","v25","v27"])])
assert not rp["blocks"]["b3"]["ops"]and rp["blocks"]["b3"]["term"]==dict(kind="ret",values=["v16"])
raw_word=dict(whole_alpha_equal_only_fn_name=normalized[0],actual_whole_bodies={n:guard_wholes[n]for n in accessor_names},iteration_indices=list(range(8)),checked_shift_amounts=[8*i for i in range(8)],all_values_remain_arbitrary=True,object_address_call_unchanged_and_opaque=True,no_memory_test=True)
independent_guard=put(O/"INDEPENDENT_F32_SELF_GUARD_ALL_PARTITIONS.json",enc(dict(complete_guards=guard_wholes,types=guard_types,terror_two=terror_rows,valid_eight=valid_rows,valid_f32_four=f32_rows,raw_word_contract=raw_word,partitions=14,rank_descriptor_offset=0,dtype_descriptor_offset=576,nonzero_valid_f32_requires_same_node_rank_at_most4_and_dtype0=True,geometry_implementation_opaque_and_unchanged=True,no_representative_nonzero_value_used=True)))
# Rebind the exact prior six-stage context to both whole source trees.
context=j(H["existing_context_replay"]);assert context["original"]==CQ["existing_context"]
Traw=read(CQ["original_transform"]["path"],CQ["original_transform"]).decode()
tr=ast.parse(Traw);assert all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))for n in tr.body)
T=types.ModuleType("frozen_complete_six_stage_context");exec(compile(Traw,CQ["original_transform"]["path"],"exec"),T.__dict__)
context_rows={}
for n in names:
 row=context["full_replayed_context"][n];original=M.parse_source(common[RR])["definitions"][n].decode()
 assert row["whole_actual_common"]==original and row["whole_frozen_before"]==before[n]
 assert row["original_whole_context"]==NP["whole_actual_common_to_final_inverse"]["changed_functions"][n]
 assert row["prior_frozen_V8_change"]==VP["common_changed_functions"][n]
 projected,proof=T.full_local_cfg_projection(original)
 assert projected==before[n]and enc(proof)==enc(row["original_six_stage_effect_recomputed"])
 context_rows[n]=dict(whole_actual_common=original,whole_frozen_before=before[n],all_six_stages=proof,source_context=row["original_whole_context"],complete_projection_replayed=True)
contextpin=put(O/"INDEPENDENT_COMMON_TO_FROZEN_SIX_STAGE_CONTEXT.json",enc(dict(original=H["existing_context_replay"],functions=context_rows,existing_context_failure_preserved=history["context_adapter_failure"],no_original_failure_discarded=True)))
protected=j(H["preserved_public_components"])
for n,row in protected["components"].items():
 body=base["runtime"]["definitions"][n]
 assert body==final["runtime"]["definitions"][n]and pin(body)==row["whole"]and base["owners"][n]==row["owner"]and repr(base["runtime"]["signatures"][n])==row["ABI"]
assert len(protected["components"])==6 and len(protected["client14"])==14
for p,row in protected["client14"].items():assert row["whole_utf8"].encode()==clients[p]and row["pin"]==pin(clients[p])
scopeproof=put(O/"INDEPENDENT_COMPLETE_CALLERS_AND_OPAQUE_BOUNDARY.json",enc(dict(actual_callers=observed,complete_unchanged_guards_and_callers=guard_wholes,all_opaque_boundaries=opaque,independent_guard_proof=independent_guard,existing_six_stage_context=contextpin,all_original_prefix_b0_b3_bytes_exact=True,mixed_MSE_upper_caller_whole_untouched=True,preserved_six_NLL_components_and_clients=protected,no_F64_geometry_high_rank_VM_route_expanded_modified_or_executed=True)))
for root,rows in list(ns["directory_watch"].items()):
 ns["members"](root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
assert ns["directory_watch"]==j(H["directory_membership"])
for p,e in ns["watch"].items():read(p,e);assert watch[p]==e
membership=put(O/"ORIGINAL_COMPLETE_DIRECTORY_MEMBERSHIP_RECHECK.json",enc(ns["directory_watch"]))
finish_watch();count=len(watch);inputs=put(O/"ALL_INPUTS.json",enc(watch))
report=dict(status="PASS_INDEPENDENT_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_REVIEW",controller=cp,request=qp,original_handoff=q["handoff"],original_controller=H["controller"],original_request=H["request"],original_report=H["original_proof_report"],original_transform=H["transform"],original_verifier=H["independent_verifier"],original_guard_verifier=H["independent_guard_verifier"],all_seven_original_authorities=ap,original_failure_history=fp,original_full_controller_replay=replay,whole_controller_adapter=adapter,whole_source_double_inverse=whole,independent_all_u64_effects=independent_effect,independent_guard_proof=independent_guard,existing_context_replay=contextpin,complete_scope=scopeproof,all_inputs=inputs,input_count=count,directory_membership=membership,functions=4397,units=64,external_calls=24160,source_files=82,clients=14,parent_trees=2,old_ABIs_and_owners_preserved=4396,other_old_whole_functions_unchanged=4394,unchanged_other_units=63,owner=owner,owner_before=R["owner_before"],owner_after=caps[owner],new_helpers=1,old_changed=2,all_14_limits=M.LIMITS,arbitrary_mode_zero_nonzero_partition=True,cutpoint_comparisons=17,helper_blocks_covered=10,prefix_cases=12,guard_cases=14,all_opaque_returns_and_input_parameters_arbitrary=True,MSE_dense_branch_and_ordered_sum_unchanged=True,all_original_failures_preserved=True,no_original_process_restarted=True,no_candidate_tree_written=True,no_source_gate_ancestor_admission_cold_compiler_linker_native_or_Torch_execution=True,no_binary_candidate_composed=True,no_machine_capacity_or_behavioral_qualification=True,current_common_deficit_bytes_still=86016)
report["independent_reviewer_schema_repair"]=reviewer_history_pin
rp=put(O/"REPORT.json",enc(report))
print(json.dumps(dict(report=rp,all_inputs=inputs,controller=cp,request=qp,original_handoff=q["handoff"],functions=4397,external_calls=24160,independent_static_only=True),sort_keys=True),flush=True)
