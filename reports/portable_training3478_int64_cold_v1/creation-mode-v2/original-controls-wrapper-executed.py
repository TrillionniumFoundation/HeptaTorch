import hashlib,json,os,resource,shutil,subprocess,sys,time
from pathlib import Path
R=Path("/tmp/heptatorch-e891-cold-mode-c10d-v2");P=R/"repository/tools/current_runtime/portable_training3478_int64_cold_v1"
source=R/"basis/original-builder.py";target=R/"basis/parent-prepared/source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();shutil.copy2(source,target)
a=source.read_bytes();assert len(a)==16789 and hashlib.sha256(a).hexdigest()=="d445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05"
lock=hashlib.sha256((P/"inputs.json").read_bytes()).hexdigest();run=R/"original-controls-v2-process";run.mkdir()
argv=[sys.executable,"-I","-S","-B",str(R/"controls-original.py"),"--package",str(P),"--parent-consumer",str(R/"basis/parent-consumer"),"--parent-prepared",str(R/"basis/parent-prepared"),"--source-package",str(R/"basis/NOT_MATERIALIZED_source_package"),"--successor-consumer",str(R/"basis/successor-consumer"),"--expected-lock-sha256",lock,"--output",str(R/"original-controls-v2")]
def write(n,x):
 p=run/n;assert not p.exists();p.write_bytes(x if type(x)is bytes else (json.dumps(x,indent=2,sort_keys=True)+"\n").encode());p.chmod(0o644)
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
write("request.json",dict(argv=argv,cwd=str(R),timeout_seconds=120,cleanup_timeout_seconds=15,address_space_limit_bytes=536870912,cpu_affinity_count=1,scope="finite original source/custody controls; parent-prepared has fixed builder only"))
start=time.monotonic();c=subprocess.Popen(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
out,err=c.communicate(timeout=120)
write("stdout",out);write("stderr",err);write("terminal.json",dict(pid=c.pid,exit_code=c.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,stdout_bytes=len(out),stderr_bytes=len(err),native_or_Torch_started=False))
print(json.dumps(dict(exit_code=c.returncode,stdout=out.decode(),stderr=err.decode()),sort_keys=True));raise SystemExit(c.returncode)
