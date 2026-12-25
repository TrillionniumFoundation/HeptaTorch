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

import io,re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
oid=(O.stat().st_dev,O.stat().st_ino)
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("seal-only",event))
 if event=="open":
  path,mode,flags=args
  if flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(mode,str)and any(c in mode for c in"wax+"):
   p=Path(os.fsdecode(path)).absolute();assert p.is_relative_to(O)and p!=O
 elif event=="os.mkdir":
  p=Path(os.fsdecode(args[0])).absolute()
  if p==O:assert p.is_dir()and(p.stat().st_dev,p.stat().st_ino)==oid
  else:assert p.is_relative_to(O)
 elif event in("os.remove","os.unlink","os.rmdir","os.rename","os.link","os.symlink","os.chmod","os.chown","os.truncate"):raise AssertionError(("frozen mutation forbidden",event))
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
R=j(q["report"]);H=j(R["original_handoff"]);Q=j(R["request"])
assert R["status"]=="PASS_INDEPENDENT_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_REVIEW"
assert(R["functions"],R["units"],R["external_calls"],R["parent_trees"])==(4395,64,24184,2)
assert R["no_source_gate_ancestor_admission_cold_compiler_linker_native_or_Torch_execution"]and R["no_machine_capacity_or_behavioral_qualification"]
assert Q["controller"]==R["original_controller"]and Q["report"]==R["original_report"]and Q["handoff"]==R["original_handoff"]
for p,row in j(R["all_inputs"]).items():read(p,row);assert watch[p]==row
assert R["input_count"]==len(j(R["all_inputs"]))
def under(root):
 root=Path(root);assert root.is_dir()and not any(p.is_symlink()for p in(root,*root.parents))
 out={}
 for p in [root]+sorted(root.rglob("*")):
  assert not p.is_symlink();s=p.lstat();assert stat.S_ISREG(s.st_mode)or stat.S_ISDIR(s.st_mode)
  out["."if p==root else p.relative_to(root).as_posix()]={k:str(getattr(s,k))for k in F}
 return out
for root,rows in j(R["directory_membership"]).items():
 actual=under(root)
 # Original member snapshots use the empty path for the root directory.
 if ""in rows:actual[""]=actual.pop(".")
 assert actual==rows,("complete directory identity",root)
root=Path(R["controller"]["path"]).parent
before_members=under(root);files={}
for rel,physical in before_members.items():
 if not stat.S_ISREG(int(physical["st_mode"])):continue
 b=read(root/rel);assert watch[str(root/rel)]["physical"]==physical
 files[rel]=dict(path=str(root/rel),**pin(b),physical=physical)
assert under(root)==before_members
fp=put(O/"COMPLETE_INDEPENDENT_REVIEW_FILES.json",enc(files))
original_auth=j(R["all_four_original_authorities"]);assert set(original_auth)=={"original_screen","proof_v1","proof_v2","seal"}
for label,row in original_auth.items():
 assert row["full_terminal"]
 for n,e in row["complete_durable_files"].items():read(e["path"],e)
 read(row["status"]["path"],row["status"]);read(row["pages"]["path"],row["pages"])
live=q["review_live"];s=live["status"];pages=live["pages"];job=s["job_id"];nonce=s["launch_nonce"]
assert s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
raw={n:read(Path(q["job_root"])/job/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
lr=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);lq=json.loads(raw["stdin.bin"])
assert lr["job_id"]==ex["job_id"]==wi["job_id"]==job and lr["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce
assert ex["exit_code"]==0 and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
assert lr["args"][3]=="-c"and lr["args"][4].encode()==lq["program"].encode()==read(R["controller"]["path"],R["controller"])
assert {k:v for k,v in lq.items()if k!="program"}==Q
pos={"stdout":0,"stderr":0};logs={"stdout":b"","stderr":b""}
for p in pages:
 assert p["job_id"]==job
 for n in logs:
  z=p[n];b=bytes.fromhex(z["bytes_hex"]);assert b==z["text"].encode()and z["offset"]==pos[n]and z["next_offset"]==pos[n]+len(b)
  logs[n]+=b;pos[n]=z["next_offset"]
for n in logs:
 assert pages[-1][n]["eof"]and logs[n]==raw[n+".log"]and len(logs[n])==s["log_bytes"][n]["seen"]==s["log_bytes"][n]["stored"]
 assert not s["log_truncated"][n]and s["log_synced"][n]and s["log_errors"][n]is None
assert raw["stderr.log"]==b""and json.loads(raw["stdout.log"].splitlines()[-1])["report"]==q["report"]
ar={n:put(O/"review-authority"/n,b)for n,b in raw.items()}
authority=dict(job_id=job,launch_nonce=nonce,exit_code=0,status=put(O/"review-authority"/"STATUS.json",enc(s)),pages=put(O/"review-authority"/"PAGES.json",enc(pages)),complete_durable_files=ar,full_terminal=True)
ap=put(O/"AUTHORITIES.json",enc(dict(original_four=original_auth,independent_review=authority)))
finish_watch();inp=put(O/"ALL_INPUTS.json",enc(watch))
handoff=dict(status="PASS_SEALED_INDEPENDENT_STATIC_ONLY_BOUNDED_F32_L1_MSE_REVIEW",controller=R["controller"],request=R["request"],report=q["report"],original_handoff=R["original_handoff"],original_controller=R["original_controller"],original_request=R["original_request"],original_report=R["original_report"],original_transform=R["original_transform"],original_verifier=R["original_verifier"],authorities=ap,files=fp,all_inputs=inp,seal_controller=cp,seal_request=qp,full_controller_replay=R["original_full_controller_replay"],complete_two_parent_inverse=R["whole_source_double_inverse"],complete_arbitrary_mode_effects=R["independent_all_u64_effects"],complete_scope=R["complete_scope"],original_failure_history=R["original_failure_history"],functions=4395,units=64,external_calls=24184,old_ABI_owners=4394,other_whole_functions_unchanged=4392,other_units_unchanged=63,source_files=82,clients=14,parent_trees=2,original_prefix_four_blocks_exact=True,all_u64_zero_nonzero_and_all_opaque_returns=True,complete_helper_blocks=13,cutpoint_mode_pairs=18,unused_reads_tnew_scalar_record_order_kept=True,no_candidate_or_machine_image_created=True,no_source_ancestor_cold_compiler_linker_native_Torch_or_new_behavior=True,no_capacity_savings_claim=True,current_common_deficit_bytes=86016,first_parser_adapter_failure_and_all_original_logs_preserved=True)
hp=put(O/"HANDOFF.json",enc(handoff))
print(json.dumps(dict(handoff=hp,report=q["report"],controller=R["controller"],request=R["request"],authorities=ap,seal_controller=cp,seal_request=qp,functions=4395,external_calls=24184,static_only=True),sort_keys=True),flush=True)
