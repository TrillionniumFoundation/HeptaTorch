"""Observe real kernel child-stop delivery before consuming its parent's fork event.

This controlled ordering demonstrates the ordering allowed by the kernel. It
does not recover the unrecorded PID from the earlier v4 failure.
"""
import ctypes
import errno
import json
import os
from pathlib import Path
import signal
import sys
import time

WALL = 0x40000000
libc = ctypes.CDLL(None, use_errno=True)
libc.ptrace.argtypes = [ctypes.c_uint,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
libc.ptrace.restype = ctypes.c_long


def request(code, pid, value=0):
    ctypes.set_errno(0)
    v = ctypes.c_void_p(value) if type(value) is int else value
    result = libc.ptrace(code,pid,None,v)
    error = ctypes.get_errno()
    if result == -1 and error:
        raise OSError(error,os.strerror(error))
    return result


def identity(pid):
    raw = Path(f'/proc/{pid}/stat').read_text()
    fields = raw.rsplit(')',1)[1].split()
    status = Path(f'/proc/{pid}/status').read_text().splitlines()
    tracer = [int(x.split(':',1)[1]) for x in status if x.startswith('TracerPid:')]
    assert tracer == [os.getpid()]
    return dict(pid=pid,parent_pid=int(fields[1]),start_ticks=int(fields[19]),tracer_pid=tracer[0])


def main():
    output = Path(sys.argv[1]); output.mkdir(exist_ok=False)
    journal = (output/'kernel-waits.jsonl').open('x',buffering=1)
    rows = []
    def wait(selected):
        pid,status = os.waitpid(selected,WALL)
        row = dict(sequence=len(rows)+1,selected_pid=selected,pid=pid,status=status)
        rows.append(row); journal.write(json.dumps(row,sort_keys=True)+'\n')
        return pid,status
    read,write = os.pipe2(os.O_CLOEXEC)
    root = os.fork()
    if root == 0:
        os.close(write)
        if os.read(read,1) != b'G':os._exit(124)
        os.close(read)
        child = os.fork()
        if child == 0:os._exit(0)
        waited,status = os.waitpid(child,0)
        os._exit(0 if waited == child and os.WIFEXITED(status) and os.WEXITSTATUS(status)==0 else 125)
    os.close(read)
    request(0x4206,root,2|64|0x100000)
    request(0x4207,root)
    pid,status = wait(root)
    assert pid == root and os.WIFSTOPPED(status) and status >> 16 == 128
    root_identity = identity(root)
    os.write(write,b'G');os.close(write);request(7,root)
    deadline = time.monotonic()+10
    while True:
        children = Path(f'/proc/{root}/task/{root}/children').read_text().split()
        if children:break
        assert time.monotonic() < deadline, 'controlled root did not reach fork'
        time.sleep(0.0001)
    assert len(children)==1
    child = int(children[0]); child_identity=identity(child)
    assert child_identity['parent_pid']==root
    got,early = wait(child)
    assert got==child and os.WIFSTOPPED(early) and os.WSTOPSIG(early)==signal.SIGTRAP and early>>16==128
    registered_before_fork_event = {root}
    old_live_assertion_would_reject = got not in registered_before_fork_event
    assert old_live_assertion_would_reject
    got,status = wait(root)
    assert got==root and os.WIFSTOPPED(status) and status>>16==1 and os.WSTOPSIG(status)==signal.SIGTRAP
    message=ctypes.c_ulonglong();request(0x4201,root,ctypes.byref(message))
    assert message.value==child
    live={root,child};exits={}
    request(7,child);request(7,root)
    while live:
        pid,status=wait(-1)
        assert pid in live
        if os.WIFEXITED(status) or os.WIFSIGNALED(status):
            exits[str(pid)] = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -os.WTERMSIG(status)
            live.remove(pid)
        else:
            assert os.WIFSTOPPED(status)
            sig,event=os.WSTOPSIG(status),status>>16
            assert event==6 or event==0 and sig==signal.SIGCHLD
            request(7,pid,0 if event else sig)
    try: os.waitpid(-1,WALL|os.WNOHANG)
    except ChildProcessError as e: assert e.errno==errno.ECHILD
    else: raise AssertionError('unaccounted control descendant')
    assert set(exits.values())=={0}
    journal.close()
    result=dict(status='PASS_REAL_CHILD_STOP_CONSUMABLE_BEFORE_PARENT_FORK_EVENT',
        root_identity=root_identity,child_identity=child_identity,early_child_status=early,
        parent_geteventmsg_child=message.value,old_live_assertion_would_reject=old_live_assertion_would_reject,
        kernel_wait_count=len(rows),kernel_terminal_drain='ECHILD',exits=exits,
        actual_controlled_wait_order=True,earlier_v4_missing_pid_recovered=False,
        production_hia_executed=False,full_pytorch_rewrite_complete=False)
    (output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True),flush=True)


if __name__=='__main__':main()
