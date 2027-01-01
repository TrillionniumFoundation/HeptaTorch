import hashlib,json,os,resource,signal,subprocess,time
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/ci-process-v1");R.mkdir(exist_ok=False)
Q=json.loads("{\"schema\":\"heptatorch.exact9d0b-ci-recovery.actual-local.request.v1\",\"argv\":[\"python3\",\"/workspace/library-files/heptatorch-execution-cp175/source/ci-frozen-v1/CI_RECOVER_COMPLETE113_FROM_ORIGINAL_ZIP.py\",\"--archive\",\"/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/github-actions-artifact-18382311829.zip\",\"--frozen\",\"/workspace/library-files/heptatorch-execution-cp175/source/ci-frozen-v1\",\"--output\",\"/workspace/library-files/heptatorch-execution-cp175/source/ci-actual-v1\"],\"outer_seconds\":100,\"scope\":\"complete-original-ZIP-and-exact-source-recovery-only\",\"native_executed\":false,\"models_executed\":false,\"H_process_started\":false}")
(R/"REQUEST.json").write_text(json.dumps(Q,sort_keys=True,indent=2)+"\n")
t=time.monotonic();p=subprocess.Popen(Q["argv"],cwd="/",stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timeout=False
(R/"START.json").write_text(json.dumps({"pid":p.pid,"monotonic":t},sort_keys=True)+"\n")
try:out,err=p.communicate(timeout=Q["outer_seconds"])
except subprocess.TimeoutExpired:
 timeout=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
(R/"stdout").write_bytes(out);(R/"stderr").write_bytes(err)
u=resource.getrusage(resource.RUSAGE_CHILDREN)
j={"pid":p.pid,"exit_code":p.returncode,"timeout":timeout,"elapsed_seconds":time.monotonic()-t,"wait_returned":True,"stdout_EOF":True,"stderr_EOF":True,"stdout":{"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest()},"stderr":{"bytes":len(err),"sha256":hashlib.sha256(err).hexdigest()},"child_user_CPU_seconds":u.ru_utime,"child_system_CPU_seconds":u.ru_stime,"child_maxrss_kib":u.ru_maxrss,"models_or_native_executed":False,"H_process_started":False}
(R/"TERMINAL.json").write_text(json.dumps(j,sort_keys=True,indent=2)+"\n")
print(json.dumps({"terminal":j,"stdout_utf8":out.decode(),"stderr_utf8":err.decode(),"capture":str(R)},sort_keys=True),flush=True)
raise SystemExit(0 if p.returncode==0 and not timeout else 1)
