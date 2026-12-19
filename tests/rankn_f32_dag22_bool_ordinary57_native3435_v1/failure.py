"""Failure-only raw-pipe custody; never change the original successful transport or reported failure."""
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import stat
import time


def fact(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def write(path, raw):
    with path.open("xb") as stream:
        if stream.write(raw)!=len(raw):
            raise IOError("incomplete failure evidence write")
    if path.read_bytes()!=raw:
        raise IOError("failure evidence readback differs")
    return fact(raw)


def row(pid):
    fields=(Path("/proc")/str(pid)/"stat").read_text().rsplit(")",1)[1].split()
    return dict(state=fields[0],ppid=int(fields[1]),start_ticks=int(fields[19]))



def locate_session(run, error, session_type):
    """Locate only this failed original constructor's actual object; never construct a replacement."""
    session=getattr(run,"session",None)
    if session is not None:
        if type(session) is not session_type:
            raise AssertionError("failure session is not the unchanged original exact class")
        return session
    constructors={value.__code__ for cls in session_type.__mro__
                  for value in [cls.__dict__.get("__init__")] if hasattr(value,"__code__")}
    found={}
    traceback=error.__traceback__
    while traceback is not None:
        frame=traceback.tb_frame
        candidate=frame.f_locals.get("self")
        if frame.f_code in constructors and type(candidate) is session_type:
            found[id(candidate)]=candidate
        traceback=traceback.tb_next
    if len(found)>1:
        raise AssertionError("more than one original partial session in one constructor failure")
    return next(iter(found.values())) if found else None


def launch_facts(session):
    if session is None:
        return dict(child_created=None,complete_native_response_observed=None,
                    complete_transport_responses_recorded=None,native_executed=None)
    pid=getattr(session,"pid",None)
    frames=getattr(session,"frames",None)
    if type(frames) is not int or frames<0:
        frames=None
    created=type(pid) is int and pid>0 and pid!=os.getpid()
    observed=True if frames is not None and frames>0 else None
    return dict(child_created=created,complete_native_response_observed=observed,
                complete_transport_responses_recorded=frames,
                native_executed=True if observed else (None if created else False))


def capture(run, error, directory):
    """Best-effort bounded capture after an already-recorded original failure; return completeness, never PASS."""
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=False)
    session=run.session
    report=dict(schema="heptatorch.current-f32-small-reduce.failure-custody.v1",
        original_exception_type=type(error).__name__,original_exception_message=str(error),
        original_observed_exit_code=getattr(session,"exit_code",None),pid=getattr(session,"pid",None),
        actual_launch_facts=launch_facts(session),
        success_path_changed=False,original_failure_reclassified=False,
        cleanup_is_separate_from_original_result=True,
        maximum_pipe_drain_deadline_seconds_after_start=5,complete=False,
        original_frames_recorded=getattr(session,"frames",None),consumed_fragments=[],remaining_streams={},
        cleanup_attempted=False,cleanup_errors=[],traceback_interfaces=[])
    started=time.monotonic()
    finish_code=session.finish.__func__.__code__
    methods={}
    for cls in type(session).__mro__:
        for name in ("send","receive","read_exact"):
            value=cls.__dict__.get(name)
            if hasattr(value,"__code__"):
                methods[value.__code__]=name
    traceback=error.__traceback__
    observed_finish={}
    index=0
    while traceback is not None:
        frame=traceback.tb_frame
        code=frame.f_code
        local=frame.f_locals
        name="finish" if code is finish_code else methods.get(code)
        if name:
            item=dict(method=name,filename=code.co_filename,line=traceback.tb_lineno,
                complete_CodeType_bytecode=fact(code.co_code),saved_fields={})
            fields={}
            if name=="finish":
                for key in ("error","extra"):
                    if type(local.get(key)) is bytes:
                        fields[key]=local[key]
                        observed_finish[key]=local[key]
            elif name=="send" and type(local.get("raw")) is bytes:
                fields["whole_attempted_input"]=local["raw"]
                written=local.get("at")
                if type(written) is int and 0<=written<=len(local["raw"]):
                    fields["actual_written_prefix"]=local["raw"][:written]
                    item["actual_successful_write_bytes"]=written
            elif name=="receive":
                for key in ("head","body"):
                    if type(local.get(key)) is bytes:
                        fields[key]=local[key]
            elif name=="read_exact" and isinstance(local.get("result"),(bytes,bytearray)):
                fields["actual_read_prefix"]=bytes(local["result"])
                if type(local.get("fd")) is int:
                    item["original_fd"]=local["fd"]
                for key in ("n","count"):
                    if type(local.get(key)) is int:
                        item["requested_bytes"]=local[key]
            for key,raw in fields.items():
                filename="consumed-%02d-%s.bin"%(index,key)
                item["saved_fields"][key]=dict(path=filename,identity=write(directory/filename,raw))
                report["consumed_fragments"].append(dict(role=name+"."+key,path=filename,identity=fact(raw)))
            report["traceback_interfaces"].append(item)
            index+=1
        traceback=traceback.tb_next
    try:
        if getattr(session,"input",None) is not None:
            session.close_input()
    except BaseException as cleanup_error:
        report["cleanup_errors"].append(dict(operation="close-original-input",error=repr(cleanup_error)))
    try:
        if type(getattr(session,"pid",None)) is int and session.pid>0 and session.pid!=os.getpid() and session.poll() is None:
            first=row(session.pid)
            if session.pid==os.getpid() or first["ppid"]!=os.getpid():
                raise RuntimeError("cleanup must bind only this exact freshly forked direct child")
            descriptor=os.pidfd_open(session.pid)
            try:
                second=row(session.pid)
                if second["start_ticks"]!=first["start_ticks"] or second["ppid"]!=os.getpid():
                    raise RuntimeError("direct child incarnation changed before pidfd cleanup")
                report["cleanup_attempted"]=True
                report["cleanup_identity"]=first
                signal.pidfd_send_signal(descriptor,signal.SIGKILL)
            finally:
                os.close(descriptor)
    except (FileNotFoundError,ProcessLookupError):
        pass
    except BaseException as cleanup_error:
        report["cleanup_errors"].append(dict(operation="exact-child-pidfd-stop",error=repr(cleanup_error)))
    streams={}
    acquired={}
    for label,attribute,old_key in (("stdout","output","extra"),("stderr","stderr","error")):
        fd=getattr(session,attribute,None)
        result=dict(fd_present=fd is not None,EOF=False,bytes=0,sha256=None,
            previously_consumed_finish_prefix=None,entire_pipe_reconstructed=False)
        if old_key in observed_finish:
            result["previously_consumed_finish_prefix"]=fact(observed_finish[old_key])
        report["remaining_streams"][label]=result
        if fd is None:
            result["EOF"]=observed_finish.get(old_key) == b""
            continue
        try:
            physical=os.fstat(fd)
            if type(fd) is not int or fd<3 or not stat.S_ISFIFO(physical.st_mode):
                raise RuntimeError("only this original retained FIFO descriptor can be drained")
            acquired[fd]=(attribute,physical.st_dev,physical.st_ino,physical.st_mode)
            os.set_blocking(fd,False)
            destination=(directory/("remaining-"+label+".bin")).open("xb")
            streams[fd]=(label,destination,hashlib.sha256())
        except BaseException as cleanup_error:
            report["cleanup_errors"].append(dict(operation="prepare-drain-"+label,error=repr(cleanup_error)))
    deadline=started+5
    try:
        while streams and time.monotonic()<deadline:
            ready,_,_=select.select(list(streams),[],[],max(0,min(.1,deadline-time.monotonic())))
            for fd in ready:
                label,destination,digest=streams[fd]
                try:
                    raw=os.read(fd,65536)
                except BlockingIOError:
                    continue
                if not raw:
                    report["remaining_streams"][label]["EOF"]=True
                    destination.flush()
                    destination.close()
                    report["remaining_streams"][label]["sha256"]=digest.hexdigest()
                    del streams[fd]
                    continue
                destination.write(raw)
                digest.update(raw)
                report["remaining_streams"][label]["bytes"]+=len(raw)
    except BaseException as cleanup_error:
        report["cleanup_errors"].append(dict(operation="bounded-stream-drain",error=repr(cleanup_error)))
    finally:
        for fd,(label,destination,digest) in streams.items():
            destination.flush()
            destination.close()
            report["remaining_streams"][label]["sha256"]=digest.hexdigest()
        for label,value in report["remaining_streams"].items():
            path=directory/("remaining-"+label+".bin")
            if path.exists():
                raw=path.read_bytes()
                if fact(raw)!=dict(bytes=value["bytes"],sha256=value["sha256"]):
                    report["cleanup_errors"].append(dict(operation="whole-drained-file-readback",stream=label))
        try:
            report["cleanup_observed_exit_code"]=session.poll() if type(getattr(session,"pid",None)) is int and session.pid>0 else None
        except BaseException as cleanup_error:
            report["cleanup_errors"].append(dict(operation="poll-after-cleanup",error=repr(cleanup_error)))
        for name in ("requests","responses"):
            handle=getattr(session,name,None)
            if handle is not None:
                try:
                    handle.flush()
                    handle.close()
                except BaseException as cleanup_error:
                    report["cleanup_errors"].append(dict(operation="flush-original-"+name,error=repr(cleanup_error)))
        for fd,(attribute,device,inode,mode) in acquired.items():
            try:
                current=os.fstat(fd)
                if (getattr(session,attribute,None)!=fd
                        or (current.st_dev,current.st_ino,current.st_mode)!=(device,inode,mode)):
                    raise RuntimeError("original FIFO descriptor changed before failure-only close")
                os.close(fd)
                setattr(session,attribute,None)
            except BaseException as cleanup_error:
                report["cleanup_errors"].append(dict(operation="close-original-drained-"+attribute,error=repr(cleanup_error)))
        # Stdout may also have a failed read_exact fragment; keep each exact fragment, without guessing concatenation.
        # Only stderr has no reads before the single unchanged finish() read.
        stderr=report["remaining_streams"]["stderr"]
        stderr["entire_pipe_reconstructed"]=stderr["EOF"] and not report["cleanup_errors"]
        if stderr["entire_pipe_reconstructed"]:
            prefix=observed_finish.get("error",b"")
            remaining=directory/"remaining-stderr.bin"
            tail=remaining.read_bytes() if remaining.exists() else b""
            stderr["complete_stderr"]=dict(path="complete-native-stderr.bin",
                identity=write(directory/"complete-native-stderr.bin",prefix+tail))
        report["complete_remaining_stream_EOF"]=all(value["EOF"] for value in report["remaining_streams"].values())
        report["complete"]=report["complete_remaining_stream_EOF"] and not report["cleanup_errors"]
        report["complete_original_stdout_reconstruction_claimed"]=False
        report["elapsed_seconds"]=time.monotonic()-started
        write(directory/"report.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    return report
