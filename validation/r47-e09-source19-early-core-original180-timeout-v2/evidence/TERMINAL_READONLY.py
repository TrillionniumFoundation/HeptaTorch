import hashlib,json,os,resource,signal,stat,subprocess,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
root=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1")
out=root/"terminal-readback-v2"
out.mkdir(exist_ok=False)
started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns()
rows=[]
for base in (root/"proposal-v2",root/"actual-v2"):
 for path in sorted(base.rglob("*")):
  q=path.lstat()
  if not stat.S_ISREG(q.st_mode):continue
  row=dict(path=str(path),bytes=q.st_size,mtime_ns=q.st_mtime_ns,ctime_ns=q.st_ctime_ns,nlink=q.st_nlink)
  if q.st_size<=65536:
   raw=path.read_bytes();after=path.stat()
   assert (q.st_size,q.st_mtime_ns,q.st_ctime_ns)==(after.st_size,after.st_mtime_ns,after.st_ctime_ns)
   row["sha256"]=hashlib.sha256(raw).hexdigest()
  rows.append(row)
argv=["/usr/bin/systemctl","--user","show","heptatorch-r47-c188-complex-real-export-copy-format-source-precision-v2-followupv2.service","--property=Id,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,ControlGroup,MemoryMax,MemoryPeak,RuntimeMaxUSec,CPUUsageNSec,IOReadBytes,IOWriteBytes,TasksCurrent"]
proc=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
report=dict(schema="r47.e09.source19-v2-terminal-readonly-stat.v1",status="PASS_READONLY_METADATA_ONLY",started_ns=started,finished_ns=time.time_ns(),wall_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,limits=dict(cpu_seconds=15,address_space=536870912,alarm_seconds=30),rows=rows,systemctl=dict(argv=argv,returncode=proc.returncode,stdout=proc.stdout.decode(),stderr=proc.stderr.decode()),HIA_executed=False,SOURCE_reexecuted=False,compressed_proofs_decoded=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
path=out/"REPORT.json"
with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert path.read_bytes()==raw
print(json.dumps(dict(report=dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),status=report["status"],rows=len(rows),cpu_ns=report["cpu_ns"],wall_ns=report["wall_ns"]),sort_keys=True),flush=True)
