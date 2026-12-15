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
   self.resource_rows=self.growth;self.resource_pending=[];self.resource_position=0;self.pidfd=os.pidfd_open(self.session.pid)
   self.control_dir=controls/self.path.name;self.control_dir.mkdir(parents=True,exist_ok=False)
  def proc(self,root,stage):
   values={}
   for field in("stat","status","limits","maps"):
    p=root/(stage+"."+field);p.write_bytes(Path(f"/proc/{self.session.pid}/{field}").read_bytes());values[field]=X.file_record(p)
   return values
  def call(self,commands,*,label,error=0,readonly=False):
   if label not in TARGETS:return super().call(commands,label=label,error=error,readonly=readonly)
   need(error==0 and not readonly and len(commands)==1 and commands[0][:3]==(2301,1,1),"original unchanged Add-first backward")
   need(self.resource_position<len(TARGETS)and label==TARGETS[self.resource_position],"fixed original first/repeat target order")
   root=self.control_dir/label;root.mkdir();row=dict(label=label,packet_sha256=sha(self.wire.packet(commands)),before_frame=self.session.frames)
   self.growth.append(row);self.resource_pending.append(row)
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
   verify_growth_control(row,root,X,self.session.pid,ready,recovered,self.wire.packet(commands))
   self.resource_pending.remove(row);self.resource_position+=1
   return result
  def finish(self):
   super().finish()
   if self.pidfd is not None:os.close(self.pidfd);self.pidfd=None
  def failure(self):
   if self.limit_restore is not None:
    need(self.session.poll()is None,"live owned child before failure restoration")
    resource.prlimit(self.session.pid,resource.RLIMIT_AS,tuple(self.limit_restore));self.limit_restore=None
   if self.active_trace is not None:
    trace=self.active_trace.stop();self.active_trace=None
    dump(self.control_dir/"failed-control-trace.json",trace)
   result=super().failure()
   return result
 return GrowthRun
CALLSITE_PATH=Path("/data/heptatorch-1b03-add2281-native-callsite-binding-v1/report.json")
CALLSITE_SHA="fdaaabedc5be1df33f6318ec8fc26bc61b49610e5d2a63118f27dcb7c677ec40"
def verify_growth_control(row,root,X,pid,ready,recovered,request):
 need(row["label"]in TARGETS and row["packet_sha256"]==sha(request)and len(request)==96,"exact unchanged target packet")
 need(row["allocation_callsite_semantic_binding_complete"]is True and row["caller_function"]=="make_trial","explicit qualified native allocation site")
 need(X.file_record(root/"syscalls.json")==row["trace"],"full original actual syscall bytes and physical custody")
 trace=json.loads(bind(root/"syscalls.json",row["trace"]["sha256"]))
 need(trace["pid"]==pid and trace["start_ticks"]==row["start_ticks"]and trace["error"]is None,"original child incarnation and clean trace")
 need(trace["detached"]and trace["thread_joined"]and trace["observation_only"]and not trace["native_code_modified"],"complete read-only syscall observation")
 previous=0
 for call in trace["syscalls"]:
  entry=bytes.fromhex(call["entry_info_hex"]);leave=bytes.fromhex(call["exit_info_hex"])
  need(len(entry)==call["entry_info_bytes"]==80 and len(leave)==call["exit_info_bytes"]==33,"complete literal entry/exit kernel records")
  op,arch,ip,sp=struct.unpack_from("<B3xIQQ",entry);nr,*args=struct.unpack_from("<7Q",entry,24)
  need(op==1 and arch==0xc000003e and ip==call["entry_ip"]and sp==call["entry_sp"]and nr==call["nr"]and args==call["args"],"all six syscall arguments independently decoded")
  op,arch,ip,sp,value,is_error=struct.unpack_from("<B3xIQQqB",leave)
  need(op==2 and arch==0xc000003e and ip==call["exit_ip"]==call["entry_ip"]and sp==call["exit_sp"]==call["entry_sp"],"exact original syscall return site")
  need(value==call["exit_value"]and is_error in(0,1)and bool(is_error)==call["is_error"],"actual signed kernel result and error flag")
  need(previous<call["entry_monotonic_ns"]<call["exit_monotonic_ns"],"ordered complete actual syscall pairs");previous=call["exit_monotonic_ns"]
  if nr in(9,11,12):need(len(bytes.fromhex(call["entry_stack_hex"]))==256,"full observed allocator stack")
 times=[]
 for event in trace["events"]:
  need("detach_error"not in event,"no unhandled detach failure")
  if "wait_status"in event:
   status=event["wait_status"];need(os.WIFSTOPPED(status)and status in(8390015,34175),"only actual expected traced-child stops");times.append(event["at_monotonic_ns"])
  else:need(set(event)=={"phase","initial_orphan_exit","bytes"}and event["bytes"]==33,"only original attach orphan exit")
 need(times==sorted(times)and len(times)>=2*len(trace["syscalls"]),"complete monotonic observed stop stream")
 mmap=[x for x in trace["syscalls"]if x["nr"]==9 and x["phase"]=="target-Add-refusal"]
 need(mmap==row["all_target_mmaps"],"no ignored target mmap")
 bad=[x for x in mmap if x["is_error"]]
 need(len(bad)==1 and bad[0]==row["failed_mmap"]and bad[0]["exit_value"]==-errno.ENOMEM,"one actual growth ENOMEM")
 failed=bad[0]
 def site(x):
  return x["entry_ip"]==12724828 and struct.unpack_from("<Q",bytes.fromhex(x["entry_stack_hex"]))[0]==12698958
 need(site(failed)and failed["args"]==[0,recovered["length"]+16,3,34,(1<<64)-1,0],"exact grown buffer mapping at make_trial")
 need(any(site(x)and not x["is_error"]and x["args"]==[0,ready["length"]+16,3,34,(1<<64)-1,0]and x["exit_monotonic_ns"]<failed["entry_monotonic_ns"]for x in mmap),"old-capacity make_trial clone actually succeeds before growth refusal")
 need(any(x["nr"]==9 and x["phase"]=="target-Add-recovery"and site(x)and not x["is_error"]and x["args"]==failed["args"]for x in trace["syscalls"]),"identical extent and same make_trial site recover")
 captures={}
 need(set(row["proc"])=={"before","limited","ready","refused","restored","recovered"},"all six actual resource stages")
 for stage,item in row["proc"].items():
  need(set(item)=={"stat","status","limits","maps"},"complete proc population at each stage")
  values={}
  for field,fact in item.items():
   p=root/(stage+"."+field);need(X.file_record(p)==fact,"all original proc bytes and physical identity");values[field]=bind(p,fact["sha256"])
  need(birth(values["stat"],pid)==row["start_ticks"],"exact owned child throughout all stages");captures[stage]=values
 original=limits(captures["before"]["limits"]);temporary=[row["soft_limit"],original[1]]
 need(original==row["original_limit"]==row["restored_limit"],"exact original soft and hard limits restored")
 need(row["vm_bytes"]==vm_size(captures["before"]["status"])and row["soft_limit"]==row["vm_bytes"]+((ready["length"]+4095)//4096)*4096+65536,"exact clone-sized headroom")
 need(original[0]==resource.RLIM_INFINITY or temporary[0]<original[0],"actual lowered soft limit")
 need(original[1]==resource.RLIM_INFINITY or temporary[0]<original[1],"unchanged hard limit")
 for stage in("limited","ready","refused"):need(limits(captures[stage]["limits"])==temporary,"low resource limit held through refusal")
 for stage in("restored","recovered"):need(limits(captures[stage]["limits"])==original,"original limits held through recovery")
 need(captures["ready"]["maps"]==captures["refused"]["maps"]==captures["restored"]["maps"],"all actual native mappings rollback before recovery")
 need(row["actual_kernel_ENOMEM"]and row["complete_Owner_rollback"]and row["identical_command_recovery"]and row["original_gate_unchanged"],"complete native control flags")
 need(json.loads(bind(root/"control.json"))==row,"entire original unmodified control record")
 return row

def resource_class(f,X,controls_root,*,replay=False,recorded=None):
 if not replay:return growth_class(f,X,controls_root)
 class ReplayGrowth(f.native.CapturedRun):
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs);self.resource_rows=[];self.resource_pending=[];self.resource_position=0;self.recorded=recorded or [];self.pidfd=None
   self.control_dir=controls_root/self.path.name
  def call(self,commands,*,label,error=0,readonly=False):
   if label not in TARGETS:return super().call(commands,label=label,error=error,readonly=readonly)
   need(error==0 and not readonly and len(commands)==1 and commands[0][:3]==(2301,1,1),"only unchanged successful retained Add backward")
   need(self.resource_position<len(TARGETS)and label==TARGETS[self.resource_position]and self.resource_position<len(self.recorded),"whole original two-target order")
   row=normalized(self.recorded[self.resource_position]);root=self.control_dir/label;request=self.wire.packet(commands)
   need(row["label"]==label and row["before_frame"]==self.session.frames and row["packet_sha256"]==sha(request),"exact actual exchange boundary")
   initial=self.owner("growth-original-before-padding",True);initial_pool=pool_image(initial)
   need(row["initial_pool"]==initial_pool,"entire observed initial free-extent table")
   padding=[];padded=initial;padded_pool=initial_pool
   while padded_pool["free_bytes"]>1024:
    need(len(padding)<16 and padded_pool["largest"]>256,"bounded real free-extent padding")
    allowance=768 if padded_pool["largest"]>8192 else 128
    amount=min((padded_pool["largest"]-allowance)//16*16,1<<19);need(128<=amount<=1<<19,"complete padding extent")
    geometry=f.native.geometry(dict(dtype=1,shape=[16,amount//16],strides=[amount//16,1],offset=0,storage_elements=amount))
    filler=(147,1,1,self.wire.Payload(geometry),len(geometry),self.wire.Payload(bytes(amount)),amount,0)
    made=super().call((filler,),label="growth-create-live-padding-"+str(len(padding)));handle=made[0]["value"];need(handle!=0,"actual live padding Tensor")
    prior_free=padded_pool["free_bytes"];padded=self.owner("growth-padded-owner-"+str(len(padding)),True);padded_pool=pool_image(padded)
    need(padded_pool["pool"]==initial_pool["pool"]and padded_pool["slots"]==initial_pool["slots"]and padded_pool["free_bytes"]<prior_free,"actual padding stays within original capacities")
    padding.append(dict(handle=handle,elements=amount,owner=owner_fact(padded),pool=padded_pool))
   need(padding==row["padding"]and padding and row["padding_handle"]==handle and row["padding_elements"]==sum(x["elements"]for x in padding),"every complete padding command independently reconstructed")
   need(padded_pool==row["padded_pool"]and owner_fact(padded)==row["padded_owner"],"whole padded Owner and pool")
   calibration=((147,1,2,handle,0,0,0,0),)
   need(len(self.wire.packet(calibration))==len(request)==96,"same-size full packet control")
   super().call(calibration,label="growth-same-size-clone-control",readonly=True)
   ready=self.owner("growth-ready-whole-owner",True)
   need(ready["bytes"]==padded["bytes"]and ready["length"]==padded["length"]and owner_fact(ready)==row["ready_owner"],"calibration preserves every Owner byte")
   super().call(commands,label="growth-target-Add-refusal",error=3)
   refused=self.owner("growth-refused-whole-owner",True)
   need(refused==ready and owner_fact(refused)==row["refused_owner"]and self.session.frames==row["refusal_frame"],"complete failed growth pointer/length/live/bytes rollback")
   result=super().call(commands,label=label,error=0,readonly=False)
   recovered=self.owner("growth-recovered-whole-owner",True);recovered_pool=pool_image(recovered)
   need(recovered_pool==row["recovered_pool"]and recovered_pool["pool"]>padded_pool["pool"]and owner_fact(recovered)==row["recovered_owner"],"same complete Add causes actual capacity growth")
   need(self.session.frames==row["recovery_frame"],"exact original successful recovery frame")
   for item in reversed(padding):super().call(((147,1,5,item["handle"],0,0,0,0),),label="growth-release-live-padding")
   need(owner_fact(self.owner("growth-padding-released",True))==row["after_padding_release"],"every live padding Tensor released in original order")
   verify_growth_control(row,root,X,self.session.pid,ready,recovered,request)
   self.resource_rows.append(row);self.resource_position+=1;return result
 return ReplayGrowth

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--mode",choices=("native","replay"),required=True)
 p.add_argument("--scope",choices=("probe1","original92"),required=True)
 for name in("producer","baseline-report","binary","build-report","reference","original-package","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"Python -I -S -B")
 out=a.output.absolute()
 if a.mode=="native":out.mkdir(parents=True,exist_ok=False)
 need(out.is_dir()and not out.is_symlink(),"distinct real output")
 sys.path.insert(0,str(a.producer.resolve(strict=True)))
 import support,build_binding,reference_binding,gate,model,cases,execution_support as X
 baseline_raw=bind(a.baseline_report,BASELINE_REPORT_SHA);baseline=json.loads(baseline_raw)
 need(baseline["status"]=="PASS_SUPERVISED_TYPED_BACKWARD92_WITH_COMPLETE_RAW_REPLAY","original full92 qualification retained")
 producers=X.producer_inventory();need(producers==baseline["producer_files"],"every original producer unmodified")
 f=gate.framework(a.original_package);original_sources=f.old.original_inventory()
 need(gate.ADMISSION["native_allocation_faults_not_claimed"]is True,"original claims unchanged")
 script=bind(__file__);callsite_raw=bind(CALLSITE_PATH,CALLSITE_SHA)
 need(json.loads(callsite_raw)["status"]=="PASS_EXACT_MAKE_TRIAL_ALLOCATION_CALLSITE","exact original independent code-site binding")
 raw_root=out/"raw";os_root=out/"os-controls"
 current=None;fd=None;locked=False
 result=dict(status="RUNNING",schema="heptatorch.cross-family-add2281.real-storage-pool-growth.v1",mode=a.mode,scope=a.scope,
  producer=producers,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,script_sha256=sha(script),
  original_gate_modified=False,original92_numerical_controls_and_release_predicates_unchanged=True,
  allocation_domain="make_trial-storage-pool-growth",deep_internal_growth_qualified=False,callsite_report_sha256=sha(callsite_raw),
  numerical_expectations_computed_by_host=False,Torch_executed=False,native_executed=False,
  complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
 try:
  lock=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock")
  fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);li=os.fstat(fd)
  need(stat.S_ISREG(li.st_mode)and li.st_size==0 and li.st_nlink==1,"unchanged existing shared custody lock")
  stamp=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
  need(stamp(li)==stamp(lock.lstat()),"existing custody lock identity")
  fcntl.flock(fd,fcntl.LOCK_SH);locked=True
  build=build_binding.bind_current(a.build_report,a.binary);reference=reference_binding.bind(a.reference)
  need(build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA and build["functions"]==2281,"exact unchanged native2281 build and entire ancestry")
  observations=bind(a.reference/"reference/observations.jsonl");reference_report=bind(a.reference/"reference/report.json")
  recipes=bind(a.producer/"recipes.jsonl","0c19ef4ae428521eb35126d6cff3814f80e37cf662b7a2a166bfb38823782e5a")
  validation=model.validate(observations,json.loads(reference_report),recipes)
  need(validation==reference["complete_reference_validation"],"complete existing actual92 full17 and independent IEEE reference")
  all_rows=[json.loads(x)for x in observations.splitlines()]
  need([r["spec"]for r in all_rows]==cases.rows()and len(all_rows)==92,"whole unchanged original92 reference denominator")
  selected=all_rows[:1]if a.scope=="probe1"else all_rows
  expected_faults=2*sum(r["spec"]["implementation_domain"]=="supported"for r in selected)
  need(expected_faults==(2 if a.scope=="probe1"else 128),"declared actual resource denominator")
  result.update(build=build,reference=reference,original_sources=original_sources,selected_indices=[r["spec"]["index"]for r in selected],cases=len(selected),expected_real_allocation_refusals=expected_faults)
  if a.mode=="native":
   raw_root.mkdir();os_root.mkdir();files={};children=[];resources={};counts=collections.Counter()
   for name,body in zip(X.REFERENCE_FILES,(observations,reference_report,recipes)):
    (raw_root/name).open("xb").write(body);files[name]=X.file_record(raw_root/name)
   resource_run=resource_class(f,X,os_root)
   for row in selected:
    space=os.statvfs(out);need(space.f_bavail*space.f_frsize>=10<<30,"10GiB complete-case capacity floor")
    name="case-"+str(row["spec"]["index"]).zfill(6)
    current=resource_run(f.wire,f.observe,a.binary,raw_root/name);result["native_executed"]=True
    final=gate.execute_case(f,current,row);current.finish()
    required=2 if row["spec"]["implementation_domain"]=="supported"else 0
    need(current.resource_position==len(current.resource_rows)==required and not current.resource_pending,"all declared actual resource controls complete")
    census={str(q.relative_to(raw_root)):X.file_record(q)for q in sorted((raw_root/name).rglob("*"))if q.is_file()};files.update(census)
    child=dict(name=name,path=name,geometry_index=row["spec"]["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),
     exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,
     files={n:census[name+"/"+n]for n in sorted(f.replay.PRINCIPAL)},final=final)
    children.append(child);resources[name]=current.resource_rows;counts.update(final["actual_counts"])
    print(json.dumps(dict(completed=len(children),case=row["spec"]["name"],real_refusals=required,frames=len(current.frames))),flush=True);current=None
   totals=X.complete_counts(counts,children,all_rows)if a.scope=="original92"else dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
   need(f.replay.E.file_census(raw_root)==set(files),"entire original principal/reference/CAS raw census")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"every captured raw byte and physical identity unchanged")
   control_files={str(q.relative_to(os_root)):X.file_record(q)for q in sorted(os_root.rglob("*"))if q.is_file()}
   result.update(children=children,files=files,resources=resources,os_control_files=control_files,actual_counts=dict(counts),**totals)
  else:
   recorded_raw=bind(out/"native.json");recorded=json.loads(recorded_raw)
   need(recorded["status"]=="PASS_NATIVE_EXACT_GROWTH_ALLOCATION_AND_ORIGINAL_GATE"and recorded["scope"]==a.scope and recorded["script_sha256"]==sha(script),"exact complete native supplement")
   for name,value in (("build",build),("reference",reference),("producer",producers),("original_sources",original_sources)):
    need(normalized(recorded[name])==normalized(value),"complete original binding unchanged: "+name)
   need(recorded["selected_indices"]==result["selected_indices"]and recorded["expected_real_allocation_refusals"]==expected_faults,"fixed native scope")
   files=recorded["files"];control_files=recorded["os_control_files"];children=[];resources={};counts=collections.Counter()
   need(f.replay.E.file_census(raw_root)==set(files),"whole raw census before replay")
   need(f.replay.E.file_census(os_root)==set(control_files),"all real OS control files and no extras")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"all complete native raw files")
   for name,fact in control_files.items():need(X.file_record(os_root/name)==fact,"all complete actual resource files")
   need(len(recorded["children"])==len(selected),"exact entire selected native population")
   for row,child in zip(selected,recorded["children"]):
    name=child["name"];need(name=="case-"+str(row["spec"]["index"]).zfill(6),"fixed original case order")
    replay_session=f.replay.ReplaySession(raw_root,child,files,NATIVE_SHA)
    resource_run=resource_class(f,X,os_root,replay=True,recorded=recorded["resources"][name])
    current=resource_run(f.wire,f.observe,None,raw_root/name,session=replay_session,persist=False)
    final=gate.execute_case(f,current,row);current.finish();actual=replay_session.check_reconstruction(current,final,row["spec"]["index"])
    required=2 if row["spec"]["implementation_domain"]=="supported"else 0
    need(current.resource_position==required and current.resource_rows==recorded["resources"][name],"all actual OS controls independently validated")
    children.append(actual);resources[name]=current.resource_rows;counts.update(final["actual_counts"]);current=None
   totals=X.complete_counts(counts,children,all_rows)if a.scope=="original92"else dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
   need(children==recorded["children"]and dict(counts)==recorded["actual_counts"]and all(recorded[k]==v for k,v in totals.items()),"every original observation/event/CAS/child/final-audit reconstructed")
   for name,fact in files.items():need(X.file_record(raw_root/name)==fact,"complete raw custody after replay")
   for name,fact in control_files.items():need(X.file_record(os_root/name)==fact,"complete OS resource custody after replay")
   need(bind(out/"native.json")==recorded_raw,"native success record unchanged")
   result.update(actual_counts=dict(counts),**totals,complete_raw_reconstruction=True,actual_control_records_revalidated=True,
    native_report=dict(bytes=len(recorded_raw),sha256=sha(recorded_raw)),raw_files=len(files),os_control_file_count=len(control_files))
  expected_names={"case-"+str(row["spec"]["index"]).zfill(6)for row in selected}
  need(set(resources)==expected_names and {c["name"]for c in children}==expected_names,"exact selected child and resource key populations")
  if a.mode=="replay":need(set(recorded["resources"])==expected_names,"no ignored native resource entries")
  for name,body in zip(X.REFERENCE_FILES,(observations,reference_report,recipes)):
   need(bind(raw_root/name)==body,"complete captured reference file equals independently bound original actual reference")
  expected_proc_files={
   "case-"+str(row["spec"]["index"]).zfill(6)+"/"+label+"/"+name
   for row in selected if row["spec"]["implementation_domain"]=="supported"
   for label in TARGETS for name in(
    [stage+"."+field for stage in("before","limited","ready","refused","restored","recovered")for field in("stat","status","limits","maps")]+["control.json","syscalls.json"])}
  need(set(control_files)==expected_proc_files,"exact supported-case target stage, complete proc and syscall file population")
  faults=sum(len(x)for x in resources.values());need(faults==expected_faults,"all exact real refusals and identical-command recoveries")
  need(build_binding.bind_current(a.build_report,a.binary)==build,"complete native build and all ancestor inputs unchanged")
  need(reference_binding.bind(a.reference)==reference,"complete original92 reference and private custody unchanged")
  need(X.producer_inventory()==producers and f.old.original_inventory()==original_sources and bind(__file__)==script and bind(a.baseline_report)==baseline_raw and bind(CALLSITE_PATH)==callsite_raw,"all original/new sources and exact native callsite binding unchanged")
  need(stamp(li)==stamp(os.fstat(fd))==stamp(lock.lstat()),"existing shared lock unchanged")
  result.update(status="PASS_NATIVE_EXACT_GROWTH_ALLOCATION_AND_ORIGINAL_GATE"if a.mode=="native"else"PASS_PURE_FULL_RAW_AND_EXACT_GROWTH_SYSCALL_REPLAY",
   real_allocation_refusals=faults,identical_command_recoveries=faults,complete_build_and_reference_bound_before_after=True,
   all_original_sources_unchanged=True,original_baseline_false_allocator_flag_preserved=True,
   native_deep_growth_controls_passed=True,deep_internal_growth_qualified=a.mode=="replay")
 except BaseException as ex:
  result.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc())
  if current is not None and a.mode=="native":
   result["partial_resources"]=current.resource_rows;result["pending_resources"]=current.resource_pending
   try:
    code=current.failure()
    if code is None and current.pidfd is not None:
     signal.pidfd_send_signal(current.pidfd,signal.SIGKILL);until=time.monotonic()+5
     while current.session.poll()is None and time.monotonic()<until:time.sleep(.01)
    result["failed_child_exit_code"]=current.session.poll()
   except BaseException:result["cleanup_error"]=traceback.format_exc()
  raise
 finally:
  if fd is not None:
   if locked:fcntl.flock(fd,fcntl.LOCK_UN)
   os.close(fd)
  dump(out/(a.mode+".json"),result)
 print(json.dumps({k:result.get(k)for k in("status","scope","cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries")}),flush=True)
if __name__=="__main__":main()
