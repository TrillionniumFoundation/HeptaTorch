import hashlib,json,os,subprocess,sys,time
from pathlib import Path
q=json.loads(sys.stdin.buffer.read());u=q["unit"]+".service";out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
props=["Id","ActiveState","SubState","MainPID","ControlGroup","MemoryMax","MemoryPeak","MemoryCurrent","CPUUsageNSec","RuntimeMaxUSec","Result","ExecMainCode","ExecMainStatus","ExecMainStartTimestampMonotonic","ExecMainExitTimestampMonotonic"]
p=subprocess.run(["/usr/bin/systemctl","--user","show",u,"--property="+",".join(props)],capture_output=True,timeout=10)
raw=p.stdout;err=p.stderr;d={}
if p.returncode==0:
 for l in raw.decode().splitlines():
  k,v=l.split("=",1);d[k]=v
cg=d.get("ControlGroup","");pid=int(d.get("MainPID","0"));files={}
if cg:
 root=Path("/sys/fs/cgroup"+cg)
 for n in("memory.max","memory.peak","memory.current","memory.events","cpu.max","cpu.stat","pids.current","cgroup.procs"):
  f=root/n
  if f.is_file():files[str(f)]=f.read_text()
if pid:
 for n in("cgroup","stat","status"):
  f=Path("/proc")/str(pid)/n
  if f.is_file():files[str(f)]=f.read_text()
r=dict(schema="r47.complex32.original65-observed-systemd-resources.v1",unit=u,job_id=q["job_id"],observed_unix_ns=time.time_ns(),command=p.args,returncode=p.returncode,stdout_utf8=raw.decode(),stderr_utf8=err.decode(),properties=d,files=files,requested_budget=dict(wall_seconds=600,memory_max_bytes=4294967296))
b=(json.dumps(r,indent=2,sort_keys=True)+"\n").encode();f=out/"REPORT.json";f.write_bytes(b)
assert f.read_bytes()==b
print(json.dumps(dict(report=dict(path=str(f),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),returncode=p.returncode,properties=d),sort_keys=True),flush=True)
