import ast,concurrent.futures,hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback,types
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(path,expected=None):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"real input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular nlink1");b=f.read();c=os.fstat(f.fileno())
 d=p.stat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if expected is not None:need(pin(b)==ident(expected),"whole input "+str(p))
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete persisted bytes");return dict(path=str(p),**pin(b))
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("60 second preparation")));signal.alarm(60)
started=time.time_ns();payload_raw=read(sys.argv[1],{"bytes":341150,"sha256":"f87c25337beedbb383aed165bde6feb042aad4a74d277057d39f3b8c49118bb0"});q=json.loads(payload_raw)
patch_raw=read(sys.argv[2],{"bytes":38604,"sha256":"2bbf31c9fbe130da2b052a935d62b86f24a5cdff67ff61da5e0d57f46ff6762e"});patch=json.loads(patch_raw)
need(patch["original_payload_identity"]==pin(payload_raw),"original preparation payload")
for n,row in patch["corrected_files"].items():
 need(pin(row["raw"].encode())==ident(row),"whole corrected control");q["files"][n]=row["raw"];q["expected_files"][n]=ident(row)
root=P(q["root"]);need(not root.exists(),"fresh repair root");here=P(q["controls"]);here.mkdir(parents=True);prep=root/"preparation-v1";prep.mkdir()
R=dict(schema="r47.complex-leaf-cfg-repair.preflight.v1",status="STARTING",started_time_ns=started,payload=pin(payload_raw),control_correction=pin(patch_raw),source_gate_executed=False,compiler_executed=False,native_executed=False)
try:
 jobs=[]
 for n,raw in q["files"].items():jobs.append((n,raw.encode(),None))
 for n,e in q["copies"].items():jobs.append((n,read(e["path"],e),e))
 need(len(jobs)==len(q["expected_files"])==len({n for n,b,e in jobs}),"exact control membership")
 for n,b,e in jobs:need(P(n).as_posix()==n and not P(n).is_absolute()and ".."not in P(n).parts and pin(b)==q["expected_files"][n],"fixed whole control "+n)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  futures=[pool.submit(write,here/n,b)for n,b,e in jobs];rows={n:f.result()for(n,b,e),f in zip(jobs,futures)}
 compiled=[]
 for n,b,e in jobs:
  if n.endswith(".py"):ast.parse(b,str(here/n));compile(b,str(here/n),"exec");compiled.append(n)
 E=types.ModuleType("_repair_cfg_preflight");E.__file__=str(here/"CFG_EQUIVALENCE.py");sys.modules[E.__name__]=E;exec(compile(read(E.__file__),E.__file__,"exec"),E.__dict__)
 S=json.loads(read(here/"SPEC.json"));eq=E.verify(S);neg=E.negative_controls(S)
 R.update(status="PASS_CONTROL_AST_AND_CFG_RELATION_ONLY",files=rows,compiled_python=compiled,relation=eq,negative_controls=neg,
  copy_sources=q["copies"],whole_inputs_unchanged=all(read(e["path"],e)==read(here/n)for n,e in q["copies"].items()))
except BaseException as e:R.update(status="FAIL_CONTROL_AST_AND_CFG_RELATION_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 signal.alarm(0);R["finished_time_ns"]=time.time_ns();rp=write(prep/"REPORT.json",enc(R));hp=write(prep/"HANDOFF.json",enc(dict(status=R["status"],report=rp)))
 print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_CONTROL_AST_AND_CFG_RELATION_ONLY"else 1)
