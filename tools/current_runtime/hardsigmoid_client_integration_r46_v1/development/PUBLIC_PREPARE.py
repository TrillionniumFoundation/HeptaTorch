import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

import subprocess,time,traceback
O=Path(q["output"]);need(not O.exists(),"fresh combined client public package");O.mkdir(parents=True)
R=O/"repository";P=R/q["prefix"];P.mkdir(parents=True)
def put(rel,b,mode=0o644):
 p=P/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole public package file");f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(read(p)[0]==b,"whole public package readback");return {"path":str(p),**pin(b)}
def copyto(rel,p):
 b=bind(p["path"],p);put(rel,b);return b
S=q["component_inputs"]
raws={name:copyto("source/"+name+".json",p)for name,p in (("hardsigmoid",S["parent_source"]),("assign",S["assign_source"]),("methods",S["methods_source"]),("merge",S["integrated_source"]))}
H=json.loads(raws["hardsigmoid"]);A=json.loads(raws["assign"]);M=json.loads(raws["methods"]);merged=json.loads(raws["merge"])
layout={"hardsigmoid":[],"assign":{},"tensor_methods":"source/deltas/tensor_methods_added.py"}
for d in H["client_deltas"]:
 row={"label":d["label"],"module":d["module"]}
 for kind in("before","after"):
  rel="source/deltas/hardsigmoid/"+d["label"]+"."+kind+".py";copyto(rel,d[kind]);row[kind]=rel
 layout["hardsigmoid"].append(row)
for name,d in A["whole_methods"].items():
 row={}
 for kind in("before","after"):
  rel="source/deltas/assign/"+name+"."+kind+".py";copyto(rel,d[kind]);row[kind]=rel
 layout["assign"][name]=row
put(layout["tensor_methods"],M["whole_added_block"].encode());put("SOURCE_LAYOUT.json",enc(layout))
for name,body in q["code"].items():compile(body,name,"exec",dont_inherit=True,optimize=0);put(name,body.encode())
C=q["methods_controls"];copyto("controls200/PLAN.json",C["plan"]);copyto("controls200/WORKER.py",C["worker"]);copyto("controls200/REFERENCE.json",C["torch"]);copyto("controls200/compare.py",q["method_comparator"])
for item in q["owner_dependencies"]:
 name="owner_client.py"if item["path"].endswith("/owner_client.py")else"owner_observer.py";copyto("controls200/"+name,item)
specs={}
for name,label in(("assign84","controls84"),("training8","controls8")):
 a=q[name];specs[name]=a["controls"]
 for rel,p in a["controls"]["files"].items():copyto(label+"/"+rel,{"path":str(Path(a["controls_root"])/rel),**p})
 copyto(label+"/REFERENCE.json",a["reference"])
put("CONTROLS.json",enc(specs))
for name,p in q["prior_reports"].items():copyto("original-results/"+name+".json",p)
put("README.md",q["readme"].encode())
core={n:pin(read(P/n)[0])for n in members(P)}
I={"schema":"heptatorch.combined-client.public-inputs.r46.v1","files":core,"parent_client14":H["client_after"],"expected_client14":{n:{k:p[k]for k in("bytes","sha256")}for n,p in merged["after"].items()},"native":{k:S["native"][k]for k in("bytes","sha256")},"HIA_unchanged":True,"whole_original_populations":{"methods":200,"assignment":80,"ownership":4,"postassignment_training":8}}
ip=put("SOURCE_INPUTS.json",enc(I))
before={n:pin(read(P/n)[0])for n in members(P)}
argv=["/usr/bin/python3","-I","-B","-S",str(P/"run.py"),"--parent-client14",q["parent_client14"],"--native",S["native"]["path"],"--source-inputs-sha256",ip["sha256"],"--output",q["run_output"]]
start=time.monotonic()
with(O/"public.stdout").open("xb")as out,(O/"public.stderr").open("xb")as err:proc=subprocess.run(argv,stdout=out,stderr=err,timeout=1100)
process={"argv":argv,"exit_code":proc.returncode,"seconds":time.monotonic()-start,"stdout":pin(bind(O/"public.stdout")),"stderr":pin(bind(O/"public.stderr")),"stdout_EOF":True,"stderr_EOF":True}
outcome=json.loads(bind(Path(q["run_output"])/"REPORT.json"))
need({n:pin(read(P/n)[0])for n in members(P)}==before,"all public package core unchanged")
for path,v in list(watch.items()):need(read(path)[1]==v,"all original components controls and reports unchanged")
report={"schema":"heptatorch.combined-client.public-preparation.r46.v1","status":outcome["status"],"repository":str(R),"prefix":q["prefix"],"source_inputs":ip,"public_report":{"path":str(Path(q["run_output"])/"REPORT.json"),**pin(read(Path(q["run_output"])/"REPORT.json")[0])},"process":process,"core_files":len(before),"core_bytes":sum(v["bytes"]for v in before.values()),"frozen_core":before,"full_pytorch_rewrite_complete":False}
b=enc(report);rp=O/"REPORT.json";rp.write_bytes(b);need(read(rp)[0]==b,"whole preparation report")
print(json.dumps({"report":{"path":str(rp),**pin(b)},"status":report["status"],"repository":str(R),"prefix":q["prefix"],"source_inputs":ip,"public_report":report["public_report"],"core_files":report["core_files"],"core_bytes":report["core_bytes"],"process":process},sort_keys=True))
sys.exit(0 if proc.returncode==0 and outcome["status"]=="PASS_PUBLIC_COMBINED_CLIENT_200_ASSIGN80_OWNER4_TRAINING8"else 1)
