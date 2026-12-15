#!/usr/bin/env python3
"""Real owned-child RLIMIT_AS refusal and recovery around the unchanged whole Add92 gate."""
import argparse,collections,fcntl,hashlib,json,os,re,resource,signal,stat,sys,time,traceback
from pathlib import Path
TARGETS=("Add-first","Add-repeat")
HEADROOM=65536
BASELINE_REPORT_SHA="63c33f2af40c9f6134b21d312f7a7722c61620994b6ea08b449fe367465cea6d"
SOURCE_SHA="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
NATIVE_SHA="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def normalized(v):return json.loads(canonical(v))
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def bind(p,expected=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,n)==getattr(z,n)for n in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 need(expected is None or sha(b)==expected,"exact input digest: "+str(p));return b
def owner_fact(s):return dict(pointer=s["pointer"],length=s["length"],live=s["live"],sha256=sha(s["bytes"]))
def limits(raw):
 m=re.search(rb"^Max address space\s+(\S+)\s+(\S+)\s+bytes\s*$",raw,re.M)
 need(m is not None,"actual full Linux address-space limit row")
 return [resource.RLIM_INFINITY if x==b"unlimited"else int(x)for x in m.groups()]
def birth(raw,pid):
 prefix,tail=raw.rsplit(b")",1);need(int(prefix.split(b" ",1)[0])==pid,"actual owned PID in proc stat")
 return int(tail.split()[19])
def vm_size(raw):
 m=re.search(rb"^VmSize:\s+(\d+)\s+kB\s*$",raw,re.M);need(m is not None,"actual native VmSize")
 return int(m[1])*1024
import ctypes,threading,errno,struct
class OwnChildSyscalls:
 def __init__(self,session):
  self.session=session;self.pid=session.pid;self.ready=threading.Event();self.stop_request=threading.Event()
  self.events=[];self.rows=[];self.error=None;self.phase="attach";self.detached=False;self.attached=False
  self.original_poll=session.poll;self.had_poll="poll" in session.__dict__;self.original_instance_poll=session.__dict__.get("poll")
  self.started=time.monotonic();self.start_ticks=birth(Path(f"/proc/{self.pid}/stat").read_bytes(),self.pid)
  self.libc=ctypes.CDLL(None,use_errno=True);self.libc.ptrace.restype=ctypes.c_long
  self.libc.ptrace.argtypes=[ctypes.c_ulong,ctypes.c_ulong,ctypes.c_void_p,ctypes.c_void_p]
 def ptrace(self,request,address=0,data=0):
  ctypes.set_errno(0)
  result=self.libc.ptrace(request,self.pid,ctypes.c_void_p(address),ctypes.c_void_p(data))
  code=ctypes.get_errno()
  if result==-1 and code:raise OSError(code,os.strerror(code))
  return result
 def poll(self):return self.session.exit_code
 def run(self):
  stopped=False;pending=None;interrupt_sent=False
  try:
   need(birth(Path(f"/proc/{self.pid}/stat").read_bytes(),self.pid)==self.start_ticks,"trace only original own child incarnation")
   self.ptrace(0x4206,0,1);self.attached=True
   self.ptrace(0x4207);interrupt_sent=True
   while True:
    need(time.monotonic()-self.started<90,"complete own-child trace budget")
    pid,status=os.waitpid(self.pid,os.WNOHANG|0x40000000)
    if not pid:
     if self.stop_request.is_set() and not interrupt_sent:
      self.ptrace(0x4207);interrupt_sent=True
     time.sleep(.0005);continue
    self.events.append(dict(phase=self.phase,wait_status=status,at_monotonic_ns=time.monotonic_ns()))
    if os.WIFEXITED(status)or os.WIFSIGNALED(status):
     self.session.exit_code=os.waitstatus_to_exitcode(status);self.attached=False
     raise AssertionError("own child exited while observing an in-session allocation")
    need(os.WIFSTOPPED(status),"only complete traced own-child stop")
    stopped=True;sig=os.WSTOPSIG(status);event=status>>16
    if self.stop_request.is_set():
     self.ptrace(17,0,0);self.detached=True;self.attached=False;stopped=False;break
    if event==128:
     need(sig==signal.SIGTRAP and interrupt_sent,"only our explicit interrupt stop")
     interrupt_sent=False;self.ready.set()
    elif sig==(signal.SIGTRAP|0x80):
     buf=ctypes.create_string_buffer(128)
     n=self.ptrace(0x420e,128,ctypes.addressof(buf))
     need(24<=n<=128,"complete native syscall information extent")
     raw=bytes(buf.raw[:n]);op,arch,ip,sp=struct.unpack_from("<B3xIQQ",raw)
     need(arch==0xc000003e,"actual native x86_64 syscall architecture")
     if op==1:
      need(n>=80,"complete syscall entry including all six arguments")
      nr,*args=struct.unpack_from("<7Q",raw,24)
      pending=dict(nr=nr,args=args,entry_ip=ip,entry_sp=sp,entry_info_hex=raw.hex(),entry_info_bytes=n,phase=self.phase,entry_monotonic_ns=time.monotonic_ns())
      if nr in(9,11,12):
       with open(f"/proc/{self.pid}/mem","rb",buffering=0)as f:
        f.seek(sp);stack=f.read(256)
       need(len(stack)==256,"complete own-child allocator call stack observation")
       pending["entry_stack_hex"]=stack.hex()
     elif op==2:
      need(n>=33,"complete syscall exit and kernel error flag")
      value,is_error=struct.unpack_from("<qB",raw,24);need(is_error in(0,1),"literal syscall error flag")
      if pending is not None:
       pending.update(exit_value=value,is_error=bool(is_error),exit_ip=ip,exit_sp=sp,exit_info_hex=raw.hex(),exit_info_bytes=n,exit_monotonic_ns=time.monotonic_ns())
       self.rows.append(pending);pending=None
      else:self.events.append(dict(phase=self.phase,initial_orphan_exit=raw.hex(),bytes=n))
     else:raise AssertionError(("unexpected complete syscall observation op",op))
    else:raise AssertionError(("unexpected native signal/group stop",sig,event))
    self.ptrace(24,0,0);stopped=False
  except BaseException:
   self.error=traceback.format_exc()
  finally:
   if self.attached:
    try:
     if not stopped:
      self.ptrace(0x4207)
      until=time.monotonic()+5
      while True:
       pid,status=os.waitpid(self.pid,os.WNOHANG|0x40000000)
       if pid:
        if os.WIFSTOPPED(status):stopped=True;break
        if os.WIFEXITED(status)or os.WIFSIGNALED(status):
         self.session.exit_code=os.waitstatus_to_exitcode(status);self.attached=False;break
       need(time.monotonic()<until,"complete trace detach deadline");time.sleep(.001)
     if stopped and self.attached:
      self.ptrace(17,0,0);self.detached=True;self.attached=False
    except BaseException:self.events.append(dict(detach_error=traceback.format_exc()))
   self.ready.set()
 def start(self):
  need(self.original_poll()is None,"live own child before trace")
  self.session.poll=self.poll
  self.thread=threading.Thread(target=self.run,name="own-child-allocation-observer",daemon=False);self.thread.start()
  need(self.ready.wait(10),"trace attach ready deadline");need(self.error is None,self.error)
  return self
 def stop(self):
  self.stop_request.set();self.thread.join(10)
  need(not self.thread.is_alive(),"own-child trace joined completely")
  if self.had_poll:self.session.poll=self.original_instance_poll
  else:del self.session.__dict__["poll"]
  need(not self.attached and self.detached,"own child detached and resumed")
  need(self.error is None,self.error)
  need(self.session.poll()is None and birth(Path(f"/proc/{self.pid}/stat").read_bytes(),self.pid)==self.start_ticks,"same own child remains alive after trace")
  return dict(pid=self.pid,start_ticks=self.start_ticks,events=self.events,syscalls=self.rows,detached=self.detached,
   thread_joined=True,error=self.error,observation_only=True,native_code_modified=False)
def pool_image(owner):
 raw=owner["bytes"];base=139264
 need(len(raw)>base+128,"complete storage Owner header")
 slots,pool,count=(struct.unpack_from("<Q",raw,base+i)[0]for i in(16,24,32))
 need(4<=slots<=65536 and slots&(slots-1)==0 and 16<=pool<=1<<30,"actual storage capacity")
 at=base+128+512*slots;need(at+16*count<=len(raw),"complete native free-extent table")
 extents=[list(struct.unpack_from("<QQ",raw,at+16*i))for i in range(count)]
 need(all(n>0 and a%16==0 and n%16==0 and a+n<=pool for a,n in extents),"all actual pool extents")
 need(all(a+n<=b for(a,n),(b,m)in zip(extents,extents[1:])),"ordered nonoverlapping free extents")
 return dict(slots=slots,pool=pool,free_extents=extents,free_bytes=sum(n for a,n in extents),largest=max((n for a,n in extents),default=0))
def growth_class(f,X,controls):
 class GrowthRun(f.native.CapturedRun):
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs);self.growth=[];self.active_trace=None;self.limit_restore=None
  def proc(self,root,stage):
   values={}
   for field in("stat","status","limits","maps"):
    p=root/(stage+"."+field);p.write_bytes(Path(f"/proc/{self.session.pid}/{field}").read_bytes());values[field]=X.file_record(p)
   return values
  def call(self,commands,*,label,error=0,readonly=False):
   if label not in TARGETS:return super().call(commands,label=label,error=error,readonly=readonly)
   need(error==0 and not readonly and len(commands)==1 and commands[0][:3]==(2301,1,1),"original unchanged Add-first backward")
   root=controls/label;root.mkdir();row=dict(label=label,packet_sha256=sha(self.wire.packet(commands)),before_frame=self.session.frames)
   self.growth.append(row)
   initial=self.owner("growth-original-before-padding",True);initial_pool=pool_image(initial);row["initial_pool"]=initial_pool
   padding=[];padded=initial;padded_pool=initial_pool
   while padded_pool["free_bytes"]>1024:
    need(len(padding)<16 and padded_pool["largest"]>256,"bounded real free-extent padding")
    allowance=768 if padded_pool["largest"]>8192 else 128
    amount=min((padded_pool["largest"]-allowance)//16*16,1<<19)
    need(128<=amount<=1<<19,"bounded complete live padding payload")
    geometry=f.native.geometry(dict(dtype=1,shape=[16,amount//16],strides=[amount//16,1],offset=0,storage_elements=amount))
    filler=(147,1,1,self.wire.Payload(geometry),len(geometry),self.wire.Payload(bytes(amount)),amount,0)
    made=super().call((filler,),label="growth-create-live-padding-"+str(len(padding)));handle=made[0]["value"];need(handle!=0,"actual padding Tensor")
    prior_free=padded_pool["free_bytes"];padded=self.owner("growth-padded-owner-"+str(len(padding)),True);padded_pool=pool_image(padded)
    need(padded_pool["pool"]==initial_pool["pool"]and padded_pool["slots"]==initial_pool["slots"],"padding allocated without growing either arena")
    need(padded_pool["free_bytes"]<prior_free,"each padding Tensor consumes actual free storage")
    padding.append(dict(handle=handle,elements=amount,owner=owner_fact(padded),pool=padded_pool))
   need(padding and padded_pool["free_bytes"]<=1024,"real pool substantially exhausted before target Add")
   row.update(padding=padding,padding_handle=handle,padding_elements=sum(x["elements"]for x in padding),padded_pool=padded_pool,padded_owner=owner_fact(padded))
   original=list(resource.prlimit(self.session.pid,resource.RLIMIT_AS));row["original_limit"]=original
   row["proc"]={"before":self.proc(root,"before")}
   vm=vm_size(bind(root/"before.status"));soft=vm+((padded["length"]+4095)//4096)*4096+65536
   need(original[0]==resource.RLIM_INFINITY or soft<original[0],"lower actual soft limit")
   need(original[1]==resource.RLIM_INFINITY or soft<original[1],"unchanged hard limit")
   row.update(vm_bytes=vm,soft_limit=soft,start_ticks=birth(bind(root/"before.stat"),self.session.pid))
   tracer=OwnChildSyscalls(self.session.session);self.active_trace=tracer;tracer.start()
   self.limit_restore=original
   try:
    resource.prlimit(self.session.pid,resource.RLIMIT_AS,(soft,original[1]))
    need(list(resource.prlimit(self.session.pid,resource.RLIMIT_AS))==[soft,original[1]],"actual low limit")
    row["proc"]["limited"]=self.proc(root,"limited")
    calibration=((147,1,2,handle,0,0,0,0),)
    need(len(self.wire.packet(calibration))==len(self.wire.packet(commands))==96,"equal complete request extents")
    tracer.phase="same-size-clone-control"
    super().call(calibration,label="growth-same-size-clone-control",readonly=True)
    ready=self.owner("growth-ready-whole-owner",True);need(ready["bytes"]==padded["bytes"]and ready["length"]==padded["length"],"read-only calibration preserved every Owner byte")
    row["ready_owner"]=owner_fact(ready);row["proc"]["ready"]=self.proc(root,"ready")
    tracer.phase="target-Add-refusal"
    super().call(commands,label="growth-target-Add-refusal",error=3)
    refused=self.owner("growth-refused-whole-owner",True);need(refused==ready,"all pointer length live and complete committed bytes unchanged")
    row["refused_owner"]=owner_fact(refused);row["refusal_frame"]=self.session.frames;row["proc"]["refused"]=self.proc(root,"refused")
   finally:
    need(self.session.poll()is None,"own child alive while restoring original resources")
    need(birth(Path(f"/proc/{self.session.pid}/stat").read_bytes(),self.session.pid)==row["start_ticks"],"restore only original process")
    resource.prlimit(self.session.pid,resource.RLIMIT_AS,tuple(original));self.limit_restore=None
    row["restored_limit"]=list(resource.prlimit(self.session.pid,resource.RLIMIT_AS));row["proc"]["restored"]=self.proc(root,"restored")
   tracer.phase="target-Add-recovery"
   result=super().call(commands,label=label,error=0,readonly=False)
   recovered=self.owner("growth-recovered-whole-owner",True);recovered_pool=pool_image(recovered);row["recovered_pool"]=recovered_pool
   need(recovered_pool["pool"]>padded_pool["pool"],"identical Add requires genuine storage-pool growth")
   row["recovery_frame"]=self.session.frames;row["recovered_owner"]=owner_fact(recovered);row["proc"]["recovered"]=self.proc(root,"recovered")
   tracer.phase="padding-release"
   for item in reversed(padding):super().call(((147,1,5,item["handle"],0,0,0,0),),label="growth-release-live-padding")
   row["after_padding_release"]=owner_fact(self.owner("growth-padding-released",True))
   trace=tracer.stop();self.active_trace=None
   dump(root/"syscalls.json",trace);row["trace"]=X.file_record(root/"syscalls.json")
   mmap=[x for x in trace["syscalls"]if x["nr"]==9 and x["phase"]=="target-Add-refusal"]
   failed=[x for x in mmap if x["is_error"]]
   need(len(failed)==1 and failed[0]["exit_value"]==-errno.ENOMEM,"one actual kernel ENOMEM during target Add")
   failure=failed[0];success=[x for x in mmap if not x["is_error"]]
   need(any(ready["length"]<=x["args"][1]<ready["length"]+4096 and x["exit_monotonic_ns"]<failure["entry_monotonic_ns"]for x in success),"actual old-size successful mapping before failed growth mapping")
   need(recovered["length"]<=failure["args"][1]<recovered["length"]+4096,"actual failed extent matches subsequently successful grown Owner")
   need(any(x["nr"]==9 and x["phase"]=="target-Add-recovery"and not x["is_error"]and x["args"]==failure["args"]and x["entry_ip"]==failure["entry_ip"]for x in trace["syscalls"]),"same syscall site and complete mapping arguments recover")
   need(failure["entry_ip"]==12724828 and struct.unpack_from("<Q",bytes.fromhex(failure["entry_stack_hex"]))[0]==12698958,"exact original make_trial syscall and caller")
   need(failure["args"][1]==recovered["length"]+16,"exact native buffer mapping overhead")
   need(any(x["args"][1]==ready["length"]+16 and x["entry_ip"]==12724828 and struct.unpack_from("<Q",bytes.fromhex(x["entry_stack_hex"]))[0]==12698958 and not x["is_error"]for x in mmap),"same exact make_trial old-size clone precedes growth refusal")
   row.update(actual_kernel_ENOMEM=True,complete_Owner_rollback=True,identical_command_recovery=True,original_gate_unchanged=True,
    allocation_callsite_semantic_binding_complete=True,caller_function="make_trial",failed_mmap=failure,all_target_mmaps=mmap)
   dump(root/"control.json",row)
   return result
 return GrowthRun
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=a.output;out.mkdir(exist_ok=False);rawroot=out/"raw";rawroot.mkdir();controlroot=out/"controls";controlroot.mkdir()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,"unchanged isolated unoptimized assertions")
 source=bind(__file__)
 producer=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/producer");sys.path.insert(0,str(producer))
 import support,build_binding,reference_binding,gate,model,cases,execution_support as X
 binary=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native/heptatorch")
 build_report=binary.parent/"build.json";reference_root=Path("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1")
 package=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source/tests/typed_view_vjp_common_v1")
 report=dict(status="RUNNING",scope="first-original92-case-first-and-repeat-growth-mechanism-probe",source_sha256=sha(source),native_sha256=NATIVE_SHA,
  original_gate_modified=False,original92_complete_qualification_claimed=False,deep_internal_growth_qualified=False,Torch_executed=False,
  complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
 current=None;lockfd=None
 try:
  need(os.statvfs(out).f_bavail*os.statvfs(out).f_frsize>=10<<30,"10GiB free capacity floor")
  lockfd=os.open("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock",os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(lockfd,fcntl.LOCK_SH)
  callsite=bind("/data/heptatorch-1b03-add2281-native-callsite-binding-v1/report.json","fdaaabedc5be1df33f6318ec8fc26bc61b49610e5d2a63118f27dcb7c677ec40")
  need(json.loads(callsite)["status"]=="PASS_EXACT_MAKE_TRIAL_ALLOCATION_CALLSITE","exact independently bound original allocation site")
  baseline=bind("/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/report.json",BASELINE_REPORT_SHA)
  build=build_binding.bind_current(build_report,binary);reference=reference_binding.bind(reference_root)
  need(build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA and build["functions"]==2281,"exact original full2281 native and all ancestry")
  producers=X.producer_inventory();f=gate.framework(package);original=f.old.original_inventory()
  need(producers==json.loads(baseline)["producer_files"],"complete unchanged original producer")
  observations=bind(reference_root/"reference/observations.jsonl");rr=bind(reference_root/"reference/report.json");recipes=bind(producer/"recipes.jsonl")
  need(model.validate(observations,json.loads(rr),recipes)==reference["complete_reference_validation"],"full original actual92 reference remains bound")
  rows=[json.loads(line)for line in observations.splitlines()];need([r["spec"]for r in rows]==cases.rows()and len(rows)==92,"whole original92 denominator")
  row=rows[0];need(row["spec"]["implementation_domain"]=="supported","explicit first original supported case")
  for name,body in zip(X.REFERENCE_FILES,(observations,rr,recipes)):(rawroot/name).write_bytes(body)
  klass=growth_class(f,X,controlroot);current=klass(f.wire,f.observe,binary,rawroot/"case-000000")
  final=gate.execute_case(f,current,row);current.finish()
  need(len(current.growth)==2 and all(x["actual_kernel_ENOMEM"]and x["allocation_callsite_semantic_binding_complete"]for x in current.growth),"two actual exact make_trial first/repeat controls")
  files={str(q.relative_to(rawroot)):X.file_record(q)for q in sorted(rawroot.rglob("*"))if q.is_file()}
  need(f.replay.E.file_census(rawroot)==set(files),"whole original principal/reference/CAS raw census")
  child=dict(name="case-000000",path="case-000000",geometry_index=row["spec"]["index"],frames=len(current.frames),owner_observations=len(current.owners),
   owner_objects=len(current.owner_objects),exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,
   readonly_bytes=current.readonly_bytes,files={n:files["case-000000/"+n]for n in sorted(f.replay.PRINCIPAL)},final=final)
  need(build_binding.bind_current(build_report,binary)==build and reference_binding.bind(reference_root)==reference,"complete native ancestry and original reference unchanged")
  need(X.producer_inventory()==producers and f.old.original_inventory()==original and bind(__file__)==source,"all producer original gate and test sources unchanged")
  report.update(status="PASS_ORIGINAL_CASE_TWO_EXACT_GROWTH_ENOMEM_CONTROLS",build=build,reference=reference,producer=producers,
   callsite_report_sha256=sha(callsite),original_sources=original,case_spec=row["spec"],children=[child],files=files,resource_controls=current.growth,
   control_files={str(q.relative_to(controlroot)):X.file_record(q)for q in sorted(controlroot.rglob("*"))if q.is_file()},full_original_case_gate_passed=True)
 except BaseException as ex:
  report.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc())
  if current is not None:
   report["partial_controls"]=current.growth
   if current.limit_restore is not None:
    try:resource.prlimit(current.session.pid,resource.RLIMIT_AS,tuple(current.limit_restore));current.limit_restore=None
    except BaseException:report["limit_restore_error"]=traceback.format_exc()
   if current.active_trace is not None:
    try:
     tr=current.active_trace;trace=tr.stop();dump(controlroot/"partial-trace.json",trace)
    except BaseException:
     report["trace_cleanup_error"]=traceback.format_exc()
     dump(controlroot/"partial-trace-failed.json",dict(events=tr.events,syscalls=tr.rows,error=tr.error,attached=tr.attached,detached=tr.detached))
   try:report["child_cleanup_exit_code"]=current.failure()
   except BaseException:report["child_cleanup_error"]=traceback.format_exc()
  raise
 finally:
  if lockfd is not None:fcntl.flock(lockfd,fcntl.LOCK_UN);os.close(lockfd)
  dump(out/"report.json",report)
 print(json.dumps({k:report[k]for k in("status","scope","full_original_case_gate_passed","deep_internal_growth_qualified")}),flush=True)
if __name__=="__main__":main()
