#!/usr/bin/env python3
import hashlib,json,os,subprocess,sys
from pathlib import Path
JOB="1a28488faff-774e-2509"
UNIT="hepta-runtime-job-"+JOB
ORIGINAL="/data/heptatorch-root-layout2970-unary216-v1"
OUT=Path("/data/heptatorch-root-layout2970-2509-quiescence-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated quiescence")
fence=json.loads(sys.stdin.buffer.read())
need(fence["job_id"]==JOB and fence["request_digest"]=="6106ab060d675d627982f86af5e1d55ce40c5417ccac3043f3d1b1ebe5cbaef7" and fence["future_original_launch_fenced"] is True and fence["retirement_publication_confirmed"] is True and fence["historical_execution_outcome"]=="unknown","formal original future fence")
def unit():
 argv=["/usr/bin/systemctl","--user","show",UNIT,"--property=LoadState,ActiveState,SubState,MainPID"]
 r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,timeout=20)
 text=r.stdout.decode();properties=dict(x.split("=",1) for x in text.splitlines() if "=" in x)
 return dict(argv=argv,returncode=r.returncode,stdout=text,stderr=r.stderr.decode(),properties=properties)
def quiet(u):
 p=u["properties"];return p.get("LoadState")=="not-found" and p.get("ActiveState")=="inactive" and p.get("MainPID")=="0"
before=unit();need(quiet(before),"original unit quiescent before scan")
own=os.getpid();uid=os.getuid();matches=[];denied=[];races=[];seen=0;same_user=0;other_user=0
for p in sorted(Path("/proc").iterdir()):
 if not p.name.isdigit():continue
 pid=int(p.name)
 if pid==own:continue
 try:
  seen+=1
  if p.stat().st_uid!=uid:other_user+=1;continue
  same_user+=1
  command=(p/"cmdline").read_bytes();group=(p/"cgroup").read_bytes()
  if ORIGINAL.encode() in command or JOB.encode() in group:
   matches.append(dict(pid=pid,command_sha256=hashlib.sha256(command).hexdigest(),command=command.replace(b"\0",b" ").decode(errors="replace"),cgroup=group.decode(errors="replace")))
 except (FileNotFoundError,ProcessLookupError):races.append(pid)
 except PermissionError:denied.append(pid)
after=unit();exists=Path(ORIGINAL).exists()
report=dict(schema="heptatorch.original2509.quiescence.v1",job_id=JOB,request_digest=fence["request_digest"],formal_fence=fence,unit_before=before,unit_after=after,uid=uid,observed_processes=seen,same_user_processes=same_user,other_user_processes=other_user,scan_races=races,permission_denied=denied,matches=matches,original_output_exists=exists,historical_execution_outcome="unknown",old_request_replayed=False)
report["status"]="PASS_FUTURE_FENCED_AND_CURRENTLY_QUIESCENT" if quiet(after) and not matches and not denied and not exists else "FAIL_QUIESCENCE"
OUT.mkdir()
with (OUT/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],report=pin((OUT/"report.json").read_bytes()),observed_processes=seen,same_user_processes=same_user,matches=len(matches),permission_denied=len(denied),original_output_exists=exists,historical_execution_outcome="unknown")),flush=True)
need(report["status"]=="PASS_FUTURE_FENCED_AND_CURRENTLY_QUIESCENT","original future fence and complete current quiescence required")
