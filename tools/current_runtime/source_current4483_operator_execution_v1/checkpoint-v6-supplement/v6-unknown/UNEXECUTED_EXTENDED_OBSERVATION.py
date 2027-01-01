import os,json,resource,signal,subprocess,time,stat,hashlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(15)
def file(p):
 q=Path(p)
 try:
  a=q.lstat()
  r=dict(path=p,exists=True,mode=a.st_mode,device=a.st_dev,inode=a.st_ino,bytes=a.st_size,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
  if stat.S_ISREG(a.st_mode) and a.st_size<=65536:
   with q.open("rb") as f:b=f.read();assert f.read(1)==b""
   c=q.lstat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)
   r.update(sha256=hashlib.sha256(b).hexdigest(),complete_utf8=b.decode())
  return r
 except FileNotFoundError as e:return dict(path=p,exists=False,error_type=type(e).__name__,error=str(e))
def show(unit):
 a=["/usr/bin/systemctl","--user","show",unit,"--no-pager","--property=Id,LoadState,ActiveState,SubState,Description,InvocationID,MainPID,ControlPID,ControlGroup,ExecMainCode,ExecMainStatus,Result,StateChangeTimestampMonotonic,InactiveEnterTimestampMonotonic,ActiveEnterTimestampMonotonic,MemoryCurrent,MemoryPeak"]
 r=subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=4)
 return dict(unit=unit,argv=a,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode())
paths=["/proc/sys/kernel/random/boot_id","/proc/uptime","/tmp/heptatorch-current4483-source-controls-v6/CONTROL_MANIFEST.json","/tmp/heptatorch-current4483-source-stage-installation-v6/REPORT.json","/tmp/heptatorch-current4483-source-proposal-v5/REPORT.json","/tmp/heptatorch-current4483-source-actual-v5/FINAL_REPORT.json","/tmp/heptatorch-current4483-preparation-failure-capture-v1/REPORT.json","/tmp/heptatorch-source-original1215-controlled-copy-v1","/tmp/heptatorch-current4483-source-inputs-v1","/tmp/heptatorch-shared-cp165-v1/repository.git","/tmp/heptatorch-dead-parameters-native-cp172-v1","/tmp/heptatorch-root-complete-transfer-cp173-v1"]
r=dict(schema="heptatorch.current4483.v6-unknown.readonly-observation.v2",uid=os.getuid(),euid=os.geteuid(),monotonic_ns=time.monotonic_ns(),observed_unix_ns=time.time_ns(),files=[file(p)for p in paths],units=[show(u)for u in ["heptatorch-current4483-source-7d8a-v6.service","hepta-runtime-job-1a2d059cfa1-17916-cd9.service"]],SOURCE_started=False,unit_reset_or_stopped=False,files_mutated=False,historical_terminal_inferred=False)
print(json.dumps(r,sort_keys=True,indent=2,allow_nan=False))
