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
R=j(q["review"]);assert R["status"]=="PASS_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_ALL_U64_AND_DUAL_PARENT_REVIEW"
assert(R["functions"],R["units"],R["external_calls"],R["source_files"],R["clients"])==(4397,64,24151,82,14)
assert(R["body_cutpoints"],R["prefix_cases_per_wrapper"],R["helper_blocks"],R["guard_partitions"])==(31,2,24,14)
assert R["original_jobs"]==6 and R["original_failures"]==2 and R["original_producer_outputs"]==38 and R["original_stdout_bytes"]==2600
assert R["no_source_admission_or_ancestor_execution"]and R["no_cold_or_native_or_Torch_execution"]and R["no_capacity_or_behavior_qualification"]
assert R["retained_actual_common_deficit_bytes"]==86016
refs(R);ledger=j(R["all_inputs"]);assert len(ledger)==R["input_count"]
for p,e in ledger.items():read(p,e);assert watch[p]==e
E=j(R["independent_effect_guard_proof"]);T=j(R["complete_tree"]);scope=j(R["scope"])
assert E["status"]=="PASS_INDEPENDENT_INDEXED_COPY_ALL_U64_CUTPOINTS_AND_SELF_GUARDS"
assert E["guards"]["status"]=="PASS_INDEPENDENT_F32_RANK_AT_MOST_FOUR_SELF_GUARD_PARTITIONS"
assert len(E["all_24_helper_blocks"])==24 and sum(len(x["cutpoints"])for x in E["functions"].values())==E["cutpoint_count"]==31
assert all(len(x["prefix"]["partitions"])==2 for x in E["functions"].values())
assert len(E["guards"]["terror_two_partitions"])==2 and len(E["guards"]["valid_eight_partitions"])==8 and len(E["guards"]["valid_f32_four_partitions"])==4
assert E["original_owner_read_after_allocation_even_failure"]and E["original_two_metadata_descriptor_reads"]
assert E["original_index_count_read_at_every_loop_test_including_exit"]and E["original_gather_count_precomputed"]
for n,row in E["functions"].items():
 assert row["whole_before"].encode()==read(R["whole_functions"]["before"][n]["path"],R["whole_functions"]["before"][n])
 assert row["whole_after"].encode()==read(R["whole_functions"]["after"][n]["path"],R["whole_functions"]["after"][n])
hp=next(iter(R["whole_functions"]["new"].values()));assert E["helper_whole"].encode()==read(hp["path"],hp)
assert len(T["source82"])==82 and len(T["client14"])==14 and T["both_parent82_14_forward_reverse_repeated_exact"]and T["all_4396_old_ABI_owner_unchanged"]
assert scope["rank_domain_closed"]==[0,4]and scope["dtype_word"]==0 and len(scope["new_helper_callers"])==2
Q=j(R["request"]);assert read(R["independent_checker"]["path"],R["independent_checker"]).decode()==Q["independent_engine"]
assert R["unchanged_independent_interpreter"]==Q["unchanged_independent_interpreter"]
launch_validation=Q["unlaunched_launch_validation"]
assert launch_validation["old_executable"]=="python3"and launch_validation["new_executable"]=="/usr/bin/python3"and launch_validation["no_job_started"]
assert launch_validation["tool_result"]["isError"]and launch_validation["tool_result"]["structuredContent"]["error_code"]=="INVALID_ARGUMENT"
inv=put(O/"UNLAUNCHED_EXECUTABLE_VALIDATION_PRESERVED.json",enc(dict(original=launch_validation,failed_before_remote_dispatch=True,reviewer_process_count=1,no_source_HIA_T_V_limit_or_gate_changed=True)))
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
old_authorities=j(R["authorities"]);assert len(old_authorities)==7
assert {n for n,v in old_authorities.items()if v["exit_code"]!=0}=={"controlflow_screen_v1","proof_v1"}
assert old_authorities["creator_seal"]["exit_code"]==0
refs(old_authorities)
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
report=dict(status="PASS_SEALED_INDEPENDENT_STATIC_GATHER_INDEX_SELECT_REVIEW",controller=cp,request=qp,review=q["review"],creator_handoff=R["creator_handoff"],
 independent_checker=R["independent_checker"],unchanged_independent_interpreter=R["unchanged_independent_interpreter"],independent_effect_guard_proof=R["independent_effect_guard_proof"],scope=R["scope"],complete_tree=R["complete_tree"],
 original_producer_replay=R["original_producer_replay"],original_transform=R["original_transform"],original_verifier=R["original_verifier"],
 original_guard_verifier=R["original_guard_verifier"],whole_functions=R["whole_functions"],original_authorities=R["authorities"],review_authority=authoritypin,
 unlaunched_validation=inv,original_failures=R["failures"],all_inputs=ap,functions=4397,units=64,external_calls=24151,
 source_files=82,clients=14,body_cutpoints=31,prefix_cases_per_wrapper=2,helper_blocks=24,guard_partitions=14,
 no_source_cold_native_or_behavior_qualification=True,no_actual_capacity_reduction_claim=True,retained_common_deficit_bytes=86016,
 original_six_jobs_and_two_failures_with_complete_repairs_retained=True,reviewer_first_actual_job_passed=True,
 readbuf_parser_failure_and_candidate_screen_lookup_failure_preserved=True,held_bernoulli_not_selected=True)
rp=put(O/"REPORT.json",enc(report))
hp=put(O/"HANDOFF.json",enc(dict(status=report["status"],report=rp,controller=cp,request=qp,review=q["review"],review_controller=R["controller"],
 independent_checker=R["independent_checker"],unchanged_independent_interpreter=R["unchanged_independent_interpreter"],independent_effect_guard_proof=R["independent_effect_guard_proof"],scope=R["scope"],complete_tree=R["complete_tree"],
 original_producer_replay=R["original_producer_replay"],creator_handoff=R["creator_handoff"],whole_functions=R["whole_functions"],
 review_authority=authoritypin,original_authorities=R["authorities"],all_failures=R["failures"],unlaunched_validation=inv,
 functions=4397,units=64,external_calls=24151,source_files=82,clients=14,local_static_only=True,retained_common_deficit_bytes=86016)))
print(json.dumps(dict(handoff=hp,report=rp,review=q["review"],authority=authoritypin,unlaunched_validation=inv,no_source_cold_or_behavior=True),sort_keys=True),flush=True)
