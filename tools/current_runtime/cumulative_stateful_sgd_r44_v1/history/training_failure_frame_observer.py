import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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

R=Path(q["root"]);out={}
def frames(raw,magic):
 rows=[];at=0
 while at<len(raw):
  need(len(raw)-at>=16 and raw[at:at+8]==magic,"complete frame envelope")
  size=struct.unpack_from("<Q",raw,at+8)[0];end=at+16+size;need(size<=1048576 and end<=len(raw),"full bounded frame")
  rows.append(raw[at+16:end]);at=end
 need(at==len(raw),"all complete bytes consumed");return rows
for case in q["cases"]:
 d=R/"native"/case/"full/trace";rq=frames(bind(d/"requests.frames.bin"),b"HTOWNR01");rp=frames(bind(d/"responses.frames.bin"),b"HTOWNS01");need(len(rq)==len(rp),"complete paired traffic")
 updates=[];backward=[];linears=[];failures=[]
 for i,(a,b)in enumerate(zip(rq,rp),1):
  count=struct.unpack_from("<Q",a,8)[0];need(32+64*count<=len(a),"all command records")
  ops=[struct.unpack_from("<Q",a,32+64*k)[0]for k in range(count)]
  status=struct.unpack_from("<Q",b,24)[0]
  if any(op in(9,61130)for op in ops):updates.append({"frame":i,"ops":ops,"status":status})
  if any(op in(57,58)for op in ops):backward.append({"frame":i,"status":status})
  if 15 in ops:linears.append({"frame":i,"status":status})
  if status:failures.append({"frame":i,"ops":ops,"status":status})
 out[case]={"frames":len(rq),"optimizer_updates":updates,"backward":backward,"linears":linears,"failures":failures}
for p,v in watch.items():need(read(p)[1]==v,"all raw bytes and9 stable")
print(json.dumps(out,sort_keys=True),flush=True)
