import hashlib,json,os,stat,sys,types
from pathlib import Path
STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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

import subprocess,time
ROOT=Path(__file__).absolute().parent
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"use python -I -B -S")
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"complete output");return{"path":str(p),**pin(b)}
def tree(root,want):
 root=Path(root);need(members(root)==sorted(want),"complete tree membership "+str(root))
 for name,v in want.items():bind(root/name,v)
def inputs(expected):
 idx=json.loads(bind(ROOT/"SOURCE_INPUTS.json",expected))
 for name,v in idx["files"].items():bind(ROOT/name,v)
 return json.loads(bind(ROOT/"CONTRACT.json"))
def proof(p):
 b=bind(Path(p));return json.loads(b),{"path":str(Path(p)),**pin(b)}
def stable():
 for p,v in list(watch.items()):need(read(p)[1]==v,"all input bytes and9 unchanged")
def run(label,script,request,out,timeout=650):
 argv=[sys.executable,"-I","-B","-S",str(script)];t=time.monotonic()
 p=subprocess.run(argv,input=enc(request),capture_output=True,timeout=timeout)
 r={"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-t,"stdout":put(out/"processes"/(label+".stdout"),p.stdout),"stderr":put(out/"processes"/(label+".stderr"),p.stderr),"stdout_EOF":True,"stderr_EOF":True}
 put(out/"processes"/(label+".json"),enc(r));return r
def finish(out,result):
 stable();ref=put(out/"REPORT.json",enc(result));put(out/"ALL_INPUTS.json",enc(watch))
 print(json.dumps({"status":result["status"],"report":ref},sort_keys=True))
