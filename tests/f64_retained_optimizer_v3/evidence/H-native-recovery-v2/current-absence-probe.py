import json,os,stat,subprocess,sys,time
from pathlib import Path
old=Path("/tmp/HeptaTorch-current-sgd-parameter-nan-retained96-native-v1")
job="1a28667d220-774e-3827"
unit="hepta-runtime-job-"+job
started=time.monotonic()
r=subprocess.run(["systemctl","--user","show",unit,"--property=LoadState,ActiveState,SubState,MainPID,ExecMainPID","--no-pager"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
text=r.stdout.decode("utf-8","strict"); props=dict(x.split("=",1) for x in text.splitlines() if "=" in x)
matches=[];vanished=[];same_user_read_errors=[];own=os.geteuid()
for p in Path("/proc").iterdir():
 if not p.name.isdigit() or int(p.name)==os.getpid():continue
 try:
  info=p.stat()
  if info.st_uid!=own:continue
  command=(p/"cmdline").read_bytes().split(b"\0")
  cgroup=(p/"cgroup").read_bytes()
  if str(old).encode() in command or job.encode() in cgroup:
   matches.append(dict(pid=int(p.name),state=(p/"stat").read_text().split(") ",1)[1].split()[0],start_ticks=(p/"stat").read_text().split(") ",1)[1].split()[19],matched_task_only=True))
 except FileNotFoundError:vanished.append(int(p.name))
 except (PermissionError,ProcessLookupError) as e:same_user_read_errors.append(dict(pid=int(p.name),error=type(e).__name__))
exists=old.exists() or old.is_symlink()
out=dict(schema="heptatorch.retained96.unknown-launch-current-quiescence.v1",old_job=job,original_output=str(old),original_output_exists=exists,unit_returncode=r.returncode,unit_properties=props,unit_stdout=text,unit_stderr=r.stderr.decode(),matching_processes=matches,same_user_read_errors=same_user_read_errors,raced_vanished_pids=vanished,elapsed_seconds=time.monotonic()-started,historical_execution_outcome="unknown",future_fence_already_confirmed=True,native_or_Torch_executed=False)
okay=not exists and not matches and not same_user_read_errors and props.get("LoadState")=="not-found" and props.get("ActiveState")=="inactive" and props.get("MainPID","0")=="0" and props.get("ExecMainPID","0")=="0"
out["status"]="PASS_CURRENT_ABSENCE_ONLY" if okay else "FAIL_CURRENT_ABSENCE_NOT_ESTABLISHED"
print(json.dumps(out,sort_keys=True),flush=True)
raise SystemExit(0 if okay else 1)
