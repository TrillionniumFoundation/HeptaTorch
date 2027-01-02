#!/usr/bin/env python3
"""Observe actual native pipe bytes without changing the original transport."""
import hashlib,json,os,select,time
from pathlib import Path
STREAM_CAP=24*1024*1024
EVENT_CAP=65536

def need(value,message):
    if not value:raise ValueError(message)

class OSProxy:
    def __init__(self,observer):self.observer=observer
    def __getattr__(self,name):return getattr(os,name)
    def read(self,fd,count):
        raw=os.read(fd,count);self.observer.record_read(fd,raw);return raw
    def write(self,fd,raw):
        count=os.write(fd,raw);self.observer.record_write(fd,raw[:count]);return count
    def close(self,fd):
        result=os.close(fd);self.observer.record_close(fd);return result
    def waitpid(self,pid,options):
        result=os.waitpid(pid,options);self.observer.record_wait(*result);return result

class PipeCapture:
    def __init__(self,session,directory,byte_cap=STREAM_CAP,event_cap=EVENT_CAP):
        need(0<byte_cap<=STREAM_CAP and 0<event_cap<=EVENT_CAP,"original bounded evidence limits")
        self.session=session;self.directory=Path(directory)
        self.directory.mkdir(parents=True,exist_ok=False)
        self.byte_cap=byte_cap;self.event_cap=event_cap;self.events=[];self.errors=[]
        self.waits=[];self.streams={};self.handles={};self.by_fd={};self.sealed=False
        for role,field in (("stdin","input"),("stdout","output"),("stderr","stderr")):
            fd=getattr(session,field);need(isinstance(fd,int)and fd>=3 and fd not in self.by_fd,"three distinct actual native pipe FDs")
            path=self.directory/(role+".bin");handle=path.open("xb",buffering=0)
            self.streams[role]={"path":str(path),"fd":fd,"field":field,"observed_bytes":0,"stored_bytes":0,"EOF":False,"closed":False,"sha256":None,"capture_complete":True}
            self.handles[role]=handle;self.by_fd[fd]=role
        self.proxy=OSProxy(self)
    def event(self,value):
        if len(self.events)>=self.event_cap:
            if "event-cap"not in self.errors:self.errors.append("event-cap")
            raise ValueError("bounded native I/O observation event cap")
        self.events.append(value)
    def append(self,role,raw):
        row=self.streams[role];row["observed_bytes"]+=len(raw)
        if self.sealed or row["stored_bytes"]+len(raw)>self.byte_cap:
            row["capture_complete"]=False;self.errors.append("stream-cap-or-sealed:"+role)
            raise ValueError("complete stored native stream cap")
        try:
            count=self.handles[role].write(raw)
            need(count==len(raw),"complete captured actual pipe bytes")
            row["stored_bytes"]+=count
        except BaseException:
            row["capture_complete"]=False;self.errors.append("stream-write:"+role);raise
    def record_read(self,fd,raw):
        role=self.by_fd.get(fd)
        if role not in("stdout","stderr"):return
        row=self.streams[role];need(not row["closed"],"read only registered open native FD")
        self.append(role,raw)
        if raw==b"":row["EOF"]=True
        self.event({"operation":"read","role":role,"bytes":len(raw),"EOF":raw==b""})
    def record_write(self,fd,raw):
        if self.by_fd.get(fd)!="stdin":return
        need(not self.streams["stdin"]["closed"],"write only registered open native input")
        self.append("stdin",raw);self.event({"operation":"write","role":"stdin","bytes":len(raw)})
    def record_close(self,fd):
        role=self.by_fd.get(fd)
        if role is None:return
        row=self.streams[role];row["closed"]=True
        self.event({"operation":"close","role":role,"EOF_already_observed":row["EOF"]})
        del self.by_fd[fd]
    def record_wait(self,pid,status):
        if pid!=self.session.pid:return
        row={"pid":pid,"wait_status":status,"exit_code":os.waitstatus_to_exitcode(status)}
        need(not self.waits,"one actual nonzero wait result for native PID")
        self.waits.append(row);self.event({"operation":"waitpid",**row})
    def close_input(self):
        row=self.streams["stdin"]
        if not row["closed"]:
            self.proxy.close(row["fd"])
            if self.session.input==row["fd"]:self.session.input=None
    def drain(self,until):
        need(isinstance(until,(int,float)),"one absolute cleanup deadline")
        for role in("stdout","stderr"):
            row=self.streams[role]
            if not row["closed"]:os.set_blocking(row["fd"],False)
        while True:
            active=[x["fd"]for k,x in self.streams.items()if k in("stdout","stderr")and not x["closed"]and not x["EOF"]]
            if not active:break
            remaining=until-time.monotonic()
            if remaining<=0:
                self.errors.append("cleanup-deadline-before-dual-EOF");break
            ready,_,_=select.select(active,[],[],min(.02,remaining))
            for fd in ready:
                try:self.proxy.read(fd,65536)
                except(BlockingIOError,InterruptedError):pass
        for role in("stdout","stderr"):
            row=self.streams[role]
            if not row["closed"]:
                self.proxy.close(row["fd"])
                if getattr(self.session,row["field"])==row["fd"]:setattr(self.session,row["field"],None)
        return all(self.streams[k]["EOF"]for k in("stdout","stderr"))
    def seal(self):
        if not self.sealed:
            for role,handle in self.handles.items():
                handle.flush();os.fsync(handle.fileno());handle.close()
                raw=Path(self.streams[role]["path"]).read_bytes()
                row=self.streams[role];need(len(raw)==row["stored_bytes"],"complete raw stream physical EOF")
                row["sha256"]=hashlib.sha256(raw).hexdigest()
            self.sealed=True
        return {"schema":"heptatorch.native22.actual-pipe-capture.v1","pid":self.session.pid,
            "streams":self.streams,"waits":self.waits,"events":self.events,"errors":self.errors,
            "all_observed_bytes_stored":not self.errors and all(x["capture_complete"]and x["stored_bytes"]==x["observed_bytes"]for x in self.streams.values()),
            "stdout_EOF":self.streams["stdout"]["EOF"],"stderr_EOF":self.streams["stderr"]["EOF"],
            "native_executed_by_helper":False}
    def verify_normal_finish(self,transport,requests,responses,image_sha256,frames):
        row=self.seal()
        need(row["all_observed_bytes_stored"]and row["stdout_EOF"]and row["stderr_EOF"],"actual complete captured raw streams and dual EOF")
        need(len(self.waits)==1 and self.waits[0]["exit_code"]==0 and self.session.exit_code==0,"one real zero-exit wait result")
        need(all(x["closed"]for x in self.streams.values())and self.session.input is None and self.session.output is None and self.session.stderr is None,"all actual native pipe FDs closed after original finish")
        need(transport["pid"]==self.session.pid and transport["executable_sha256"]==image_sha256 and transport["exit_code"]==0 and transport["frames"]==frames==self.session.frames,"original terminal exact process image and frame roles")
        need(transport["responses_before_stdin_eof"]is True and len(transport["rows"])==frames,"whole original terminal frame population")
        for i,item in enumerate(transport["rows"]):
            need(item["frame"]==i+1 and item["pid"]==self.session.pid and item["stdin_open"]is True and 32<=item["response_bytes"]<=1048576,"whole original terminal frame detail")
        need(Path(self.streams["stdin"]["path"]).read_bytes()==Path(requests).read_bytes(),"all actual written stdin equals original complete request frames")
        need(Path(self.streams["stdout"]["path"]).read_bytes()==Path(responses).read_bytes(),"all actual read stdout equals original complete response frames")
        need(self.streams["stderr"]["stored_bytes"]==0,"whole actual stderr empty")
        return row
