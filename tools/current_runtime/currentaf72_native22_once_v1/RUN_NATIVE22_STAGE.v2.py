#!/usr/bin/env python3
"""New same-run af72 native22 stage with actual pipe EOF and complete owned-descendant cleanup."""
import argparse,ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib,re
from pathlib import Path
def boot(name,filename,expected):
 p=Path(__file__).with_name(filename);b=p.read_bytes()
 if (len(b),hashlib.sha256(b).hexdigest())!=expected:raise ValueError("complete fixed helper "+filename)
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
C=boot("_fixed_af72_common","AF72_CI_COMMON.py",(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"))
F=boot("_fixed_af72_formal","DERIVE_FORMAL_CONTROLS.v2.py",(8960,"523ba2e1cbe58c0dffcb6e858351307557ed1e5fd6c73a7908f7e72fdb4b4768"))
import ctypes,selectors,subprocess
AUDITOR={"bytes":11440,"sha256":"2fe234827918119c46c2d9863bfafefe5644454c64d07954bd7daba24bce21d0"}
def supervise(argv,cwd,out,N,before,deadline):
 baseline={os.getpid()};C.need({int(x)for x in before["cgroup.procs"].split()}==baseline,"sole original stage controller")
 C.need(not Path("/proc/self/task").joinpath(str(os.getpid()),"children").read_text().split(),"no pre-existing child")
 libc=ctypes.CDLL(None,use_errno=True);old=ctypes.c_int()
 C.need(libc.prctl(37,ctypes.byref(old),0,0,0)==0 and old.value==0,"exact original parent subreaper")
 C.need(libc.prctl(36,1,0,0,0)==0,"own all native descendants for accounting")
 process=None;entered=False;failure=None;actions=[];samples=[];cleanup_error=None;selector=selectors.DefaultSelector();streams={};handles={};start=time.monotonic()
 for role in("stdout","stderr"):
  p=out/(role+".bin");handles[role]=p.open("xb",buffering=0);streams[role]={"path":str(p),"bytes":0,"EOF":False}
 def consume(wait):
  for key,event in selector.select(wait):
   role=key.data
   try:b=os.read(key.fd,65536)
   except(BlockingIOError,InterruptedError):continue
   if not b:
    streams[role]["EOF"]=True;selector.unregister(key.fd);continue
   C.need(handles[role].write(b)==len(b),"every actual worker pipe byte durably captured")
   streams[role]["bytes"]+=len(b)
 def observe():
  now=N.resources()
  for k in("proc_cgroup","cgroup","cgroup_path","cgroup_dev","cgroup_inode","pid","nice","RLIMIT_CPU","RLIMIT_AS","memory.max","cpu.max","child_cgroups"):C.need(now[k]==before[k],"unchanged actual native stage "+k)
  old_events=N.ints(before["memory.events"]);new_events=N.ints(now["memory.events"])
  C.need(all(old_events[k]==new_events[k]for k in old_events),"no stage memory event changed")
  return now
 try:
  entered=True
  process=subprocess.Popen(argv,cwd=str(cwd),env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  for role in("stdout","stderr"):
   fd=getattr(process,role).fileno();os.set_blocking(fd,False);selector.register(fd,selectors.EVENT_READ,role);streams[role]["fd"]=fd
  C.dump(out/"WORKER_STARTED.json",{"pid":process.pid,"argv":argv,"cwd":str(cwd),"native_image_executed_by_parent":False})
  last=-1
  while True:
   now=time.monotonic();C.need(now<deadline,"original absolute1800-second outer deadline")
   if now-last>=1:samples.append(observe());last=now
   consume(min(0.05,max(0,deadline-now)))
   code=process.poll()
   if code is not None:
    remaining={int(x)for x in Path(before["cgroup_path"]).joinpath("cgroup.procs").read_text().split()}-baseline
    C.need(not remaining,"no surviving owned descendants after worker exit")
    if all(s["EOF"]for s in streams.values()):break
  C.need(code==0,"actual worker exit0")
 except BaseException:failure=traceback.format_exc()
 finally:
  until=min(time.monotonic()+15,deadline+15)
  try:
   if process is None or process.poll()is None or {int(x)for x in Path(before["cgroup_path"]).joinpath("cgroup.procs").read_text().split()}!=baseline:
    N.cleanup_owned(before,baseline,actions,until)
   if process is not None:
    matches=[x for x in actions if x.get("reaped_pid")==process.pid]
    if matches:process.returncode=matches[-1]["exit_code"]
    else:process.poll()
   while selector.get_map()and time.monotonic()<until:consume(min(0.02,max(0,until-time.monotonic())))
   C.need(not selector.get_map()and all(s["EOF"]for s in streams.values()),"actual dual worker pipe EOF after bounded cleanup")
   C.need(not Path("/proc/self/task").joinpath(str(os.getpid()),"children").read_text().split(),"every owned child waited")
   after=observe();C.need({int(x)for x in after["cgroup.procs"].split()}==baseline,"only original parent remains");samples.append(after)
  except BaseException:cleanup_error=traceback.format_exc();failure=failure or cleanup_error
  selector.close()
  for role,h in handles.items():
   h.flush();os.fsync(h.fileno());h.close()
   raw,row=C.read(Path(streams[role]["path"]));C.need(len(raw)==streams[role]["bytes"],"every stored actual worker byte")
   streams[role]["physical"]=row
   if process is not None:getattr(process,role).close()
  C.need(libc.prctl(36,old.value,0,0,0)==0,"restore exact original subreaper")
 row={"schema":"heptatorch.af72.actual-native22-worker-pipes.v1","argv":argv,"cwd":str(cwd),"env":{"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"},"constructor_entered":entered,"process_started":True if process is not None else None if entered else False,"pid":process.pid if process else None,"exit_code":process.returncode if process else None,"elapsed_seconds":time.monotonic()-start,"absolute_original_outer_deadline":deadline,"stdout_EOF":streams["stdout"]["EOF"],"stderr_EOF":streams["stderr"]["EOF"],"streams":streams,"cleanup_actions":actions,"error":failure,"cleanup_error":cleanup_error,"resource_samples":samples,"original_subreaper_restored":True}
 C.dump(out/"WORKER_PROCESS.json",row)
 C.need(failure is None and not actions and process is not None and process.returncode==0 and streams["stderr"]["bytes"]==0,"complete actual worker exit EOF resources and no cleanup")
 return row
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("repo","ci-root","chain-root","prepared","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("head","suffix","unit"):p.add_argument("--"+n,required=True)
 a=p.parse_args()
 for name in("repo","ci_root","chain_root","prepared","output"):setattr(a,name,C.clean(getattr(a,name)))
 C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated stage")
 C.need(a.unit=="heptatorch-current110-native22-"+a.suffix,"one same-run native22 service")
 C.need(not a.output.exists(),"new native22 stage identity");a.output.mkdir(parents=True)
 start=time.monotonic();deadline=start+1800;watched={};failure=None
 report={"schema":"heptatorch.af72.new-CI-native22-and-complete-Owner-stage.v1","status":"FAIL","head":a.head,"execution_origin":"new-independent-CI-execution","historical_H_state_changed":False,"native_source_profile_qualification_inherited":False,"runtime_qualified":False,"full_SOURCE_admission":None,"Core":False,"full_PyTorch":False,"error":None}
 def bind(path,expected=None):
  raw,row=C.read(path,expected);C.need(str(path)not in watched or watched[str(path)]==row,"one actual stage input");watched[str(path)]=row;return raw
 def interrupted(signum,frame):raise TimeoutError("original external systemd stage termination")
 signal.signal(signal.SIGTERM,interrupted)
 try:
  own,_=C.committed(a.repo,a.head,C.PREFIX+"/RUN_NATIVE22_STAGE.v2.py");C.need(own==Path(__file__).read_bytes(),"whole actual frozen stage controller")
  chain=C.parse(bind(a.chain_root/"REPORT.json"));C.need(chain["status"]=="PASS_EXPLICIT_9D_C9A_AF72_COMPLETE113_AND_FORMAL_CONTROLS"and chain["head"]==a.head,"same actual complete source chain")
  formal=a.chain_root/"formal";expected,relation=F.generate(a.repo,a.head,Path(chain["package"]),formal,Path(chain["c9a_package"]))
  for name,raw in expected.items():C.need(bind(formal/name)==raw,"every whole formal control rederived")
  R,_=C.module("_actual_af72_native22_resources",formal/"CI_NATIVE22_RESOURCES.py",C.pin(expected["CI_NATIVE22_RESOURCES.py"]))
  limits=R.observe_limits(a.unit,19,memory_max=4294967296,wall_seconds=1800);report["limits"]=limits
  C.dump(a.output/"OBSERVED_LIMITS.json",limits)
  admission=C.admit_ci(a,R,watched);report["same_run_original_admission"]=admission
  protocol=C.parse(bind(a.prepared/"PROTOCOL_REPORT.json"));prep_raw=bind(a.prepared/"PREPARATION_REPORT.json",protocol["preparation"]);prepared=C.parse(prep_raw)
  C.need(protocol["status"]=="PASS_NEW_AF72_ORIGINAL39_PREPARATION_ONLY"and protocol["head"]==a.head and protocol["native_or_source_VM_executed"]is False,"same complete native preparation")
  C.same_preparation(protocol["resource_before"],protocol["resource_after"])
  C.need(protocol["elapsed_seconds"]<=180 and protocol["CPU_seconds"]<=120,"original preparation time bounds")
  template,_=C.committed(a.repo,a.head,C.PREFIX+"/RUN_NATIVE22.template.py",{"bytes":28726,"sha256":"cc7863996ef088abb7a693efe08f5f3a89c045335e8c40cf0f99fd5c9fac566b"})
  worker_path=a.prepared/"controls/RUN_NATIVE22.py";worker=bind(worker_path,protocol["worker"])
  placeholder='PREPARATION={"bytes":0,"sha256":"0000000000000000000000000000000000000000000000000000000000000000"}'
  rendered="PREPARATION="+json.dumps(C.pin(prep_raw),separators=(",",":"))
  C.need(template.decode().count(placeholder)==1 and template.replace(placeholder.encode(),rendered.encode())==worker and worker.replace(rendered.encode(),placeholder.encode())==template,"entire frozen22 worker and only actual preparation binding")
  N,_=C.module("_actual_af72_native22_worker_readonly_module",worker_path,C.pin(worker))
  p0,plans,oracle,P,wire,memory,lifetime,IO,original_inputs=N.input_check()
  C.need(p0==prepared and N.INNER_SECONDS==1500 and N.OUTER_SECONDS==1800 and N.MEMORY_MAX==4294967296 and N.CAPS==C.CAPS,"whole exact input population and unchanged original limits")
  for path,row in original_inputs.items():C.need(C.read(Path(path))[1]==row,"all original prepared physical identities");watched[path]=row
  before=N.resources();C.need(before["proc_cgroup"]==limits["cgroup_membership"],"same actual outer and inner resource observation")
  C.dump(a.output/"BEFORE_INPUTS.json",watched)
  worker_out=a.output/"worker";process=supervise([sys.executable,"-I","-S","-B",str(worker_path),"--output",str(worker_out)],a.repo,a.output,N,before,deadline);report["worker_process"]=process
  actual=C.parse(bind(worker_out/"REPORT.json"))
  A,_=C.module("_independent_af72_native22_wire_audit",Path(__file__).with_name("AUDIT_NATIVE22_OUTPUT.v2.py"),AUDITOR)
  audited=A.audit(actual,worker_out,a.prepared,N,P,wire,memory,lifetime,plans,oracle);audit_row=C.dump(a.output/"INDEPENDENT_COMPLETE_WIRE_AND_OWNER_REVIEW.json",audited)
  after=N.resources();limits_after=R.observe_limits(a.unit,19,memory_max=4294967296,wall_seconds=1800)
  for k in("proc_cgroup","cgroup","cgroup_path","cgroup_dev","cgroup_inode","pid","nice","RLIMIT_CPU","RLIMIT_AS","memory.max","cpu.max","child_cgroups"):C.need(after[k]==before[k],"whole-stage stable resource "+k)
  C.need(N.ints(before["memory.events"])==N.ints(after["memory.events"])and {int(x)for x in after["cgroup.procs"].split()}=={os.getpid()},"whole-stage events unchanged and no descendants")
  C.need(limits["properties"]==limits_after["properties"],"unchanged original systemd outer limit properties")
  report["resource_after"]=after;report["limits_after"]=limits_after
  C.need(time.monotonic()<=deadline,"original1800-second whole stage including complete independent readback")
  for row in watched.values():C.same(row)
  C.need(time.monotonic()<=deadline,"original1800-second whole stage after every complete input reread")
  report.update(status="PASS_NEW_CI_ALL22_NATIVE_WHERE_AND_COMPLETE_ORIGINAL_OWNER",native=C.NATIVE,source=C.SOURCE,actual_worker=actual,complete_independent_review=audit_row,frames=642,complete_Owner_endpoints=1284,all_complete_inputs_unchanged=True,formal_original_resource_gate_verified=True,native_executed=True)
 except BaseException:report["error"]=traceback.format_exc();failure=True
 report["elapsed_seconds"]=time.monotonic()-start
 C.dump(a.output/"FINAL_INPUTS.json",watched);row=C.dump(a.output/"REPORT.json",report)
 print(json.dumps({"status":report["status"],"report":C.ident(row),"frames":report.get("frames"),"error":report["error"],"runtime_qualified":False},sort_keys=True),flush=True)
 return int(bool(failure))
if __name__=="__main__":raise SystemExit(main())
