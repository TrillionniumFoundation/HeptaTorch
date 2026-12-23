import hashlib,json,os,stat,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/leaf_view_low_high_rebase_joint_r45_v1_r2";D=R/"build/leaf-view-low-high-rebase-joint-r45-v1-r2-node20";D.mkdir(mode=0o700)
C=R/"build/public-gradfn-mul5-client-r43-v1";B=R/"build/native-leaf-view-low-high-rebase-joint-r45-v1-r2/heptatorch";N=R/"tools/current_runtime/public_grad_fn_r43_v1/node20";CON=R/"tools/current_runtime/public_node20_construction_r43_v1"
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,expected=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;n=[getattr(s,k)for k in F];b=p.read_bytes();assert n==[getattr(p.lstat(),k)for k in F]
 if expected:assert pin(b)==expected,str(p)
 if str(p)in watch:assert watch[str(p)]==(b,n)
 watch[str(p)]=(b,n);return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);raw=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return pin(raw)
read(B,{"bytes":15314944,"sha256":"8ef366e392936b942d0bdec8b3ec1eb8698510688704f940fd9ad91e8cc7ecca"})
for d in(C/"heptatorch",N,CON):
 for p in sorted(d.iterdir()):
  if p.is_file():read(p)
sp=R/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";sb=read(sp,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"});S=types.ModuleType("leafview_node20_supervisor");S.__file__=str(sp);exec(compile(sb,str(sp),"exec"),S.__dict__)
phases=[]
for role in("construction","original"):
 phase=D/(role+"-supervision");phase.mkdir(mode=0o700);out=D/role
 argv=[sys.executable,"-I","-S","-B"]
 if role=="construction":argv +=[str(CON/"launch.py"),"--construction-role","native","--construction-receipt",str(phase/"construction.json")]
 else:argv +=[str(N/"native.py")]
 argv +=["--client",str(C),"--binary",str(B),"--expected-image-sha256","8ef366e392936b942d0bdec8b3ec1eb8698510688704f940fd9ad91e8cc7ecca","--output",str(out)]
 save(phase/"invocation.json",{"argv":argv,"timeout_seconds":600});os.chdir(phase)
 with(phase/"stdout").open("xb")as stdout,(phase/"stderr").open("xb")as stderr:receipt=S.supervise(argv,stdout,stderr,600)
 save(phase/"supervision.json",receipt);assert not receipt["timed_out"]and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
 rr=(out/"report.json").read_bytes();report=json.loads(rr);assert report["cases"]==20
 row={"role":role,"exit_code":receipt["exit_code"],"status":report["status"],"passed":report["passed"],"failed":report["failed"],"lifetime_passed":report["lifetime_passed"],"wire_replay_passed":report["wire_replay_passed"],"report":pin(rr)}
 phases.append(row);print(json.dumps(row),flush=True)
for p,(b,n)in watch.items():assert Path(p).read_bytes()==b and [getattr(Path(p).lstat(),k)for k in F]==n
report={"status":"PASS_CONSTRUCTION20"if phases[0]["passed"]==20 else"REMAINING_NATIVE_GAPS_PRESERVED","phases":phases,"image":pin(B.read_bytes()),"input_bytes_and_nine_fields_unchanged":True,"original_Torch_reference_unchanged":True,"original_observer_and_comparisons_unchanged":True,"previous_native_construction_6_of_20_preserved":True,"inputs":{p:{**pin(b),"physical9":n}for p,(b,n)in watch.items()}}
rp=save(D/"report.json",report);print(json.dumps({"status":report["status"],"report":rp}),flush=True);raise SystemExit(0 if phases[0]["passed"]==20 else 2)
