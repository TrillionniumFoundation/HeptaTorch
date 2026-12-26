import ast,hashlib,json,os,stat,sys,traceback
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watch={}
def read(p,e=None):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  ph={k:str(getattr(s,k))for k in F};b=f.read()
  assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watch[str(p)]=dict(**pin(b),physical=ph);return b
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);files={}
def put(name,b):
 if type(b)is not bytes:b=enc(b)
 p=O/name
 if not p.parent.exists():p.parent.mkdir(parents=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 r=dict(path=str(p),**pin(b));assert read(p,r)==b;files[name]=r;return r
def audit(ev,args):
 if ev.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or ev in("os.system","os.fork","os.forkpty"):raise RuntimeError(("preparation only",ev))
 if ev=="open":
  p,m,f=args;w=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O)
 if ev in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):assert ev=="os.mkdir"and Path(args[0]).absolute().is_relative_to(O)
sys.addaudithook(audit)
try:
 put("CONTROLLER.py",q["program"].encode());put("REQUEST.json",{k:v for k,v in q.items()if k!="program"})
 old=read(q["old_controller"]["path"],q["old_controller"]);new=q["measurement_controller"].encode()
 reb=old
 for e in q["edits"]:
  a=e["before"].encode();b=e["after"].encode();assert reb.count(a)==1;reb=reb.replace(a,b,1)
 assert reb==new
 for e in reversed(q["edits"]):
  a=e["after"].encode();b=e["before"].encode();assert reb.count(a)==1;reb=reb.replace(a,b,1)
 assert reb==old
 def functions(s):
  ls=s.decode().splitlines(keepends=True)
  return{n.name:"".join(ls[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 A=functions(old);B=functions(new);assert set(A)==set(B)and len(A)==11
 for n in A:assert A[n]==B[n],n
 cp=put("MEASUREMENT_CONTROLLER.py",new)
 qi=q["measurement_request"];qi["controller"]=cp
 qp=put("MEASUREMENT_REQUEST.json",qi)
 launch=dict(host="public-host-14",executable="/usr/bin/python3",args=["-I","-B","-S",cp["path"]],env={},nice=0,timeout_seconds=330,memory_max_bytes=4294967296,idempotency_key="r46-final4415-owner27-dead-block-parameters-two-objects-v1",stdin=enc(qi).decode())
 lp=put("PREPARED_MEASUREMENT_LAUNCH.json",launch)
 oldq=read(q["old_request"]["path"],q["old_request"])
 qold=json.loads(oldq);changed={k:dict(before=qold.get(k),after=qi.get(k))for k in sorted(set(qold)|set(qi))if qold.get(k)!=qi.get(k)}
 inv=put("MEASUREMENT_CONTROLLER_REQUEST_WHOLE_FORWARD_INVERSE.json",dict(
  original_controller=q["old_controller"],current_controller=cp,whole_controller_before=old.decode(),whole_controller_after=new.decode(),exact_unique_edits=q["edits"],
  eleven_control_functions_whole_equal={n:pin(A[n])for n in A},original_request=q["old_request"],current_request=qp,
  whole_request_before=oldq.decode(),whole_request_after=enc(qi).decode(),field_changes=changed,
  launch=lp,resource_contract=dict(outer_timeout_seconds=330,memory_max_bytes=4294967296,cpu_quota_percent=None,cwd=None,env={},nice=0,child_timeout_seconds=120,compiler=qi["compiler"],limits=qi["limits"]),
  new_baseline_is_frozen_final4415_not_public_graph=True,no_compile_in_preparation=True))
 job=Path(q["proposal_job_dir"]);names=sorted(p.name for p in job.iterdir())
 required=["request.json","started.json","exit.json","stdout.log","stderr.log"]
 for n in required:assert n in names,(n,names)
 ins=[n for n in names if n in("stdin","stdin.bin","stdin.txt","input.stdin")];assert len(ins)==1,names
 six={n:read(job/n)for n in required+ins}
 sj=json.loads(six["exit.json"]);assert sj["exit_code"]==0 and sj["output_complete"]and sj["output_durable"]
 witness=read(job/"exit.witness.json");wj=json.loads(witness)
 assert wj["exit_sha256"]==pin(six["exit.json"])["sha256"]and wj["job_id"]==q["proposal_job"]and wj["launch_nonce"]==q["proposal_nonce"]
 assert sj["launch_nonce"]==q["proposal_nonce"]
 assert six["stdout.log"]==bytes.fromhex(q["proposal_stdout_hex"])and six["stderr.log"]==b""
 copied={n:put("original-static-authority/"+n,b)for n,b in six.items()};copied["exit.witness.json"]=put("original-static-authority/exit.witness.json",witness)
 authority=put("ORIGINAL_STATIC_AUTHORITY.json",dict(job_id=q["proposal_job"],nonce=q["proposal_nonce"],six=copied,original_names=names,status=sj,stdout=pin(six["stdout.log"]),stderr=pin(six["stderr.log"]),raw_bytes_copied_without_JSON_rewriting=True))
 for e in(qi["proposal_handoff"],qi["proof_report"],qi["source_contract"],qi["source_static"],qi["parent_static"],qi["builder"],qi["compiler"]):read(e["path"],e)
 for e in qi["requests"]:read(e["stdin"]["path"],e["stdin"])
 rp=put("REPORT.json",dict(status="PASS_DEAD_BLOCK_PARAMETERS_TWO_OBJECT_MEASUREMENT_PREPARATION_ONLY",controller=cp,request=qp,launch=lp,whole_inverse=inv,original_static_authority=authority,eleven_functions_equal=True,edits=len(q["edits"]),request_fields=len(changed),actual_measurement=None,no_compiler_started=True))
 hp=put("HANDOFF.json",dict(report=rp,controller=cp,request=qp,launch=lp,whole_inverse=inv,original_static_authority=authority,proposal=qi["proposal_handoff"],actual_measurement=None))
 oldprep=read(q["prior_preparation"]+"/CONTROLLER.py");oldpreq=read(q["prior_preparation"]+"/REQUEST.json")
 failure_records={}
 for n in("request.json","started.json","exit.json","exit.witness.json","stdin.bin","stdout.log","stderr.log"):
  failure_records[n]=put("prior-preparation-failure/"+n,read(Path(q["failed_job_dir"])/n))
 assert json.loads(read(Path(q["failed_job_dir"])/"exit.json"))["exit_code"]==1
 repair=put("PREPARATION_SCHEMA_FAILURE_AND_WHOLE_REPAIR.json",dict(old_controller=oldprep.decode(),new_controller=q["program"],old_request=oldpreq.decode(),new_request=enc({k:v for k,v in q.items()if k!="program"}).decode(),failure=failure_records,reason="Preparation-only durable terminal filename and witness schema corrected; original measurement run/audit/ELF and product bytes unchanged",compiler_executed=False))
 put("ALL_INPUTS.json",watch);put("FILES.json",files)
 print(json.dumps(dict(handoff=hp,report=rp,controller=cp,request=qp,launch=lp,whole_inverse=inv,status="PASS_PREPARATION_ONLY"),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.txt",traceback.format_exc().encode());raise
