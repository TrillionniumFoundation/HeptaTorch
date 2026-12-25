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

def verify_nan_authority(role,row,live=False):
 if live:
  st=json.loads(row["status_raw"]);pages=[json.loads(x)for x in row["pages_raw"]]
  raw={n:read(Path(q["job_root"])/st["job_id"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")};exitcode=row["expected_exit"]
 else:
  st=j(row["status"]);pages=j(row["pages"]);raw={n:read(e["path"],e)for n,e in row["complete_six_files"].items()};exitcode=row["expected_exit"]
  assert st["job_id"]==row["job_id"]and st["launch_nonce"]==row["launch_nonce"]
 assert st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]and not st["timed_out"]and not st["cancelled"]and st["exit_code"]==exitcode
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wi["job_id"]==st["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==st["launch_nonce"]
 assert ex["exit_code"]==exitcode and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 for stream in("stdout","stderr"):
  b=raw[stream+".log"];assert len(b)==st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]and st["log_synced"][stream]and not st["log_truncated"][stream]and st["log_errors"][stream]is None
  at=0
  for page in pages:
   assert page["job_id"]==st["job_id"];z=page[stream];part=bytes.fromhex(z["bytes_hex"])
   assert part==z["text"].encode()and z["offset"]==at and z["next_offset"]==at+len(part)and z["size"]==len(b)and b[at:at+len(part)]==part;at+=len(part)
  assert at==len(b)and pages[-1][stream]["eof"]
 assert req["args"][:4]==["-I","-B","-S","-c"]
 code=req["args"][4];stdin=json.loads(raw["stdin.bin"]);assert stdin["program"]==code
 files={n:put(O/"authorities"/role/n,b)for n,b in raw.items()}
 return dict(job_id=st["job_id"],nonce=st["launch_nonce"],exit_code=exitcode,runtime_files=files,status=put(O/"authorities"/role/"STATUS.json",enc(st)),pages=put(O/"authorities"/role/"PAGES.json",enc(pages)),controller=put(O/"authorities"/role/"CONTROLLER.py",code.encode()),complete_streams=True),raw
def main():
 prior_authority,prior_raw=verify_nan_authority("reviewer_v1_failure",q["prior_review_failure"],True)
 oldc=json.loads(prior_raw["request.json"])["args"][4];assert oldc==q["prior_controller"]
 assert prior_authority["exit_code"]==1 and b'AssertionError'in prior_raw["stderr.log"]
 work=oldc
 for e in q["reviewer_whole_edits"]:
  assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
 assert work==q["program"]
 for e in reversed(q["reviewer_whole_edits"]):
  assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
 assert work==oldc
 prevfail=put(O/"prior-reviewer-failure"/"FAILURE.json",read(q["prior_failure"]["path"],q["prior_failure"]))
 previnputs=put(O/"prior-reviewer-failure"/"FAILURE_INPUTS.json",read(q["prior_failure_inputs_path"]))
 prior_record=put(O/"PRIOR_REVIEWER_FAILURE_AND_WHOLE_REPAIR.json",enc(dict(authority=prior_authority,failure=prevfail,failure_inputs=previnputs,whole_before=oldc,whole_after=q["program"],edits=q["reviewer_whole_edits"],original_request_utf8=prior_raw["stdin.bin"].decode(),current_request=q,reason="The original archived error is TypeError from json.loads(dict); the review v1 wrongly expected SyntaxError. Only the review classifier and this complete preservation were repaired. No product or original history changed.")))
 H=j(q["handoff"]);refs(H);R=j(H["report"]);D=j(H["full_delta"]);Q=j(H["request"]);P=j(R["base_plan"]);IV=j(H["complete_double_parent_inverse"]);IR=j(R["original_intake"]);SR=j(R["original_screen"])
 assert(H["status"],R["functions"],R["units"],R["external_calls"])==("SEALED_STATIC_SELF_GUARDED_F32_NAN_PRELU_OUTPUT_SHARING",4397,64,24161)
 assert H["no_source_cold_native_Torch_or_ancestor_execution"]and H["no_machine_or_behavior_qualification"]and R["all_original14_limits"]==q["limits"]and len(q["limits"])==14
 for record in(H["all_inputs"],H["proof_inputs"]):
  for path,row in j(record).items():read(path,row);assert watch[path]==row
 A=j(H["authorities"]);assert set(A)=={"new_static_proof","old_intake","old_screen_failure","old_screen_final"}
 authorities={};raws={}
 for role,row in A.items():
  authorities[role],raws[role]=verify_nan_authority(role,row)
  assert row["expected_exit"]==(1 if role=="old_screen_failure"else 0)
  if role=="old_screen_failure":assert not raws[role]["stdout.log"]and pin(raws[role]["stderr.log"])=={"bytes":496,"sha256":"a9cbd1f8d8b2d29d32bcfdcd1438b156f82c7592883e0188a4f1e94bc9e9aa43"}and b"TypeError: the JSON object must be str, bytes or bytearray, not dict\n"in raws[role]["stderr.log"]
  else:assert raws[role]["stderr.log"]==b""
 for role,row in q["live_authorities"].items():authorities[role],raws[role]=verify_nan_authority(role,row,True)
 assert len(authorities)==5
 phase("four_original_jobs_recorded_TypeError_and_seal_complete")
 original=read(H["controller"]["path"],H["controller"]).decode();assert original==json.loads(raws["new_static_proof"]["request.json"])["args"][4]
 original_stdin=raws["new_static_proof"]["stdin.bin"];oi=json.loads(original_stdin)
 assert oi["program"]==original and {k:v for k,v in oi.items()if k!="program"}==Q
 tree=ast.parse(original);oldput=next(ast.get_source_segment(original,n)for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="put")
 newput='def put(p,b):\n p=Path(p);assert p.is_file()and read(p)==b,str(p)\n original_replay_outputs[str(p)]=pin(b);return dict(path=str(p),**pin(b))'
 edits=[dict(before=oldput,after=newput,count=1),dict(before="O.mkdir(parents=True,exist_ok=False)",after="assert O.is_dir()",count=1)]
 replay=original
 for e in edits:assert replay.count(e["before"])==e["count"];replay=replay.replace(e["before"],e["after"])
 inv=replay
 for e in reversed(edits):assert inv.count(e["after"])==e["count"];inv=inv.replace(e["after"],e["before"])
 assert inv==original
 ns={"__name__":"nan_prelu_frozen_static_readonly_replay","original_replay_outputs":{}}
 oldin,oldout,olderr=sys.stdin,sys.stdout,sys.stderr;out,err=io.StringIO(),io.StringIO()
 try:
  sys.stdin=io.StringIO(original_stdin.decode());sys.stdout=out;sys.stderr=err
  exec(compile(replay,"frozen_nan_prelu_static_producer_readonly","exec"),ns)
 finally:
  ns["O"]=O;sys.stdin,sys.stdout,sys.stderr=oldin,oldout,olderr
 assert out.getvalue().encode()==raws["new_static_proof"]["stdout.log"]and err.getvalue().encode()==raws["new_static_proof"]["stderr.log"]==b""
 for path,row in ns["watch"].items():read(path,row);assert watch[path]==row
 replaypin=put(O/"ORIGINAL_PRODUCER_READONLY_REPLAY.json",enc(dict(original=H["controller"],whole_before=original,whole_after=replay,edits=edits,raw_original_stdin=put(O/"original-replay.stdin",original_stdin),all_outputs_compared=ns["original_replay_outputs"],stdout=put(O/"original-replay.stdout",out.getvalue().encode()),stderr=put(O/"original-replay.stderr",err.getvalue().encode()),only_two_IO_changes=True)))
 phase("original_static_producer_full_outputs_and_raw_stdin_replayed",outputs=len(ns["original_replay_outputs"]),stdout_bytes=len(out.getvalue().encode()))
 C=read(Q["reused_static_controller"]["path"],Q["reused_static_controller"]).decode();ct=ast.parse(C)
 utility_names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps","reverse_stage"}
 functions={n.name:ast.get_source_segment(C,n)+"\n"for n in ct.body if isinstance(n,ast.FunctionDef)and n.name in utility_names};assert set(functions)==utility_names
 for code in functions.values():exec(compile(code,"whole_original_static_utility","exec"),globals())
 VP=j(P["frozen_V8_plan"]);frame=read(VP["original_framing_functions"]["path"],VP["original_framing_functions"])
 assert all(isinstance(n,ast.FunctionDef)for n in ast.parse(frame).body);exec(compile(frame,"whole_original_static_frames","exec"),globals())
 CS,common,client=source_bytes(P["actual_common4392"]);assert pin(common[BR])==Q["builder"]
 M=types.ModuleType("fixed_parser_only");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
 base,bc,bd=mapped_forward(M,common,client,P["whole_actual_common_to_final_inverse"],RR,PRE)
 assert bc==client and {r:pin(b)for r,b in base.items()}==P["final82"]and{r:pin(b)for r,b in client.items()}==P["clients14"]
 back,bcl,_=mapped_inverse(M,base,client,P["whole_actual_common_to_final_inverse"],RR,PRE);assert back==common and bcl==client
 CP,CU,CSM,CO=checkmem(M,common,"actual-common4392");BP,BU,BS,BO=checkmem(M,base,"frozen-V8-NLL4396")
 assert CP["functions"]==4392 and BP["functions"]==4396 and calls(M,BU)==24165 and bd==BP["definitions"]
 final,fc,fd=mapped_forward(M,base,client,IV["frozen_V8_NLL4396"],RR,PRE)
 other,oc,od=mapped_forward(M,common,client,IV["actual_common4392"],RR,PRE);assert final==other and fc==oc==client and fd==od
 assert {r:pin(b)for r,b in final.items()}==D["final82"]and{r:pin(b)for r,b in client.items()}==D["client14"]
 for label,src in(("frozen_V8_NLL4396",base),("actual_common4392",common)):
  prior,cl,_=mapped_inverse(M,final,client,IV[label],RR,PRE);assert prior==src and cl==client
  again,acl,_=mapped_forward(M,prior,cl,IV[label],RR,PRE);assert again==final and acl==client
 assert reverse_stage(final,D["stage"])==base
 FP,FU,FS,FO=checkmem(M,final,"nan-prelu-static4397");names=("native_f32_nan_to_num","native_f32_prelu");hn="capacity_f32_nan_prelu_output_body_r46_v1"
 assert FP["functions"]==4397 and calls(M,FU)==24161 and len(FU)==64 and FS==D["source_summary"]
 assert M.LIMITS==Q["limits"]==q["limits"]and FS["module_dependencies"]==BS["module_dependencies"]
 assert {n for n,b in BP["definitions"].items()if FP["definitions"][n]!=b}==set(names)and set(FP["definitions"])-set(BP["definitions"])=={hn}
 for n in BP["definitions"]:assert FP["signatures"][n]==BP["signatures"][n]and FO[n]==BO[n]
 bu,fu=unit_records(BU),unit_records(FU);assert {n for n in bu if bu[n][1]!=fu[n][1]}=={"scan3920v1_16"}
 for n in bu:assert bu[n][2]["imports"]==fu[n][2]["imports"]
 assert count_caps(FU)==D["unit_capacities"]and count_caps(FU)["scan3920v1_16"]==R["owner_after"]and count_caps(BU)["scan3920v1_16"]==R["owner_before"]
 phase("complete_double_parent82_client14_inverse_and_4396_ABI_owner_DAG_limits",functions=4397,external_calls=24161,other_units=63)

 before={n:read(H["all_whole_functions"]["before"][n]["path"],H["all_whole_functions"]["before"][n]).decode()for n in names}
 after={n:read(H["all_whole_functions"]["after"][n]["path"],H["all_whole_functions"]["after"][n]).decode()for n in names}
 helper=read(H["all_whole_functions"]["new"][hn]["path"],H["all_whole_functions"]["new"][hn]).decode()
 for n in names:assert before[n].encode()==BP["definitions"][n]and after[n].encode()==FP["definitions"][n]and BO[n]==FO[n]=="scan3920v1_16"
 assert helper.encode()==FP["definitions"][hn]and FO[hn]=="scan3920v1_16"
 original18=j(H["original18_scope"]);assert len(original18)==18
 for n,row in original18.items():
  assert row["whole_body"].encode()==BP["definitions"][n]==read(row["file"]["path"],row["file"])
  assert row["owner"]==BO[n]and row["ABI"]==repr(BP["signatures"][n])and IR["rows"][n]==SR["original_whole_functions"][n]
  if n not in names:assert FP["definitions"][n]==BP["definitions"][n]
 scope=j(H["complete_scope"]);bodies={}
 for n,row in scope["whole_existing_guards_and_callers"].items():
  assert row["whole_body"].encode()==BP["definitions"][n]==FP["definitions"][n]and row["pin"]==pin(BP["definitions"][n])
  assert row["owner"]==BO[n]and row["typed_ABI"]==repr(BP["signatures"][n]);bodies[n]=row["whole_body"]
 accessor="r43_local_getw_scan3920v1_05";assert FP["definitions"][accessor]==BP["definitions"][accessor];bodies[accessor]=BP["definitions"][accessor].decode()
 actual_callers={}
 for n in names:
  old,new=unit_callers(M,BU,n),unit_callers(M,FU,n);assert old==new==IR["rows"][n]["callers"]
  assert scope["complete_actual_callers"][n]["before"]==old and scope["complete_actual_callers"][n]["after"]==new
  details={}
  for key,row in old.items():
   owner,fn=key.split("::",1);b=bu[owner][2]["definitions"][fn];assert b==fu[owner][2]["definitions"][fn]==read(IR["rows"][fn]["file"]["path"],IR["rows"][fn]["file"])
   assert row["whole"]==pin(b)and scope["complete_actual_callers"][n]["complete_actual_callers"][key]["whole_body"].encode()==b
   details[key]=dict(row,whole_body=b.decode())
  actual_callers[n]=details
 assert set(actual_callers[names[0]])=={"scan3920v1_16::celu_previous_parameterized_unary"}and set(actual_callers[names[1]])=={"scan3920v1_16::nan_to_num_previous_parameterized_unary"}
 hc=unit_callers(M,FU,hn);assert set(hc)=={"scan3920v1_16::"+n for n in names}and all(x["call_count"]==1 for x in hc.values())
 for n,row in scope["opaque_unchanged_boundaries"].items():
  assert FP["definitions"][n]==BP["definitions"][n]and row["pin"]==pin(BP["definitions"][n])and row["owner"]==FO[n]and row["typed_ABI"]==repr(FP["signatures"][n])
 context=j(scope["existing_common_to_frozen_context"]);assert set(context)==set(names)
 for n,row in context.items():
  assert row["whole_actual_common"].encode()==CP["definitions"][n]and row["whole_frozen_4396"]==before[n]
  if row["whole_identity"]:assert row["whole_actual_common"]==row["whole_frozen_4396"]
  else:assert row["existing_complete_context"]==P["whole_actual_common_to_final_inverse"]["changed_functions"][n]
 protected=j(H["preserved_NLL_and_client14"])
 for n,row in protected["components"].items():
  assert row["whole"]==pin(BP["definitions"][n])and FP["definitions"][n]==BP["definitions"][n]and row["owner"]==BO[n]
 for rel,row in protected["client14"].items():assert row["whole_utf8"].encode()==client[rel]and row["pin"]==pin(client[rel])
 parserinv=j(H["typed_parser_inverse"]);originalparser=read(Q["original_typed_parser"]["path"],Q["original_typed_parser"]).decode()
 assert originalparser==parserinv["whole_before"]and originalparser.count(parserinv["before"])==1
 assert originalparser.replace(parserinv["before"],parserinv["after"])==parserinv["whole_after"]and parserinv["whole_after"].replace(parserinv["after"],parserinv["before"])==originalparser
 parsertext=read(H["typed_parser"]["path"],H["typed_parser"]).decode();assert parsertext==parserinv["whole_after"]
 I=pure_module(parsertext,"original_readbuf_only_parser")
 Traw,Vraw,GVraw=(read(H[k]["path"],H[k]).decode()for k in("transform","independent_verifier","independent_guard_verifier"))
 assert Traw==Q["transform"]and Vraw==Q["verifier"]and GVraw==Q["guard_verifier"]
 T=pure_module(Traw,"original_nan_prelu_transform");V=pure_module(Vraw,"original_nan_prelu_verifier");GV=pure_module(GVraw,"original_self_guard_verifier");E=pure_module(read(H["symbolic_segment_engine"]["path"],H["symbolic_segment_engine"]).decode(),"original_opaque_segment_engine")
 aa,hh,tr=T.transform(I,before);assert aa==after and hh==helper and enc(tr)==read(H["whole_transform_inverse"]["path"],H["whole_transform_inverse"])
 assert enc(V.verify(I,E,T,before,after,helper,FP["signatures"]))==read(H["effect_proof"]["path"],H["effect_proof"])
 guardb={n:bodies[n]for n in scope["whole_existing_guards_and_callers"]}
 assert enc(GV.verify(I,E,guardb,FP["signatures"]))==read(H["self_guard"]["path"],H["self_guard"])
 checker=put(O/"INDEPENDENT_NAN_PRELU_ALL_U64_CHECKER.py",q["independent_engine"].encode());Z=pure_module(q["independent_engine"],"independent_nan_prelu_all_u64")
 ownproof=Z.verify(I,before,after,helper,bodies,FP["signatures"])
 assert ownproof["body"]["all16_old_cutpoints"]==16 and len(ownproof["body"]["all16_blocks"])==16
 assert len(ownproof["body"]["functions"][names[0]]["prefix"]["whole_guard_combinations"])==2 and len(ownproof["body"]["functions"][names[1]]["prefix"]["whole_guard_combinations"])==4
 assert len(ownproof["guards"]["terror_two_partitions"])+len(ownproof["guards"]["valid_eight_partitions"])+len(ownproof["guards"]["valid_f32_four_partitions"])==14
 effectpin=put(O/"INDEPENDENT_ALL_U64_EFFECT_AND_GUARD_PROOF.json",enc(plain(ownproof)))
 scopepin=put(O/"INDEPENDENT_COMPLETE_CALLERS_AND_SCOPE.json",enc(dict(actual_callers=actual_callers,helper_callers=hc,whole_guards=bodies,guard_pins={n:dict(owner=BO[n],ABI=repr(BP["signatures"][n]),**pin(b.encode()))for n,b in bodies.items()},context=context,opaque_boundaries=scope["opaque_unchanged_boundaries"],all18_original_bodies=original18,original_parameter_helper_unchanged=pin(FP["definitions"]["capacity_f32_elu_celu_gelu_forward_r46_v1"]),protected=protected,no_geometry_or_F64_or_high_rank_expansion=True)))
 phase("independent_all_u6416_cutpoints16_helper_blocks_and14_guard_partitions",cutpoints=16,helper_blocks=16,prefix_Nan=2,prefix_PReLU=4,weight_rank=2)
 for record in(H["controller_template_inverse"],H["guard_owner_wording_inverse"]):assert text_inverse(j(record))
 assert j(H["controller_template_inverse"])["whole_after"]==original and j(H["guard_owner_wording_inverse"])["whole_after"]==GVraw
 repair=j(H["original_screen_failure_full_repair"]);refs(repair)
 assert set(repair)=={"current_controller","current_request_utf8","old_job","original_controller","original_request_utf8","reason","records"}
 assert repair["original_controller"]==json.loads(raws["old_screen_failure"]["request.json"])["args"][4]and repair["current_controller"]==json.loads(raws["old_screen_final"]["request.json"])["args"][4]
 oldq=json.loads(raws["old_screen_failure"]["stdin.bin"]);newq=json.loads(raws["old_screen_final"]["stdin.bin"])
 assert json.loads(repair["original_request_utf8"])=={k:v for k,v in oldq.items()if k!="program"}and json.loads(repair["current_request_utf8"])=={k:v for k,v in newq.items()if k!="program"}
 for n,e in repair["records"].items():assert read(e["path"],e)==raws["old_screen_failure"][n]
 assert repair["old_job"]["job_id"]==authorities["old_screen_failure"]["job_id"]and repair["old_job"]["nonce"]==authorities["old_screen_failure"]["nonce"]
 import difflib
 def reversible_text_delta(a,b):
  changes=[];shift=0
  for tag,i,j,k,l in difflib.SequenceMatcher(None,a.splitlines(keepends=True),b.splitlines(keepends=True),autojunk=False).get_opcodes():
   if tag=="equal":continue
   aa="".join(a.splitlines(keepends=True)[:i]);bb="".join(a.splitlines(keepends=True)[i:j]);cc="".join(b.splitlines(keepends=True)[k:l])
   changes.append(dict(old_offset=len(aa),new_offset=len("".join(b.splitlines(keepends=True)[:k])),before=bb,after=cc))
  work=a
  for e in reversed(changes):assert work[e["old_offset"]:e["old_offset"]+len(e["before"])]==e["before"];work=work[:e["old_offset"]]+e["after"]+work[e["old_offset"]+len(e["before"]):]
  assert work==b
  for e in reversed(changes):assert work[e["new_offset"]:e["new_offset"]+len(e["after"])]==e["after"];work=work[:e["new_offset"]]+e["before"]+work[e["new_offset"]+len(e["after"]):]
  assert work==a
  return dict(whole_before=a,whole_after=b,edits=changes)
 ownrepair=dict(controller=reversible_text_delta(repair["original_controller"],repair["current_controller"]),request=reversible_text_delta(repair["original_request_utf8"],repair["current_request_utf8"]))
 repairpin=put(O/"ORIGINAL_SCREEN_FAILURE_REPAIR_AND_BOUNDARY.json",read(H["original_screen_failure_full_repair"]["path"],H["original_screen_failure_full_repair"]));repairinverse=put(O/"INDEPENDENT_ORIGINAL_SCREEN_REPAIR_WHOLE_INVERSE.json",enc(ownrepair))
 phase("original_screen_failure_and_full_controller_request_repair_bound")

 treepin=put(O/"COMPLETE_BOTH_PARENT_TREES_ABI_OWNER_IMPORT_DAG_REVIEW.json",enc(dict(base_report=R["base"],base_plan=R["base_plan"],original_common=P["actual_common4392"],complete_both_inverses=H["complete_double_parent_inverse"],current82=D["final82"],clients14=D["client14"],old4396_ABI_owner_all_preserved=True,changed_only=list(names),new_only=hn,other63_units_whole_equal=True,imports_unchanged=True,full_source_summary=FS,all64_unit_capacities=count_caps(FU),limits=M.LIMITS)))
 ap=put(O/"AUTHORITIES.json",enc(authorities));fp=put(O/"PRESERVED_ORIGINAL_FAILURES.json",enc(dict(original_screen_exit1=authorities["old_screen_failure"],original_intake=authorities["old_intake"],screen_repair=repairpin,screen_repair_independent_whole_inverse=repairinverse,original_screen_final=authorities["old_screen_final"],direct_existing_parameter_helper_delegate_still_rejected=True,earlier_undispatched_construction_events=H["pre_dispatch_only_events"],new_original_proposal_had_no_failure=True)))
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();directorypin=put(O/"DIRECTORY_MEMBERSHIP.json",enc(directory_watch));count=len(watch);ip=put(O/"ALL_INPUTS.json",enc(watch))
 result=dict(status="PASS_INDEPENDENT_STATIC_NAN_PRELU_ALL_U64_EFFECT_GUARD_AND_DOUBLE_PARENT_REVIEW",controller=cp,request=qp,creator_handoff=q["handoff"],reviewer_failure_and_whole_repair=prior_record,original_producer_replay=replaypin,independent_checker=checker,independent_effect_guard_proof=effectpin,complete_scope=scopepin,complete_tree=treepin,original_whole_functions=H["all_whole_functions"],original_transform=H["transform"],original_verifier=H["independent_verifier"],original_guard_verifier=H["independent_guard_verifier"],all_inputs=ip,input_count=count,directory_membership=directorypin,authorities=ap,failures=fp,functions=4397,units=64,external_calls=24161,source_files=82,clients=14,cutpoints=16,helper_blocks=16,guard_partitions=14,prefix_cases=[2,4],weight_rank_cases=2,original_jobs=4,original_failures=1,original_outputs=len(ns["original_replay_outputs"]),original_stdout_bytes=len(out.getvalue().encode()),all_original_uint64_preserved=True,no_source_admission_or_ancestor_gate_or_cold_or_native_or_Torch_execution=True,no_machine_or_behavior_qualification=True,retained_actual_common_deficit_bytes=86016)
 rp=put(O/"REPORT.json",enc(result));phase("independent_static_review_complete",inputs=count)
 return dict(report=rp,all_inputs=ip,effect=effectpin,scope=scopepin,tree=treepin,authorities=ap,functions=4397,external_calls=24161,static_only=True)
try:
 r=main();print(json.dumps(dict(result=r),sort_keys=True),flush=True)
except Exception as e:
 f=dict(status="FAIL_INDEPENDENT_STATIC_NAN_PRELU_REVIEW",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),phases=phases,no_source_cold_native_or_Torch=True)
 fp=put(O/"FAILURE.json",enc(f));put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp,error=f["error"]),sort_keys=True),file=sys.stderr,flush=True);raise
