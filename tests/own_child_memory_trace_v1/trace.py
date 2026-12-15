"""Read-only memory-syscall tracing of one existing, directly owned HIA child.

Linux x86-64 only. No native source, register, argument or memory modification.
The one tracer thread owns all ptrace/waitpid calls until a confirmed detach.
"""
import ctypes,errno,hashlib,json,os,platform,signal,stat,struct,sys,threading,time,traceback
from pathlib import Path
SEIZE=0x4206
INTERRUPT=0x4207
GET_SYSCALL_INFO=0x420e
SYSCALL=24
DETACH=17
TRACESYSGOOD=1
EVENT_STOP=128
WALL=0x40000000
ARCH=0xc000003e
MEMORY={9:"mmap",11:"munmap",25:"mremap"}
MISSING=object()
class TraceError(RuntimeError):pass
def need(ok,label):
    if not ok:raise TraceError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def proc_identity(pid):
    raw=Path("/proc/%d/stat"%pid).read_bytes()
    end=raw.rfind(b")");need(end>0,"complete own-child stat")
    fields=raw[end+2:].split()
    return dict(pid=int(raw.split(b" ",1)[0]),ppid=int(fields[1]),start_ticks=int(fields[19]))
def file_identity(path):
    p=Path(path);a=p.stat();raw=p.read_bytes();b=p.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable entire own executable")
    return dict(bytes=len(raw),sha256=sha(raw))

class OwnChildMemoryTrace:
    def __init__(self,session,directory,*,expected_elf_sha256,stack_bytes=128,mapping_bytes=128,unmap_snapshot_limit=2097152,total_snapshot_limit=67108864,max_stops=65536):
        need(sys.platform=="linux"and platform.machine()=="x86_64"and sys.byteorder=="little","explicit Linux x86-64 scope")
        need("pid"in vars(session)and"input"in vars(session)and"exit_code"in vars(session),
             "pass the underlying original OwnerSession, not its EventSession wrapper")
        need(type(session.pid)is int and session.pid>1 and session.poll()is None,"existing live own child")
        self.s=session;self.pid=session.pid;self.identity=proc_identity(self.pid)
        need(self.identity["ppid"]==os.getpid(),"only this Python process's direct child")
        need({x.name for x in Path("/proc/%d/task"%self.pid).iterdir()}=={str(self.pid)},"single-threaded HIA child only")
        executable=Path("/proc/%d/exe"%self.pid).resolve(strict=True)
        need(executable==Path(session.executable).resolve(strict=True),"exact existing transport executable")
        self.executable=executable;self.elf=file_identity(executable)
        need(self.elf["sha256"]==expected_elf_sha256==session.binary_sha256,"caller and transport whole ELF identity")
        need(0<=stack_bytes<=512 and 0<=mapping_bytes<=512 and 1<=max_stops<=1000000,"bounded trace evidence")
        status=Path("/proc/%d/status"%self.pid).read_text()
        need(next(line for line in status.splitlines()if line.startswith("TracerPid:")).split()[1]=="0","no existing tracer")
        # This unrecorded observation is read-only and requires the original
        # transport's exact next-read position. Numerical Owner capture is untouched.
        self.initial_owner=session.owner(read_bytes=False)
        need(self.initial_owner["live"]==1,"original live canonical Owner at a request boundary")
        self.directory=Path(directory).absolute()
        need(not self.directory.exists(),"fresh trace evidence directory")
        if session.directory is not None:
            need(not self.directory.is_relative_to(Path(session.directory).resolve()),"trace outside unchanged transport directory")
        self.directory.mkdir(parents=True);(self.directory/"maps").mkdir();(self.directory/"memory").mkdir()
        self.log=(self.directory/"events.jsonl").open("x")
        self.log_lock=threading.Lock();self.sequence=0;self.stop_count=0
        self.stack_bytes=stack_bytes;self.mapping_bytes=mapping_bytes;self.max_stops=max_stops
        need(0<=unmap_snapshot_limit<=2097152 and 0<=total_snapshot_limit<=268435456,"bounded entire unmap evidence")
        self.unmap_snapshot_limit=unmap_snapshot_limit;self.total_snapshot_limit=total_snapshot_limit
        self.memory_bytes=0;self.unmap_snapshots=0;self.unmap_not_captured=0
        self.ready=threading.Event();self.stop_requested=threading.Event();self.done=threading.Event()
        self.error=None;self.cleanup_errors=[];self.attached=False;self.detached=False;self.stopped=False;self.last_status=None
        self.wait_owner=None;self.child_exit=None;self.pending=None;self.memory_entries=0;self.memory_exits=0
        self.enomem=0;self.first_inflight_exit=False;self.saved_poll_attr=vars(session).get("poll",MISSING)
        self.original_poll=session.poll;self.poll_restored=False
        self.libc=ctypes.CDLL(None,use_errno=True)
        self.libc.ptrace.argtypes=[ctypes.c_uint,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
        self.libc.ptrace.restype=ctypes.c_long
        self.thread=threading.Thread(target=self._run,name="own-hia-memory-trace",daemon=True)
        self.report=None
    def _ptrace(self,request,address=0,data=0):
        need(threading.get_native_id()==self.wait_owner,"one owner for every ptrace request")
        ctypes.set_errno(0)
        result=self.libc.ptrace(request,self.pid,ctypes.c_void_p(address),ctypes.c_void_p(data))
        if result==-1:raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()),"ptrace request %d own pid %d"%(request,self.pid))
        if request in(SYSCALL,DETACH):self.stopped=False
        return result
    def _log(self,kind,**fields):
        with self.log_lock:
            row=dict(sequence=self.sequence,kind=kind,monotonic_ns=time.monotonic_ns(),pid=self.pid,
                     start_ticks=self.identity["start_ticks"],transport_frames=self.s.frames,**fields)
            self.sequence+=1;self.log.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n");self.log.flush()
        return row["sequence"]
    def mark(self,label,request_sha256):
        need(self.ready.is_set()and not self.done.is_set()and self.error is None,"active complete tracer")
        need(isinstance(label,str)and len(label)<=128 and label.isascii(),"bounded trace marker")
        need(len(request_sha256)==64 and all(c in"0123456789abcdef"for c in request_sha256),"whole native request identity")
        return self._log("request-marker",label=label,request_sha256=request_sha256)
    def _maps(self):
        raw=Path("/proc/%d/maps"%self.pid).read_bytes();need(len(raw)<=1048576,"bounded complete maps")
        name=sha(raw)+".txt";p=self.directory/"maps"/name
        if not p.exists():p.write_bytes(raw)
        else:need(p.read_bytes()==raw,"whole maps content identity")
        rows=[]
        for line in raw.decode().splitlines():
            parts=line.split();a,b=(int(x,16)for x in parts[0].split("-"));rows.append((a,b,parts[1],line))
        return dict(path="maps/"+name,bytes=len(raw),sha256=sha(raw)),rows
    def _sample(self,address,limit,rows):
        hit=next((row for row in rows if row[0]<=address<row[1]),None)
        if not limit:return dict(address=address,bytes=0,disabled=True)
        if hit is None or"r"not in hit[2]:
            return dict(address=address,bytes=0,unreadable=True,map_line=None if hit is None else hit[3])
        amount=min(limit,hit[1]-address)
        fd=os.open("/proc/%d/mem"%self.pid,os.O_RDONLY)
        try:raw=os.pread(fd,amount,address)
        finally:os.close(fd)
        need(len(raw)==amount,"whole bounded own-child memory sample")
        return dict(address=address,bytes=len(raw),sha256=sha(raw),hex=raw.hex(),map_line=hit[3])
    def _unmap_snapshot(self,address,extent,rows):
        if not 0<extent<=self.unmap_snapshot_limit:
            self.unmap_not_captured+=1
            return dict(captured=False,address=address,extent=extent,reason="outside explicit whole-snapshot size bound")
        end=address+extent;cursor=address
        for low,high,permissions,line in rows:
            if low<=cursor<high and"r"in permissions:
                cursor=min(end,high)
                if cursor==end:break
        if cursor!=end:
            self.unmap_not_captured+=1
            return dict(captured=False,address=address,extent=extent,reason="argument is not fully readable")
        fd=os.open("/proc/%d/mem"%self.pid,os.O_RDONLY)
        try:raw=os.pread(fd,extent,address)
        finally:os.close(fd)
        need(len(raw)==extent,"complete before-munmap Owner/trial extent")
        digest=sha(raw);path=self.directory/"memory"/(digest+".bin")
        if not path.exists():
            need(self.memory_bytes+len(raw)<=self.total_snapshot_limit,"complete trace snapshot byte budget; never truncate")
            path.write_bytes(raw);self.memory_bytes+=len(raw)
        need(path.read_bytes()==raw,"whole before-munmap snapshot readback")
        self.unmap_snapshots+=1
        return dict(captured=True,address=address,extent=extent,bytes=len(raw),sha256=digest,
                    path="memory/"+path.name,read_before_kernel_munmap=True,whole_file_readback=True)
    def _info(self):
        buffer=ctypes.create_string_buffer(256)
        length=self._ptrace(GET_SYSCALL_INFO,ctypes.sizeof(buffer),ctypes.addressof(buffer))
        need(24<=length<=len(buffer),"entire kernel syscall-info extent")
        raw=buffer.raw[:length];op,reserved,flags,arch,rip,rsp=struct.unpack_from("<BBHIQQ",raw)
        need(reserved==0 and flags==0 and arch==ARCH,"fixed original x86-64 syscall ABI")
        row=dict(op=op,rip=rip,rsp=rsp,kernel_info_bytes=len(raw),kernel_info_hex=raw.hex())
        if op==1:
            need(length>=80,"complete syscall entry");nr,*args=struct.unpack_from("<7Q",raw,24)
            row.update(nr=nr,args=args)
        elif op==2:
            need(length>=33,"complete syscall exit");value,error=struct.unpack_from("<qB",raw,24)
            need(error in(0,1),"kernel error flag");row.update(return_value=value,is_error=bool(error))
        return row
    def _poll_proxy(self):
        # Ptrace-stop is never converted into a native exit status.
        if self.child_exit is not None:self.s.exit_code=self.child_exit
        if self.error is not None:raise TraceError("own-child trace failed: "+self.error["message"])
        return self.s.exit_code
    def _restore_poll(self):
        need(not self.attached,"never give waitpid back while still traced")
        if self.saved_poll_attr is MISSING:
            if"poll"in vars(self.s):delattr(self.s,"poll")
        else:self.s.poll=self.saved_poll_attr
        self.poll_restored=True

    def _wait(self,deadline=None):
        while True:
            pid,status=os.waitpid(self.pid,WALL|os.WNOHANG)
            if pid:
                need(pid==self.pid,"only exact owned child wait result")
                self.last_status=status;self.stopped=os.WIFSTOPPED(status)
                self._log("wait-status",raw_wait_status=status);return status
            if deadline is not None:need(time.monotonic()<deadline,"bounded own-child stop wait")
            time.sleep(.001)
    def _consume(self,info):
        if info["op"]==1:
            need(self.pending is None,"one syscall entry before its exit")
            self.pending=dict(info)
            if info["nr"]in MEMORY:
                self.memory_entries+=1;maps,rows=self._maps()
                info.update(memory_operation=MEMORY[info["nr"]],maps=maps,
                            stack=self._sample(info["rsp"],self.stack_bytes,rows))
                if info["nr"]in(11,25):
                    info["old_mapping_sample"]=self._sample(info["args"][0],self.mapping_bytes,rows)
                if info["nr"]==11:
                    info["entire_unmap_snapshot"]=self._unmap_snapshot(info["args"][0],info["args"][1],rows)
            self._log("syscall-entry",**info)
        elif info["op"]==2:
            entry=self.pending
            if entry is None:
                need(not self.first_inflight_exit and self.memory_entries==0 and self.stop_count==1,
                     "only initial already-blocked transport read may lack an entry")
                self.first_inflight_exit=True
                self._log("initial-inflight-read-exit",observed_initial_syscall=0,**info);return
            info.update(nr=entry["nr"],entry_rip=entry["rip"],entry_rsp=entry["rsp"],args=entry["args"])
            if entry["nr"]in MEMORY:
                self.memory_exits+=1;maps,rows=self._maps()
                info.update(memory_operation=MEMORY[entry["nr"]],maps=maps,
                            stack=self._sample(info["rsp"],self.stack_bytes,rows))
                info["kernel_ENOMEM"]=info["is_error"]and info["return_value"]==-errno.ENOMEM
                self.enomem+=int(info["kernel_ENOMEM"])
                if not info["is_error"]and entry["nr"]in(9,25):
                    size=entry["args"][1 if entry["nr"]==9 else 2]
                    info["new_mapping_requested_bytes"]=size
                    info["new_mapping_sample"]=self._sample(info["return_value"],min(size,self.mapping_bytes),rows)
            self._log("syscall-exit",**info);self.pending=None
        else:raise TraceError("unsupported kernel syscall-info op %r"%info["op"])
    def _record_exit(self,status):
        self.child_exit=os.waitstatus_to_exitcode(status);self.s.exit_code=self.child_exit;self.attached=False
        self._log("unexpected-child-exit",native_exit_code=self.child_exit,raw_wait_status=status)
    def _cleanup_detach(self):
        if not self.attached:return
        try:
            if not self.stopped:
                self._ptrace(INTERRUPT);status=self._wait(time.monotonic()+5)
            else:status=self.last_status
            if os.WIFEXITED(status)or os.WIFSIGNALED(status):
                self._record_exit(status);return
            need(os.WIFSTOPPED(status),"actual stop before cleanup detach")
            sig=os.WSTOPSIG(status);event=status>>16
            deliver=0 if sig==(signal.SIGTRAP|0x80)or event==EVENT_STOP else sig
            self._ptrace(DETACH,0,deliver);self.attached=False;self.detached=True
            self._log("cleanup-detach",delivered_signal=deliver)
        except BaseException as error:
            self.cleanup_errors.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))

    def _run(self):
        self.wait_owner=threading.get_native_id()
        try:
            self._ptrace(SEIZE,0,TRACESYSGOOD);self.attached=True
            self._ptrace(INTERRUPT);status=self._wait(time.monotonic()+5)
            need(os.WIFSTOPPED(status)and os.WSTOPSIG(status)==signal.SIGTRAP and status>>16==EVENT_STOP,
                 "actual seized initial request-boundary stop")
            self._log("attached",tracer_thread_id=self.wait_owner,initial_owner=self.initial_owner)
            self._ptrace(SYSCALL);self.ready.set();interrupt_sent=False
            while True:
                if self.stop_requested.is_set()and not interrupt_sent:
                    self._ptrace(INTERRUPT);interrupt_sent=True
                pid,status=os.waitpid(self.pid,WALL|os.WNOHANG)
                if not pid:time.sleep(.001);continue
                need(pid==self.pid,"one exact waitpid owner and child")
                self.last_status=status;self.stopped=os.WIFSTOPPED(status)
                self._log("wait-status",raw_wait_status=status)
                if os.WIFEXITED(status)or os.WIFSIGNALED(status):
                    self._record_exit(status);raise TraceError("child exited inside a request-boundary trace window")
                need(os.WIFSTOPPED(status),"actual ptrace stop")
                self.stop_count+=1;need(self.stop_count<=self.max_stops,"bounded complete stop population")
                sig,event=os.WSTOPSIG(status),status>>16
                if sig==(signal.SIGTRAP|0x80):
                    need(event==0,"ordinary syscall stop without an unparsed ptrace event")
                    self._consume(self._info())
                elif event==EVENT_STOP:
                    need(interrupt_sent and sig==signal.SIGTRAP,"only our explicit close-window interruption")
                else:
                    self._log("signal-delivery",signal=sig,event=event)
                    need(event==0,"no fork/clone/exec tracing or unrelated process event")
                    self._ptrace(SYSCALL,0,sig);continue
                if interrupt_sent:
                    need(self.pending is None or self.pending["nr"]==0,"no unfinished memory syscall at requested close")
                    self._ptrace(DETACH);self.attached=False;self.detached=True
                    self._log("detached",memory_entries=self.memory_entries,memory_exits=self.memory_exits);break
                self._ptrace(SYSCALL)
            need(self.memory_entries==self.memory_exits,"complete entry/exit pair for every memory syscall")
        except BaseException as error:
            self.error=dict(type=type(error).__name__,message=str(error),
                            errno=getattr(error,"errno",None),traceback=traceback.format_exc())
            self._log("trace-error",error=self.error)
        finally:
            self._cleanup_detach();self.ready.set();self.done.set()
    def _seal(self,body_error=None):
        if self.report is not None:return
        need(not self.thread.is_alive() and self.done.is_set(),"seal only after the sole waitpid owner has terminated")
        if not self.attached:self._restore_poll()
        self.log.flush();os.fsync(self.log.fileno());self.log.close()
        files={str(p.relative_to(self.directory)):file_identity(p)
               for p in sorted(self.directory.rglob("*"))if p.is_file()}
        good=(self.error is None and not self.cleanup_errors and self.detached and self.poll_restored
              and self.memory_entries==self.memory_exits and body_error is None)
        self.report=dict(schema="heptatorch.own-child.memory-syscall-trace.v1",
            status="PASS_TRACE_CAPTURE_ONLY"if good else"FAIL_TRACE_CAPTURE",
            identity=self.identity,executable=str(self.executable),elf=self.elf,
            waitpid_owner_thread=self.wait_owner,original_poll_restored=self.poll_restored,
            ptrace_detached=self.detached,ptrace_still_attached=self.attached,
            child_exit_inside_window=self.child_exit,recorded_events=self.sequence,
            syscall_stops=self.stop_count,memory_entries=self.memory_entries,memory_exits=self.memory_exits,
            kernel_ENOMEM=self.enomem,stack_sample_limit=self.stack_bytes,mapping_sample_limit=self.mapping_bytes,
            unmap_snapshot_limit=self.unmap_snapshot_limit,total_snapshot_limit=self.total_snapshot_limit,
            full_unmap_snapshots=self.unmap_snapshots,unmap_snapshots_not_captured=self.unmap_not_captured,
            unique_full_memory_bytes=self.memory_bytes,files=files,error=self.error,cleanup_errors=self.cleanup_errors,
            body_error=body_error,no_register_or_memory_writes=True,native_semantic_qualification=False,
            original_finish_EOF_and_owner_predicates_still_required=True,
            successful_clone_or_second_leaf_allocation_not_inferred=True)
        (self.directory/"report.json").write_text(json.dumps(self.report,indent=2,sort_keys=True)+"\n")
    def __enter__(self):
        self.s.poll=self._poll_proxy;self.thread.start()
        if not self.ready.wait(10):
            self.stop_requested.set();self.thread.join(10)
            if self.thread.is_alive():
                self._log("unsealed-startup-timeout",supervisor_cleanup_required=True)
                raise TraceError("tracer startup did not terminate; original poll stays guarded")
            self._seal("tracer-startup-deadline");raise TraceError("tracer startup deadline")
        if self.error is not None:
            self.thread.join(10);self._seal();raise TraceError(self.error["message"])
        return self
    def __exit__(self,kind,value,tb):
        boundary_error=None
        if value is None and self.error is None:
            try:
                observed=self.s.owner(read_bytes=False)
                need(observed["live"]==1 and self.s.input is not None,"same live child blocked at next original read")
                self._log("close-request-boundary",owner=observed)
            except BaseException as error:boundary_error=str(error)
        self.stop_requested.set();self.thread.join(10)
        if self.thread.is_alive():
            raise TraceError("tracer did not terminate; original poll remains guarded and supervisor cleanup is required")
        if self.child_exit is None:
            try:
                need(proc_identity(self.pid)==self.identity and file_identity(self.executable)==self.elf,"same original child/image after trace")
            except BaseException as error:
                boundary_error="final child/image identity: "+str(error)
        self._seal(str(value)if value is not None else boundary_error)
        if self.report["status"]!="PASS_TRACE_CAPTURE_ONLY":
            raise TraceError("incomplete own-child trace: "+str(self.report["error"]or boundary_error or value))
        return False
