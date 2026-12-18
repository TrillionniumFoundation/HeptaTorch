#!/usr/bin/env python3
"""Read actual cgroup limits, preserve admission, then exec one fixed Python stage."""
import hashlib,json,os,stat,sys
from pathlib import Path

def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    p=Path(path);a=p.stat()
    with p.open("rb") as f:s=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.stat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable complete stage input")
    need(stat.S_ISREG(a.st_mode),"regular stage input")
    return dict(bytes=a.st_size,sha256=s)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled launcher")
    need(len(sys.argv)==3,"request and whole request hash")
    path=Path(sys.argv[1]);raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==sys.argv[2],"whole immutable launch request")
    request=json.loads(raw)
    need(request["schema"]=="heptatorch.branch252.hosted-resource-request.v1","exact request schema")
    need(request["stage"] in ("source-check","fixed-environment","reference252","readback252"),"closed ordinary Python stages")
    need(request["native_HIA_executed"] is False,"no HIA stage")
    limits=request["limits"]
    allowed={"source-check":(120,536870912),"fixed-environment":(7500,2147483648),
             "reference252":(600,2147483648),"readback252":(600,2147483648)}
    need((limits["timeout_seconds"],limits["memory_max_bytes"])==allowed[request["stage"]]
         and limits["cpu_quota_percent"]==100 and limits["nice"]==10,"unchanged numerical and source budgets")
    need(os.getuid()==request["uid"] and os.getgid()==request["gid"] and os.getuid()!=0,
         "ordinary runner account inside resource unit")
    lines=Path("/proc/self/cgroup").read_text().splitlines()
    unified=[line[3:] for line in lines if line.startswith("0::")]
    need(len(unified)==1 and unified[0].startswith("/"),"one real unified cgroup")
    cg=Path("/sys/fs/cgroup")/unified[0].lstrip("/")
    cpu=(cg/"cpu.max").read_text().strip().split()
    memory=(cg/"memory.max").read_text().strip()
    need(len(cpu)==2 and cpu[0].isdigit() and cpu[1].isdigit()
         and int(cpu[0])==int(cpu[1])>0,"actual one-CPU cgroup quota")
    need(memory.isdigit() and int(memory)==limits["memory_max_bytes"],"actual exact MemoryMax")
    need(os.getpriority(os.PRIO_PROCESS,0)==10,"actual nice 10")
    need(sorted(os.sched_getaffinity(0))==[request["cpu"]],"actual one-CPU affinity")
    need(request["unit"] in cg.parts,"own exact transient unit")
    observed={name:pin(name) for name in request["input_pins"]}
    need(observed==request["input_pins"],"all whole immediate stage inputs")
    argv=request["argv"]
    need(len(argv)>=4 and Path(argv[0]).is_absolute() and argv[1]=="-I" and "-B" in argv[:4],
         "absolute isolated Python argv")
    need(argv[0] in observed and request["script"] in observed and request["script"] in argv,
         "whole interpreter and actual script bound")
    inherited=dict(os.environ);inherited.update(request["environment_overrides"])
    need(inherited.get("PYTHONDONTWRITEBYTECODE")=="1","no reference pycache writes")
    admission=dict(schema="heptatorch.branch252.actual-cgroup-admission.v1",
        stage=request["stage"],pid=os.getpid(),uid=os.getuid(),gid=os.getgid(),
        unit=request["unit"],cgroup=str(cg),cpu_max=cpu,memory_max=memory,
        affinity=sorted(os.sched_getaffinity(0)),nice=os.getpriority(os.PRIO_PROCESS,0),
        complete_input_pins=observed,request_sha256=sys.argv[2],argv=argv,
        limits=limits,environment_overrides=request["environment_overrides"],
        same_pid_exec_follows=True,Torch_execution_qualified=False,native_HIA_executed=False)
    target=Path(request["admission"])
    with target.open("x") as f:json.dump(admission,f,sort_keys=True,indent=2);f.write("\n")
    need(json.loads(target.read_bytes())==admission,"whole resource admission readback")
    os.execve(argv[0],argv,inherited)
if __name__=="__main__":main()
