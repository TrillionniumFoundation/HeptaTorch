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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
def refs(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x)and isinstance(x["path"],str)and x["path"].startswith("/"):read(x["path"],x)
  for v in x.values():refs(v)
 elif isinstance(x,list):
  for v in x:refs(v)
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal only",event))
 if event=="open":
  p,mode,flags=args;w=(isinstance(mode,str)and any(c in mode for c in"wax+"))or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O)
sys.addaudithook(audit)
R=j(q["review"]);assert R["status"]=="PASS_INDEPENDENT_STATIC_UNARY_NOGRAD_ALL_U64_AND_DUAL_PARENT_REVIEW"
assert(R["functions"],R["units"],R["external_calls"],R["source_files"],R["clients"])==(4397,64,24161,82,14)
assert(R["body_cutpoints"],R["prefix_cases_per_wrapper"],R["helper_blocks"],R["guard_partitions"])==(12,10,8,14)
assert R["original_jobs"]==4 and R["original_screen_syntax_failure"]==1 and R["original_producer_outputs"]==27 and R["original_stdout_bytes"]==2564
assert R["no_source_admission_or_ancestor_execution"]and R["no_cold_or_native_or_Torch_execution"]and R["no_capacity_or_behavior_qualification"]
assert R["retained_actual_common_deficit_bytes"]==86016
refs(R);ledger=j(R["all_inputs"]);assert len(ledger)==R["input_count"]
for p,e in ledger.items():read(p,e);assert watch[p]==e
E=j(R["independent_effect_guard_proof"]);T=j(R["complete_tree"]);scope=j(R["scope"])
assert E["body"]["status"]=="PASS_INDEPENDENT_ALL_U64_UNARY_NOGRAD_CUTPOINT_EQUIVALENCE"
assert E["guards"]["status"]=="PASS_INDEPENDENT_F32_RANK_AT_MOST_FOUR_SELF_GUARD_PARTITIONS"
assert len(E["body"]["all_eight_helper_blocks_covered"])==8 and sum(len(x["cutpoints"])for x in E["body"]["functions"].values())==12
assert all(x["prefix"]["case_count"]==10 for x in E["body"]["functions"].values())
assert len(E["guards"]["terror_two_partitions"])==2 and len(E["guards"]["valid_eight_partitions"])==8 and len(E["guards"]["valid_f32_four_partitions"])==4
assert len(T["source82"])==82 and len(T["client14"])==14 and T["both_parent82_14_forward_reverse_repeated_exact"]and T["all_4396_old_ABI_owner_unchanged"]
assert scope["rank_domain_closed"]==[0,4]and scope["dtype_word"]==0 and len(scope["new_helper_callers"])==2
Q=j(R["request"]);old=read(q["old_review_request"]["path"]);oldq=json.loads(old)
prior_authorities=j(R["authorities"]);original_launch=json.loads(read(prior_authorities["review_v1_failed"]["runtime_files"]["stdin.bin"]["path"],prior_authorities["review_v1_failed"]["runtime_files"]["stdin.bin"]))
assert old==enc({k:v for k,v in original_launch.items()if k!="program"})
old_request_pin=dict(path=q["old_review_request"]["path"],**pin(old))
repair=Q["reviewer_engine_repair"];assert repair["whole_before"]==oldq["independent_engine"]and repair["whole_after"]==Q["independent_engine"]
assert repair["whole_before"].count(repair["before"])==1 and repair["whole_before"].replace(repair["before"],repair["after"])==repair["whole_after"]
assert repair["whole_after"].replace(repair["after"],repair["before"])==repair["whole_before"]
assert read(R["independent_checker"]["path"],R["independent_checker"])==repair["whole_after"].encode()
assert read(R["controller"]["path"],R["controller"])==read(q["old_review_controller"]["path"],q["old_review_controller"])
reverse=copy.deepcopy(Q);del reverse["reviewer_engine_repair"];del reverse["live_authorities"]["review_v1_failed"]
reverse["output"]=oldq["output"];reverse["independent_engine"]=oldq["independent_engine"]
assert reverse==oldq and enc(reverse)==old
inv=put(O/"REVIEWER_SYNTAX_FAILURE_AND_EXACT_REQUEST_ENGINE_REPAIR.json",enc(dict(old_controller=q["old_review_controller"],current_controller=R["controller"],whole_controller_unchanged=True,
 old_request=old_request_pin,current_request=R["request"],whole_request_before=old.decode(),whole_request_after=read(R["request"]["path"],R["request"]).decode(),
 complete_engine_repair=repair,old_failure=q["old_failure"],all_original_source_HIA_T_V_and_limits_unchanged=True)))
refs(q["old_failure"]);assert j(q["old_failure"])["error_type"]=="SyntaxError"
s=json.loads(q["status_raw"]);pages=[json.loads(v)for v in q["pages_raw"]]
assert s["job_id"]==q["job_id"]and s["launch_nonce"]==q["nonce"]and s["exit_code"]==0
assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"]
raw={n:read(Path(q["job_root"])/s["job_id"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
assert req["job_id"]==ex["job_id"]==wi["job_id"]==s["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==s["launch_nonce"]
assert ex["exit_code"]==0 and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
for sn in("stdout","stderr"):
 pos=0
 for page in pages:
  assert page["job_id"]==s["job_id"];v=page[sn];b=bytes.fromhex(v["bytes_hex"])
  assert b==v["text"].encode()and v["offset"]==pos and len(b)==v["next_offset"]-pos and v["size"]==len(raw[sn+".log"])
  assert raw[sn+".log"][pos:v["next_offset"]]==b;pos=v["next_offset"]
 assert pos==len(raw[sn+".log"])==s["log_bytes"][sn]["stored"]==s["log_bytes"][sn]["seen"]and pages[-1][sn]["eof"]
 assert s["log_synced"][sn]and not s["log_truncated"][sn]and s["log_errors"][sn]is None
assert not raw["stderr.log"]and req["args"][4].encode()==read(R["controller"]["path"],R["controller"])
rq=json.loads(raw["stdin.bin"]);assert rq["program"].encode()==req["args"][4].encode()and {k:v for k,v in rq.items()if k!="program"}==Q
last=json.loads(raw["stdout.log"].decode().strip().splitlines()[-1]);assert last["result"]["report"]==q["review"]
copies={n:put(O/"review-authority"/n,b)for n,b in raw.items()}
authority=dict(job_id=s["job_id"],nonce=s["launch_nonce"],exit_code=0,files=copies,status=put(O/"review-authority"/"STATUS_RAW.json",q["status_raw"].encode()),
 pages=[put(O/"review-authority"/("READ_PAGE_"+str(i)+".json"),v.encode())for i,v in enumerate(q["pages_raw"])],all_full_durable_terminal=True)
authoritypin=put(O/"REVIEW_AUTHORITY.json",enc(authority))
old_authorities=j(R["authorities"]);assert len(old_authorities)==8 and old_authorities["review_v1_failed"]["exit_code"]==1
refs(old_authorities)
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
report=dict(status="PASS_SEALED_INDEPENDENT_STATIC_UNARY_NOGRAD_REVIEW",controller=cp,request=qp,review=q["review"],creator_handoff=R["creator_handoff"],
 independent_checker=R["independent_checker"],independent_effect_guard_proof=R["independent_effect_guard_proof"],scope=R["scope"],complete_tree=R["complete_tree"],
 original_producer_replay=R["original_producer_replay"],original_transform=R["original_transform"],original_verifier=R["original_verifier"],
 original_guard_verifier=R["original_guard_verifier"],whole_functions=R["whole_functions"],original_authorities=R["authorities"],review_authority=authoritypin,
 reviewer_failure_and_repair=inv,original_failures=R["failures"],all_inputs=ap,functions=4397,units=64,external_calls=24161,
 source_files=82,clients=14,body_cutpoints=12,prefix_cases_per_wrapper=10,helper_blocks=8,guard_partitions=14,
 no_source_cold_native_or_behavior_qualification=True,no_actual_capacity_reduction_claim=True,retained_common_deficit_bytes=86016,
 original_four_jobs_and_screen_SyntaxError_retained=True,reviewer_only_SyntaxError_retained_and_repaired=True,initial_path_read_failure_retained=True)
rp=put(O/"REPORT.json",enc(report))
hp=put(O/"HANDOFF.json",enc(dict(status=report["status"],report=rp,controller=cp,request=qp,review=q["review"],review_controller=R["controller"],
 independent_checker=R["independent_checker"],independent_effect_guard_proof=R["independent_effect_guard_proof"],scope=R["scope"],complete_tree=R["complete_tree"],
 original_producer_replay=R["original_producer_replay"],creator_handoff=R["creator_handoff"],whole_functions=R["whole_functions"],
 review_authority=authoritypin,original_authorities=R["authorities"],all_failures=R["failures"],reviewer_failure_and_repair=inv,
 functions=4397,units=64,external_calls=24161,source_files=82,clients=14,local_static_only=True,retained_common_deficit_bytes=86016)))
print(json.dumps(dict(handoff=hp,report=rp,review=q["review"],authority=authoritypin,reviewer_failure_and_repair=inv,no_source_cold_or_behavior=True),sort_keys=True),flush=True)
