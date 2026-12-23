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

import struct,subprocess,time
P=json.loads(bind(q["source"]["path"],q["source"]));C=Path(P["candidate"]);J=Path(P["client14"]);O=Path(q["root"]);need(not O.exists(),"fresh cold")
need(P["status"]=="PASS_SOURCE_ONLY"and P["functions"]==4069 and P["unit_count"]==43 and P["whole61_to60_inverse"]and P["client14_unchanged"],"complete source derivation")
for root,want in((C,P["after"]),(J,P["client_after"])):
 need(members(root)==sorted(want),"full membership")
 for n,v in want.items():bind(root/n,v)
for name in("compiler","linker"):bind(q[name],q["toolchain"][name])
O.mkdir(parents=True)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"full cold write");return{"path":str(p),**pin(b)}
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q))
R=C/"tools/current_runtime/source";N=O/"native";argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(R/"manifest.json"),"--source-root",str(R),"--compiler",q["compiler"],"--linker",q["linker"],"--output",str(N)]
t=time.monotonic();proc=subprocess.run(argv,capture_output=True,timeout=300)
process={"argv":argv,"exit_code":proc.returncode,"seconds":time.monotonic()-t,"stdout":put("build.stdout",proc.stdout),"stderr":put("build.stderr",proc.stderr),"stdout_EOF":True,"stderr_EOF":True};put("build.PROCESS.json",enc(process));need(proc.returncode==0 and not proc.stderr,"actual cold completed")
br=bind(N/"build.json");B=json.loads(br)
need(B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["objects_reused"]is False and B["all_inputs_unchanged"]and B["functions"]==4069 and B["units_planned"]==43 and B["limits"]==P["limits"],"cold native source/limit identity")
need(len(B["processes"])==44 and all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in B["processes"]),"44 actual native processes")
external=0;objects={}
for u in B["units"]:
 b=bind(N/(u["name"]+".o"),{"bytes":u["object_bytes"],"sha256":u["object_sha256"]});objects[u["name"]]=pin(b);need(b[:6]==b"\x7fELF\x02\x01","ELF64")
 off=struct.unpack_from("<Q",b,40)[0];size,count=struct.unpack_from("<HH",b,58)
 for i in range(count):
  h=struct.unpack_from("<IIQQQQIIQQ",b,off+i*size)
  if h[1]==4:need(h[9]==24 and h[5]%24==0,"complete RELA");external+=h[5]//24
need(external==P["external_calls_after"],"same actual relocations")
native=bind(N/"heptatorch")
for p,v in list(watch.items()):need(read(p)[1]==v,"all input bytes and9 stable")
result={"schema":"heptatorch.complex-global-sum.cold.r46.v1","status":"PASS_COLD","native":{"path":str(N/"heptatorch"),**pin(native)},"source":q["source"],"client14":str(J),"build":{"path":str(N/"build.json"),**pin(br)},"functions":4069,"units":43,"native_processes":44,"external_calls":external,"objects":objects,"objects_reused":False,"all14_limits_unchanged":True,"whole61_to60_inverse_and14_unchanged":True,"process":process,"full_pytorch_rewrite_complete":False}
ref=put("REPORT.json",enc(result));put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":result["status"],"native":result["native"],"build":result["build"],"report":ref,"functions":4069,"units":43,"external_calls":external,"process":process},sort_keys=True),flush=True)
