#!/usr/bin/env python3
"""One fixed read-only machine relation with real pipes and original600/4GiB policy."""
import argparse,ast,hashlib,json,os,resource,selectors,signal,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output")
 need(p.read_bytes()==b,"whole output readback")
def proc(pid):
 try:return(Path("/proc")/str(pid)/"stat").read_text()
 except FileNotFoundError:return None
def reap(p,state):
 if state["exit_code"]is not None:return
 pid,status,ru=os.wait4(p.pid,os.WNOHANG)
 if pid:
  need(pid==p.pid,"same child wait4");state.update(exit_code=os.waitstatus_to_exitcode(status),reaped=True,actual_child_CPU_seconds=ru.ru_utime+ru.ru_stime,user_CPU_seconds=ru.ru_utime,system_CPU_seconds=ru.ru_stime,maxrss_native_units=ru.ru_maxrss);p.returncode=state["exit_code"]
def drain(sel,streams):
 for key,_ in sel.select(.05):
  r=streams[key.data]
  try:b=os.read(key.fileobj.fileno(),262144)
  except BlockingIOError:continue
  if b:need(r["file"].write(b)==len(b),"whole actual pipe write");r["bytes"]+=len(b);r["sha"].update(b)
  else:r["EOF"]=True;sel.unregister(key.fileobj);key.fileobj.close()
def cleanup(p,sel,streams,state):
 deadline=time.monotonic()+15
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 killed=False
 while state["exit_code"]is None or sel.get_map():
  if time.monotonic()>deadline:state["cleanup_deadline_exceeded"]=True;break
  if not killed and time.monotonic()>deadline-10:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   killed=True
  drain(sel,streams);reap(p,state)
 if state["exit_code"]is None:
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  pid,status,ru=os.wait4(p.pid,0);state.update(exit_code=os.waitstatus_to_exitcode(status),reaped=True,actual_child_CPU_seconds=ru.ru_utime+ru.ru_stime);p.returncode=state["exit_code"]
 state["cleanup_complete"]=state["exit_code"]is not None and all(r["EOF"]for r in streams.values())and proc(p.pid)is None

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0));need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original unlimited CPU");os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 report=dict(schema="heptatorch.mov32.one-readonly-machine-process.v1",status="FAIL",started=False,retry_count=0,native_execution=False,aggregate_cgroup_qualification=False,limits=dict(wall=600,cleanup=15,AS=4294967296,CPU=None,nice=19));p=None;sel=None;streams={};state=dict(exit_code=None,reaped=False);sources={}
 try:
  request=a.request.read_bytes();need(pin(request)["sha256"]==a.sha256,"whole fixed predeclared request");put(a.output/"REQUEST.json",request);q=json.loads(request)
  need(q["limits"]==dict(wall=600,AS=4294967296,CPU=None,nice=19)and q["read_only"]is True and q["native_execution"]is False,"complete original machine policy")
  need(q["output"]==str(a.output/"result")and not Path(q["output"]).exists(),"fresh actual proof directory")
  for row in q["controls"]:
   path=Path(row["path"]);raw=path.read_bytes();need(pin(raw)==row["content"],"complete fixed actual control")
   if path.suffix==".py":ast.parse(raw);compile(raw,str(path),"exec",dont_inherit=True)
   sources[str(path)]=raw
  worker=Path(q["worker"]);need(str(worker)in sources and q["argv"]==[sys.executable,"-I","-S","-B",str(worker)]+q["arguments"],"actual isolated argv")
  need(q["arguments"][-2:]==["--output",q["output"]],"actual unique result path")
  report.update(request=pin(request),controls=q["controls"],argv=q["argv"],all_control_AST_pass=True)
  start=time.monotonic();deadline=start+600;p=subprocess.Popen(q["argv"],cwd=str(worker.parent),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={"PATH":"/usr/bin:/bin","LANG":"C","LC_ALL":"C"})
  report.update(started=True,pid=p.pid,process_before=proc(p.pid));sel=selectors.DefaultSelector()
  for role,pipe in(("stdout",p.stdout),("stderr",p.stderr)):
   path=a.output/(role+".original.log");f=path.open("xb");os.set_blocking(pipe.fileno(),False);sel.register(pipe,selectors.EVENT_READ,role);streams[role]=dict(pipe=pipe,file=f,path=path,bytes=0,EOF=False,sha=hashlib.sha256())
  while state["exit_code"]is None or sel.get_map():
   if time.monotonic()>deadline:report["outer_timeout"]=True;break
   drain(sel,streams);reap(p,state)
   if any(r["bytes"]>8388608 for r in streams.values()):report["stream_limit_exceeded"]=True;break
  if state["exit_code"]is None or sel.get_map():cleanup(p,sel,streams,state)
  report.update(state);report.update(elapsed_seconds=time.monotonic()-start,process_after=proc(p.pid),outer_timeout=report.get("outer_timeout",False))
  for role,r in streams.items():
   r["file"].flush();r["file"].close();b=r["path"].read_bytes();need(len(b)==r["bytes"]and pin(b)["sha256"]==r["sha"].hexdigest(),"whole actual pipe readback");report[role+"_EOF"]=r["EOF"];report[role]=pin(b)
  report["controls_after_equal"]=all(Path(path).read_bytes()==raw for path,raw in sources.items());report["request_after_equal"]=a.request.read_bytes()==request
  rp=a.output/"result/REPORT.json"
  if rp.exists():
   rr=rp.read_bytes();report["worker_report"]=pin(rr);report["worker_status"]=json.loads(rr).get("status")
  report["complete_readback_elapsed_seconds"]=time.monotonic()-start
  report["status"]="PASS_READONLY_COMPLETE_MACHINE_RELATION_AND_TERMINAL"if state["exit_code"]==0 and report.get("worker_status")=="PASS_COMPLETE_PAIRED_MOV32_OBJECT_AND_IMAGE_RELATION_ONLY"and all(report.get(k)is True for k in("stdout_EOF","stderr_EOF","controls_after_equal","request_after_equal"))and not report["outer_timeout"]and not report.get("stream_limit_exceeded",False)and report["process_after"]is None and report["complete_readback_elapsed_seconds"]<=600 else"FAIL"
 except BaseException as e:
  report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if p is not None and sel is not None:
   try:cleanup(p,sel,streams,state);report.update(state)
   except BaseException as cleanup_error:report["cleanup_error"]=dict(type=type(cleanup_error).__name__,message=str(cleanup_error))
 finally:
  for role,r in streams.items():
   if not r["file"].closed:r["file"].flush();r["file"].close()
   if not r["pipe"].closed:r["pipe"].close()
   report.setdefault(role+"_EOF",r["EOF"]);report.setdefault(role,pin(r["path"].read_bytes()))
  if sel is not None:sel.close()
 put(a.output/"TERMINAL.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","worker_status","failure")}),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
