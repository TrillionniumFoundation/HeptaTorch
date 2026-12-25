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
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(event)
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
repair=q["adapter_repair"];old=read(repair["old_controller_path"]).decode();assert old==repair["whole_before_controller"]
work=old
for edit in repair["edits"]:assert work.count(edit["before"])==1;work=work.replace(edit["before"],edit["after"],1)
assert work==q["program"]
for edit in reversed(repair["edits"]):assert work.count(edit["after"])==1;work=work.replace(edit["after"],edit["before"],1)
assert work==old
repair_pin=put(O/"ADAPTER_WHOLE_REPAIR_AND_ORIGINAL_FAILURE.json",enc(dict(whole_before=old,whole_after=q["program"],edits=repair["edits"],original_status=repair["status"],original_read=repair["read"],failure="Missing __file__ in the unchanged builder module adapter")))
P=j(q["base"]);S=j(P["actual_common4392"]);VP=j(P["frozen_V8_plan"])
RR="tools/current_runtime/source/runtime.hepta";BR="tools/current_runtime/build.py"
br=read(Path(S["candidate"])/BR,S["after"][BR]);raw=read(Path(S["candidate"])/RR,S["after"][RR])
M=types.ModuleType("fixed_parser");M.__file__=str(Path(S["candidate"])/BR);exec(compile(br,M.__file__,"exec"),M.__dict__);defs=M.parse_source(raw)["definitions"]
rows={}
for n,e in q["targets"].items():
 frozen=read(e["path"],e);actual=defs[n];context=P["whole_actual_common_to_final_inverse"]["changed_functions"].get(n)
 if actual!=frozen:
  assert context and context["whole_before"].encode()==actual and context["whole_after"].encode()==frozen
  assert context["before"]==pin(actual)and context["after"]==pin(frozen)
 else:assert context is None
 v8=VP.get("common_changed_functions",{}).get(n)
 rows[n]=dict(common=put(O/"functions"/"common4392"/(n+".hepta"),actual),frozen=put(O/"functions"/"frozen4396"/(n+".hepta"),frozen),whole_common=actual.decode(),whole_frozen=frozen.decode(),whole_context=context,frozen_V8_original_change=v8)
failure=j(q["failure"]);assert failure["status"]=="FAIL_STATIC_LOSS_REDUCTION_SHARING_PROOF"
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc(dict(status="PASS_EXACT_EXISTING_COMMON_TO_FROZEN_REDUCTION_CONTEXT",controller=cp,request=qp,base=q["base"],actual_source=P["actual_common4392"],whole_rows=rows,prior_failed_assumption=q["failure"],all_inputs=ap,no_source_cold_or_behavior=True)))
print(json.dumps(dict(report=rp,rows={n:dict(common=r["common"],frozen=r["frozen"],whole_common=r["whole_common"],whole_context=r["whole_context"])for n,r in rows.items()}),sort_keys=True),flush=True)
