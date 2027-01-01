#!/usr/bin/env python3
"""Actual bounded Linux pipes against the complete fixed original Owner transport."""
import ast,hashlib,json,os,resource,signal,struct,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load(name,file,want):
 b=file.read_bytes();need(pin(b)==want,"whole fixed input "+str(file));ast.parse(b,filename=str(file));m=types.ModuleType(name);m.__file__=str(file);exec(compile(b,str(file),"exec"),m.__dict__);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated assertion-enabled helper test")
 started=time.monotonic();resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CPU,(10,10));signal.alarm(15)
 out=HERE/"PIPE_CONTROLS.actual-v1";out.mkdir(exist_ok=False)
 T=load("original_owner_transport",HERE/"ORIGINAL_OWNER_TRANSPORT.py",{"bytes":9780,"sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"})
 C=load("bounded_native_pipe_observer",HERE/"NATIVE_IO_CAPTURE.py",{"bytes":7836,"sha256":"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"})
 rows=[];children=set();caps=[];active=[]
 def spawn(name,action,cap=24*1024*1024):
  T.os=os;d=out/name;d.mkdir();ir,iw=os.pipe();orr,ow=os.pipe();er,ew=os.pipe();fds=(ir,iw,orr,ow,er,ew);pid=os.fork()
  if pid==0:
   try:
    os.dup2(ir,0);os.dup2(ow,1);os.dup2(ew,2)
    for fd in fds:os.close(fd)
    action();os._exit(0)
   except BaseException:
    os.write(2,traceback.format_exc().encode());os._exit(91)
  children.add(pid)
  for fd in(ir,ow,ew):os.close(fd)
  s=T.OwnerSession.__new__(T.OwnerSession);s.pid=pid;s.exit_code=None;s.input=iw;s.output=orr;s.stderr=er;s.frames=0;s.rows=[];s.probe=False;s.marker=None;s.ack=None;s.read_control=None;s.base=None
  s.executable=HERE/"ORIGINAL_OWNER_TRANSPORT.py";s.binary_sha256=hashlib.sha256(s.executable.read_bytes()).hexdigest()
  s.directory=d/"raw";s.directory.mkdir();s.requests=(s.directory/"requests.frames.bin").open("wb");s.responses=(s.directory/"responses.frames.bin").open("wb")
  c=C.PipeCapture(s,d/"capture",byte_cap=cap);T.os=c.proxy;caps.append(c);active.append(s);return s,c,d
 def wait(s,c):
  until=time.monotonic()+2
  while s.poll()is None:
   need(time.monotonic()<until,"bounded actual child exit");time.sleep(.002)
  children.discard(s.pid);return s.exit_code
 def cleanup(s,c):
  c.close_input();c.drain(time.monotonic()+2);wait(s,c)
  for f in(s.requests,s.responses):
   if not f.closed:f.flush();f.close()
  return c.seal()
 def normal_child():
  h=b""
  while len(h)<16:h+=os.read(0,16-len(h))
  magic,n=struct.unpack("<8sQ",h);need(magic==b"HTOWNR01","original request magic");b=b""
  while len(b)<n:b+=os.read(0,n-len(b))
  need(b==b"HTORCH03"+struct.pack("<3Q",0,32,0),"whole fixed empty public frame")
  reply=b"HTOWNS01"+struct.pack("<Q",32)+b"HTORSP03"+struct.pack("<3Q",3,0,0)
  for chunk in(reply[:7],reply[7:21],reply[21:]):os.write(1,chunk);time.sleep(.002)
  need(os.read(0,1)==b"","actual stdin EOF before exit")
 s,c,d=spawn("normal",normal_child)
 body=s.exchange(b"HTORCH03"+struct.pack("<3Q",0,32,0));need(body==b"HTORSP03"+struct.pack("<3Q",3,0,0),"whole original response")
 s.finish();children.discard(s.pid);terminal=json.loads((d/"raw/transport.json").read_bytes())
 r=c.verify_normal_finish(terminal,d/"raw/requests.frames.bin",d/"raw/responses.frames.bin",s.binary_sha256,1)
 need(r["stdout_EOF"]and r["stderr_EOF"]and r["all_observed_bytes_stored"],"true normal raw dual EOF")
 rows.append({"name":"normal-original-transport","status":"PASS","observation":r})
 refused=[]
 for key,value in(("pid",s.pid+1),("executable_sha256","0"*64),("exit_code",1),("frames",0),("responses_before_stdin_eof",False),("rows",[])):
  bad=json.loads(json.dumps(terminal));bad[key]=value
  try:c.verify_normal_finish(bad,d/"raw/requests.frames.bin",d/"raw/responses.frames.bin",s.binary_sha256,1)
  except(ValueError,KeyError):refused.append(key)
  else:raise AssertionError("must reject terminal role "+key)
 for key,value in(("pid",s.pid+1),("frame",2),("stdin_open",False),("response_bytes",1048577)):
  bad=json.loads(json.dumps(terminal));bad["rows"][0][key]=value
  try:c.verify_normal_finish(bad,d/"raw/requests.frames.bin",d/"raw/responses.frames.bin",s.binary_sha256,1)
  except(ValueError,KeyError):refused.append("rows."+key)
  else:raise AssertionError("must reject row role "+key)
 need(len(refused)==10,"all10 actual terminal refusal variants")
 rows.append({"name":"complete-terminal-role-refusals","status":"PASS","refused":refused})
 def partial_child():os.write(1,b"early");os._exit(0)
 s,c,d=spawn("partial-early-EOF",partial_child);error=None
 try:s.read_exact(s.output,12,timeout=1)
 except AssertionError:error=traceback.format_exc()
 need(error is not None,"original partial early EOF must reject")
 r=cleanup(s,c);need((d/"capture/stdout.bin").read_bytes()==b"early"and r["stdout_EOF"]and r["stderr_EOF"]and r["all_observed_bytes_stored"],"all partial bytes retained through true dual EOF")
 rows.append({"name":"partial-early-EOF","status":"PASS","original_error":error,"observation":r})
 def large_child():
  need(os.read(0,1)==b"","close before drain")
  for fd,raw in((1,b"A"*196613),(2,b"B"*81931)):
   at=0
   while at<len(raw):at+=os.write(fd,raw[at:])
 s,c,d=spawn("large-failure-drain",large_child);r=cleanup(s,c)
 need((d/"capture/stdout.bin").read_bytes()==b"A"*196613 and(d/"capture/stderr.bin").read_bytes()==b"B"*81931,"complete streams larger than original65536 failure read")
 need(r["stdout_EOF"]and r["stderr_EOF"]and r["all_observed_bytes_stored"],"actual large stream dual EOF")
 rows.append({"name":"large-failure-drain","status":"PASS","observation":r})
 def extra_child():os.write(1,b"unexpected-tail");os._exit(0)
 s,c,d=spawn("original-finish-rejection",extra_child);error=None
 try:s.finish()
 except AssertionError:error=traceback.format_exc()
 need(error is not None,"original nonempty extra output must reject finish")
 r=cleanup(s,c);need((d/"capture/stdout.bin").read_bytes()==b"unexpected-tail"and r["stdout_EOF"]and r["stderr_EOF"],"original failed finish bytes retained and remainder truly drained")
 rows.append({"name":"original-finish-rejection","status":"PASS","original_error":error,"observation":r})
 def live_child():os.write(1,b"X");time.sleep(2)
 s,c,d=spawn("no-false-EOF",live_child);need(s.read_exact(s.output,1,timeout=1)==b"X","live output prefix")
 c.close_input();finished=c.drain(time.monotonic()+.05)
 need(finished is False and not c.streams["stdout"]["EOF"]and not c.streams["stderr"]["EOF"],"deadline and FD close cannot stand in for EOF")
 os.kill(s.pid,signal.SIGKILL);wait(s,c)
 for f in(s.requests,s.responses):f.close()
 r=c.seal();need(s.exit_code==-9 and r["stdout_EOF"]is False and r["stderr_EOF"]is False,"real forced exit remains distinct from missing EOF")
 rows.append({"name":"no-false-EOF","status":"PASS","observation":r})
 def cap_child():os.write(1,b"0123456789ab");os._exit(0)
 s,c,d=spawn("bounded-capture-refusal",cap_child,cap=8);error=None
 try:s.read_exact(s.output,12,timeout=1)
 except ValueError:error=traceback.format_exc()
 need(error is not None,"capture budget must reject");r=cleanup(s,c)
 need(r["all_observed_bytes_stored"]is False and r["streams"]["stdout"]["observed_bytes"]==12 and r["streams"]["stdout"]["stored_bytes"]==0,"lost bytes cannot be declared complete")
 rows.append({"name":"bounded-capture-refusal","status":"PASS","error":error,"observation":r})
 T.os=os
 need(not children and all(s.exit_code is not None for s in active),"all actual test children reaped")
 for name in("RUN_NATIVE22.v1.py","RUN_NATIVE22.py","NATIVE_IO_CAPTURE.py","TEST_PIPE_CONTROLS.py"):
  ast.parse((HERE/name).read_bytes(),filename=str(HERE/name))
 report={"schema":"heptatorch.native22.local-real-pipe-controls.v1","status":"PASS_ALL7_PIPE_CONTROLS_AND10_TERMINAL_REFUSALS","cases":rows,"control_cases":7,"terminal_refusals":10,"all_test_children_reaped":True,"wall_seconds":time.monotonic()-started,"limits":{"CPU_seconds":10,"alarm_seconds":15,"RLIMIT_AS":268435456},"HIA_native_executed":False,"source_VM_executed":False,"Python_AST_executed":True,"hard_resource_qualification":False}
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(raw);need((out/"REPORT.json").read_bytes()==raw,"whole report EOF")
 signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(raw),"path":str(out/"REPORT.json"),"wall_seconds":report["wall_seconds"]}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
