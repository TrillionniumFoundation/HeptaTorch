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
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);os.umask(0o022)
cp=put(O/"PREPARE.py",q["program"].encode());qp=put(O/"PREPARE_REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
rq=q["request"];old=rq["packaging_failure"];raw=read(old["failure_inputs"]["path"])
old["failure_inputs"]=dict(path=old["failure_inputs"]["path"],**pin(raw))
oldc=read(old["controller"]["path"],old["controller"]).decode()
oldq=json.loads(read(old["request"]["path"],old["request"]))
assert read(old["runner"]["path"],old["runner"])==oldq["runner"].encode()
assert oldq["output"].endswith("/publication-v1")and rq["output"].endswith("/publication-v2")
H=json.loads(read(rq["creator"]["path"],rq["creator"]));inv=json.loads(read(H["complete_double_parent_inverse"]["path"],H["complete_double_parent_inverse"]))
parent_schema={k:sorted(v)for k,v in inv.items()}
recovery=rq["review_intake_full_pages"];pages=[]
for i,e in enumerate(recovery["groups"]):
 g=json.loads(read(e["path"],e));assert g["page_first"]==i*10==len(pages)and g["total_pages"]==79
 assert g["job_id"]==recovery["job_id"]and len(g["pages"])==g["page_count"]==min(10,79-len(pages));pages.extend(g["pages"])
IH=json.loads(read(rq["independent"]["path"],rq["independent"]));A=json.loads(read(IH["original_authorities"]["path"],IH["original_authorities"]))
original=A["review_intake_v1"];assert original["pages_complete"]is False and len(original["pages"])==1
oldpage=json.loads(read(original["pages"][0]["path"],original["pages"][0]))
for stream in("stdout","stderr"):
 pos=0;parts=[]
 for page in pages:
  s=page[stream];z=bytes.fromhex(s["bytes_hex"])
  assert s["offset"]==pos and s["next_offset"]==pos+len(z)and z.decode()==s["text"]
  assert s["size"]==(1289494 if stream=="stdout"else 0);pos=s["next_offset"];parts.append(z)
 assert pages[-1][stream]["eof"]and oldpage[stream]==pages[0][stream]
 assert b"".join(parts)==read(original["runtime_files"][stream+".log"]["path"],original["runtime_files"][stream+".log"])
for name,e in original["runtime_files"].items():
 assert read(Path(rq["job_root"])/original["job_id"]/name)==read(e["path"],e)
assert len(pages)==79

for name,code in(("CONTROLLER.py",q["controller"]),("replay_local_static.py",q["request"]["runner"])):
 compile(code,name,"exec");ast.parse(code);put(O/name,code.encode())
f=lambda s:{n.name:ast.get_source_segment(s,n)+"\n"for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
t=read(q["request"]["template_controller"]["path"],q["request"]["template_controller"]).decode()
tf,nf=f(t),f(q["controller"]);names=("project_string","project_value","project_blob","number_leaves","identity_kind","decoded_texts","add_identity","discover_value","discover_text","check_sensitive_public","privacy")
assert all(tf[n]==nf[n]for n in names)
assert f(oldc)["verify_job"]==nf["verify_job"]
assert all(f(oldc)[n]==nf[n]for n in names)
request=put(O/"REQUEST.json",enc(q["request"]))
launch=dict(host="public-host-0001",executable="/usr/bin/python3",args=["-I","-B","-S","-c",q["controller"]],cwd=q["cwd"],stdin=json.dumps(dict(q["request"],program=q["controller"]),ensure_ascii=True),timeout_seconds=1800,memory_max_bytes=4294967296,idempotency_key=q["key"])
lp=put(O/"PREPARED_LAUNCH.json",enc(launch))
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
rp=put(O/"REPORT.json",enc(dict(status="PREPARED_UNARY_NOGRAD_STATIC_PUBLICATION_ONLY_NOT_LAUNCHED",controller=dict(path=str(O/"CONTROLLER.py"),**pin(q["controller"].encode())),request=request,runner=dict(path=str(O/"replay_local_static.py"),**pin(q["request"]["runner"].encode())),launch=lp,identity_projection_functions_unchanged=list(names),original_pagination_verifier_unchanged=True,recovered_full_pages=79,original_partial_archive_preserved=True,double_parent_schema=parent_schema,all_inputs=ap,no_source_cold_native_Torch_or_Git=True)))
print(json.dumps(dict(report=rp,launch=lp,controller=dict(path=str(O/"CONTROLLER.py"),**pin(q["controller"].encode())),request=request,runner=dict(path=str(O/"replay_local_static.py"),**pin(q["request"]["runner"].encode()))),sort_keys=True),flush=True)
