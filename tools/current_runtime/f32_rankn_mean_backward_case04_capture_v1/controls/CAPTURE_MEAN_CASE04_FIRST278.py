#!/usr/bin/env python3
"""One exact recorded mean case04 prefix; own-child Owner snapshots only; no source VM."""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1")
PINS={
"transport":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1/controls/owner_client.py"),9780,"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
"capture":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1/controls/NATIVE_IO_CAPTURE.py"),7836,"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"),
"image":(Path("/home/qq/HeptaTorch-work/root-2c2f451f-native-r74-v1/native65/cold/heptatorch"),16506880,"0e87da0149583d9d6de6069e94e9e841bdc172ad7958062d9588c73e18ef657a"),
"runtime":(Path("/home/qq/HeptaTorch-work/precision-rankn-mean-backward-r72-v1/result-v5/package/source82/tools/current_runtime/source/runtime.hepta"),16508108,"2c2f451fcd15485dd50b4901c1df7014a202476f10076e160bc5bb7233dbca89"),
"binding":(Path("/home/qq/HeptaTorch-work/root-2c2f451f-native-r74-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json"),263477,"d12792667e6a745e9590564ba8ef5c053b1a1112eea6adab3264e9c81477367c"),
"machine":(Path("/home/qq/HeptaTorch-work/root-2c2f451f-native-r74-v1/machine-controls-v2/result/REPORT.json"),150206,"6dc6b08c880a192c94af12cdcbe7540f8ff34bdec3e40292530adfa495f226cd"),
"report":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on2c2f-r74-v1/actual-native12-v1/result/REPORT.json"),1195381,"db4c421e8862a816a94e66934c97693d9f1e8be368fccd904a63856d4402fc3e"),
"frames":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on2c2f-r74-v1/actual-native12-v1/result/case-04/frames.jsonl"),66186,"a7cd766f1af3f2fc737e628b561feb04c943697033e46e8036fbb43fed7fb4d2"),
"requests":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on2c2f-r74-v1/actual-native12-v1/result/case-04/requests.frames.bin"),31572,"bb60d486f27bdf8f2cd4afd97da0df4614235b03f2fa14b3272c2c6fc8e3453a"),
"responses":(Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on2c2f-r74-v1/actual-native12-v1/result/case-04/responses.frames.bin"),33780,"5f65c1f6b88f0f59dd3ac4b11bcfb9f16c47f35fa5f6ea101c14077371929112")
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
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
 request_raw=args.request.read_bytes();need(pin(request_raw)["sha256"]==args.request_sha256,"whole frozen diagnostic request");request=json.loads(request_raw)
 need(request["schema"]=="heptatorch.mean-case04.first278-owner-capture.request.v1" and request["kind"]=="candidate-native","distinct fixed diagnostic identity")
 need(request["cohort"]==dict(cases=1,stages=1) and request["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"unchanged original diagnostic bounds")
 out=ROOT/"actual-v1/result";need(str(out)==request["output"]==str(Path(request["worker_report_path"]).parent),"exact new output identity");out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original120 wall diagnostic limit")
 signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.f32-rankn-mean.case04-first278.complete-owner-capture.v1",status="FAIL",native_process_started=False,construction_entered=False,original_native12_retried=False,new_diagnostic_identity=True,whole_backward_qualification=False,aggregate_cgroup_qualification=False,source_VM_executed=False,host_callee_cuts=False,limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),files=[],frames=[])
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
  original_report=json.loads(loaded["report"]);case=original_report["cases"][4]
  need(case["case"]==4 and case["status"]=="FAIL" and len(case["stages"])==3 and all(not x["differences"] for x in case["comparisons"]),"original case04 first three exact observations retained")
  need(json.loads(loaded["binding"])["schema"]=="heptatorch.exact2c2f451f.native65-image-binding.v1","same observed source-image binding schema")
  r["request_content"]=pin(request_raw);r["capture_mechanism"]="unchanged OwnerSession read-only own-child /proc/syscall+mem while blocked between exact original frames; probe=False"
  r["new_image_or_extra_privilege"]=False
  rows=[json.loads(x)for x in loaded["frames"].splitlines()];need(len(rows)==278 and rows[277]["frame"]==278 and rows[277]["status"]==9,"fixed actual failed frame")
  reqs=[];resps=[];a=b=0
  for j,row in enumerate(rows):
   need(row["frame"]==j+1,"whole recorded frame sequence")
   x=loaded["requests"][a:a+row["request"]["bytes"]];y=loaded["responses"][b:b+row["response"]["bytes"]]
   need(pin(x)["sha256"]==row["request"]["sha256"]and pin(y)["sha256"]==row["response"]["sha256"],"original complete frame bindings")
   need(x[:8]==b"HTOWNR01"and struct.unpack_from("<Q",x,8)[0]==len(x)-16 and y[:8]==b"HTOWNS01"and struct.unpack_from("<Q",y,8)[0]==len(y)-16,"complete wire lengths")
   reqs.append(x);resps.append(y);a+=len(x);b+=len(y)
  need(a==len(loaded["requests"])and b==len(loaded["responses"]),"whole original stream EOF")
  need(reqs[277][16:24]==b"HTORCH03"and struct.unpack_from("<8Q",reqs[277],48)==(53,0,0,0,0,0,0,0),"actual original first rejected public53")
  need(struct.unpack_from("<8Q",reqs[123],48)==(57,4311744516,8606711810,1,0,0,0,0),"exact successful original first backward")
  actual_statuses=[(j+1,struct.unpack_from("<Q",resps[j],40)[0])for j in range(278)if struct.unpack_from("<Q",resps[j],40)[0]!=0]
  need(actual_statuses==[(15,7),(17,7),(278,9)],"all original nonzero status boundaries fixed")
  need(struct.unpack_from("<8Q",reqs[14],48)==(41,4311744514,0,0,0,0,0,0) and struct.unpack_from("<8Q",reqs[16],48)==(13,4311744515,0,0,0,0,0,0),"two exact original frontend fallbacks")
  r["original_nonzero_statuses"]=actual_statuses
  T=module("transport",loaded);C=module("capture",loaded)
  r["construction_entered"]=True
  n=T.OwnerSession(PINS["image"][0],directory=out/"native-transport",address_limit=2147483648);r["native_process_started"]=True
  native_identity=identity(n.pid);need(native_identity is not None,"live original child identity");r["native_identity"]=native_identity
  cap=C.PipeCapture(n,out/"native-raw");T.os=cap.proxy
  captured={}
  for j in range(278):
   need(time.monotonic()-start<120 and time.process_time()-cpu<=90,"original total bounds")
   if j==277:
    owner=n.owner();emit("native-before-failed-step.owner.gz",owner["bytes"],True);captured["before"]=bytes(owner["bytes"]);r["native_owner_before"]={k:v for k,v in owner.items()if k!="bytes"}
   n.send(reqs[j]);body=n.receive();wire=b"HTOWNS01"+struct.pack("<Q",len(body))+body
   need(wire==resps[j],"new diagnostic complete original response equality frame "+str(j+1))
   r["frames"].append(dict(frame=j+1,request=pin(reqs[j]),response=pin(wire),original_response_equal=True,status=struct.unpack_from("<Q",body,24)[0]))
   if j in (122,123,128,276,277):
    observed=n.owner();saved=emit("frame-%03d.complete-owner.gz"%(j+1),observed["bytes"],True)
    r.setdefault("per_frame_owners",[]).append(dict(frame=j+1,opcode=struct.unpack_from("<Q",reqs[j],48)[0],command_words=list(struct.unpack_from("<8Q",reqs[j],48)),owner={k:v for k,v in observed.items()if k!="bytes"},file=saved))
  owner=n.owner();emit("native-after-failed-step.owner.gz",owner["bytes"],True);captured["after"]=bytes(owner["bytes"]);r["native_owner_after"]={k:v for k,v in owner.items()if k!="bytes"}
  r["native_error_owner_whole_equal"]=captured["before"]==captured["after"];emit("failed-step.request.body",reqs[277][16:]);emit("failed-step.response.body",resps[277][16:])
  n.finish();transport=json.loads((out/"native-transport/transport.json").read_bytes())
  r["native_pipe_terminal"]=cap.verify_normal_finish(transport,out/"native-transport/requests.frames.bin",out/"native-transport/responses.frames.bin",PINS["image"][2],278)
  need(identity(n.pid)is None,"same native PID absent after exact wait and dual EOF");finish=True
  T.os=os
  need([x["frame"] for x in r.get("per_frame_owners",[])]==[123,124,129,277,278],"complete exact owner checkpoint census")
  final=[]
  for x in bound:
   p=Path(x["path"]);_,y=read(p,x["content"]["bytes"],x["content"]["sha256"]);need(y==x,"whole original input entity unchanged");final.append(y)
  need(args.request.read_bytes()==request_raw,"whole diagnostic request unchanged");r["inputs_after"]=final;r["all_fixed_inputs_unchanged"]=True
  children=resource.getrusage(resource.RUSAGE_CHILDREN);r["CPU_self_and_reaped_children_seconds"]=time.process_time()-cpu+children.ru_utime+children.ru_stime
  need(r["CPU_self_and_reaped_children_seconds"]<=90 and time.monotonic()-start<120,"same original final total bounds including reaped child")
  r["completed_cases"]=1;r["passed_cases"]=1;r["completed_stages"]=1;r["status"]="PASS_EXACT_MEAN_CASE04_FIRST278_AND_COMPLETE_OWNER_CAPTURE"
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
 return int(r["status"]!="PASS_EXACT_MEAN_CASE04_FIRST278_AND_COMPLETE_OWNER_CAPTURE")
if __name__=="__main__":raise SystemExit(main())
