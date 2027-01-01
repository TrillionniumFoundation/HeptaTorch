#!/usr/bin/env python3
"""Read exact original ELF symbol extents without executing a compiler or application."""
import hashlib,json,os,resource,signal,stat,struct,time,traceback
from pathlib import Path
I=json.loads("{\"root\":\"/tmp/heptatorch-sgd-native-function-size-census-v1\",\"baseline\":{\"path\":\"/tmp/heptatorch-native-success-original-cp167-v1/artifact-18382311829/restored/native/result/cold/scan3920v1_24.o\",\"bytes\":171368,\"sha256\":\"70676ebf15d993baea5548b11639152ac29b88cb1e10bed4d5441dbf544195e4\"},\"candidate\":{\"path\":\"/tmp/heptatorch-native4512-header-fixed-cp169-v1/native/result/cold/scan3920v1_24.o\",\"bytes\":299944,\"sha256\":\"f0251313dfae2f2f0a7de461b819e64cf18e62d84f445430b41f6d38ad9e41d6\"}}")
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(15)
R=Path(I["root"]);R.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.stat();return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def put(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def read(q):
 p=Path(q["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
 before=phys(p);assert stat.S_ISREG(before["mode"])and before["nlink"]==1
 b=p.read_bytes();after=phys(p);assert before==after and len(b)==q["bytes"]and hashlib.sha256(b).hexdigest()==q["sha256"]
 return b,dict(path=str(p),**pin(b),physical_before=before,physical_after=after)
report=dict(schema="heptatorch.complete-original-ELF-function-size-census.v1",status="FAIL",native_executed=False,model_executed=False,limits_raised=False)
try:
 put("PROGRAM.py",Path(__file__).read_bytes());put("FIXED_INPUTS.json",enc(I));results={}
 for key in ("baseline","candidate"):
  b,file=read(I[key]);assert b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",b,16)[0]==1
  at=struct.unpack_from("<Q",b,40)[0];width,count,strings=struct.unpack_from("<3H",b,58);assert width==64 and at+width*count<=len(b)
  sections=[struct.unpack_from("<IIQQQQIIQQ",b,at+i*64)for i in range(count)]
  sn=sections[strings];names=b[sn[4]:sn[4]+sn[5]]
  def name(buf,i):
   z=buf.find(b"\0",i);assert z>=i;return buf[i:z].decode("ascii")
  funcs=[];section_rows=[]
  for j,s in enumerate(sections):
   section_rows.append(dict(index=j,name=name(names,s[0]),type=s[1],flags=s[2],offset=s[4],bytes=s[5],sha256=hashlib.sha256(b[s[4]:s[4]+s[5]]).hexdigest()if s[1]!=8 else None))
   if s[1]!=2:continue
   assert s[9]==24 and s[5]%24==0 and s[6]<len(sections)
   st=sections[s[6]];table=b[st[4]:st[4]+st[5]]
   for off in range(s[4],s[4]+s[5],24):
    ni,info,other,sec,value,size=struct.unpack_from("<IBBHQQ",b,off)
    if info&15!=2 or not sec:continue
    assert sec<len(sections);target=sections[sec];assert value+size<=target[5]
    raw=b[target[4]+value:target[4]+value+size]
    funcs.append(dict(name=name(table,ni),binding=info>>4,section_index=sec,section=name(names,target[0]),offset=value,bytes=size,sha256=hashlib.sha256(raw).hexdigest()))
  assert funcs and len({f["name"]for f in funcs})==len(funcs)
  results[key]=dict(file=file,sections=section_rows,functions=funcs,defined_function_symbols=len(funcs),sum_symbol_function_bytes=sum(f["bytes"]for f in funcs))
 old={x["name"]:x for x in results["baseline"]["functions"]};rank=[]
 for x in results["candidate"]["functions"]:
  y=old.get(x["name"]);rank.append(dict(name=x["name"],bytes=x["bytes"],baseline_bytes=y["bytes"]if y else 0,new_symbol=y is None,delta=x["bytes"]-(y["bytes"]if y else 0)))
 rank.sort(key=lambda x:(-x["bytes"],x["name"]))
 report.update(status="PASS_COMPLETE_ORIGINAL_ELF_FUNCTION_EXTENTS",results=results,ranked_candidate_functions=rank,new_function_bytes=sum(x["bytes"]for x in rank if x["new_symbol"]),existing_function_size_delta=sum(x["delta"]for x in rank if not x["new_symbol"]),zero_size_symbols=sum(x["bytes"]==0 for x in rank))
except BaseException as e:report["exception"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 report.update(cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start)
 row=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=row,new_function_bytes=report.get("new_function_bytes"),zero_size_symbols=report.get("zero_size_symbols"),top=report.get("ranked_candidate_functions",[])[:14],exception=report.get("exception")),sort_keys=True),flush=True)
if report["status"]!="PASS_COMPLETE_ORIGINAL_ELF_FUNCTION_EXTENTS":raise SystemExit(1)
