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
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static evidence seal only",event))
 if event=="open":
  path,mode,flags=args;writing=isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(mode,str)and any(c in mode for c in"wax+")
  if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(path).absolute().is_relative_to(O)
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
def refs(x):
 if isinstance(x,dict):
  if {"path","bytes","sha256"}<=set(x)and isinstance(x["path"],str)and x["path"].startswith("/"):read(x["path"],x)
  for v in x.values():refs(v)
 elif isinstance(x,list):
  for v in x:refs(v)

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

try:
 R=j(q["report"]);assert R["status"]=="PASS_INDEPENDENT_STATIC_NORMALIZATION_AFFINE_ALL_U64_EFFECT_GUARD_AND_DOUBLE_PARENT_REVIEW"
 refs(R)
 for p,e in j(R["all_inputs"]).items():read(p,e);assert watch[p]==e
 assert (R["functions"],R["external_calls"],R["cutpoints"],R["helper_blocks"],R["guard_partitions"],R["original_outputs"],R["original_stdout_bytes"])==(4397,24164,10,11,14,45,2652)
 assert R["no_source_admission_or_ancestor_gate_or_cold_or_native_or_Torch_execution"]and R["no_machine_or_behavior_qualification"]
 originals=j(R["authorities"]);all_auth={}
 for label,row in originals.items():
  adapted=dict(status=row["status"],pages=row["pages"],complete_six_files=row["runtime_files"],expected_exit=row["exit_code"],job_id=row["job_id"],launch_nonce=row["nonce"])
  a,raw=verify_nan_authority(label,adapted);all_auth[label]=a
 for label,row in q["reviewer_live"].items():
  a,raw=verify_nan_authority(label,row,True);all_auth[label]=a
  if label=="independent_review_v2":
   assert read(R["controller"]["path"],R["controller"])==json.loads(raw["request.json"])["args"][4].encode()
   assert {k:v for k,v in json.loads(raw["stdin.bin"]).items()if k!="program"}==j(R["request"])
   assert json.loads(raw["stdout.log"].splitlines()[-1])["result"]["report"]==q["report"]and raw["stderr.log"]==b""
 assert len(all_auth)==5
 previous=j(R["reviewer_failure_and_whole_repair"]);work=previous["whole_before"]
 for e in previous["edits"]:assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
 assert work==previous["whole_after"]==read(R["controller"]["path"],R["controller"]).decode()
 for e in reversed(previous["edits"]):assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
 assert work==previous["whole_before"]
 assert previous["original_request_utf8"]==read(all_auth["independent_review_v1_failure"]["runtime_files"]["stdin.bin"]["path"],all_auth["independent_review_v1_failure"]["runtime_files"]["stdin.bin"]).decode()
 artifacts={}
 for root in q["review_roots"]:
  for path in sorted(Path(root).rglob("*")):
   assert not path.is_symlink()
   if path.is_file():artifacts[str(path)]=dict(path=str(path),**pin(read(path)),physical=watch[str(path)]["physical"])
 ap=put(O/"AUTHORITIES.json",enc(all_auth));fp=put(O/"COMPLETE_REVIEW_FILES.json",enc(artifacts))
 template=read(q["seal_template"]["path"],q["seal_template"]).decode();work=template
 for e in q["seal_whole_edits"]:
  assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
 assert work==q["program"]
 for e in reversed(q["seal_whole_edits"]):
  assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
 assert work==template
 seal_inverse=put(O/"SEAL_TEMPLATE_WHOLE_INVERSE.json",enc(dict(template=q["seal_template"],whole_before=template,whole_after=q["program"],edits=q["seal_whole_edits"],full_forward_and_reverse=True)))
 finish_watch();count=len(watch);ip=put(O/"ALL_INPUTS.json",enc(watch))
 H=dict(status="PASS_SEALED_INDEPENDENT_NORMALIZATION_AFFINE_STATIC_REVIEW",report=q["report"],controller=R["controller"],request=R["request"],creator_handoff=R["creator_handoff"],independent_checker=R["independent_checker"],all_u64_effect_and_guard=R["independent_effect_guard_proof"],complete_scope=R["complete_scope"],complete_tree=R["complete_tree"],original_replay=R["original_producer_replay"],original_whole_functions=R["original_whole_functions"],original_transform=R["original_transform"],original_verifier=R["original_verifier"],original_guard_verifier=R["original_guard_verifier"],authorities=ap,original_jobs=2,original_seal=1,reviewer_jobs=2,original_failed_jobs=0,original_history_and_pre_dispatch_correction=R["failures"],reviewer_failed_attempt_and_full_repair=R["reviewer_failure_and_whole_repair"],complete_review_files=fp,all_inputs=ip,input_count=count,seal_controller=cp,seal_request=qp,seal_full_template_inverse=seal_inverse,functions=4397,external_calls=24164,cutpoints=10,helper_blocks=11,guard_partitions=14,input_self_guard_cases=[2,2],rank_re_read_cases=[2,2],vector_guard_cases=8,required_or_optional_vector_guard_sites=[2,4],source_files=82,client_files=14,no_source_cold_native_Torch_or_ancestor_execution=True,no_machine_or_behavior_qualification=True,current_common_deficit_bytes_still=86016)
 hp=put(O/"HANDOFF.json",enc(H));print(json.dumps(dict(handoff=hp,report=q["report"],authorities=ap,files=fp,all_inputs=ip,controller=cp,request=qp),sort_keys=True),flush=True)
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),no_source_cold_native_or_Torch=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp)),file=sys.stderr,flush=True);raise
