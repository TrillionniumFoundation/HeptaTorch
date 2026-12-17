"""Capture real original native11 kernel observations and reference subprocesses."""
import builtins
import contextlib
import io
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import types

class SystemCapture:
    def __init__(self,S,directory):
        self.S=S;self.directory=Path(directory);self.directory.mkdir(parents=True)
        self.events=[];self.children=[];self.opened=0
    def event(self,kind,*,raw=None,**details):
        row=dict(index=len(self.events),kind=kind,**details)
        if raw is not None:
            path=self.directory/("event-%06d.bin"%len(self.events))
            with path.open("xb") as stream:stream.write(raw)
            row["payload"]=dict(path=path.name,**self.S.pin(raw))
        self.events.append(row)
        self.S.save(self.directory/("event-%06d.json"%row["index"]),row)
        return row
    def pid(self,value):
        value=int(value);matches=[r for r in self.children if r["pid"]==value]
        self.S.need(len(matches)==1,"only an actual captured original native PID")
        return value
    def session(self,base):
        capture=self
        class Captured(base):
            def __init__(self,executable,preexec_fn=None):
                super().__init__(executable,preexec_fn=preexec_fn)
                pid=self.process.pid
                start=Path("/proc")/str(pid)
                fields=(start/"stat").read_text().rsplit(")",1)[1].split()
                actual=self.audit_child
                capture.S.need(pid==actual["pid"] and capture.S.sha((start/"exe").read_bytes())==capture.S.IMAGE,
                               "original captured native process before observation")
                capture.children.append(dict(index=len(capture.children),pid=pid,start_ticks=int(fields[19]),
                                             native_sha256=capture.S.IMAGE,real_entropy_denial=preexec_fn is not None))
                capture.event("session",child_index=len(capture.children)-1,pid=pid,start_ticks=int(fields[19]),
                              native_sha256=capture.S.IMAGE,real_entropy_denial=preexec_fn is not None)
        return Captured
    def path(self,*args):
        path=Path(*args);match=re.fullmatch(r"/proc/([0-9]+)/(maps|statm)",str(path))
        if match is None:return path
        pid=self.pid(match[1]);capture=self
        class ReadPath:
            def read_text(self,*args,**kwargs):
                capture.S.need(not args and not kwargs,"original complete proc text read")
                raw=path.read_bytes();text=raw.decode()
                capture.event("proc_text",pid=pid,leaf=match[2],raw=raw)
                return text
        return ReadPath()
    def open(self,path,mode="r",*args,**kwargs):
        match=re.fullmatch(r"/proc/([0-9]+)/mem",str(path))
        if match is None:return builtins.open(path,mode,*args,**kwargs)
        pid=self.pid(match[1]);self.S.need(mode=="rb" and not args and kwargs=={"buffering":0},"original read-only native memory observation")
        original=builtins.open(path,mode,**kwargs);capture=self
        stream_id=self.opened;self.opened+=1
        self.event("mem_open",pid=pid,stream=stream_id)
        class Memory:
            def __enter__(self):return self
            def seek(self,offset):
                result=original.seek(offset)
                capture.event("mem_seek",pid=pid,stream=stream_id,offset=offset,result=result)
                return result
            def read(self,size):
                capture.S.need(type(size) is int and 0<=size<=16<<20,"bounded original owner observation")
                offset=original.tell();raw=original.read(size)
                capture.event("mem_read",pid=pid,stream=stream_id,offset=offset,requested=size,raw=raw)
                return raw
            def __exit__(self,kind,value,tb):
                original.close();capture.event("mem_close",pid=pid,stream=stream_id,normal=kind is None)
        return Memory()
    def sysconf(self,name):
        self.S.need(name=="SC_PAGE_SIZE","original observed page size")
        result=os.sysconf(name);self.event("sysconf",name=name,result=result);return result
    def prlimit(self,pid,kind,*limits):
        pid=self.pid(pid)
        self.S.need(kind==resource.RLIMIT_AS and len(limits)<=1,"original exact native address-space quota")
        result=resource.prlimit(pid,kind,*limits)
        self.event("prlimit",pid=pid,resource=kind,limits=list(limits),result=list(result))
        return result
    def install(self,program):
        program.Session=self.session(program.Session)
        program.Path=self.path;program.open=self.open
        capture=self
        class OS:
            def __getattr__(self,name):return getattr(os,name)
            sysconf=staticmethod(capture.sysconf)
        class Resource:
            def __getattr__(self,name):return getattr(resource,name)
            prlimit=staticmethod(capture.prlimit)
        program.os=OS();program.resource=Resource()
    def finish(self):
        result=dict(schema="heptatorch.generator131.actual-native11-system-observations.v1",
           children=self.children,events=self.events,system_operations_forwarded_unchanged=True,
           original_qualifier_source_modified=False,reference_values_supplied_by_recorder=False)
        self.S.save(self.directory/"report.json",result)
        return result

class ReferenceProcesses:
    def __init__(self,S,supervisor,directory):
        self.S=S;self.supervisor=supervisor;self.directory=Path(directory)
        self.directory.mkdir(parents=True);self.rows=[]
    def __getattr__(self,name):return getattr(subprocess,name)
    def run(self,argv,**kwargs):
        self.S.need(type(argv) is list and argv and kwargs.get("capture_output") is True
          and set(kwargs)<= {"capture_output","check"} and kwargs.get("check",True) is True,
          "unchanged original reference command options")
        path=self.directory/("process-%04d"%len(self.rows));path.mkdir()
        command=[str(v) for v in argv]
        self.S.save(path/"request.json",dict(argv=command,cwd=str(Path.cwd()),timeout_seconds=300,
                                          original_options=kwargs))
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            receipt=self.supervisor.execute(command,path,300,cwd=Path.cwd(),mirror_stderr=False)
        out=(path/"runner.stdout").read_bytes();err=(path/"runner.stderr").read_bytes()
        self.S.need(receipt["argv"]==command and receipt["stdout_EOF"] and receipt["stderr_EOF"]
          and receipt["stdout_sha256"]==self.S.sha(out) and receipt["stderr_sha256"]==self.S.sha(err),
          "complete real reference execution")
        self.rows.append(dict(index=len(self.rows),directory=str(path),receipt=receipt))
        result=subprocess.CompletedProcess(argv,receipt["exit_code"],out,err)
        if kwargs.get("check"):result.check_returncode()
        return result
    def finish(self,original_rows):
        self.S.need(len(original_rows)==len(self.rows)>0,"all actual original reference calls")
        for old,new in zip(original_rows,self.rows):
            r=new["receipt"]
            self.S.need(old["argv"]==r["argv"] and old["exit_code"]==r["exit_code"]
              and all(old[k]==r[k] for k in ("stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256","stdout_EOF","stderr_EOF"))
              and r["exit_code"]==0 and r["pid"]>0 and not r["forced_cleanup"]
              and not r["cleanup_errors"] and not r["terminated_process_groups"]
              and not r["running_descendants_after_cleanup"],"original reference rows join actual PID and whole terminal")
        result=dict(schema="heptatorch.generator131.actual-reference-process-authorities.v1",processes=self.rows)
        self.S.save(self.directory/"report.json",result);return result

