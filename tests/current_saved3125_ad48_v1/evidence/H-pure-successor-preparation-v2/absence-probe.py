import os,json,stat,time
paths=(
"/tmp/HeptaTorch-current3125-original48-pure-v1",
"/tmp/HeptaTorch-current3125-original48-pure-request-v1",
"/tmp/HeptaTorch-current3125-original48-H-pure-request-v1.py")
rows=[]
for path in paths:
 try:
  s=os.lstat(path)
  rows.append(dict(path=path,exists=True,mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino,bytes=s.st_size))
 except FileNotFoundError:
  rows.append(dict(path=path,exists=False,observed_errno=2))
job="/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a2856bba29-774e-2ce2"
try:
 s=os.lstat(job)
 meta=dict(path=job,exists=True,mode=stat.S_IMODE(s.st_mode),device=s.st_dev,inode=s.st_ino)
 meta["entries"]=[]
 with os.scandir(job) as entries:
  for entry in sorted(entries,key=lambda e:e.name):
   t=entry.stat(follow_symlinks=False)
   meta["entries"].append(dict(name=entry.name,mode=stat.S_IMODE(t.st_mode),regular=stat.S_ISREG(t.st_mode),bytes=t.st_size))
except FileNotFoundError:
 meta=dict(path=job,exists=False,observed_errno=2)
print(json.dumps(dict(schema="heptatorch.current3125.original48.pure-old-output-absence.v1",
 observed_unix_ns=time.time_ns(),paths=rows,retired_original_job_directory=meta,
 all_exact_expected_outputs_absent=all(not r["exists"] for r in rows),
 historical_execution_outcome="unknown",current_process_quiescence_verified=False,
 future_original_launch_fence="Separate complete official result retained; absence does not redefine past execution."),sort_keys=True),flush=True)
assert all(not r["exists"] for r in rows),"old exact expected output appeared; retain and investigate"
