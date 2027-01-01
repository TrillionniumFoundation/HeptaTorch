#!/usr/bin/env python3
import hashlib,json,os,pathlib,resource,signal,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,obj):
    body=obj if isinstance(obj,bytes)else (json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
    with p.open("xb")as f:f.write(body);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==body
controller=ROOT/"git-capsule/RESTORE_COMPLETE_CAPTURE.v2.py";body=controller.read_bytes()
assert pin(body)==dict(bytes=4491,sha256="bd3aa996d1abe9f0312616be7d13e1653c98675798009da62057353f47d8ec77")
directory=ROOT/"restore-v2-process";directory.mkdir(exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(controller),"--capsule",str(ROOT/"git-capsule"),"--output",str(ROOT/"restored-readback-v2")]
q=dict(schema="heptatorch.complete28-restoration-explicit-v2.v1",argv=argv,controller=pin(body),original_child_limits=dict(CPU=10,alarm=15,AS=268435456,nice=19),outer_seconds=20,original_v1_exit_code=142,old_identity_retried=False,new_HIA_execution=False,Torch_execution=False)
put(directory/"REQUEST.json",q);os.nice(max(0,19-os.nice(0)));start=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
put(directory/"STARTED.json",dict(pid=child.pid,pgid=os.getpgid(child.pid),argv=argv))
timed_out=False
try:stdout,stderr=child.communicate(timeout=20)
except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=5)
last=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=last.ru_utime+last.ru_stime-usage.ru_utime-usage.ru_stime
try:os.killpg(child.pid,0);gone=False
except ProcessLookupError:gone=True
report=dict(schema="heptatorch.complete28-restoration-actual-terminal.v2",elapsed_seconds=time.monotonic()-start,actual_child_CPU_seconds=cpu,exit_code=child.returncode,child_reaped=child.poll()is not None,stdout_EOF=True,stderr_EOF=True,process_group_gone=gone,timed_out=timed_out,stdout=pin(stdout),stderr=pin(stderr),retry_count=0,original_v1_exit_code=142,controller_unchanged=controller.read_bytes()==body)
for name,b in(("stdout.original.log",stdout),("stderr.original.log",stderr)):put(directory/name,b)
put(directory/"TERMINAL.json",report);print(json.dumps(report,sort_keys=True))
raise SystemExit(0 if child.returncode==0 and cpu<=10 and not timed_out and gone else 1)
