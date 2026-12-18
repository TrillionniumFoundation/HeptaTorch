import json,os,subprocess
from pathlib import Path
job="1a286b2eeb3-774e-3c61";unit="hepta-runtime-job-"+job
markers=["/tmp/HeptaTorch-retained96-rankn3271-source-request-v1.py","/tmp/HeptaTorch-retained96-rankn3271-native-source-v1","/tmp/HeptaTorch-retained96-rankn3271-source-derivation-v1","/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository/tests/training_rankn3271_retained96_v1"]
def identity(pid):
 raw=Path("/proc",str(pid),"stat").read_text();fields=raw[raw.rfind(")")+2:].split();return int(fields[1]),fields[19]
ancestors=set();pid=os.getpid()
while pid>0 and pid not in ancestors:
 ancestors.add(pid)
 try:pid=identity(pid)[0]
 except FileNotFoundError:break
units=[]
for scope in ([],["--user"]):
 result=subprocess.run(["/usr/bin/systemctl"]+scope+["show",unit,"--property=LoadState,ActiveState,SubState,MainPID,ExecMainPID","--no-pager"],capture_output=True,timeout=10)
 values=dict(line.split("=",1) for line in result.stdout.decode().splitlines() if "=" in line)
 units.append(dict(scope="user" if scope else "system",properties=values,exit_code=result.returncode,stderr=result.stderr.decode()))
matches=[];errors=[];uid=os.getuid();scanned=0
for entry in Path("/proc").iterdir():
 if not entry.name.isdigit() or int(entry.name) in ancestors:continue
 try:
  if entry.stat().st_uid!=uid:continue
  before=identity(int(entry.name));command=(entry/"cmdline").read_bytes();cgroup=(entry/"cgroup").read_bytes();after=identity(int(entry.name));scanned+=1
  if before!=after:errors.append(dict(pid=int(entry.name),reason="process identity changed"));continue
  if job.encode() in command or job.encode() in cgroup or any(x.encode() in command for x in markers):matches.append(dict(pid=int(entry.name),parent=before[0],start_identity=before[1]))
 except (FileNotFoundError,ProcessLookupError):continue
 except BaseException as exc:errors.append(dict(pid=int(entry.name),error=type(exc).__name__))
exists={p:Path(p).exists() or Path(p).is_symlink() for p in markers}
passed=all(v["properties"].get("LoadState")=="not-found" and v["properties"].get("ActiveState")=="inactive" and v["properties"].get("MainPID","0")=="0" and v["properties"].get("ExecMainPID","0")=="0" for v in units) and not any(exists.values()) and not matches and not errors
out=dict(status="PASS_CURRENT_ABSENCE_AFTER_OFFICIAL_FENCE" if passed else "FAIL_CURRENT_ABSENCE_RETAINED",original_job_id=job,units=units,original_artifacts_exist=exists,own_uid_processes_scanned=scanned,matching_processes=matches,read_errors=errors,historical_execution_known=False,no_signals_or_mutations=True)
print(json.dumps(out,sort_keys=True),flush=True);raise SystemExit(0 if passed else 1)
