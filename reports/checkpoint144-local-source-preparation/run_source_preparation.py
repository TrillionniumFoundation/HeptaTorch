#!/usr/bin/env python3
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
root=Path(__file__).resolve().parent
repo=root/"repo";out=root/"preparation-0001";capture=root/"preparation-process-0001"
capture.mkdir(exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/current110_final_scalar_bulk_shared_v1/PREPARE_FINAL_CI.py"),"--repo",str(repo),"--head","d33816634854e153fbb5802af9fe0f6aec0c5925","--output",str(out)]
begin=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);p=None;failure=None;timed=False
with (capture/"stdout.log").open("xb") as stdout,(capture/"stderr.log").open("xb") as stderr:
 try:
  p=subprocess.Popen(argv,cwd=repo,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,close_fds=True)
  p.wait(timeout=200)
 except BaseException as e:
  failure={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()};timed=isinstance(e,subprocess.TimeoutExpired)
  if p is not None and p.poll() is None:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
def pin(path):
 raw=path.read_bytes();return {"path":str(path),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"EOF":True}
report={"schema":"heptatorch.root.actual-local-unchanged-source-preparation.v1","head":"d33816634854e153fbb5802af9fe0f6aec0c5925","repository_transport":"Authorized GitHub connector; exact complete Git commit/tree/blob object identities verified locally","argv":argv,"cwd":str(repo),"pid":None if p is None else p.pid,"exit_code":None if p is None else p.returncode,"timed_out":timed,"elapsed_seconds":time.monotonic()-begin,"child_user_seconds":after.ru_utime-before.ru_utime,"child_system_seconds":after.ru_stime-before.ru_stime,"stdout":pin(capture/"stdout.log"),"stderr":pin(capture/"stderr.log"),"failure":failure,"cgroup_mount_present":Path("/sys/fs/cgroup").is_dir(),"observed_self_cgroup":Path("/proc/self/cgroup").read_text(),"formal_aggregate_cgroup_qualification":False,"native_executed":False,"original_controller_modified":False}
(capture/"PROCESS.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
sys.exit(0 if p is not None and p.returncode==0 and failure is None else 1)

