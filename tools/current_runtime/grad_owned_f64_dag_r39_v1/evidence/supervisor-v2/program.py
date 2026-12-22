import json,os,signal,sys,time
from pathlib import Path
mode=sys.argv[1]; root=Path(sys.argv[2]); pids=root/"pids"
def record(label):
    raw=Path("/proc/self/stat").read_bytes(); f=raw[raw.rfind(b")")+2:].split()
    row={"label":label,"pid":os.getpid(),"ppid":os.getppid(),"process_group":os.getpgrp(),"session":os.getsid(0),"start_time_ticks":f[19].decode("ascii")}
    with (pids/(str(os.getpid())+".json")).open("x") as out:
        json.dump(row,out,sort_keys=True);out.write("\n");out.flush();os.fsync(out.fileno())
def forever():
    signal.signal(signal.SIGTERM,signal.SIG_IGN)
    while True:time.sleep(0.02)
record("program")
if mode=="success":
    print("successful phase",flush=True);sys.exit(0)
if mode=="nonzero":
    print("expected nonzero",file=sys.stderr,flush=True);sys.exit(7)
if mode=="success_nested":
    child=os.fork()
    if child==0:
        os.setsid();record("joined-session-child")
        grand=os.fork()
        if grand==0:
            os.setsid();record("joined-session-grandchild");os._exit(0)
        os.waitpid(grand,0);os._exit(0)
    os.waitpid(child,0);sys.exit(0)
readfd,writefd=os.pipe()
first=os.fork()
if first==0:
    os.close(readfd);os.setsid();record("double-fork-parent")
    middle=os.fork()
    if middle==0:
        os.setsid();record("double-fork-middle")
        leaf=os.fork()
        if leaf==0:
            os.setsid();record("detached-leaf")
            os.write(writefd,b"A");os.close(writefd);forever()
        os._exit(0)
    os._exit(0)
os.close(writefd)
assert os.read(readfd,1)==b"A";os.close(readfd);os.waitpid(first,0)
readfd,writefd=os.pipe()
child=os.fork()
if child==0:
    os.close(readfd);os.setsid();record("live-session-parent")
    grand=os.fork()
    if grand==0:
        os.setsid();record("live-session-grandchild")
        os.write(writefd,b"B");os.close(writefd);forever()
    os.close(writefd);forever()
os.close(writefd)
assert os.read(readfd,1)==b"B";os.close(readfd)
with (root/"ready").open("x") as out:out.write("ready\n");out.flush();os.fsync(out.fileno())
if mode=="orphan_exit":os._exit(0)
forever()
