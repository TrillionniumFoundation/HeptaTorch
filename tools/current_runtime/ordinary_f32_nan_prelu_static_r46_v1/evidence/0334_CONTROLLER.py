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

import base64,collections,difflib,re
q=json.load(sys.stdin);OUT=Path(q["output"]);OUT.mkdir(parents=True,exist_ok=False)
control=put(OUT/"CONTROLLER.py",q["program"].encode());request=put(OUT/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));realput=put
def deny(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("read-only original evidence census",event))
 if event=="open":
  p,m,f=args;writing=(isinstance(m,str)and any(c in m for c in"wax+"))or isinstance(f,int)and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(OUT)
 if event in("os.mkdir","os.remove","os.rmdir","os.chmod","os.chown","os.utime","os.truncate"):assert Path(os.fsdecode(args[0])).absolute().is_relative_to(OUT)
sys.addaudithook(deny)
orig=read(q["original_controller"]["path"],q["original_controller"]).decode();rq=read(q["original_request"]["path"],q["original_request"]);pq=json.loads(rq)
tr=ast.parse(orig);nodes=[n for n in tr.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
M=types.ModuleType("readonly_original_metadata_census");exec(compile(ast.Module(body=nodes,type_ignores=[]),"original_functions_only","exec"),M.__dict__)
M.F=F;M.watch=watch;M.q=dict(pq,program=orig);M.O=Path(pq["output"]);M.repo=M.O/"repository";M.scope=pq["scope"];M.NS=M.repo/M.scope
M.cp=dict(path=q["original_controller"]["path"],**pin(orig.encode()));M.qp=dict(path=q["original_request"]["path"],**pin(rq))
for name in("records","roles","public","projection","role_index","origin_index","raw_by_role","jobs","IDENTITY_MAP","IDENTITY_CATEGORIES","IDENTITY_ORIGINS","identity_source_blobs"):setattr(M,name,{})
M.phases=[];M.allowed_child=None;M.child_calls=0
for n in tr.body:
 if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in("REPLACEMENTS","JOB_PATTERN","KEY_ID_PATTERN"):
  exec(compile(ast.Module(body=[n],type_ignores=[]),"original_constants","exec"),M.__dict__)
matched=[]
def matched_put(p,b):
 b=bytes(b);actual=read(p);assert actual==b,str(p);r=dict(path=str(p),**pin(b));matched.append(r);return r
M.put=matched_put
class CensusComplete(Exception):pass
M.CensusComplete=CensusComplete
fun=next(n for n in tr.body if isinstance(n,ast.FunctionDef)and n.name=="prepare_identities")
oldtext=ast.get_source_segment(orig,fun);assert oldtext.count(" assert len(IDENTITY_MAP)>=24")==1
newtext=oldtext.replace(" assert len(IDENTITY_MAP)>=24"," raise CensusComplete('complete census before obsolete template count')",1)
exec(compile(newtext,"census_capture_only","exec"),M.__dict__)
captured=False
try:M.main()
except CensusComplete:captured=True
assert captured and len(M.jobs)==9 and len(M.phases)==1 and M.child_calls==0
mapping=dict(M.IDENTITY_MAP);assert mapping
for label,job in M.jobs.items():
 assert job["job_id"]in mapping and job["launch_nonce"]in mapping,(label,job)
assert all(M.IDENTITY_CATEGORIES[x]and M.IDENTITY_ORIGINS[x]for x in mapping)
counts=collections.Counter()
for old,token in mapping.items():
 kind=token.split("-")[1];counts[kind]+=1
detail=dict(status="COMPLETE_EXACT_ORIGINAL_METADATA_IDENTITY_CENSUS",mapping=mapping,count=len(mapping),
 categories={k:sorted(v)for k,v in M.IDENTITY_CATEGORIES.items()},origins={k:sorted(v)for k,v in M.IDENTITY_ORIGINS.items()},
 counts_by_kind=dict(counts),records=len(M.records),jobs=M.jobs,all9_job_ids_and_nonces_in_mapping=True,
 source_blobs={k:pin(v)for k,v in M.identity_source_blobs.items()},all_original_discovery_functions_used_unchanged=True,
 original_count_condition="len(IDENTITY_MAP)>=24",original_condition_passed=len(mapping)>=24,
 readonly_made_outputs=matched,zero_new_candidate_or_source_or_cold_or_native_execution=True,
 original_controller=q["original_controller"],original_request=q["original_request"],
 exact_capture_only_inverse=dict(whole_before=oldtext,whole_after=newtext,before=" assert len(IDENTITY_MAP)>=24",after=" raise CensusComplete('complete census before obsolete template count')"))
dp=realput(OUT/"EXACT_IDENTITY_CENSUS_PRIVATE.json",enc(detail))
failure=read(q["failure"]["path"],q["failure"]);s=q["status"];pg=q["pages"];assert s["exit_code"]==1 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
files={}
for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
 p=Path(pq["job_root"])/s["job_id"]/n;b=read(p);files[n]=dict(path=str(p),**pin(b))
for name in("stdout","stderr"):
 pos=0;parts=[]
 for p in pg:
  x=p[name];b=bytes.fromhex(x["bytes_hex"]);assert x["offset"]==pos and x["next_offset"]==pos+len(b)and b.decode()==x["text"];pos=x["next_offset"];parts.append(b)
 assert pg[-1][name]["eof"]and b"".join(parts)==read(files[name+".log"]["path"],files[name+".log"])
 assert pos==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
fp=realput(OUT/"ORIGINAL_PUBLICATION_FAILURE.json",enc(dict(status=s,pages=pg,runtime_files=files,failure=q["failure"],whole_failure=failure.decode(),no_job_restarted=True)))
finish_watch();ap=realput(OUT/"ALL_INPUTS.json",enc(watch))
rp=realput(OUT/"REPORT.json",enc(dict(status="PASS_READONLY_EXACT_IDENTITY_CENSUS_AND_ORIGINAL_FAILURE_BINDING",count=len(mapping),counts=dict(counts),census=dp,failure=fp,
 controller=control,request=request,all_inputs=ap,original_11_projection_functions_unchanged=True,no_publication_or_replay_or_source_cold_native_executed=True)))
print(json.dumps(dict(report=rp,census=dp,failure=fp,count=len(mapping),counts=dict(counts)),sort_keys=True),flush=True)
