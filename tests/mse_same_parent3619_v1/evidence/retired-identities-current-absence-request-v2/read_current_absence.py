from pathlib import Path
import hashlib,json,os,stat,time
OUT=Path('/tmp/HeptaTorch-mse63-cumsum3675-current-absence-v2')
TARGETS=json.loads("[{\"job_id\":\"1a28b318ae6-774e-66ac\",\"request_digest\":\"15cbda283fd465aa83c5259142c90899c63dc6b6284ba886dee82bbf71c28d0e\",\"fence_sha256\":\"4fc30724c47130c03f42ad68350409e416a447f48d41530ea1d1ff40e5d9a08e\",\"root\":\"/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v1\",\"markers\":[\"/tmp/HeptaTorch-public-cumsum224-core3675-source-bootstrap-v1.py\",\"/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v1/\"],\"paths\":[\"/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v1\",\"/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v1/report.json\"]},{\"job_id\":\"1a28b4003a1-774e-66c7\",\"request_digest\":\"ac1221ca2970a59897557f947c0fd0a2046aeb0a96ea67a88a43b570268944ae\",\"fence_sha256\":\"83b76d5362380b6a1baf37e76094f355bf78c5e3d7c37cae97df93e27b0d4350\",\"root\":\"/tmp/HeptaTorch-mse-same-parent63-reference-H-v1\",\"markers\":[\"/tmp/HeptaTorch-mse-same-parent63-reference-Git-stage-v1/bootstrap.py\",\"/tmp/HeptaTorch-mse-same-parent63-reference-H-v1/\"],\"paths\":[\"/tmp/HeptaTorch-mse-same-parent63-reference-H-v1\",\"/tmp/HeptaTorch-mse-same-parent63-reference-H-v1/report.json\"]},{\"job_id\":\"1a28b429a71-774e-66d2\",\"request_digest\":\"29f143e9979287fb3f14c435ed8f1e18e274ce0a8e5dca031af7f5e22dedae7c\",\"fence_sha256\":\"2439799b690f03f7e1c2aad02a2d2397d1c90333993fed76027668864e54e93f\",\"root\":\"/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1\",\"markers\":[\"/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1\",\"/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1/\"],\"paths\":[\"/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1\",\"/tmp/HeptaTorch-cumsum3675-source66ac-current-absence-v1/report.json\"]}]")
def need(v,m):
 if not v:raise ValueError(m)
def exists(p):
 try:p.lstat()
 except FileNotFoundError:return False
 else:return True
def processes(markers):
 result=[]
 for p in sorted(Path('/proc').iterdir(),key=lambda x:x.name):
  if not p.name.isdecimal() or int(p.name)==os.getpid():continue
  try:
   if p.stat().st_uid!=os.getuid():continue
   raw=(p/'cmdline').read_bytes()
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
  argv=raw.split(b'\0')
  if any(marker in arg for marker in markers for arg in argv):
   result.append(dict(pid=int(p.name),argv=[a.decode('utf-8','backslashreplace') for a in argv if a],cmdline_bytes=len(raw),cmdline_sha256=hashlib.sha256(raw).hexdigest()))
 return result
OUT.mkdir(exist_ok=False)
observations=[]
for target in TARGETS:
 markers=tuple(m.encode() for m in target['markers'])
 before=processes(markers)
 paths={p:not exists(Path(p)) for p in target['paths']}
 after=processes(markers)
 observations.append(dict(original_job=target['job_id'],original_digest=target['request_digest'],official_future_fence_sha256=target['fence_sha256'],historical_execution_outcome='unknown',paths_absent=paths,matching_processes_before=before,matching_processes_after=after,current_absence=all(paths.values()) and not before and not after))
report=dict(schema='heptatorch.mse63-cumsum3675.retired-current-absence.v2',original_replayed=False,pid=os.getpid(),uid=os.getuid(),observed_unix_ns=time.time_ns(),observations=observations,native_executed=False,Torch_executed=False)
report['status']='PASS_CURRENT_OUTPUTS_AND_PROCESSES_ABSENT' if all(x['current_absence'] for x in observations) else 'FAIL_CURRENT_ABSENCE'
with (OUT/'report.json').open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(report['status']!='PASS_CURRENT_OUTPUTS_AND_PROCESSES_ABSENT')
