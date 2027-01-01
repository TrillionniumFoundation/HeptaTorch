#!/usr/bin/env python3
"""One bounded process tree, actual pipe EOF, complete streams, and no retries."""
import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import resource
import selectors
import signal
import stat
import subprocess
import sys
import time

PROFILES={
 "source":{"cpu":10,"wall":15,"outer":20,"memory":268435456},
 "offline":{"cpu":60,"wall":90,"outer":120,"memory":536870912},
 "download":{"cpu":60,"wall":600,"outer":630,"memory":268435456},
 "site":{"cpu":90,"wall":120,"outer":150,"memory":2147483648},
 "reference":{"cpu":90,"wall":120,"outer":150,"memory":2147483648},
 "native":{"cpu":90,"wall":120,"outer":150,"memory":2147483648}
}

def need(x,m):
    if not x: raise ValueError(m)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def put(path,raw):
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"complete supervisor output readback")

def file_binding(path):
    path=Path(path).resolve()
    before=path.stat();need(stat.S_ISREG(before.st_mode),"control regular file")
    raw=path.read_bytes();after=path.stat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    v=[getattr(before,k) for k in fields]
    need(v==[getattr(after,k) for k in fields],"control physical version")
    return {"path":str(path),"physical":v,"content":pin(raw)}

def process_info(pid):
    try:
        text=Path("/proc",str(pid),"stat").read_text()
    except OSError as ex:
        if ex.errno in (errno.ENOENT,errno.ESRCH):
            return None
        raise
    close=text.rfind(")");need(close>=0,"whole process stat")
    words=text[close+2:].split()
    need(len(words)>=20,"complete process stat fields")
    return {"pid":pid,"ppid":int(words[1]),"start_tick":int(words[19]),"state":words[0]}

def descendants():
    info={}
    for path in Path("/proc").iterdir():
        if path.name.isdigit():
            row=process_info(int(path.name))
            if row is not None: info[row["pid"]]=row
    found=set();pending={os.getpid()}
    while pending:
        next_ids={pid for pid,row in info.items() if row["ppid"] in pending and pid not in found}
        found.update(next_ids);pending=next_ids
    return [info[pid] for pid in sorted(found)]

def cgroup_observation(expected_memory):
    raw=Path("/proc/self/cgroup").read_text()
    rows=[line.split(":",2) for line in raw.splitlines()]
    unified=[row[2] for row in rows if row[:2]==["0",""]]
    need(len(unified)==1,"one actual cgroup v2 role")
    relative=unified[0]
    need(relative.startswith("/") and ".." not in relative.split("/"),"actual cgroup path")
    path=Path("/sys/fs/cgroup")/relative.lstrip("/")
    need(path.is_dir(),"actual stage cgroup exists")
    files={}
    for name in ("memory.max","memory.swap.max","memory.current","memory.events","memory.stat","cpu.stat"):
        data=(path/name).read_bytes()
        files[name]={"text":data.decode(),"identity":pin(data)}
    need(files["memory.max"]["text"].strip()==str(expected_memory),"actual aggregate MemoryMax")
    need(files["memory.swap.max"]["text"].strip()=="0","actual swap bound")
    peak=path/"memory.peak"
    if peak.exists():
        data=peak.read_bytes();files["memory.peak"]={"text":data.decode(),"identity":pin(data)}
        need(int(data)<=expected_memory,"actual aggregate peak within MemoryMax")
    events={line.split()[0]:int(line.split()[1]) for line in files["memory.events"]["text"].splitlines()}
    st=path.stat()
    return {"proc_self_cgroup":raw,"path":str(path),"device":st.st_dev,"inode":st.st_ino,
            "files":files,"events":events,"memory_max":expected_memory}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--profile",choices=tuple(PROFILES),required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("argv",nargs=argparse.REMAINDER)
    a=ap.parse_args();argv=a.argv
    if argv and argv[0]=="--": argv=argv[1:]
    need(argv and not a.output.exists(),"fresh single process request")
    a.output.mkdir(parents=True)
    limits=PROFILES[a.profile]
    controls=[file_binding(Path(x)) for x in argv if str(x).endswith(".py") and Path(x).is_file()]
    need(controls,"actual Python worker source binding")
    environment=dict(os.environ,LC_ALL="C",PYTHONDONTWRITEBYTECODE="1",ATEN_CPU_CAPABILITY="avx2",
                     OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",
                     NUMEXPR_NUM_THREADS="1",VECLIB_MAXIMUM_THREADS="1")
    libc=ctypes.CDLL(None,use_errno=True)
    need(libc.prctl(36,1,0,0,0)==0,"actual Linux child subreaper")
    need(not descendants(),"no pre-existing process-tree roles")
    require_cgroup=os.environ.get("HEPTA_REFERENCE_REQUIRE_CGROUP")=="1"
    cgroup_before=cgroup_observation(limits["memory"]) if require_cgroup else None
    request={"schema":"heptatorch.fixed-reference.exact-one-process-tree.v1","argv":argv,
             "controls":controls,"profile":a.profile,"limits":limits,"nice":19,"retry_count":0,
             "subreaper":True,"environment":{k:environment[k] for k in
               ("LC_ALL","PYTHONDONTWRITEBYTECODE","ATEN_CPU_CAPABILITY","OMP_NUM_THREADS",
                "MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS")},
             "aggregate_cgroup_qualification":False,"actual_cgroup_before":cgroup_before}
    put(a.output/"REQUEST.json",encoded(request))
    def child_limits():
        resource.setrlimit(resource.RLIMIT_CPU,(limits["cpu"],limits["cpu"]))
        resource.setrlimit(resource.RLIMIT_AS,(limits["memory"],limits["memory"]))
        signal.alarm(limits["wall"])
        os.nice(max(0,19-os.nice(0)))
    before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    proc=None;selector=selectors.DefaultSelector();streams={};eofs={"stdout":False,"stderr":False}
    cleanup=[];adopted=[];seen={};failed=None;timed=False;cleanup_deadline=None
    stdout_path=a.output/"stdout.bin";stderr_path=a.output/"stderr.bin"
    writers={"stdout":stdout_path.open("xb"),"stderr":stderr_path.open("xb")}
    def kill_current(reason):
        nonlocal cleanup_deadline
        if cleanup_deadline is None:
            cleanup_deadline=time.monotonic()+15
        rows=descendants()
        for row in rows:
            now=process_info(row["pid"])
            if now is None or now["start_tick"]!=row["start_tick"]:
                continue
            try:
                os.kill(row["pid"],signal.SIGKILL)
                cleanup.append({"reason":reason,"process":row,"signal":"SIGKILL","sent":True})
            except ProcessLookupError:
                cleanup.append({"reason":reason,"process":row,"signal":"SIGKILL","sent":False,"already_absent":True})
    try:
        proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              env=environment,start_new_session=True,preexec_fn=child_limits)
        put(a.output/"START.json",encoded({"pid":proc.pid,"process":process_info(proc.pid),
                                        "monotonic":time.monotonic(),"attempt":1}))
        for name,pipe in (("stdout",proc.stdout),("stderr",proc.stderr)):
            os.set_blocking(pipe.fileno(),False);streams[name]=pipe
            selector.register(pipe,selectors.EVENT_READ,name)
        while True:
            now=time.monotonic()
            if now-start>=limits["outer"] and cleanup_deadline is None:
                timed=True;failed="outer deadline";kill_current(failed)
            rows=descendants()
            for row in rows: seen[(row["pid"],row["start_tick"])]=row
            returncode=proc.poll()
            if returncode is not None:
                # Popen has reaped its own child before any waitpid(-1).
                while True:
                    try: pid,status=os.waitpid(-1,os.WNOHANG)
                    except ChildProcessError: break
                    if not pid: break
                    adopted.append({"pid":pid,"wait_status":status,"reaped":True})
                live=[row for row in descendants() if row["state"]!="Z"]
                if live and cleanup_deadline is None:
                    failed="descendant survived worker terminal";kill_current(failed)
            for key,_ in selector.select(0.02):
                name=key.data;block=os.read(key.fileobj.fileno(),65536)
                if block:
                    writers[name].write(block)
                else:
                    eofs[name]=True;selector.unregister(key.fileobj);key.fileobj.close()
            if proc.poll() is not None and all(eofs.values()) and not descendants():
                break
            if cleanup_deadline is not None:
                if time.monotonic()>=cleanup_deadline:
                    failed=failed or "cleanup deadline"
                    break
                kill_current(failed or "failure cleanup")
    except BaseException as ex:
        failed=type(ex).__name__+": "+str(ex)
        if proc is not None:
            kill_current(failed)
            while time.monotonic()<cleanup_deadline:
                for key,_ in selector.select(0.02):
                    name=key.data
                    try: block=os.read(key.fileobj.fileno(),65536)
                    except BlockingIOError: continue
                    if block: writers[name].write(block)
                    else:
                        eofs[name]=True;selector.unregister(key.fileobj);key.fileobj.close()
                if proc.poll() is not None:
                    while True:
                        try: pid,status=os.waitpid(-1,os.WNOHANG)
                        except ChildProcessError: break
                        if not pid: break
                        adopted.append({"pid":pid,"wait_status":status,"reaped":True})
                if proc.poll() is not None and all(eofs.values()) and not descendants(): break
                kill_current(failed)
    finally:
        for stream in writers.values():
            stream.flush();os.fsync(stream.fileno());stream.close()
        for pipe in streams.values():
            if not pipe.closed: pipe.close()
        selector.close()
    remaining=descendants()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime
    same=all(file_binding(row["path"])==row for row in controls)
    stdout=stdout_path.read_bytes();stderr=stderr_path.read_bytes()
    cgroup_after=cgroup_observation(limits["memory"]) if require_cgroup else None
    cgroup_ok=True
    if require_cgroup:
        cgroup_ok=all(cgroup_before[k]==cgroup_after[k] for k in ("path","device","inode","proc_self_cgroup","memory_max"))
        for key in ("oom","oom_kill","oom_group_kill"):
            cgroup_ok=cgroup_ok and cgroup_before["events"].get(key,0)==cgroup_after["events"].get(key,0)
    elapsed=time.monotonic()-start
    terminal={"schema":"heptatorch.fixed-reference.exact-one-process-tree-terminal.v1",
              "argv":argv,"pid":None if proc is None else proc.pid,
              "returncode":None if proc is None else proc.returncode,
              "outer_timeout":timed,"failure":failed,"elapsed_seconds":elapsed,
              "child_user_seconds":after.ru_utime-before.ru_utime,
              "child_system_seconds":after.ru_stime-before.ru_stime,
              "child_total_CPU_seconds":cpu,"child_maxrss_native_units":after.ru_maxrss,
              "stdout":pin(stdout),"stderr":pin(stderr),"stdout_EOF":eofs["stdout"],
              "stderr_EOF":eofs["stderr"],"reaped":proc is not None and proc.returncode is not None,
              "controls_after_equal":same,"observed_processes":list(seen.values()),
              "adopted_waits":adopted,"cleanup":cleanup,"remaining_descendants":remaining,
              "limits":limits,"nice":19,"retry_count":0,
              "aggregate_cgroup_qualification":bool(require_cgroup and cgroup_ok),
              "actual_cgroup_before":cgroup_before,"actual_cgroup_after":cgroup_after}
    terminal["original_resource_gate_pass"]=(
        proc is not None and proc.returncode==0 and failed is None and not timed
        and all(eofs.values()) and not remaining and not cleanup and same
        and cpu<=limits["cpu"] and elapsed<=limits["outer"] and cgroup_ok)
    put(a.output/"TERMINAL.json",encoded(terminal))
    print(json.dumps({"status":"PASS" if terminal["original_resource_gate_pass"] else "FAIL",
                      "terminal":pin(encoded(terminal)),"returncode":terminal["returncode"],
                      "child_total_CPU_seconds":cpu,"elapsed_seconds":elapsed},sort_keys=True),flush=True)
    return 0 if terminal["original_resource_gate_pass"] else 1

if __name__=="__main__":
    raise SystemExit(main())
