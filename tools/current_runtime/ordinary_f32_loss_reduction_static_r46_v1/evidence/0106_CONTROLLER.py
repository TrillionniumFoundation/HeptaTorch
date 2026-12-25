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
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal only",event))
 if event=="open":
  path,mode,flags=args
  writeflag=(isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))or(isinstance(mode,str)and any(c in mode for c in"wax+"))
  if writeflag:assert isinstance(path,(str,bytes,os.PathLike))and Path(os.fsdecode(path)).absolute().is_relative_to(O)
sys.addaudithook(audit)
R=j(q["report"])
assert R["status"]=="PASS_INDEPENDENT_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_REVIEW"
assert(R["functions"],R["units"],R["source_files"],R["clients"],R["external_calls"])==(4397,64,82,14,24160)
assert(R["cutpoint_comparisons"],R["helper_blocks_covered"],R["prefix_cases"],R["guard_cases"])==(17,10,12,14)
assert R["old_ABIs_and_owners_preserved"]==4396 and R["other_old_whole_functions_unchanged"]==4394 and R["unchanged_other_units"]==63
assert R["all_opaque_returns_and_input_parameters_arbitrary"]and R["MSE_dense_branch_and_ordered_sum_unchanged"]
assert R["no_source_gate_ancestor_admission_cold_compiler_linker_native_or_Torch_execution"]and R["no_binary_candidate_composed"]and R["no_machine_capacity_or_behavioral_qualification"]
assert R["current_common_deficit_bytes_still"]==86016
for v in R.values():
 if isinstance(v,dict)and{"path","bytes","sha256"}<=set(v):read(v["path"],v)
C=read(R["controller"]["path"],R["controller"]);Q=j(R["request"])
ledger=j(R["all_inputs"]);assert len(ledger)==R["input_count"]
for path,e in ledger.items():read(path,e);assert watch[path]==e
E=j(R["independent_all_u64_effects"]);G=j(R["independent_guard_proof"]);T=j(R["whole_source_double_inverse"])
assert E["cutpoint_comparisons"]==17 and len(E["all_helper_blocks_covered"])==10 and E["all_mode_values_partitioned_by_zero_not_zero"]
assert sorted(len(x["complete_blocks"])for x in E["functions"].values())==[8,9]
assert all(len(x["prefix_partitions"])==6 for x in E["functions"].values())and E["mode_absent_from_all_loop_backedges"]
assert G["partitions"]==14 and[len(G[k])for k in("terror_two","valid_eight","valid_f32_four")]==[2,8,4]
assert G["geometry_implementation_opaque_and_unchanged"]and G["nonzero_valid_f32_requires_same_node_rank_at_most4_and_dtype0"]
assert set(T["parents"])=={"frozen_V8_NLL4396","actual_common4392"}and len(T["after82"])==82 and len(T["client14"])==14
for row in T["parents"].values():assert row["all82_and14_forward_reverse_exact"]and row["old_ABI_owners_preserved"]and len(row["source82"])==82 and len(row["clients14"])==14
original=j(R["all_seven_original_authorities"]);assert len(original)==7
assert {k for k,v in original.items()if v["exit_code"]!=0}=={"proof_v1","context_v1"}
for row in original.values():
 assert row["full_terminal"]
 for e in row["complete_durable_files"].values():read(e["path"],e)
 j(row["status"]);j(row["pages"])
adapter=j(R["whole_controller_adapter"]);x=adapter["whole_before"]
for e in adapter["edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
assert x==adapter["whole_after"]
for e in reversed(adapter["edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
assert x==adapter["whole_before"]==read(R["original_controller"]["path"],R["original_controller"]).decode()
replay=j(R["original_full_controller_replay"]);assert len(replay["verified_original_outputs"])==26 and replay["exact_stdout"]["bytes"]==2571 and replay["exact_stderr"]["bytes"]==0
for p,e in replay["verified_original_outputs"].items():read(p,e)
files={}
root=Path(R["controller"]["path"]).parent
for p in sorted(root.rglob("*")):
 assert not p.is_symlink()
 if p.is_file():
  b=read(p);files[p.relative_to(root).as_posix()]=dict(path=str(p),**pin(b),physical=watch[str(p)]["physical"])
 else:assert p.is_dir()
filespin=put(O/"COMPLETE_REVIEW_FILES.json",enc(files))
live=q["live"];s=live["status"];pages=live["pages"];job=s["job_id"];nonce=s["launch_nonce"]
assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
rq=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);inp=json.loads(raw["stdin.bin"])
assert rq["job_id"]==ex["job_id"]==wi["job_id"]==job and rq["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce
assert ex["exit_code"]==0 and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
assert rq["args"][3]=="-c"and rq["args"][4].encode()==inp["program"].encode()==C and {k:v for k,v in inp.items()if k!="program"}==Q
assert json.loads(raw["stdout.log"].splitlines()[-1])["report"]==q["report"]
for name in("stdout","stderr"):
 pos=0;parts=[]
 for page in pages:
  assert page["job_id"]==job
  v=page[name];b=bytes.fromhex(v["bytes_hex"]);assert b.decode()==v["text"]and v["offset"]==pos and v["next_offset"]==pos+len(b)
  pos=v["next_offset"];parts.append(b)
 assert pages[-1][name]["eof"]and b"".join(parts)==raw[name+".log"]and pos==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
 assert not s["log_truncated"][name]and s["log_synced"][name]and s["log_errors"][name]is None
assert not raw["stderr.log"]
ownfiles={n:put(O/"review-authority"/n,b)for n,b in raw.items()}
authority=put(O/"REVIEW_AUTHORITY.json",enc(dict(job_id=job,launch_nonce=nonce,exit_code=0,complete_durable_files=ownfiles,status=put(O/"review-authority"/"STATUS.json",enc(s)),pages=put(O/"review-authority"/"PAGES.json",enc(pages)),full_terminal=True)))
finish_watch();inputpin=put(O/"ALL_INPUTS.json",enc(watch))
H=dict(status="PASS_SEALED_INDEPENDENT_STATIC_ONLY_LOSS_REDUCTION_WHOLE_LOOP_REVIEW",report=q["report"],controller=R["controller"],request=R["request"],original_handoff=R["original_handoff"],original_controller=R["original_controller"],original_request=R["original_request"],original_report=R["original_report"],original_transform=R["original_transform"],original_verifier=R["original_verifier"],original_guard_verifier=R["original_guard_verifier"],independent_reviewer_schema_repair=R["independent_reviewer_schema_repair"],complete_original_controller_readonly_replay=R["original_full_controller_replay"],whole_adapter_inverse=R["whole_controller_adapter"],complete_two_parent_inverse=R["whole_source_double_inverse"],independent_all_u64_effect_proof=R["independent_all_u64_effects"],independent_self_guard_proof=R["independent_guard_proof"],existing_common_context=R["existing_context_replay"],complete_scope=R["complete_scope"],all_seven_original_authorities=R["all_seven_original_authorities"],all_original_failures=R["original_failure_history"],review_authority=authority,review_files=filespin,all_inputs=inputpin,seal_controller=cp,seal_request=qp,functions=4397,units=64,external_calls=24160,source_files=82,clients=14,parents=2,old_ABIs_owners_preserved=4396,cutpoints=17,helper_blocks=10,prefix_partitions=12,guard_partitions=14,original_H_records=6,original_seal_H_records=1,original_failures=2,no_binary_composition=True,no_source_cold_native_Torch_or_ancestor_execution=True,no_machine_capacity_or_behavioral_qualification=True,common_actual_deficit_bytes_still=86016)
hp=put(O/"HANDOFF.json",enc(H))
print(json.dumps(dict(handoff=hp,report=q["report"],controller=R["controller"],request=R["request"],review_authority=authority,seal_controller=cp,seal_request=qp,all_inputs=inputpin,functions=4397,external_calls=24160,static_only=True),sort_keys=True),flush=True)
