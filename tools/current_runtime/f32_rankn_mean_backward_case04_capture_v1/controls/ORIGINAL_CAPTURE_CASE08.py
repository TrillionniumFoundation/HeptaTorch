#!/usr/bin/env python3
"""One new bounded diagnostic: exact captured native prefix then unchanged original HIA VM."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1")
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
CASE=BASE/"precision/adam-rankn-client-v1/actual-native28-v1/result"
PINS={
"transport":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/owner_client.py"),9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
"capture":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/NATIVE_IO_CAPTURE.py"),7836,"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"),
"VM":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/ORIGINAL_SOURCE_VM.py"),7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"image":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/native65/cold/heptatorch"),16523264,"a7a4d258e09cd8b11407406413b8f7f847512406ff151747fc48bfbf6b38184c"),
"runtime":(Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta"),16382745,"df39348008989a582657798391deb646e43caa846d3a1afe6f9f091b9efd864f"),
"report":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-native-v1/result/REPORT.json"),876522,"917f22a7f9f65f78e29bb589c052806909f8fd14756082f71f590a724f777cd7"),
"case":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-native-v1/result/case-08.RESULT.json"),10560,"5ed2bb8ecef45669456fe0ae1b22e116165ebbe27ece3b1c262d2ea63a448743"),
"frames":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-native-v1/result/case-08/frames.jsonl"),30454,"0e20a3cb957468c400db64bb863f09f39a6dae7f2ff55d5cb48005566b5f5a74"),
"requests":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-native-v1/result/case-08/requests.frames.bin"),14644,"8b6fcb8d63bc2e0a4c6339ae5a8297827340954e3b83ef65eebcc6cccbf6fc6e"),
"responses":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-native-v1/result/case-08/responses.frames.bin"),19036,"a9f7463dd2780a638cff4af26c907ec965a05527a0de3b4e6e7da8c7cc5a0477")
}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def physical(p):
 st=p.lstat();return{k:getattr(st,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,n,h):
 a=physical(p);b=p.read_bytes();need(not p.is_symlink()and physical(p)==a and len(b)==a["st_size"] and (len(b),pin(b)["sha256"])==(n,h),"fixed whole physical input "+str(p));return b,dict(path=str(p),physical=a,content=pin(b))
def module(key,loaded):
 p=PINS[key][0];s=importlib.util.spec_from_file_location("fixed_"+key,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def identity(pid):
 try:
  raw=Path("/proc/%d/stat"%pid).read_text();p=raw.rsplit(")",1)[1].split();return dict(pid=pid,start_ticks=int(p[19]),state=p[0],ppid=int(p[1]),pgrp=int(p[2]),raw=raw)
 except FileNotFoundError:return None
def main():
 out=ROOT/"legal-prefix-native-v1";out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original120 wall diagnostic limit")
 signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.f32-sum-rankn.view-backward.legal-case08-prefix-capture.v1",status="FAIL",native_process_started=False,construction_entered=False,original_native12_retried=False,new_diagnostic_identity=True,whole_backward_qualification=False,aggregate_cgroup_qualification=False,source_VM_executed=False,host_callee_cuts=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,steps_per_VM=20000000,nice=19),files=[],frames=[])
 loaded={};bound=[];n=cap=T=None;finish=False;native_identity=None
 def emit(name,b,compressed=False):
  original=b
  if compressed:b=gzip.compress(b,compresslevel=1,mtime=0);need(gzip.decompress(b)==original,"lossless complete evidence")
  p=out/name
  with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only evidence");f.flush()
  need(p.read_bytes()==b,"whole evidence readback")
  row=dict(path=name,content=pin(b))
  if compressed:row["decoded"]=pin(original)
  r["files"].append(row);return row
 try:
  for key,(p,l,h)in PINS.items():loaded[key],x=read(p,l,h);bound.append(x)
  r["inputs_before"]=bound
  rows=[json.loads(x)for x in loaded["frames"].splitlines()];need(len(rows)==128 and rows[125]["frame"]==126 and rows[125]["status"]==9,"fixed actual failed frame")
  reqs=[];resps=[];a=b=0
  for j,row in enumerate(rows):
   need(row["frame"]==j+1,"whole recorded frame sequence")
   x=loaded["requests"][a:a+row["request"]["bytes"]];y=loaded["responses"][b:b+row["response"]["bytes"]]
   need(pin(x)["sha256"]==row["request"]["sha256"]and pin(y)["sha256"]==row["response"]["sha256"],"original complete frame bindings")
   need(x[:8]==b"HTOWNR01"and struct.unpack_from("<Q",x,8)[0]==len(x)-16 and y[:8]==b"HTOWNS01"and struct.unpack_from("<Q",y,8)[0]==len(y)-16,"complete wire lengths")
   reqs.append(x);resps.append(y);a+=len(x);b+=len(y)
  need(a==len(loaded["requests"])and b==len(loaded["responses"]),"whole original stream EOF")
  need(reqs[125][16:24]==b"HTORCH03"and struct.unpack_from("<8Q",reqs[125],48)==(57,4311744516,0,1,0,0,0,0),"actual original legal sum-view backward command")
  T=module("transport",loaded);C=module("capture",loaded)
  r["construction_entered"]=True
  n=T.OwnerSession(PINS["image"][0],directory=out/"native-transport",address_limit=2147483648);r["native_process_started"]=True
  native_identity=identity(n.pid);need(native_identity is not None,"live original child identity");r["native_identity"]=native_identity
  cap=C.PipeCapture(n,out/"native-raw");T.os=cap.proxy
  captured={}
  for j in range(126):
   need(time.monotonic()-start<120 and time.process_time()-cpu<=90,"original total bounds")
   if j==125:
    owner=n.owner();emit("native-before-failed-step.owner.gz",owner["bytes"],True);captured["before"]=bytes(owner["bytes"]);r["native_owner_before"]={k:v for k,v in owner.items()if k!="bytes"}
   n.send(reqs[j]);body=n.receive();wire=b"HTOWNS01"+struct.pack("<Q",len(body))+body
   need(wire==resps[j],"new diagnostic complete original response equality frame "+str(j+1))
   r["frames"].append(dict(frame=j+1,request=pin(reqs[j]),response=pin(wire),original_response_equal=True,status=struct.unpack_from("<Q",body,24)[0]))
   if j>=122:
    observed=n.owner();saved=emit("frame-%03d.complete-owner.gz"%(j+1),observed["bytes"],True)
    r.setdefault("per_frame_owners",[]).append(dict(frame=j+1,opcode=struct.unpack_from("<Q",reqs[j],48)[0],command_words=list(struct.unpack_from("<8Q",reqs[j],48)),owner={k:v for k,v in observed.items()if k!="bytes"},file=saved))
  owner=n.owner();emit("native-after-failed-step.owner.gz",owner["bytes"],True);captured["after"]=bytes(owner["bytes"]);r["native_owner_after"]={k:v for k,v in owner.items()if k!="bytes"}
  r["native_error_owner_whole_equal"]=captured["before"]==captured["after"];emit("failed-step.request.body",reqs[125][16:]);emit("failed-step.response.body",resps[125][16:])
  n.finish();transport=json.loads((out/"native-transport/transport.json").read_bytes())
  r["native_pipe_terminal"]=cap.verify_normal_finish(transport,out/"native-transport/requests.frames.bin",out/"native-transport/responses.frames.bin",PINS["image"][2],126)
  need(identity(n.pid)is None,"same native PID absent after exact wait and dual EOF");finish=True
  T.os=os
  need(len(r.get("per_frame_owners",[]))==4,"complete frames123..126 owner census")
  final=[]
  for x in bound:
   p=Path(x["path"]);_,y=read(p,x["content"]["bytes"],x["content"]["sha256"]);need(y==x,"whole original input entity unchanged");final.append(y)
  r["inputs_after"]=final;r["all_fixed_inputs_unchanged"]=True
  children=resource.getrusage(resource.RUSAGE_CHILDREN);r["CPU_self_and_reaped_children_seconds"]=time.process_time()-cpu+children.ru_utime+children.ru_stime
  need(r["CPU_self_and_reaped_children_seconds"]<=90 and time.monotonic()-start<120,"same original final total bounds including reaped child")
  r["status"]="PASS_CAPTURED_EXISTING_SUM_VIEW_BACKWARD_PREFIX"
 except BaseException as e:
  r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if r["construction_entered"]and n is None:r["native_process_started"]=None
 finally:
  if n is not None and not finish:
   end=min(start+150,time.monotonic()+10)
   try:
    if cap:cap.close_input()
    else:n.close_input()
    ident=identity(n.pid)
    if ident and native_identity and ident["start_ticks"]==native_identity["start_ticks"]:
     try:os.kill(n.pid,signal.SIGKILL)
     except ProcessLookupError:pass
    while n.poll()is None and time.monotonic()<end:time.sleep(.005)
    if cap:cap.drain(end);r["native_failure_capture"]=cap.seal()
    for name in("requests","responses"):
     f=getattr(n,name,None)
     if f and not f.closed:f.close()
   except BaseException as e:r["cleanup_exception"]=dict(type=type(e).__name__,message=str(e))
  if T is not None:T.os=os
  r["native_finish_verified"]=finish;r["native_pid_after"]=identity(n.pid)if n is not None else None
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);emit("REPORT.json",enc(r))
  print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure","first_failure_blocks","native_finish_verified")}),flush=True)
 return int(r["status"]!="PASS_CAPTURED_EXISTING_SUM_VIEW_BACKWARD_PREFIX")
if __name__=="__main__":raise SystemExit(main())
