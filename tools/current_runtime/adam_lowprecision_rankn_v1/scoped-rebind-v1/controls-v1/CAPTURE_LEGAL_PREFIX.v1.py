#!/usr/bin/env python3
"""One new bounded diagnostic: exact captured native prefix then unchanged original HIA VM."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1')
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
CASE=BASE/"precision/adam-rankn-client-v1/actual-native28-v1/result"
PINS={
'transport':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/native-sgd28-49ca-local-v1/frozen/observer-basis/original/owner_client.py'),9780,'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'),
'capture':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/native-sgd28-49ca-local-v1/frozen/NATIVE_IO_CAPTURE.py'),7836,'7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458'),
'VM':(Path('/workspace/library-files/heptatorch-execution-cp175/ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py'),7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'),
'image':(Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1/natived42bfcd2-lowp-adam-rankn-local-v1/cold/heptatorch'),16662528,'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134'),
'runtime':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta'),16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'),
'report':(Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/REPORT.json'),2353905,'239ed79aff9de3c67e703ef1fe0c4de1b48d0f9fb2b603e176de90816a5f768d'),
'case':(Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/case-00.RESULT.json'),19307,'75e1b361a2b97c2f1f8fed7c442c19d9ee059c4d5cf26a0afe0c3c7b675c270b'),
'frames':(Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/case-00/frames.jsonl'),60461,'79ee8fcbff54ffb57f01df56f2963d73a050db8ad4eeacf4d18ee784306c1db5'),
'requests':(Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/case-00/requests.frames.bin'),29600,'833954847911b26e2d13e3d5e908d30b14af193b5760693c473809d9684ada48'),
'responses':(Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/case-00/responses.frames.bin'),31600,'2c2187427f3a3fc92367ec6ff7ba0f8f367026d450e10b40837c8d36783600db')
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
 r=dict(schema="heptatorch.adam-lowp-rankn.transposed-moment-metadata.legal-prefix-capture.v1",status="FAIL",native_process_started=False,construction_entered=False,original_native28_retried=False,new_diagnostic_identity=True,whole_Adam_qualification=False,aggregate_cgroup_qualification=False,source_VM_executed=False,host_callee_cuts=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,steps_per_VM=20000000,nice=19),files=[],frames=[])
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
  rows=[json.loads(x)for x in loaded["frames"].splitlines()];need(len(rows)==254 and rows[249]["frame"]==250 and rows[249]["status"]==9,"fixed actual failed frame")
  reqs=[];resps=[];a=b=0
  for j,row in enumerate(rows):
   need(row["frame"]==j+1,"whole recorded frame sequence")
   x=loaded["requests"][a:a+row["request"]["bytes"]];y=loaded["responses"][b:b+row["response"]["bytes"]]
   need(pin(x)["sha256"]==row["request"]["sha256"]and pin(y)["sha256"]==row["response"]["sha256"],"original complete frame bindings")
   need(x[:8]==b"HTOWNR01"and struct.unpack_from("<Q",x,8)[0]==len(x)-16 and y[:8]==b"HTOWNS01"and struct.unpack_from("<Q",y,8)[0]==len(y)-16,"complete wire lengths")
   reqs.append(x);resps.append(y);a+=len(x);b+=len(y)
  need(a==len(loaded["requests"])and b==len(loaded["responses"]),"whole original stream EOF")
  need(reqs[249][16:24]==b"HTOPT067"and struct.unpack_from("<8Q",reqs[249],48)==(77,13019119617,0,0,5,96,0,0),"actual failing original public Adam mode5 state-bind command")
  T=module("transport",loaded);C=module("capture",loaded)
  r["construction_entered"]=True
  n=T.OwnerSession(PINS["image"][0],directory=out/"native-transport",address_limit=2147483648);r["native_process_started"]=True
  native_identity=identity(n.pid);need(native_identity is not None,"live original child identity");r["native_identity"]=native_identity
  cap=C.PipeCapture(n,out/"native-raw");T.os=cap.proxy
  captured={}
  for j in range(250):
   need(time.monotonic()-start<120 and time.process_time()-cpu<=90,"original total bounds")
   if j==249:
    owner=n.owner();emit("native-before-failed-step.owner.gz",owner["bytes"],True);captured["before"]=bytes(owner["bytes"]);r["native_owner_before"]={k:v for k,v in owner.items()if k!="bytes"}
   n.send(reqs[j]);body=n.receive();wire=b"HTOWNS01"+struct.pack("<Q",len(body))+body
   need(wire==resps[j],"new diagnostic complete original response equality frame "+str(j+1))
   r["frames"].append(dict(frame=j+1,request=pin(reqs[j]),response=pin(wire),original_response_equal=True,status=struct.unpack_from("<Q",body,24)[0]))
   if j>=246:
    observed=n.owner();saved=emit("frame-%03d.complete-owner.gz"%(j+1),observed["bytes"],True)
    r.setdefault("per_frame_owners",[]).append(dict(frame=j+1,opcode=struct.unpack_from("<Q",reqs[j],48)[0],command_words=list(struct.unpack_from("<8Q",reqs[j],48)),owner={k:v for k,v in observed.items()if k!="bytes"},file=saved))
  owner=n.owner();emit("native-after-failed-step.owner.gz",owner["bytes"],True);captured["after"]=bytes(owner["bytes"]);r["native_owner_after"]={k:v for k,v in owner.items()if k!="bytes"}
  r["native_error_owner_whole_equal"]=captured["before"]==captured["after"];emit("failed-step.request.body",reqs[249][16:]);emit("failed-step.response.body",resps[249][16:])
  n.finish();transport=json.loads((out/"native-transport/transport.json").read_bytes())
  r["native_pipe_terminal"]=cap.verify_normal_finish(transport,out/"native-transport/requests.frames.bin",out/"native-transport/responses.frames.bin",PINS["image"][2],250)
  need(identity(n.pid)is None,"same native PID absent after exact wait and dual EOF");finish=True
  T.os=os
  need(len(r.get("per_frame_owners",[]))==4,"complete frames247..250 owner census")
  final=[]
  for x in bound:
   p=Path(x["path"]);_,y=read(p,x["content"]["bytes"],x["content"]["sha256"]);need(y==x,"whole original input entity unchanged");final.append(y)
  r["inputs_after"]=final;r["all_fixed_inputs_unchanged"]=True
  need(time.process_time()-cpu<=90 and time.monotonic()-start<120,"same original final total bounds")
  r["status"]="PASS_CAPTURED_EXISTING_TRANSPOSED_MOMENT_REBIND_PREFIX"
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
 return int(r["status"]!="PASS_CAPTURED_EXISTING_TRANSPOSED_MOMENT_REBIND_PREFIX")
if __name__=="__main__":raise SystemExit(main())
