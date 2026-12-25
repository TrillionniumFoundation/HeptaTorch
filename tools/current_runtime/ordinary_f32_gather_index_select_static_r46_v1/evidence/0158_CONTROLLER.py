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

import collections,itertools,re,io
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));directory_watch={};phases=[]
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("independent static review only",event))
 if event=="open":
  path,mode,flags=args;writing=(isinstance(mode,str)and any(c in mode for c in"wax+"))or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(path).absolute().is_relative_to(O)
 if event in("os.mkdir","os.remove","os.rmdir","os.chmod","os.chown","os.utime","os.truncate"):assert Path(args[0]).absolute().is_relative_to(O)
sys.addaudithook(audit)
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";PRE="tools/current_runtime/source/";BR="tools/current_runtime/build.py"
def j(e):return json.loads(read(e["path"],e))
def phase(s,**k):phases.append(dict(stage=s,**k));print(json.dumps(phases[-1],sort_keys=True),flush=True)
def refs(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x)and isinstance(x["path"],str)and x["path"].startswith("/"):read(x["path"],x)
  for v in x.values():refs(v)
 elif isinstance(x,list):
  for v in x:refs(v)
def pure_module(raw,name):
 tr=ast.parse(raw)
 for n in tr.body:
  assert isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))
  if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
 m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
def plain(v):
 if isinstance(v,dict):
  if all(isinstance(k,str)for k in v):return {k:plain(x)for k,x in v.items()}
  return {"arbitrary_symbol_domain_pairs":[[plain(k),plain(x)]for k,x in v.items()]}
 if isinstance(v,(list,tuple)):return [plain(x)for x in v]
 assert v is None or isinstance(v,(str,bool,int,float));return v
def verify_authority(role,row,live=False,allow_partial_pages=False):
 s=json.loads(row["status_raw"])if live else j(row["status"])
 pages=[json.loads(v)for v in row["pages_raw"]]if live else[j(e)for e in row["pages"]]
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 assert s["job_id"]==row["job_id"]and s["launch_nonce"]==row["nonce"]and s["exit_code"]==row["exit_code"]
 if live:
  root=Path(q["job_root"])/s["job_id"];raw={n:read(root/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
 else:raw={n:read(e["path"],e)for n,e in row["runtime_files"].items()}
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wi["job_id"]==s["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==s["launch_nonce"]
 assert ex["exit_code"]==s["exit_code"]and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 for sn in("stdout","stderr"):
  b=raw[sn+".log"];assert len(b)==s["log_bytes"][sn]["seen"]==s["log_bytes"][sn]["stored"]
  assert s["log_synced"][sn]and not s["log_truncated"][sn]and s["log_errors"][sn]is None
  offset=0
  for page in pages:
   assert page["job_id"]==s["job_id"];r=page[sn];c=bytes.fromhex(r["bytes_hex"])
   assert c==r["text"].encode()and r["offset"]==offset and len(c)==r["next_offset"]-offset and r["size"]==len(b)
   assert b[offset:r["next_offset"]]==c;offset=r["next_offset"]
  if not allow_partial_pages:assert offset==len(b)and pages[-1][sn]["eof"]
  else:assert offset<=len(b)
 code=req["args"][4].encode();assert req["args"][3]=="-c"and json.loads(raw["stdin.bin"])["program"].encode()==code
 if not live:assert read(row["controller"]["path"],row["controller"])==code
 copies={n:put(O/"authorities"/role/n,b)for n,b in raw.items()}
 statpin=put(O/"authorities"/role/"STATUS_RAW.json",row["status_raw"].encode()if live else read(row["status"]["path"],row["status"]))
 pagepins=[put(O/"authorities"/role/("READ_PAGE_"+str(i)+".json"),row["pages_raw"][i].encode()if live else read(row["pages"][i]["path"],row["pages"][i]))for i in range(len(pages))]
 return dict(job_id=s["job_id"],nonce=s["launch_nonce"],exit_code=s["exit_code"],controller=put(O/"authorities"/role/"CONTROLLER.py",code),runtime_files=copies,status=statpin,pages=pagepins,whole_runtime_logs_read_and_bound=True,pages_complete=not allow_partial_pages),raw
def text_inverse(record):
 work=record["whole_before"]
 for e in record["edits"]:
  assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
 assert work==record["whole_after"]
 for e in reversed(record["edits"]):
  if "after_positions"in e:
   for pos in reversed(e["after_positions"]):
    assert work[pos:pos+len(e["after"])]==e["after"];work=work[:pos]+e["before"]+work[pos+len(e["after"]):]
  else:
   assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
 assert work==record["whole_before"]
 return True
def main():
 H=j(q["handoff"]);refs(H);R=j(H["original_proof_report"]);D=j(H["full_delta"]);Q=j(H["request"]);P=j(H["base_plan"]);IV=j(H["complete_double_parent_inverse"]);IR=j(H["original_intake"])
 assert(H["functions"],H["units"],H["external_calls"])==(4397,64,24151)and H["no_source_cold_native_or_Torch"]
 assert H["all_original14_limits"]==q["limits"]and len(q["limits"])==14
 for e in(H["all_inputs"],H["seal_inputs"]):
  for path,pinrow in j(e).items():read(path,pinrow);assert watch[path]==pinrow
 allart=j(H["all_artifacts"]);refs(allart);failure=j(H["complete_failure_history"]);refs(failure)
 A=j(H["authorities"]);assert set(A)=={"controlflow_screen_v1","controlflow_screen_v2","held_bernoulli_intake","pair_intake","proof_v1","proof_v2"}
 authorities={}
 for role,row in A.items():
  authorities[role],raw=verify_authority(role,row)
  if role=="controlflow_screen_v1":assert row["exit_code"]==1 and not raw["stdout.log"]and b"v0:readbuf"in raw["stderr.log"]
  elif role=="proof_v1":assert row["exit_code"]==1 and b"KeyError: 'gather'"in raw["stderr.log"]
  else:assert row["exit_code"]==0 and raw["stderr.log"]==b""
 for role,row in q["live_authorities"].items():authorities[role],_=verify_authority(role,row,True)
 phase("original_six_jobs_two_failures_and_seal_full_logs_preserved",original_jobs=6,original_failures=2)
 original=read(H["controller"]["path"],H["controller"]).decode()
 tr=ast.parse(original);oldput=next(ast.get_source_segment(original,n)for n in tr.body if isinstance(n,ast.FunctionDef)and n.name=="put")
 newput='def put(p,b):\n p=Path(p);assert p.is_file()and read(p)==b,str(p)\n original_replay_outputs[str(p)]=pin(b);return dict(path=str(p),**pin(b))'
 edits=[{"before":oldput,"after":newput,"count":1},{"before":'O.mkdir(parents=True,exist_ok=False)',"after":'assert O.is_dir()',"count":1}]
 replay=original
 for e in edits:assert replay.count(e["before"])==e["count"];replay=replay.replace(e["before"],e["after"])
 rev=replay
 for e in reversed(edits):assert rev.count(e["after"])==e["count"];rev=rev.replace(e["after"],e["before"])
 assert rev==original
 ns={"__name__":"frozen_static_readonly_replay","original_replay_outputs":{}}
 oq=dict(Q,program=original);oldin,oldout,olderr=sys.stdin,sys.stdout,sys.stderr;capout,caperr=io.StringIO(),io.StringIO()
 try:
  sys.stdin=io.StringIO(json.dumps(oq));sys.stdout=capout;sys.stderr=caperr
  exec(compile(replay,"frozen_indexed_copy_producer_readonly","exec"),ns)
 finally:
  ns["O"]=O;sys.stdin,sys.stdout,sys.stderr=oldin,oldout,olderr
 rawout=capout.getvalue().encode();rawerr=caperr.getvalue().encode()
 assert rawout==read(A["proof_v2"]["runtime_files"]["stdout.log"]["path"],A["proof_v2"]["runtime_files"]["stdout.log"])and rawerr==b""
 for path,e in ns["watch"].items():read(path,e);assert watch[path]==e
 replaypin=put(O/"ORIGINAL_PRODUCER_READONLY_REPLAY.json",enc(dict(original=H["controller"],whole_before=original,whole_after=replay,edits=edits,all_outputs_compared_byte_for_byte=ns["original_replay_outputs"],stdout=put(O/"original-replay.stdout",rawout),stderr=put(O/"original-replay.stderr",rawerr),two_IO_adaptations_only=True,audit_hook_unchanged_and_outer_readonly_audit_enforced=True)))
 phase("original_producer_complete_static_replay",outputs=len(ns["original_replay_outputs"]),stdout_bytes=len(rawout),two_IO_changes_only=True)
 C=read(Q["reused_static_controller"]["path"],Q["reused_static_controller"]).decode();tree=ast.parse(C)
 names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps","reverse_stage"}
 functions={n.name:ast.get_source_segment(C,n)+"\n"for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names}
 assert set(functions)==names
 for code in functions.values():exec(compile(code,"unchanged_static_source_utility","exec"),globals())
 VP=j(P["frozen_V8_plan"]);frame=read(VP["original_framing_functions"]["path"],VP["original_framing_functions"])
 assert all(isinstance(n,ast.FunctionDef)for n in ast.parse(frame).body)
 exec(compile(frame,"unchanged_source_frames","exec"),globals())
 CS,common,client=source_bytes(P["actual_common4392"]);assert pin(common[BR])==Q["builder"]
 M=types.ModuleType("complete_frozen_source_parser");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
 base,bc,defs=mapped_forward(M,common,client,P["whole_actual_common_to_final_inverse"],RR,PRE)
 assert bc==client and {r:pin(b)for r,b in base.items()}==P["final82"]
 back,backc,_=mapped_inverse(M,base,client,P["whole_actual_common_to_final_inverse"],RR,PRE);assert back==common and backc==client
 CP,CU,CSM,CO=checkmem(M,common,"actual-common4392");BP,BU,BS,BO=checkmem(M,base,"frozen-V8-NLL4396")
 assert CP["functions"]==4392 and BP["functions"]==4396 and calls(M,BU)==24165 and defs==BP["definitions"]
 final,fc,fd=mapped_forward(M,base,client,IV["frozen_V8_NLL4396"],RR,PRE)
 final2,fc2,fd2=mapped_forward(M,common,client,IV["actual_common4392"],RR,PRE)
 assert final2==final and fc2==fc==client and fd2==fd
 assert {r:pin(b)for r,b in final.items()}==D["final82"]and{r:pin(b)for r,b in client.items()}==D["client14"]
 for label,src in(("frozen_V8_NLL4396",base),("actual_common4392",common)):
  prior,cl,_=mapped_inverse(M,final,client,IV[label],RR,PRE);assert prior==src and cl==client
  again,cl2,_=mapped_forward(M,prior,cl,IV[label],RR,PRE);assert again==final and cl2==client
 assert reverse_stage(final,D["stage"])==base
 FP,FU,FS,FO=checkmem(M,final,"final-indexed-copy4397")
 assert FP["functions"]==4397 and calls(M,FU)==24151 and len(FU)==64 and FS==D["source_summary"]
 assert M.LIMITS==Q["limits"]==q["limits"]and FS["module_dependencies"]==BS["module_dependencies"]
 names=("gather","typed_index_select_previous");hn="capacity_f32_indexed_copy_body_r46_v1"
 assert{n for n,b in BP["definitions"].items()if FP["definitions"][n]!=b}==set(names)
 assert set(FP["definitions"])-set(BP["definitions"])=={hn}
 for n in BP["definitions"]:assert FP["signatures"][n]==BP["signatures"][n]and FO[n]==BO[n]
 bu=unit_records(BU);fu=unit_records(FU)
 assert{n for n in bu if bu[n][1]!=fu[n][1]}=={"scan3920v1_19"}
 for n in bu:assert bu[n][2]["imports"]==fu[n][2]["imports"]
 assert count_caps(FU)==D["unit_capacities"]and count_caps(FU)["scan3920v1_19"]==H["owner_after"]
 assert count_caps(BU)["scan3920v1_19"]==H["owner_before"]
 phase("both_complete82_client14_roundtrips_and_all_typed_owners_limits",functions=4397,external_calls=24151,unchanged_other_units=63)

 before={n:read(H["whole_functions"]["before"][n]["path"],H["whole_functions"]["before"][n]).decode()for n in names}
 after={n:read(H["whole_functions"]["after"][n]["path"],H["whole_functions"]["after"][n]).decode()for n in names}
 helper=read(H["whole_functions"]["new"][hn]["path"],H["whole_functions"]["new"][hn]).decode()
 for n in names:
  assert before[n].encode()==BP["definitions"][n]and after[n].encode()==FP["definitions"][n]
  row=IR["selected"][n];assert read(row["file"]["path"],row["file"])==before[n].encode()==row["body"].encode()
  assert BO[n]==row["owner"]and repr(BP["signatures"][n])==row["ABI"]
 assert helper.encode()==FP["definitions"][hn]and FO[hn]=="scan3920v1_19"
 scope=j(H["complete_scope"]);bodies={}
 for n,row in scope["whole_existing_guards_and_callers"].items():
  assert BP["definitions"][n].decode()==row["whole_body"]and FP["definitions"][n]==BP["definitions"][n]
  assert pin(BP["definitions"][n])==row["pin"]and BO[n]==row["owner"]and repr(BP["signatures"][n])==row["typed_ABI"]
  bodies[n]=row["whole_body"]
 alias="r43_local_getw_scan3920v1_05";assert FP["definitions"][alias]==BP["definitions"][alias];bodies[alias]=BP["definitions"][alias].decode()
 actual_callers={}
 for n in names:
  old=unit_callers(M,BU,n);new=unit_callers(M,FU,n);assert old==new
  expected={r["owner"]+"::"+r["name"]:r for r in IR["selected"][n]["callers"]};assert set(old)==set(expected)
  details={}
  for key,row in old.items():
   owner,fn=key.split("::",1);bd=bu[owner][2]["definitions"][fn];er=expected[key]
   assert pin(bd)==er["pin"]and row["call_count"]==er["call_count"]and row["typed_ABI"]==er["ABI"]
   assert bd==fu[owner][2]["definitions"][fn]==read(IR["callers"][key]["file"]["path"],IR["callers"][key]["file"])
   details[key]=dict(row,whole_body=bd.decode())
  actual_callers[n]=details
 assert set(actual_callers[names[0]])=={"scan3920v1_19::gather_command"}
 assert set(actual_callers[names[1]])=={"scan3920v1_19::index_select"}
 hc=unit_callers(M,FU,hn)
 assert set(hc)=={"scan3920v1_19::"+n for n in names}and all(r["call_count"]==1 for r in hc.values())
 for n,row in scope["opaque_unchanged_boundaries"].items():
  assert FP["definitions"][n]==BP["definitions"][n]and pin(FP["definitions"][n])==row["pin"]and FO[n]==row["owner"]
 context=j(scope["existing_common_to_frozen_context"]);assert set(context)==set(names)
 for n,row in context.items():
  assert row["whole_actual_common"].encode()==CP["definitions"][n]and row["whole_frozen_4396"]==before[n]
  if row["whole_identity"]:assert row["whole_actual_common"]==row["whole_frozen_4396"]
  else:assert row["existing_complete_context"]==P["whole_actual_common_to_final_inverse"]["changed_functions"][n]
 originalI=read(Q["original_typed_parser"]["path"],Q["original_typed_parser"])
 assert originalI==read(D["original_typed_parser"]["path"],D["original_typed_parser"])
 parser_inverse=j(H["typed_parser_whole_inverse"]);a,b=parser_inverse["before"],parser_inverse["after"]
 assert parser_inverse["whole_before"]==originalI.decode()and originalI.decode().count(a)==1
 assert originalI.decode().replace(a,b)==parser_inverse["whole_after"]and parser_inverse["whole_after"].replace(b,a)==originalI.decode()
 Iraw=read(H["typed_parser_readbuf"]["path"],H["typed_parser_readbuf"]);assert Iraw.decode()==parser_inverse["whole_after"]
 I=pure_module(Iraw.decode(),"fixed_readbuf_syntax_parser_only")
 Eraw=read(q["unchanged_independent_interpreter"]["path"],q["unchanged_independent_interpreter"]);E=pure_module(Eraw.decode(),"precision_independent_symbolic_interpreter")
 ep=put(O/"INDEPENDENT_INDEXED_COPY_ALL_U64_CHECKER.py",q["independent_engine"].encode());E2=pure_module(q["independent_engine"],"precision_independent_indexed_copy_relations")
 independent=E2.verify(I,E,before,after,helper,bodies,FP["signatures"])
 effectpin=put(O/"INDEPENDENT_ALL_U64_EFFECT_AND_GUARD_PROOF.json",enc(plain(independent)))
 assert len(independent["all_24_helper_blocks"])==24 and independent["cutpoint_count"]==31
 assert all(len(x["prefix"]["partitions"])==2 for x in independent["functions"].values())
 assert len(independent["guards"]["terror_two_partitions"])==2 and len(independent["guards"]["valid_eight_partitions"])==8 and len(independent["guards"]["valid_f32_four_partitions"])==4
 scopepin=put(O/"INDEPENDENT_ACTUAL_CALLERS_AND_SELF_SCOPE.json",enc(dict(actual_callers=actual_callers,new_helper_callers=hc,
  complete_guard_bodies=bodies,guard_body_pins={n:dict(owner=BO[n],ABI=repr(BP["signatures"][n]),**pin(b.encode()))for n,b in bodies.items()},
  all_whole_opaque_boundaries=scope["opaque_unchanged_boundaries"],all_upper_mixed_route_bodies_unchanged=True,
  same_input_self_valid_f32_before_helper=True,rank_domain_closed=[0,4],dtype_word=0,
  unchanged_existing_common_to_frozen_context=context,complete_source_frames_forward_and_inverse_checked=True,
  upper_F64_and_half_routes_are_unchanged_opaque_not_new_scope=True,geometry_body_not_expanded=True)))
 phase("independent_all_u64_effects_and_full_scope",body_cutpoints=31,prefix_cases_each=2,helper_blocks=24,guard_partitions=14)
 fixed=j(H["preserved_public_components"])
 for n,row in fixed["components"].items():
  assert pin(BP["definitions"][n])==row["whole"]and FP["definitions"][n]==BP["definitions"][n]and FO[n]==row["owner"]
 for rel,row in fixed["client14"].items():assert row["whole_utf8"].encode()==client[rel]and row["pin"]==pin(client[rel])
 T=read(H["transform"]["path"],H["transform"]);V=read(H["independent_verifier"]["path"],H["independent_verifier"]);GV=read(H["independent_guard_verifier"]["path"],H["independent_guard_verifier"])
 assert T.decode()==Q["transform"]and V.decode()==Q["verifier"]and GV.decode()==Q["guard_verifier"]
 repair=j(failure["complete_parser_controller_and_request_inverse"]);pr=j(repair["parser_inverse"]);a,b=pr["edit"]
 assert pr["before"].count(a)==1 and pr["before"].replace(a,b)==pr["after"]and pr["after"].replace(b,a)==pr["before"]
 assert pr["before"]==parser_inverse["whole_before"]and pr["after"]==parser_inverse["whole_after"]
 assert read(pr["old"]["path"],pr["old"]).decode()==pr["before"]and read(pr["new"]["path"],pr["new"]).decode()==pr["after"]
 for label,role in(("before","controlflow_screen_v1"),("after","controlflow_screen_v2")):
  assert repair["controller_"+label].encode()==read(A[role]["controller"]["path"],A[role]["controller"])
  ar=json.loads(read(A[role]["runtime_files"]["stdin.bin"]["path"],A[role]["runtime_files"]["stdin.bin"]))
  qr=json.loads(repair["request_before"])if label=="before"else repair["request_after"]
  assert {k:v for k,v in ar.items()if k!="program"}==qr
 gi=j(H["guard_verifier_wording_inverse"]);assert text_inverse(gi)and gi["whole_after"]==GV.decode()
 pi=j(H["controller_template_inverse"]);assert text_inverse(pi)and pi["whole_after"]==original
 fri=j(failure["proof_assertion_complete_controller_and_request_inverse"]);a,b=fri["one_assertion"]
 assert fri["whole_controller_before"].count(a)==1 and fri["whole_controller_before"].replace(a,b)==fri["whole_controller_after"]==original
 assert fri["whole_controller_after"].count(b)==1 and fri["whole_controller_after"].replace(b,a)==fri["whole_controller_before"]
 oq=json.loads(fri["whole_request_before"]);nq=json.loads(fri["whole_request_after"]);assert nq==Q
 for k in("transform","verifier","guard_verifier","base_plan","base_report","builder","limits","scope","screen","intake","original_transform","original_typed_parser"):assert oq[k]==nq[k],k
 assert set(k for k in oq if oq[k]!=nq.get(k))=={"output","controller_derivation","existing_jobs"}and set(nq)-set(oq)=={"original_proof_failure","preparation_repair"}
 assert j(nq["original_proof_failure"])["error"]=="'gather'"
 assert fri["whole_controller_before"].encode()==read(A["proof_v1"]["controller"]["path"],A["proof_v1"]["controller"])
 assert json.loads(read(A["proof_v1"]["runtime_files"]["stdin.bin"]["path"],A["proof_v1"]["runtime_files"]["stdin.bin"]))==dict(oq,program=fri["whole_controller_before"])
 assert failure["held_bernoulli_scope"]["status"]=="HOLD_NOT_SELECTED_OR_TRANSFORMED"and failure["held_bernoulli_scope"]["no_scope_qualification"]
 treepin=put(O/"COMPLETE_DUAL_PARENT_SOURCE_REVIEW.json",enc(dict(
  common_source=P["actual_common4392"],static_parent=H["base_plan"],whole_parent_inverses=H["complete_double_parent_inverse"],stage=H["full_delta"],
  source82={r:pin(b)for r,b in final.items()},client14={r:pin(b)for r,b in client.items()},source_summary=FS,
  both_parent82_14_forward_reverse_repeated_exact=True,base_common_roundtrip_exact=True,
  all_4396_old_ABI_owner_unchanged=True,old_changed=list(names),added=[hn],owner=FO[hn],
  unchanged_4394_other_bodies=True,unchanged_63_other_units=True,all_typed_imports_identical=True,module_dependencies=FS["module_dependencies"],
  all14_limits=M.LIMITS,original_source_utilities=Q["reused_static_controller"],full_unchanged_static_functions=functions,framing_source=VP["original_framing_functions"],
  owner_before=count_caps(BU)["scan3920v1_19"],owner_after=count_caps(FU)["scan3920v1_19"],
  final_functions=4397,final_external_calls=24151,no_candidate_tree_created=True)))
 ap=put(O/"AUTHORITIES.json",enc(authorities))
 failpin=put(O/"ALL_ORIGINAL_FAILURES_AND_REPAIRS.json",enc(dict(original=H["complete_failure_history"],
  original_readbuf_parser_failure=authorities["controlflow_screen_v1"],original_screen_lookup_failure=authorities["proof_v1"],
  parser_repair=repair,proof_request_controller_repair=fri,whole_controller_template_inverse=H["controller_template_inverse"],
  guard_owner_wording_inverse=H["guard_verifier_wording_inverse"],typed_parser_inverse=H["typed_parser_whole_inverse"],
  held_bernoulli_scope=failure["held_bernoulli_scope"],unlaunched_errors=failure["unlaunched_tool_construction_errors"],
  all_complete_frozen_H_and_repair_bytes_preserved=True,no_new_source_cold_or_behavior=True)))
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();dp=put(O/"DIRECTORY_MEMBERSHIP.json",enc(directory_watch));count=len(watch);ip=put(O/"ALL_INPUTS.json",enc(watch))
 result=dict(status="PASS_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_ALL_U64_AND_DUAL_PARENT_REVIEW",controller=cp,request=qp,creator_handoff=q["handoff"],
  original_producer_replay=replaypin,independent_checker=ep,unchanged_independent_interpreter=q["unchanged_independent_interpreter"],independent_effect_guard_proof=effectpin,scope=scopepin,complete_tree=treepin,
  original_transform=H["transform"],original_verifier=H["independent_verifier"],original_guard_verifier=H["independent_guard_verifier"],
  whole_functions=H["whole_functions"],authorities=ap,failures=failpin,all_inputs=ip,input_count=count,directory_membership=dp,
  functions=4397,units=64,external_calls=24151,source_files=82,clients=14,body_cutpoints=31,prefix_cases_per_wrapper=2,helper_blocks=24,guard_partitions=14,
  original_jobs=6,original_failures=2,original_producer_outputs=len(ns["original_replay_outputs"]),original_stdout_bytes=len(rawout),
  all_original_uint64_preserved=True,all_original_old_ABIs_owners_imports_DAG_and14_limits_preserved=True,
  no_source_admission_or_ancestor_execution=True,no_cold_or_native_or_Torch_execution=True,no_capacity_or_behavior_qualification=True,
  retained_actual_common_deficit_bytes=86016,geometry_opaque_and_upper_mixed_routes_whole_unchanged=True)
 rp=put(O/"REPORT.json",enc(result));phase("complete_independent_static_review_sealed",inputs=count)
 return dict(report=rp,all_inputs=ip,effect=effectpin,scope=scopepin,complete_tree=treepin,authorities=ap,functions=4397,external_calls=24151,static_only=True)
try:
 r=main();print(json.dumps(dict(result=r),sort_keys=True),flush=True)
except Exception as e:
 f=dict(status="FAIL_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_REVIEW",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),phases=phases,no_source_cold_native_or_Torch=True)
 fp=put(O/"FAILURE.json",enc(f));put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp,error=f["error"]),sort_keys=True),file=sys.stderr,flush=True);raise
