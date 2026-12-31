#!/usr/bin/env python3
import hashlib,json,os,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v4");OUT=ROOT/"workspace-fixed-donor-discovery-v1";OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=fields(os.fstat(fd));need(stat.S_ISREG(a["mode"]),"ordinary input");pieces=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   pieces.append(b)
  z=fields(os.fstat(fd))
 finally:os.close(fd)
 b=b"".join(pieces);need(a==z==fields(os.lstat(p))and len(b)==a["size"],"whole stable entity EOF and nine fields");return b,a
start=time.monotonic();sraw,ss=read(ROOT/"COMPLETE_V14_INSTALL_SPEC.json");need(pin(sraw)==dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"),"exact all-original target spec");spec=json.loads(sraw)
kraw,ks=read(ROOT/"KNOWN688.json");need(pin(kraw)==dict(bytes=48163,sha256="8b1cdfd19aec0920eaeec5c67b463ea085fb9a46ed68c600eb7173da6a497719"),"exact known688 identity set");known=set(json.loads(kraw));need(len(known)==688,"original688")
targets={}
for r in spec["fixed_inputs"]:
 if r["sha256"]not in known:
  t=targets.setdefault(r["sha256"],dict(bytes=r["bytes"],sha256=r["sha256"],fixed_paths=[]));need(t["bytes"]==r["bytes"],"unique remaining target");t["fixed_paths"].append(r["path"])
need(len(targets)==527,"all remaining527")
sizes={x["bytes"]for x in targets.values()};roots=sorted(p for p in Path("/workspace").glob("heptatorch*")if p.is_dir()and not p.is_symlink());seen=set();matches={};reads=[];errors=[];census=dict(roots=len(roots),listed_files=0,size_candidates=0,unique_entities_read=0,bytes_read=0)
for base in roots:
 for directory,dirs,files in os.walk(base,followlinks=False):
  dirs[:]=[d for d in dirs if d!=".git"and not Path(directory,d).is_symlink()]
  for name in files:
   p=Path(directory,name);census["listed_files"]+=1
   try:
    st=p.lstat()
    if not stat.S_ISREG(st.st_mode)or st.st_size not in sizes:continue
    census["size_candidates"]+=1;key=(st.st_dev,st.st_ino)
    if key in seen:continue
    seen.add(key);b,entity=read(p);record=dict(path=str(p),**pin(b),entity=entity);reads.append(record);census["unique_entities_read"]+=1;census["bytes_read"]+=len(b)
    target=targets.get(record["sha256"])
    if target and target["bytes"]==len(b):
     h=record["sha256"]
     if h not in matches:
      output=OUT/h
      with output.open("xb")as f:f.write(b)
      matches[h]=dict(**target,output=str(output),origins=[])
     matches[h]["origins"].append(record)
   except (OSError,RuntimeError)as e:errors.append(dict(path=str(p),error_type=type(e).__name__,error=str(e)))
u=resource.getrusage(resource.RUSAGE_SELF);report=dict(schema="heptatorch.source147.exact-current-workspace-donor-discovery.v1",status="DISCOVERY_COMPLETED"if not errors else"DISCOVERY_COMPLETED_WITH_READ_ERRORS",roots=[str(p)for p in roots],census=census,reads=reads,errors=errors,matches=list(matches.values()),new_bodies=len(matches),new_bytes=sum(x["bytes"]for x in matches.values()),known_before=688,remaining_before=527,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824),elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss,original_programs_executed=False,SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None)
(OUT/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k]for k in ("status","census","new_bodies","new_bytes","elapsed_seconds","maximum_rss_kib")},sort_keys=True))
