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

import concurrent.futures,copy,math,struct,subprocess,time
O=Path(q["output"]);need(not O.exists(),"fresh sum56 qualification");O.mkdir(parents=True)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"full output readback");return{"path":str(p),**pin(b)}
put("WORKER.py",q["worker"].encode());put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q));put("PLAN.json",enc(q["plan"]))
P=json.loads(bind(q["source"]["path"],q["source"]))
for name,p in P["after"].items():bind(Path(P["candidate"])/name,p)
for name,p in P["client_after"].items():bind(Path(q["client"])/name,p)
for image in q["images"].values():bind(image["path"],image)
bind(q["plan"]["owner_path"]);bind(str(Path(q["plan"]["owner_path"]).with_name("owner_client.py")))
def run(label):
 backend="torch"if label=="torch"else"native";image=q["images"]["candidate"if label=="torch"else label]
 exe=q["torch_python"]if label=="torch"else"/usr/bin/python3"
 argv=[exe,"-I","-B"]+([]if label=="torch"else["-S"])+[str(O/"WORKER.py"),"--backend",backend,"--output",str(O/label),"--image",image["path"],"--expected",image["sha256"],"--client",q["client"]]
 started=time.monotonic();p=subprocess.run(argv,input=enc(q["plan"]),capture_output=True,timeout=180,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"})
 authority={"argv":argv,"exit_code":p.returncode,"elapsed_seconds":time.monotonic()-started,"stdout":put(label+".stdout",p.stdout),"stderr":put(label+".stderr",p.stderr),"stdout_EOF":True,"stderr_EOF":True}
 put(label+".PROCESS.json",enc(authority));return label,authority
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:authorities=dict(ex.map(run,("baseline","candidate","torch")))
reports={name:json.loads(bind(O/name/"REPORT.json"))for name in authorities};by={name:{c["id"]:c for c in report["cases"]}for name,report in reports.items()};checks={}
for label in ("baseline","candidate"):
 rows=[]
 for c in q["plan"]["cases"]:
  a=by[label][c["id"]];b=by["torch"][c["id"]];same=False;error=None;difference=None
  if a["status"]==b["status"]=="PASS_OBSERVATION":
   first=a["observation"];second=b["observation"]
   if c["comparison"]=="exact":same=first==second
   else:
    first=copy.deepcopy(first);second=copy.deepcopy(second);fmt="<ff"if c["dtype"]=="complex64"else"<dd"
    av=complex(*struct.unpack(fmt,bytes.fromhex(first["output"].pop("raw"))));bv=complex(*struct.unpack(fmt,bytes.fromhex(second["output"].pop("raw"))))
    difference=abs(av-bv);same=first==second and math.isfinite(difference)and difference<=c["atol"]+c["rtol"]*abs(bv)
  owner=bool(a.get("ownership",{}).get("only_descriptor_pages_remain")and a.get("replay",{}).get("all_wire_bytes_equal"))
  rows.append({"id":c["id"],"comparison":c["comparison"],"observed":a["status"],"oracle_observed":b["status"],"output_matches":same,"complete_owner_replay":owner,"passed":same and owner,"absolute_difference":difference,"error":a.get("error"),"oracle_error":b.get("error")})
 checks[label]=rows
for path,v in list(watch.items()):need(read(path)[1]==v,"all bound physical inputs stable")
passed=sum(x["passed"]for x in checks["candidate"]);result={"schema":"heptatorch.complex-global-sum56.r46.v1","status":"PASS_COMPLEX_SUM56"if passed==56 else"COMPLEX_SUM_GAPS_PRESERVED","total":56,"passed":passed,"baseline_passed":sum(x["passed"]for x in checks["baseline"]),"cases":checks,"source":q["source"],"images":q["images"],"authorities":authorities,"full_pytorch_rewrite_complete":False}
ref=put("REPORT.json",enc(result));put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":result["status"],"report":ref,"passed":passed,"total":56,"baseline_passed":result["baseline_passed"],"failures":[x for x in checks["candidate"]if not x["passed"]]},sort_keys=True));sys.exit(0 if passed==56 else 1)
