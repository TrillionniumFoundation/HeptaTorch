import hashlib,json,os,resource,signal,subprocess,time
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/process-v1");R.mkdir(exist_ok=False)
Q=json.loads("{\"schema\":\"heptatorch.exact-9d0b-local-recovery.request.v1\",\"argv\":[\"python3\",\"/workspace/library-files/heptatorch-execution-cp175/source/recovery-inputs-v1/RECOVER_COMPLETE113_EXACT_9D0B.py\",\"--inputs\",\"/workspace/library-files/heptatorch-execution-cp175/source/recovery-inputs-v1\",\"--baseline-package\",\"/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/candidate-preparation/package\",\"--artifact-readback\",\"/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/ORIGINAL_ARTIFACT_18382311829_READBACK.json\",\"--output\",\"/workspace/library-files/heptatorch-execution-cp175/source/recovered9d0b\"],\"outer_seconds\":55,\"inner_CPU_seconds\":30,\"inner_alarm_seconds\":45,\"inner_AS_bytes\":536870912,\"scope\":\"exact-source-byte-recovery-only\",\"H_process_started\":false,\"native_executed\":false,\"models_executed\":false,\"full_SOURCE_admission\":null}")
s=os.statvfs(R);assert s.f_bavail*s.f_frsize>80000000
(R/"REQUEST.json").write_text(json.dumps(Q,sort_keys=True,indent=2)+"\n")
t=time.monotonic();p=subprocess.Popen(Q["argv"],cwd="/",stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed_out=False
(R/"START.json").write_text(json.dumps({"pid":p.pid,"monotonic_seconds":t},sort_keys=True)+"\n")
try:out,err=p.communicate(timeout=Q["outer_seconds"])
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
elapsed=time.monotonic()-t
(R/"stdout").write_bytes(out);(R/"stderr").write_bytes(err)
usage=resource.getrusage(resource.RUSAGE_CHILDREN)
j={"schema":"heptatorch.actual-local-pure-source-recovery.terminal.v1","pid":p.pid,"exit_code":p.returncode,"outer_timeout":timed_out,"wait_returned":True,"stdout_EOF":True,"stderr_EOF":True,"elapsed_seconds":elapsed,"child_user_CPU_seconds":usage.ru_utime,"child_system_CPU_seconds":usage.ru_stime,"child_maxrss_kib":usage.ru_maxrss,"stdout":{"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest()},"stderr":{"bytes":len(err),"sha256":hashlib.sha256(err).hexdigest()},"H_process_started":False,"model_or_native_executed":False}
(R/"TERMINAL.json").write_text(json.dumps(j,sort_keys=True,indent=2)+"\n")
print(json.dumps({"terminal":j,"stdout_utf8":out.decode(),"stderr_utf8":err.decode(),"capture":str(R)},sort_keys=True),flush=True)
raise SystemExit(0 if p.returncode==0 and not timed_out else 1)
