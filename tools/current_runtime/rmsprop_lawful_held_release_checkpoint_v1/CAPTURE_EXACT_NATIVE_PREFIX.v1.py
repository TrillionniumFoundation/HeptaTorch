#!/usr/bin/env python3
"""Replay one recorded lawful prefix on a fresh fixed-image child and read only its stopped Owner memory."""
import argparse,gzip,hashlib,json,os,resource,select,signal,stat,struct,subprocess,time,traceback,zlib
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
IMAGE=B/"source/rmsprop1ccddf-native65-machine64-v1/native1ccddf54-rmsprop-local-v1/cold/heptatorch"
TRACE=B/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/actual-native20-v1/result/case-07-trace"
RUNTIME=B/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1/package/source82/tools/current_runtime/source/runtime.hepta"
PINS={IMAGE:(16465920,"b60e8f19e63104ed7a71bb6c277579aa9e294ec84fde282c0b4f51a960dda916"),RUNTIME:(15889836,"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"),TRACE/"requests.frames.bin":(86288,"4bde16128ab1541a94111bb7324191263e5417514cc53769ce134fce9ee1b215"),TRACE/"responses.frames.bin":(229968,"89d3008a4ebe25d15538284d2f4cf8ea1ca3d7a94ac8acdf758d6d1844de32c9"),TRACE/"frames.jsonl":(174202,"d7d641ede9801c2da2fad00f398b58752cf3c50e3bc2b2aaa0db42b85850c21b")}
STOP_AFTER=(719,720,721,722,723,724)
LAST_FRAME=724
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fields(s):return [getattr(s,k)for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary fixed path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 need(fields(a)==fields(z)==fields(p.lstat())and len(b)==a.st_size,"whole stable input EOF")
 if w:need((len(b),pin(b)["sha256"])==w,"fixed whole input "+str(p))
 return b,dict(path=str(p),content=pin(b),physical_fields=fields(a))
def put(out,n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"whole output inverse");return dict(path=n,**pin(b))
def pack(out,n,b):
 z=gzip.compress(b,compresslevel=1,mtime=0);d=zlib.decompressobj(31);q=d.decompress(z)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and q==b,"whole snapshot CRC/EOF")
 r=put(out,n+".gz",z);r["decoded"]=pin(b);return r
def frames(raw,magic):
 rows=[];at=0
 while at<len(raw):
  need(at+16<=len(raw)and raw[at:at+8]==magic,"complete original frame header")
  n=struct.unpack_from("<Q",raw,at+8)[0];need(32<=n<=16777216 and at+16+n<=len(raw),"whole original frame bounds")
  rows.append(raw[at:at+16+n]);at+=16+n
 need(at==len(raw),"whole original frame EOF");return rows
def process_identity(pid):
 raw=Path("/proc/"+str(pid)+"/stat").read_bytes();tail=raw[raw.rfind(b")")+2:].split()
 return dict(pid=pid,start_ticks=int(tail[19]),stat=raw.decode(),exe=os.readlink("/proc/"+str(pid)+"/exe"))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original90CPU120wall2GiB nice19")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(120)
 start,cpu=time.monotonic(),time.process_time();before_children=resource.getrusage(resource.RUSAGE_CHILDREN)
 r=dict(schema="heptatorch.rmsprop.exact-case07-new-native-prefix-owner-read.v1",status="FAIL",original_native20_reexecuted=False,new_native_prefix_started=False,compile_or_VM_or_Torch_executed=False,Owner_modified_by_sampler=False,original_run_identity_inherited=False,aggregate_cgroup_qualification=False,runtime_qualified=False,full_SOURCE_admission=None,frames=[],snapshots=[],files=[],input_bindings_before=[],limits=dict(CPU_seconds=90,wall_seconds=120,AS_bytes=2147483648,nice=19),last_frame=LAST_FRAME)
 proc=None;stopped=False;stderr=bytearray();new_responses=bytearray();new_requests=bytearray();tail=b""
 try:
  bodies={}
  for p,w in PINS.items():
   bodies[p],rec=read(p,w);r["input_bindings_before"].append(rec)
  for n in("requests.frames.bin","responses.frames.bin","frames.jsonl"):r["files"].append(put(a.output,"original/"+n,bodies[TRACE/n]))
  req=frames(bodies[TRACE/"requests.frames.bin"],b"HTOWNR01");resp=frames(bodies[TRACE/"responses.frames.bin"],b"HTOWNS01");meta=[json.loads(x)for x in bodies[TRACE/"frames.jsonl"].splitlines()]
  need(len(req)==len(resp)==len(meta)==730,"whole original730 census")
  for i,(q,s,m)in enumerate(zip(req,resp,meta),1):
   need(m["frame"]==i and m["request"]=={k:pin(q)[k]for k in("bytes","sha256")}and m["response"]=={k:pin(s)[k]for k in("bytes","sha256")},"whole original ordered frame pins")
  need(struct.unpack_from("<8Q",req[722],48)==(41,8606711816,0,0,0,0,0,0)and struct.unpack_from("<8Q",req[723],48)==(147,1,5,8606711816,0,0,0,0),"exact recorded failure target")
  proc=subprocess.Popen([str(IMAGE)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},close_fds=True,bufsize=0)
  r["new_native_prefix_started"]=True;r["new_process_identity"]=process_identity(proc.pid)
  need(r["new_process_identity"]["exe"]==str(IMAGE),"owned child exact image")
  for f in(proc.stdin,proc.stdout,proc.stderr):os.set_blocking(f.fileno(),False)
  deadline=start+118
  def tick(write=False):
   need(time.monotonic()<deadline,"bounded new prefix")
   rr,ww,_=select.select([proc.stdout,proc.stderr],[proc.stdin]if write else[],[],min(0.1,deadline-time.monotonic()))
   if proc.stderr in rr:
    b=os.read(proc.stderr.fileno(),65536)
    if b:stderr.extend(b)
   return proc.stdout in rr,proc.stdin in ww
  def writeall(b):
   at=0
   while at<len(b):
    _,w=tick(True)
    if w:
     n=os.write(proc.stdin.fileno(),b[at:at+65536]);need(n>0,"new request advances");at+=n
   new_requests.extend(b)
  def exact(n):
   b=bytearray()
   while len(b)<n:
    ready,_=tick()
    if ready:
     q=os.read(proc.stdout.fileno(),min(65536,n-len(b)));need(q,"new response EOF only after request complete");b.extend(q)
   return bytes(b)
  def snapshot(frame):
   nonlocal stopped
   need(proc.poll()is None,"owned child still live");ident=process_identity(proc.pid);need(ident["start_ticks"]==r["new_process_identity"]["start_ticks"]and ident["exe"]==str(IMAGE),"same owned child")
   os.kill(proc.pid,signal.SIGSTOP);p,status=os.waitpid(proc.pid,os.WUNTRACED);need(p==proc.pid and os.WIFSTOPPED(status)and os.WSTOPSIG(status)==signal.SIGSTOP,"actual owned child stopped");stopped=True
   prefix="snapshots/after-"+str(frame).zfill(4);maps_path=Path("/proc/"+str(proc.pid)+"/maps");maps=maps_path.read_bytes();statusraw=Path("/proc/"+str(proc.pid)+"/status").read_bytes()
   need(b"\nState:\tT"in statusraw,"actual stopped kernel state")
   rec=dict(after_frame=frame,identity_before=ident,stop_wait_status=status,maps=put(a.output,prefix+".maps",maps),status=put(a.output,prefix+".status",statusraw),candidates=[],maps_scanned=[])
   regions=[]
   for line in maps.decode().splitlines():
    parts=line.split(maxsplit=5);lo,hi=[int(v,16)for v in parts[0].split("-")];perms=parts[1];path=parts[5]if len(parts)>5 else""
    if perms.startswith("rw")and perms.endswith("p")and path in("","[heap]"):regions.append((lo,hi,line))
   need(sum(hi-lo for lo,hi,_ in regions)<=536870912,"bounded own writable map inventory")
   fd=os.open("/proc/"+str(proc.pid)+"/mem",os.O_RDONLY|os.O_CLOEXEC)
   try:
    seen=set()
    for lo,hi,line in regions:
     rec["maps_scanned"].append(dict(start=lo,end=hi,original=line));pos=lo;carry=b""
     while pos<hi:
      q=os.pread(fd,min(1048576,hi-pos),pos);need(q,"whole readable owned mapping");combined=carry+q;base=pos-len(carry);at=0
      while True:
       at=combined.find(b"HTSINT02",at)
       if at<0:break
       origin=base+at-64;at+=8
       if origin in seen or not(lo<=origin and origin+139296<=hi):continue
       seen.add(origin);head=os.pread(fd,32,origin+139264)
       if len(head)!=32 or head[:8]!=b"HTOSIN02":continue
       _,size,slots,pool=struct.unpack("<4Q",head)
       expected=139264+144+552*slots+pool
       if not(4<=slots<=65536 and slots&(slots-1)==0 and 16<=pool<=1073741824 and pool%16==0 and size==expected-139264 and expected<=16777216 and origin+expected<=hi):continue
       body=os.pread(fd,expected,origin);need(len(body)==expected and os.pread(fd,expected,origin)==body,"whole stable stopped Owner")
       rec["candidates"].append(dict(address=origin,bytes=expected,slots=slots,pool=pool,so_state_size=size,owner=pack(a.output,prefix+".owner-"+str(len(rec["candidates"])),body)))
      carry=combined[-7:];pos+=len(q)
    need(maps_path.read_bytes()==maps,"whole maps unchanged while stopped");rec["identity_after"]=process_identity(proc.pid);need(rec["identity_after"]["start_ticks"]==ident["start_ticks"],"owned identity after read")
   finally:os.close(fd)
   r["snapshots"].append(rec);need(len(rec["candidates"])==1,"one exact structurally matched active Owner candidate")
   os.kill(proc.pid,signal.SIGCONT);stopped=False
  for i,(q,want)in enumerate(zip(req[:LAST_FRAME],resp[:LAST_FRAME]),1):
   writeall(q);header=exact(16);need(header[:8]==b"HTOWNS01","actual response magic");n=struct.unpack_from("<Q",header,8)[0];need(32<=n<=16777216,"actual bounded response extent");got=header+exact(n);new_responses.extend(got)
   row=dict(frame=i,request=pin(q),response=pin(got),original_response=pin(want),whole_response_equal=got==want);r["frames"].append(row)
   need(got==want,"exact original lawful prefix response "+str(i))
   if i in STOP_AFTER:snapshot(i)
  proc.stdin.close();proc.stdin=None
  tail,err=proc.communicate(timeout=max(.1,deadline-time.monotonic()));stderr.extend(err)
  r["native_terminal"]=dict(exit_code=proc.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True,unexpected_stdout=pin(tail),stderr=pin(stderr))
  need(proc.returncode==0 and not tail and not stderr,"new prefix terminal and dual EOF")
  need(len(r["frames"])==LAST_FRAME and len(r["snapshots"])==len(STOP_AFTER),"entire specified prefix and six actual snapshots")
  r["status"]="PASS_EXACT_RECORDED724_PREFIX_AND_SIX_STOPPED_OWNER_READS"
 except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if proc is not None and proc.poll()is None:
   if stopped:os.kill(proc.pid,signal.SIGCONT);stopped=False
   proc.kill();out,err=proc.communicate(timeout=5);tail+=out;stderr.extend(err)
   r["failure_cleanup"]=dict(owned_pid=proc.pid,exit_code=proc.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True,signal="SIGKILL")
  r["files"].append(put(a.output,"ACTUAL_REQUEST_PREFIX.bin",bytes(new_requests)));r["files"].append(put(a.output,"ACTUAL_RESPONSE_PREFIX.bin",bytes(new_responses)));r["files"].append(put(a.output,"native.stderr",bytes(stderr)));r["files"].append(put(a.output,"native.trailing.stdout",tail))
  final=[]
  for row in r["input_bindings_before"]:
   _,q=read(Path(row["path"]),(row["content"]["bytes"],row["content"]["sha256"]));need(q==row,"whole original input unchanged after new observation");final.append(q)
  r["input_bindings_after"]=final;after=resource.getrusage(resource.RUSAGE_CHILDREN);r.update(CPU_seconds=time.process_time()-cpu,native_child_CPU_seconds=(after.ru_utime-before_children.ru_utime)+(after.ru_stime-before_children.ru_stime),wall_seconds=time.monotonic()-start)
  r["total_observed_CPU_seconds"]=r["CPU_seconds"]+r["native_child_CPU_seconds"]
  if r["total_observed_CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ACTUAL_RESOURCE_BOUND"
  signal.alarm(0);p=put(a.output,"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=p,frames=len(r["frames"]),snapshots=len(r["snapshots"]),CPU_seconds=r["total_observed_CPU_seconds"],wall_seconds=r["wall_seconds"],failure=r.get("failure")),sort_keys=True),flush=True)
 return int(not r["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
