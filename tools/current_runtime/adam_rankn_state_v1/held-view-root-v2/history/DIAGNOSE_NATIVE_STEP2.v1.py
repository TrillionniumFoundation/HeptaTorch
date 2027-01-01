#!/usr/bin/env python3
"""One new bounded diagnostic: exact captured native prefix then unchanged original HIA VM."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
CASE=BASE/"precision/adam-rankn-client-v1/actual-native28-v1/result"
PINS={
"transport":(BASE/"owner/native-sgd28-49ca-local-v1/frozen/observer-basis/original/owner_client.py",9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
"capture":(BASE/"owner/native-sgd28-49ca-local-v1/frozen/NATIVE_IO_CAPTURE.py",7836,"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"),
"VM":(BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"image":(BASE/"owner/adam-rankn-state-v2/native82680f16-adam-state-local-v1/cold/heptatorch",16773120,"1dd55c069c2fe07b03864b314f99d911af83a913cae91ec4b7d121c3102e4035"),
"runtime":(BASE/"owner/adam-rankn-state-v2/source-v2/package/source82/tools/current_runtime/source/runtime.hepta",15866145,"82680f16700731ccdfaebd9afce0e22f7c8a23275be26f7e25e0158864c62ec9"),
"report":(CASE/"REPORT.json",2074696,"11d32a1d98f5023f9bd6cc62a8b2718c4e9a5873f685d13dd1f5e59fd99238f5"),
"case":(CASE/"case-02.RESULT.json",16071,"644e09eb2e09ae909c114d3279b62bfe0e341e8320fb237cd42c25db32ae83d7"),
"frames":(CASE/"case-02/frames.jsonl",53065,"474a46ec7f722eec5cd02509fb4624fb6edf6d3f23dbb6a52a93e6b0bf5d6d94"),
"requests":(CASE/"case-02/requests.frames.bin",26064,"1ac6a0079016d3a40628115643fb6adfaf7a2d6fd5d696ccab81676c5e481a1e"),
"responses":(CASE/"case-02/responses.frames.bin",27128,"ee1e1c060e281cecef092b040070937958d1b1e19724770236a03fecc6d1256b")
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
 out=ROOT/"diagnostic-v1";out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original120 wall diagnostic limit")
 signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.adam.step2.native-prefix-and-original-VM-diagnostic.v1",status="FAIL",native_process_started=False,construction_entered=False,original_native28_retried=False,new_diagnostic_identity=True,whole_Adam_qualification=False,aggregate_cgroup_qualification=False,original_VM_unchanged=True,host_callee_cuts=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,steps_per_VM=20000000,nice=19),files=[],frames=[])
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
  rows=[json.loads(x)for x in loaded["frames"].splitlines()];need(len(rows)==223 and rows[218]["frame"]==219 and rows[218]["status"]==9,"fixed actual failed frame")
  reqs=[];resps=[];a=b=0
  for j,row in enumerate(rows):
   need(row["frame"]==j+1,"whole recorded frame sequence")
   x=loaded["requests"][a:a+row["request"]["bytes"]];y=loaded["responses"][b:b+row["response"]["bytes"]]
   need(pin(x)["sha256"]==row["request"]["sha256"]and pin(y)["sha256"]==row["response"]["sha256"],"original complete frame bindings")
   need(x[:8]==b"HTOWNR01"and struct.unpack_from("<Q",x,8)[0]==len(x)-16 and y[:8]==b"HTOWNS01"and struct.unpack_from("<Q",y,8)[0]==len(y)-16,"complete wire lengths")
   reqs.append(x);resps.append(y);a+=len(x);b+=len(y)
  need(a==len(loaded["requests"])and b==len(loaded["responses"]),"whole original stream EOF")
  need(reqs[218][16:24]==b"HTOPT067"and struct.unpack_from("<8Q",reqs[218],48)[0]==77,"actual failing original mode5 command")
  T=module("transport",loaded);C=module("capture",loaded)
  r["construction_entered"]=True
  n=T.OwnerSession(PINS["image"][0],directory=out/"native-transport",address_limit=2147483648);r["native_process_started"]=True
  native_identity=identity(n.pid);need(native_identity is not None,"live original child identity");r["native_identity"]=native_identity
  cap=C.PipeCapture(n,out/"native-raw");T.os=cap.proxy
  captured={}
  for j in range(219):
   need(time.monotonic()-start<120 and time.process_time()-cpu<=90,"original total bounds")
   if j==218:
    owner=n.owner();emit("native-before-failed-bind.owner.gz",owner["bytes"],True);captured["before"]=bytes(owner["bytes"]);r["native_owner_before"]={k:v for k,v in owner.items()if k!="bytes"}
   n.send(reqs[j]);body=n.receive();wire=b"HTOWNS01"+struct.pack("<Q",len(body))+body
   need(wire==resps[j],"new diagnostic complete original response equality frame "+str(j+1))
   r["frames"].append(dict(frame=j+1,request=pin(reqs[j]),response=pin(wire),original_response_equal=True,status=struct.unpack_from("<Q",body,24)[0]))
  owner=n.owner();emit("native-after-failed-bind.owner.gz",owner["bytes"],True);captured["after"]=bytes(owner["bytes"]);r["native_owner_after"]={k:v for k,v in owner.items()if k!="bytes"}
  r["native_error_owner_whole_equal"]=captured["before"]==captured["after"];emit("failed-bind.request.body",reqs[218][16:]);emit("failed-bind.response.body",resps[218][16:])
  n.finish();transport=json.loads((out/"native-transport/transport.json").read_bytes())
  r["native_pipe_terminal"]=cap.verify_normal_finish(transport,out/"native-transport/requests.frames.bin",out/"native-transport/responses.frames.bin",PINS["image"][2],219)
  need(identity(n.pid)is None,"same native PID absent after exact wait and dual EOF");finish=True
  T.os=os
  V=module("VM",loaded);texts={m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",loaded["runtime"],re.M)};need(len(texts)==4540,"whole4540 actual source")
  owner=bytearray(captured["before"]);request=reqs[218][16:];response=bytearray(256);scratch=bytearray(5056)
  need(len({id(x)for x in(request,response,owner,scratch)})==4,"four disjoint complete VM buffers")
  m=V.VM(texts,maximum_steps=20000000);value=None;error=None
  try:value=m.run("entry",[request,response,owner,scratch])
  except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None))
  detail=dict(result=value,exception=error,steps=m.steps,calls=dict(m.calls),blocks=[[fn,block,n]for(fn,block),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores)
  emit("source-failed-bind.complete-trace.json.gz",enc(detail),True)
  for role,body in(("owner",owner),("response",response),("scratch",scratch)):emit("source-failed-bind."+role+".after.gz",bytes(body),True)
  r["VM"]=dict(result=value,exception=error,steps=m.steps,state_status=struct.unpack_from("<Q",owner)[0],reply_words=list(struct.unpack_from("<10Q",response)),final_returns=m.returns[-30:],executed_functions=sorted(m.calls))
  need(error is None and r["VM"]["state_status"]==9 and r["VM"]["reply_words"][3]==9,"same source rejection from complete real native pre-state")
  r["first_failure_blocks"]=[(fn,block,n)for(fn,block),n in m.blocks.items()if block in("invalid","bad","failed","no")and n]
  final=[]
  for x in bound:
   p=Path(x["path"]);_,y=read(p,x["content"]["bytes"],x["content"]["sha256"]);need(y==x,"whole original input entity unchanged");final.append(y)
  r["inputs_after"]=final;r["all_fixed_inputs_unchanged"]=True
  need(time.process_time()-cpu<=90 and time.monotonic()-start<120,"same original final total bounds")
  r["status"]="PASS_DIAGNOSED_EXISTING_HIGH_RANK_STEP2_STATUS9"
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
 return int(r["status"]!="PASS_DIAGNOSED_EXISTING_HIGH_RANK_STEP2_STATUS9")
if __name__=="__main__":raise SystemExit(main())
