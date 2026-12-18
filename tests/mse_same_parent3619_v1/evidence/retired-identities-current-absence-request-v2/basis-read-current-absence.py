from pathlib import Path
import hashlib,json,os,stat,time
OUT=Path('/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1')
OLD=Path('/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v1')
BOOT='/tmp/HeptaTorch-public-cumsum224-core3675-source-bootstrap-v1.py'
MARKERS=(BOOT.encode(),(str(OLD)+'/').encode())
def need(v,m):
 if not v:raise ValueError(m)
def exists(p):
 try:p.lstat()
 except FileNotFoundError:return False
 else:return True
def processes():
 result=[]
 for p in sorted(Path('/proc').iterdir(),key=lambda x:x.name):
  if not p.name.isdecimal() or int(p.name)==os.getpid():continue
  try:
   if p.stat().st_uid!=os.getuid():continue
   raw=(p/'cmdline').read_bytes()
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
  argv=raw.split(b'\0')
  if any(marker in arg for marker in MARKERS for arg in argv):
   result.append(dict(pid=int(p.name),argv=[a.decode('utf-8','backslashreplace') for a in argv if a],cmdline_bytes=len(raw),cmdline_sha256=hashlib.sha256(raw).hexdigest()))
 return result
OUT.mkdir(exist_ok=False)
before=processes()
paths={str(p):not exists(p) for p in (OLD,OLD/'source-execution',OLD/'source-execution/report.json')}
after=processes()
report=dict(schema='heptatorch.cumsum3675.original-source-current-absence.v1',original_job='1a28b318ae6-774e-66ac',original_digest='15cbda283fd465aa83c5259142c90899c63dc6b6284ba886dee82bbf71c28d0e',official_future_fence_sha256='4fc30724c47130c03f42ad68350409e416a447f48d41530ea1d1ff40e5d9a08e',historical_execution_outcome='unknown',original_replayed=False,pid=os.getpid(),uid=os.getuid(),observed_unix_ns=time.time_ns(),paths_absent=paths,matching_processes_before=before,matching_processes_after=after,native_executed=False,Torch_executed=False)
report['status']='PASS_CURRENT_OUTPUTS_AND_PROCESSES_ABSENT' if all(paths.values()) and not before and not after else 'FAIL_CURRENT_ABSENCE'
with (OUT/'report.json').open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(report['status']!='PASS_CURRENT_OUTPUTS_AND_PROCESSES_ABSENT')
