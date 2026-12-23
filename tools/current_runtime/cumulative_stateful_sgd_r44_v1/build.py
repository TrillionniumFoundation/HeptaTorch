import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)

ap=argparse.ArgumentParser(description="Restore and cold-build the complete 4065-function cumulative native SGD candidate.")
for key in("repository","output"):ap.add_argument("--"+key,type=Path,required=True)
for key in("compiler","linker"):ap.add_argument("--"+key,type=Path)
ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--restore-only",action="store_true");args=ap.parse_args()
S=Path(__file__).absolute().parent;repository=args.repository.absolute();O=args.output.absolute()
need(not O.exists(),"fresh cold output");I=json.loads(bind(S/"SOURCE_INPUTS.json",args.inputs_sha256))
need(I["schema"]=="heptatorch.cumulative-stateful-sgd.source-inputs.r44.v1","source schema")
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative public source");bind(S/name,p)
BASE=json.loads(bind(S/"BASE.json"));E=json.loads(bind(S/"EXPECTED.json"));parent=BASE["parent_public"]
P=repository/parent["namespace"];index=json.loads(bind(P/"SOURCE_INPUTS.json",parent["source_inputs_sha256"]))
for name,p in index["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative parent input");bind(P/name,p)
O.mkdir(mode=0o700,parents=True)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole durable output");return{"path":str(p),**pin(b)}
processes=[]
def run(argv,label,timeout=300):
 p=subprocess.run(argv,capture_output=True,timeout=timeout)
 stdout=put(label+".stdout",p.stdout);stderr=put(label+".stderr",p.stderr)
 receipt={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":stdout,"stderr":stderr}
 processes.append(receipt);put(label+".PROCESS.json",enc(receipt))
 need(p.returncode==0 and not p.stderr,"successful public process "+label)
run([sys.executable,"-I","-B","-S",str(P/"build.py"),"--repository",str(repository),"--output",str(O/"parent"),"--restore-only","--inputs-sha256",parent["source_inputs_sha256"]],"restore-parent")
run([sys.executable,"-I","-B","-S",str(S/"apply.py"),"--parent",str(O/"parent/source/candidate"),"--client14",str(O/"parent/source/client14"),"--output",str(O/"source"),"--inputs-sha256",args.inputs_sha256],"apply")
C=O/"source/candidate";J=O/"source/client14";proof=json.loads(bind(O/"source/SOURCE_PROOF.json"))
need(proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==4065 and proof["external_calls_after"]==20560 and proof["complete60_inverse"]and proof["whole_function_inverse"]and proof["all_other4047_function_bodies_and_owners_unchanged"],"complete qualified source derivation")
for root,want in((C,E["source60"]),(J,E["client14"]),(O/"source/reverse-source",BASE["source60"]),(O/"source/reverse-client14",BASE["client14"])):
 need(members(root)==sorted(want),"complete source/client membership")
 for name,p in want.items():bind(root/name,p)
if args.restore_only:
 for p,v in watch.items():need(read(p)[1]==v,"all complete input bytes and9 stable")
 result={"schema":"heptatorch.cumulative-stateful-sgd.portable-source.r44.v1","status":"PASS_PORTABLE_CUMULATIVE_SGD_SOURCE","candidate":str(C),"client14":str(J),"functions":4065,"units":42,"external_calls":20560,"processes":processes,"native_executed":False,"full_pytorch_rewrite_complete":False}
 put("REPORT.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True);raise SystemExit(0)
for name in("compiler","linker"):
 need(getattr(args,name)is not None,"exact compiler and linker are required for a cold build");bind(getattr(args,name).absolute(),E["toolchain"][name])
R=C/"tools/current_runtime/source";N=O/"native"
run([sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(R/"manifest.json"),"--source-root",str(R),"--compiler",str(args.compiler.absolute()),"--linker",str(args.linker.absolute()),"--output",str(N)],"cold",300)
raw=bind(N/"build.json");B=json.loads(raw)
need(B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["objects_reused"]is False and B["all_inputs_unchanged"]and B["functions"]==4065 and B["units_planned"]==42 and B["limits"]==E["limits"],"actual fresh same-source native build")
need(len(B["processes"])==43 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in B["processes"]),"all43 completed actual compiler/linker processes")
need({p["name"]:{"bytes":p["object_bytes"],"sha256":p["object_sha256"]}for p in B["units"]}==E["objects42"],"exact42 qualified objects")
external=0
for name,p in E["objects42"].items():
 b=bind(N/(name+".o"),p);need(b[:6]==b"\x7fELF\x02\x01","native ELF64")
 off=struct.unpack_from("<Q",b,40)[0];size,count=struct.unpack_from("<HH",b,58)
 for i in range(count):
  h=struct.unpack_from("<IIQQQQIIQQ",b,off+i*size)
  if h[1]==4:need(h[9]==24 and h[5]%24==0,"RELA shape");external+=h[5]//24
need(external==E["external_calls"]==20560,"actual20560 external relocations")
bind(N/"heptatorch",E["native"])
need(members(C)==sorted(E["source60"])and members(J)==sorted(E["client14"]),"final complete source membership")
for p,v in watch.items():need(read(p)[1]==v,"all whole bytes and nine fields stable")
result={"schema":"heptatorch.cumulative-stateful-sgd.portable-cold.r44.v1","status":"PASS_PORTABLE_CUMULATIVE_SGD_COLD","native":E["native"],"functions":4065,"units":42,"native_processes":43,"external_calls":external,"objects_reused":False,"all42_objects_byte_identical":True,"all14_limits_unchanged":True,"whole60_and14_inverse":True,"processes":processes,"inputs":watch,"all_bound_bytes_and_nine_fields_unchanged":True,"default_promoted":False,"full_pytorch_rewrite_complete":False}
put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k not in("inputs","processes")},sort_keys=True),flush=True)
