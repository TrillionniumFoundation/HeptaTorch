import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
R=Path("/tmp/heptatorch-e891-cold-mode-c10d-v2");P=R/"repository/tools/current_runtime/portable_training3478_int64_cold_v1";out=R/"mode-controls-v2-process";out.mkdir()
argv=[sys.executable,"-I","-S","-B",str(R/"mode-controls.py"),"--package",str(P),"--old",str(R/"old"),"--expected-lock-sha256",hashlib.sha256((P/"inputs.json").read_bytes()).hexdigest(),"--output",str(R/"mode-controls-v2")]
def put(n,v):
 p=out/n;assert not p.exists();p.write_bytes(v if type(v)is bytes else (json.dumps(v,indent=2,sort_keys=True)+"\n").encode());p.chmod(0o644)
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
put("request.json",dict(argv=argv,cwd=str(R),timeout_seconds=120,address_space_limit_bytes=536870912,cpu_affinity_count=1,scope="synthetic backend; actual umask/finally/file creation controls only"))
start=time.monotonic();c=subprocess.Popen(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
stdout,stderr=c.communicate(timeout=120);put("stdout",stdout);put("stderr",stderr);put("terminal.json",dict(pid=c.pid,exit_code=c.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,stdout_bytes=len(stdout),stderr_bytes=len(stderr)))
print(json.dumps(dict(exit_code=c.returncode,stdout=stdout.decode(),stderr=stderr.decode()),sort_keys=True));raise SystemExit(c.returncode)
