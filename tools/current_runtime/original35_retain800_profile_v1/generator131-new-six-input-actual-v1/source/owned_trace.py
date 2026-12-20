"""Observe only a newly spawned, fixed HeptaTorch child; no attach or code writes."""
import ctypes as C,gzip,hashlib,json,os,pathlib,signal,struct,subprocess,time
MASK=(1<<64)-1
NATIVE=pathlib.Path('/var/tmp/HeptaTorch-generator131-new-six-input-cold-build-v1/actual/native/heptatorch')
NATIVE_PIN=dict(bytes=13352960,sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057')
REG_NAMES='r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs'.split()
class Registers(C.Structure):_fields_=[(x,C.c_uint64) for x in REG_NAMES]
class FPRegisters(C.Structure):
 _fields_=[(x,C.c_uint16) for x in ('cwd','swd','ftw','fop')]+[(x,C.c_uint64) for x in ('rip','rdp')]+[(x,C.c_uint32) for x in ('mxcsr','mxcr_mask')]+[('st_space',C.c_uint32*32),('xmm_space',C.c_uint32*64),('padding',C.c_uint32*24)]
class User(C.Structure):
 _fields_=[('regs',Registers),('u_fpvalid',C.c_int),('i387',FPRegisters)]+[(x,C.c_uint64) for x in ('u_tsize','u_dsize','u_ssize','start_code','start_stack')]+[('signal',C.c_int64),('reserved',C.c_int),('u_ar0',C.c_void_p),('u_fpstate',C.c_void_p),('magic',C.c_uint64),('u_comm',C.c_char*32),('u_debugreg',C.c_uint64*8)]
DR_OFFSET=User.u_debugreg.offset
LIBC=C.CDLL(None,use_errno=True);LIBC.ptrace.restype=C.c_long;LIBC.ptrace.argtypes=[C.c_ulong,C.c_ulong,C.c_void_p,C.c_void_p]
def need(ok,why):
 if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def call_ptrace(request,pid,addr=0,data=0):
 C.set_errno(0);value=LIBC.ptrace(request,pid,C.c_void_p(addr),C.c_void_p(data));error=C.get_errno()
 if value==-1 and error:raise OSError(error,os.strerror(error))
 return value
def child_trace_self():
 if call_ptrace(0,0)!=0:os._exit(125)
def register_dict(r):return {x:int(getattr(r,x)) for x in REG_NAMES}
class OwnedSession:
 def __init__(self,case,requests,out,binding):
  need(NATIVE.resolve(strict=True)==NATIVE and ident(NATIVE.read_bytes())==NATIVE_PIN,'fixed newly built native only')
  need(C.sizeof(Registers)==216 and C.sizeof(FPRegisters)==512 and C.sizeof(User)==912 and DR_OFFSET==848,'complete admitted x86-64 user ABI')
  self.out=pathlib.Path(out);self.out.mkdir(parents=True,exist_ok=False);self.case=case;self.requests=requests;self.binding=binding
  self.events=[];self.syscalls=[];self.frames=[];self.stdout=bytearray();self.stderr=bytearray();self.eof={'stdout':False,'stderr':False};self.current=None;self.pending=None;self.sent=0;self.control=None;self.mem=None;self.child=None;self.deadline=time.monotonic()+120
  self.report=dict(case=case,native=NATIVE_PIN,events=self.events,syscalls=self.syscalls,frames=self.frames,ordinary_registers_written=False,application_code_or_data_written=False,external_process_attached=False,error=None,status='STARTED')
 def request(self,op,addr=0,data=0):
  need(self.child is not None and op in (3,6,12,24,0x4200,0x4202,0x420e),'only fixed own-child observer operations')
  if op==6:need(addr in [DR_OFFSET+8*i for i in (0,1,2,6,7)],'only own-child debug registers may be configured')
  return call_ptrace(op,self.child.pid,addr,data)
 def regs(self):
  r=Registers();need(self.request(12,0,C.addressof(r))==0,'complete GETREGS');return r
 def memory(self,address,size):
  need(self.mem is not None and type(address) is int and type(size) is int and 0<=size<=16<<20 and 0<=address<=MASK-size,'bounded own-child memory observation')
  raw=os.pread(self.mem,size,address) if size else b'';need(len(raw)==size,'complete own-child read');return raw
 def save(self,name,raw,compressed=False):
  p=self.out/name;p.parent.mkdir(parents=True,exist_ok=True);encoded=gzip.compress(raw,mtime=0) if compressed else raw;p.write_bytes(encoded)
  return dict(path=str(p.relative_to(self.out)),encoded=ident(encoded),raw=ident(raw),compression='gzip' if compressed else None)
 def drain(self):
  for name in ('stdout','stderr'):
   stream=getattr(self.child,name)
   if self.eof[name]:continue
   target=getattr(self,name)
   while True:
    try:raw=os.read(stream.fileno(),65536)
    except BlockingIOError:break
    if not raw:self.eof[name]=True;break
    target+=raw;need(len(target)<=16<<20,'bounded complete process output')
 def wait(self):
  while True:
   self.drain();pid,status=os.waitpid(self.child.pid,os.WNOHANG)
   if pid:return status
   need(time.monotonic()<self.deadline,'owned observer deadline');time.sleep(0.005)
 def snapshot(self,label):
  raw=self.memory(self.control,264);pointer,length=struct.unpack_from('<2Q',raw,32);need(length<=16<<20 and (length==0 or pointer!=0),'bounded Owner descriptor');owner=self.memory(pointer,length)
  return dict(control_address=self.control,owner_pointer=pointer,owner_length=length,control=self.save(label+'.control.bin',raw),owner=self.save(label+'.owner.bin.gz',owner,True))
 def finish_frame(self):
  if self.current is None:return
  f=self.current;response=bytes(self.stdout[f.pop('_stdout_start'):]);need(response[:8]==b'HTOWNS01' and len(response)>=16,'complete native response prefix');length=struct.unpack_from('<Q',response,8)[0];need(32<=length<=1<<20 and len(response)==16+length,'entire exact response frame')
  f['response']=self.save('frame-%05d/response.bin'%f['index'],response);f['after']=self.snapshot('frame-%05d/after'%f['index']);f['event_end']=len(self.events);f['syscall_end']=len(self.syscalls);f['status']='COMPLETE';self.current=None
 def header_read(self,r):
  if self.control is None:self.control=int(r.rsi)
  need(int(r.rsi)==self.control and int(r.r12)==self.control,'same fixed wrapper control buffer');self.finish_frame()
  if self.sent==len(self.requests):
   need(self.child.stdin is not None,'one final stdin EOF');self.child.stdin.close();self.child.stdin=None;return
  framed=self.requests[self.sent];need(framed[:8]==b'HTOWNR01' and struct.unpack_from('<Q',framed,8)[0]==len(framed)-16,'entire pinned request frame')
  i=self.sent;f=dict(index=i,status='STARTED',request=self.save('frame-%05d/request.bin'%i,framed),before=self.snapshot('frame-%05d/before'%i),event_start=len(self.events),syscall_start=len(self.syscalls),_stdout_start=len(self.stdout))
  self.frames.append(f);self.current=f;need(os.write(self.child.stdin.fileno(),framed)==len(framed),'complete one original request write');self.sent+=1
 def syscall(self,r):
  buf=C.create_string_buffer(128);count=self.request(0x420e,len(buf),C.addressof(buf));need(24<=count<=len(buf),'complete GET_SYSCALL_INFO buffer');raw=buf.raw[:count];op=raw[0];arch=struct.unpack_from('<I',raw,4)[0];ip,sp=struct.unpack_from('<2Q',raw,8);need(arch==0xc000003e and ip==r.rip and sp==r.rsp,'independent syscall ABI and registers agree')
  if op==1:
   need(count>=80 and self.pending is None,'paired syscall entry');number=struct.unpack_from('<Q',raw,24)[0];args=list(struct.unpack_from('<6Q',raw,32));need(number==r.orig_rax,'observed syscall identity')
   row=dict(index=len(self.syscalls),number=number,args=args,instruction_pointer=ip,stack_pointer=sp,entry_info_hex=raw.hex(),frame=self.current['index'] if self.current else None)
   if number==0 and args[0]==0 and args[2]==16:self.header_read(r);row['header_boundary']=True;row['frame']=self.current['index'] if self.current else None
   if number==9 and ip==self.binding['allocator_syscall_next']:
    row['owners_allocator_caller_return']=struct.unpack('<Q',self.memory(sp,8))[0]
   self.syscalls.append(row);self.pending=row
  elif op==2:
   need(count>=33 and self.pending is not None,'paired syscall exit');value,error=struct.unpack_from('<qB',raw,24);need(error in (0,1) and (value&MASK)==r.rax,'complete syscall return agrees with GETREGS');self.pending.update(exit_info_hex=raw.hex(),result=value,is_error=bool(error));self.pending=None
  else:raise ValueError('unadmitted syscall stop kind')
 def breakpoint(self,r):
  dr6=self.request(3,DR_OFFSET+48,0)&MASK;bits=dr6&15;need(bits in (1,2,4),'one known hardware execution breakpoint');index={1:0,2:1,4:2}[bits];point=self.binding['breakpoints'][index];need(r.rip==point['address'] and r.eflags&(1<<16),'kernel-set resume flag at exact hardware breakpoint')
  info=C.create_string_buffer(128);need(self.request(0x4202,0,C.addressof(info))==0,'whole hardware stop siginfo');signo,errno,code=struct.unpack_from('<iii',info.raw);need(signo==signal.SIGTRAP and code==4,'actual hardware breakpoint signal')
  need(self.current is not None,'Core/owner breakpoint belongs to one request')
  event=dict(index=len(self.events),frame=self.current['index'],kind=point['kind'],address=point['address'],debug_status=dr6,siginfo_hex=info.raw.hex(),registers=register_dict(r))
  if index:
   rbp=int(r.rbp);offsets=point['slots'];values={name:struct.unpack('<Q',self.memory(rbp+off,8))[0] for name,off in offsets.items()};need(values['ok'] in (0,1) and values['amount']>0,'actual source allocation Boolean and positive size')
   matches=[x for x in self.syscalls[self.current['syscall_start']:] if x.get('owners_allocator_caller_return')==point['caller_return'] and 'result' in x];need(matches,'independent actual mmap for this source allocation');kernel=matches[-1]
   need(kernel['args']==[0,values['amount']+16,3,0x22,MASK,0] and kernel['is_error']==(values['ok']==0),'kernel allocation arguments and Boolean agree')
   need(values['pointer']==(0 if kernel['is_error'] else kernel['result']+16) and values['length']==(0 if kernel['is_error'] else values['amount']),'kernel mapping and source buffer result agree')
   event.update(source_function=point['source_function'],source_line=point['source_line'],allocation=values,syscall_index=kernel['index'])
  else:
   args=self.memory(int(r.rdi),64);lanes=list(struct.unpack('<8Q',args));buffers=[]
   for i,name in enumerate(('request','output','trial','scratch')):
    pointer,length=lanes[2*i:2*i+2];need(length<=16<<20,'bounded complete Core argument buffer')
    if name=='output':buffers.append(dict(name=name,pointer=pointer,length=length));continue
    buffers.append(dict(name=name,pointer=pointer,length=length,complete=self.save('frame-%05d/core-%03d-%s.bin.gz'%(self.current['index'],len(self.events),name),self.memory(pointer,length),True)))
   need(buffers[0]['complete']['raw']==ident(self.requests[self.current['index']][16:]) and buffers[1]['length']==1048576 and buffers[3]['length']==5056,'actual exact Core request and source-derived capacity')
   event.update(argument_descriptor_hex=args.hex(),arguments=buffers)
  self.events.append(event);need(len(self.events)<256,'bounded complete breakpoint population');self.request(6,DR_OFFSET+48,0)
 def run(self):
  exited=False
  try:
   self.child=subprocess.Popen([str(NATIVE)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':''},preexec_fn=child_trace_self)
   self.report['pid']=self.child.pid;self.report['argv']=[str(NATIVE)]
   for name in ('stdout','stderr'):os.set_blocking(getattr(self.child,name).fileno(),False)
   status=self.wait();need(os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGTRAP,'own child stopped after fixed exec')
   proc=pathlib.Path('/proc')/str(self.child.pid);need(os.readlink(proc/'exe')==str(NATIVE),'actual fixed process executable');need([p.name for p in (proc/'task').iterdir()]==[str(self.child.pid)],'one owned native thread')
   self.report['process_stat']=self.save('process-stat.txt',(proc/'stat').read_bytes());self.report['process_maps']=self.save('process-maps.txt',(proc/'maps').read_bytes());self.report['process_cmdline']=self.save('process-cmdline.bin',(proc/'cmdline').read_bytes())
   self.mem=os.open(proc/'mem',os.O_RDONLY);self.request(0x4200,0,1|(1<<20))
   r=self.regs()
   for i,name in enumerate(REG_NAMES):need((self.request(3,i*8,0)&MASK)==getattr(r,name),'all admitted USER register offsets agree with GETREGS')
   for i,point in enumerate(self.binding['breakpoints']):
    need(self.memory(point['address'],len(bytes.fromhex(point['prefix_hex'])))==bytes.fromhex(point['prefix_hex']),'actual mapped instruction bytes')
    self.request(6,DR_OFFSET+8*i,point['address']);need((self.request(3,DR_OFFSET+8*i,0)&MASK)==point['address'],'actual debug address')
   self.request(6,DR_OFFSET+48,0);self.request(6,DR_OFFSET+56,0x15);need((self.request(3,DR_OFFSET+56,0)&MASK)&0xffff==0x15,'three execution-only debug points')
   while True:
    need(time.monotonic()<self.deadline,'complete owned session deadline');self.request(24);status=self.wait()
    if os.WIFEXITED(status):
     code=os.WEXITSTATUS(status);self.child.returncode=code;self.report['exit_code']=code;exited=True;break
    if os.WIFSIGNALED(status):
     code=-os.WTERMSIG(status);self.child.returncode=code;self.report['exit_code']=code;exited=True;raise ValueError('owned native terminated by signal')
    need(os.WIFSTOPPED(status),'recognized native stop');sig=os.WSTOPSIG(status);r=self.regs()
    if sig==signal.SIGTRAP|0x80:self.syscall(r)
    elif sig==signal.SIGTRAP:self.breakpoint(r)
    else:raise ValueError('unexpected actual native stop signal '+str(sig))
   self.drain();need(self.sent==len(self.requests)==len(self.frames) and self.current is None and all(f['status']=='COMPLETE' for f in self.frames),'all original prefix frames completed')
   need(self.report['exit_code']==0 and self.eof==dict(stdout=True,stderr=True) and not self.stderr,'actual clean process EOF and exit')
   need(ident(NATIVE.read_bytes())==NATIVE_PIN,'whole executable unchanged after execution');self.report['status']='PASS_NEW_OWNED_NATIVE_TRACE_COMPLETE'
  except BaseException as error:
   import traceback
   self.report['status']='FAIL_NEW_OWNED_NATIVE_TRACE';self.report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  finally:
   if self.child is not None and not exited:
    try:self.child.kill();_,status=os.waitpid(self.child.pid,0);self.child.returncode=-signal.SIGKILL;self.report['cleanup_wait_status']=status
    except ProcessLookupError:pass
    self.drain()
   if self.mem is not None:os.close(self.mem)
   if self.child is not None:
    for name in ('stdin','stdout','stderr'):
     stream=getattr(self.child,name)
     if stream is not None:stream.close()
   self.report['stdout']=self.save('stdout.bin',bytes(self.stdout));self.report['stderr']=self.save('stderr.bin',bytes(self.stderr));self.report['EOF']=self.eof
   (self.out/'report.json').write_text(json.dumps(self.report,sort_keys=True,indent=2)+'\n')
  return self.report
