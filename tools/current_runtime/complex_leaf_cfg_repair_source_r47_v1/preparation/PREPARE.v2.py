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
started=time.time_ns();payload_raw=read(sys.argv[1],{"bytes":104701,"sha256":"d8eb9a470a6da86aeb4095f3a52d91093d57fd1e36f3763b3accfc5b7e23649b"});q=json.loads(payload_raw)
root=P(q["root"]);here=P(q["controls"]);need(root.is_dir()and not here.exists(),"fresh repair control sibling");here.mkdir();prep=root/"preparation-v2";prep.mkdir()
R=dict(schema="r47.complex-leaf-cfg-repair.preflight.v1",status="STARTING",started_time_ns=started,payload=pin(payload_raw),old_source_v1_failure_preserved=True,source_gate_executed=False,compiler_executed=False,native_executed=False)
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
 d=json.loads(read(here/"MODEL_COMPARISON_DIAGNOSTIC.json"));packed=read(d["complete"]["file"]["path"],d["complete"]["file"])
 import zlib
 complete_raw=zlib.decompress(packed);need(pin(complete_raw)==d["complete"]["decoded"],"whole diagnostic model outputs")
 complete=json.loads(complete_raw);old_model=complete["original"];new_model=complete["candidate"];differences=[]
 def differences_at(a,b,path):
  if type(a)is not type(b):differences.append(dict(path=path,kind="type",before=a,after=b));return
  if isinstance(a,dict):
   need(set(a)==set(b),"same original model JSON keys after serialization")
   for k in sorted(a):differences_at(a[k],b[k],path+"/"+k.replace("~","~0").replace("/","~1"))
  elif isinstance(a,list):
   need(len(a)==len(b),"same full list lengths")
   for i,(x,y)in enumerate(zip(a,b)):differences_at(x,y,path+"/"+str(i))
  elif a!=b:differences.append(dict(path=path,kind="source_identity",before=a,after=b))
 differences_at(old_model,new_model,"")
 name=S["function"];expected={"/spec/bytes","/spec/sha256","/new_helpers/"+name+"/bytes","/new_helpers/"+name+"/sha256","/complete_real_helpers/"+name+"/bytes","/complete_real_helpers/"+name+"/sha256","/complete_real_helpers/"+name+"/whole_utf8"}
 need({e["path"]for e in differences}==expected,"only seven exact source identity scalar differences")
 need(d["normalized_equal"]is True and d["all_normalized_differences"]==[] and len(d["all_raw_differences"])==4,"exact four original Python key-type differences")
 mr=write(prep/"MODEL_IDENTITY_AND_SERIALIZATION_DIFF.json",enc(dict(schema="r47.cfg-model-exact-json-pointer-diff.v1",diagnostic_report=pin(read(here/"MODEL_COMPARISON_DIAGNOSTIC.json")),complete_original_and_candidate=d["complete"],source_identity_differences=differences,python_key_type_differences=d["all_raw_differences"],all_other_values_calls_steps_states_equal=True)))
 R["model_json_pointer_differences"]=mr
 R.update(status="PASS_CONTROL_AST_AND_CFG_RELATION_ONLY",files=rows,compiled_python=compiled,relation=eq,negative_controls=neg,
  copy_sources=q["copies"],whole_inputs_unchanged=all(read(e["path"],e)==read(here/n)for n,e in q["copies"].items()))
except BaseException as e:R.update(status="FAIL_CONTROL_AST_AND_CFG_RELATION_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 signal.alarm(0);R["finished_time_ns"]=time.time_ns();rp=write(prep/"REPORT.json",enc(R));hp=write(prep/"HANDOFF.json",enc(dict(status=R["status"],report=rp)))
 print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_CONTROL_AST_AND_CFG_RELATION_ONLY"else 1)
