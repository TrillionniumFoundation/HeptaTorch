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
def shape(v,d=0):
 if isinstance(v,dict):
  if d>=3:return dict(type="dict",length=len(v),keys=list(v)[:60])
  return {k:shape(x,d+1)for k,x in v.items()}
 if isinstance(v,list):
  return dict(type="list",length=len(v),first=[shape(x,d+1)for x in v[:2]])
 if isinstance(v,str)and len(v)>320:return dict(type="string",length=len(v),prefix=v[:120],suffix=v[-120:])
 return v
H=j(q["creator"]);IH=j(q["independent"]);R=j(H["report"]);IR=j(IH["report"]);out={}
for key in("complete_scope","complete_double_parent_inverse","full_delta","whole_transform_inverse","controller_template_inverse","request_template_inverse","guard_owner_wording_inverse","original_intake_history","self_guard","vector_shape_guard","effect_proof"):
 out["creator_"+key]=shape(j(H[key]))
for key in("complete_scope","complete_tree","reviewer_failed_attempt_and_full_repair","all_u64_effect_and_guard","complete_review_files","original_history_and_pre_dispatch_correction","original_replay"):
 out["independent_"+key]=shape(j(IH[key]))
sc=j(H["complete_scope"])
out["creator_existing_context"]=shape(j(sc["existing_common_to_frozen_context"]))
for tag,e in(("creator_auth",H["authorities"]),("independent_auth",IH["authorities"])):
 a=j(e);out[tag]={k:shape(v)for k,v in a.items()}
outp=put(O/"SCHEMA.json",enc(out));finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
rp=put(O/"REPORT.json",enc(dict(status="PASS_READONLY_PORTABLE_SCHEMA_INTAKE",schema=outp,all_inputs=ap,controller=cp,request=qp,root_acceptance=q["root_acceptance"],no_original_jobs_reexecuted=True,no_source_cold_native_Torch_or_ancestor_execution=True)))
print(json.dumps(dict(report=rp,schema=outp),sort_keys=True),flush=True)
