import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
q=json.load(sys.stdin);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"single regular input")
 b=p.read_bytes();ph={k:str(getattr(a,k))for k in P};need(ph=={k:str(getattr(p.lstat(),k))for k in P},"unchanged complete read")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,r=read(p)
 if expected:need(all(r[k]==expected[k]for k in("bytes","sha256")),"exact input "+str(p))
 watch[str(p)]=r;return b
E=Path(q["execution"]);E.mkdir(parents=True,exist_ok=False);os.umask(0o077)
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback");return {"path":str(p),**pin(b)}
put(E/"controller.py",q["controller_source"].encode());put(E/"request.json",enc(q))
O=Path(q["observer"])
if q["prepare"]:
 O.mkdir(parents=True,exist_ok=False)
 helper=bind(q["basis_helper"],{"bytes":19219,"sha256":"acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"})
 compile(q["driver_source"],str(O/"error_effects.py"),"exec")
 put(O/"run.py",helper);put(O/"error_effects.py",q["driver_source"].encode())
 put(O/"MAIN_DERIVATION.json",enc(q["main_derivation"]))
 put(O/"TORCH_DRIVER_DERIVATION.json",enc(q["torch_derivation"]))
 put(O/"OBSERVATION_DERIVATION.json",enc(q["observation_derivation"]))
 for name,source in q["owner_sources"].items():
  if name.endswith(".py"):compile(source,str(O/name),"exec")
  put(O/name,source.encode())
bind(O/"run.py",{"bytes":19219,"sha256":"acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"})
bind(O/"error_effects.py",pin(q["driver_source"].encode()))
bind(O/"MAIN_DERIVATION.json");bind(O/"TORCH_DRIVER_DERIVATION.json");bind(O/"OBSERVATION_DERIVATION.json")
for name,source in q["owner_sources"].items():bind(O/name,pin(source.encode()))
bind(q["image"]["path"],q["image"])
F=q["frontend"];bind(F["client_index"]["path"],F["client_index"]);C=Path(F["client"])
need(sorted(p.name for p in C.glob("*.py"))==sorted(F["modules"]),"complete exact client inventory")
for name,row in F["modules"].items():bind(C/name,row)
T=Path(q["reference"]).parent
for name in("request.json","plan.json","inputs-before.json","inputs-after.json","report.json","case-results.json"):bind(T/name)
need(pin(bind(q["reference"]))=={"bytes":84858,"sha256":"9b92029984b7b12a64cec53bc34282f426f0f30703f58ef6c3cd415d8d0887d6"},"full actual Torch observations")
put(E/"inputs-before.json",enc(watch))
argv=["/usr/bin/python3","-I","-S","-B",str(O/"error_effects.py"),"--client",str(C.parent),"--binary",q["image"]["path"],"--expected-image-sha256",q["image"]["sha256"],"--reference",q["reference"],"--output",q["output"]]
put(E/"invocation.json",enc({"argv":argv,"automatic_retry":False,"complete_population":16,"error_attempts":16}))
with(E/"stdout").open("xb")as out,(E/"stderr").open("xb")as err:r=subprocess.run(argv,stdout=out,stderr=err,timeout=540)
for p,row in watch.items():need(read(p)[1]==row,"full input bytes and nine fields unchanged")
put(E/"inputs-after.json",enc(watch));put(E/"process.json",enc({"exit_code":r.returncode,"automatic_retry":False,"stdout":pin((E/"stdout").read_bytes()),"stderr":pin((E/"stderr").read_bytes())}))
rp=Path(q["output"])/"report.json"
report=json.loads(rp.read_bytes())if rp.exists()else None
result={"process_exit_code":r.returncode,"report":None if report is None else {"pin":pin(rp.read_bytes()),"path":str(rp),"status":report["status"],"cases":report["cases"],"passed":report["passed"],"failed":report["failed"],"observed_error_attempts":report["observed_error_attempts"]},"input_files":len(watch),"full_input_bytes_and_nine_fields_unchanged":True}
put(E/"SUMMARY.json",enc(result));print(json.dumps(result),flush=True)
if report is None:raise SystemExit(3)
raise SystemExit(0 if r.returncode in(0,2) else 4)
