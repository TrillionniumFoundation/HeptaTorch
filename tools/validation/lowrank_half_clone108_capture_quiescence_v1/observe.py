import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual isolated read-only observation")
q=json.load(sys.stdin);f=q["official_fence"]
need(f["future_original_launch_fenced"] and f["original_request_must_not_be_replayed"] and f["historical_execution_outcome"]=="unknown" and f["job_id"]==q["job_id"] and f["request_digest"]==q["request_digest"],"whole original official future fence identity")
roots=[Path(x) for x in q["original_output_roots"]]
need(all(str(x).startswith("/data/heptatorch-") for x in roots),"explicit task output roots")
outputs=[]
for p in roots:
 exists=p.exists();entry=dict(path=str(p),exists=exists)
 if exists:
  st=p.lstat();entry.update(mode=stat.S_IMODE(st.st_mode),symlink=p.is_symlink(),directory=p.is_dir())
  need(p.is_dir() and not p.is_symlink(),"ordinary original output directory")
  names=sorted(x.name for x in p.iterdir());need(len(names)<=1000,"bounded original output census");entry["immediate_entries"]=names
 outputs.append(entry)
me={os.getpid(),os.getppid()};needles=[str(x).encode() for x in roots]+[q["job_id"].encode()]
matches=[];unreadable=[];scanned=0
for p in Path("/proc").iterdir():
 if not p.name.isdecimal() or int(p.name) in me:continue
 try:
  if p.stat().st_uid!=os.getuid():continue
  before=(p/"stat").read_bytes();raw=(p/"cmdline").read_bytes();after=(p/"stat").read_bytes()
  if before.split(b") ",1)[1].split()[19]!=after.split(b") ",1)[1].split()[19]:continue
  scanned+=1
  if raw and any(x in raw for x in needles):matches.append(dict(pid=int(p.name),cmdline_bytes=len(raw),cmdline_sha256=hashlib.sha256(raw).hexdigest(),stat_sha256=hashlib.sha256(after).hexdigest()))
 except FileNotFoundError:continue
 except ProcessLookupError:continue
 except PermissionError:unreadable.append(int(p.name))
unit=f["unit"];need(unit=="hepta-runtime-job-"+q["job_id"],"exact original unit")
argv=["/usr/bin/systemctl","--user","show",unit,"--property=LoadState","--property=ActiveState","--property=SubState","--property=MainPID","--property=ExecMainPID"]
s=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
values={}
for line in s.stdout.decode().splitlines():
 if "=" in line:
  k,v=line.split("=",1);need(k not in values,"unique systemd property");values[k]=v
unit_inactive=values.get("ActiveState")=="inactive" and values.get("MainPID")=="0"
no_workload=not matches and not unreadable and not any(x["exists"] for x in outputs)
report=dict(schema="heptatorch.explicit-fenced-capture-current-quiescence.v1",job_id=q["job_id"],request_digest=q["request_digest"],original_historical_execution_outcome="unknown",official_future_fence=f,actual_observation_pid=os.getpid(),observed_unix_ns=time.time_ns(),explicit_output_observations=outputs,same_uid_processes_scanned=scanned,matching_current_processes=matches,unreadable_same_uid_processes=unreadable,systemd=dict(argv=argv,exit_code=s.returncode,stdout=s.stdout.decode(),stderr=s.stderr.decode(),properties=values),current_unit_inactive=unit_inactive,current_output_absent_and_no_matching_process=no_workload,can_start_a_new_explicit_archive_producer=unit_inactive and no_workload,old_request_replayed=False,numeric_producers_executed=False,original_payloads_modified=False)
print(json.dumps(report,sort_keys=True,indent=2),flush=True)
raise SystemExit(0 if unit_inactive and no_workload else 1)
