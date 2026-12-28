"""Capture one readonly failed-record collector invocation; not a cold or native execution."""
import hashlib,json,os,pathlib,signal,subprocess,sys,time,traceback
P=pathlib.Path
root=P("/home/qq/HeptaTorch-work/r47-latest7f-public-bridge-original64-numeric-v1");out=root/"readback-supervisor-v1";out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
c=root/"FAILED_READBACK_COLLECTOR.py";assert pin(c.read_bytes())=={"bytes":7727,"sha256":"37a030960e1f78f58108d11d279f92a3fa5ff1ae6e45b0e1ed853e5009563326"}
command=["/usr/bin/python3","-I","-S","-B",str(c)];env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
q=put("REQUEST.json",dict(schema="r47.latest7f.failed-record-readback.actual-request.v1",command=command,cwd=str(root),env=env,stdin=None,child_posix_cpu_seconds=60,child_posix_address_space_bytes=2147483648,child_alarm_seconds=60,supervisor_timeout_seconds=90,compiler_executed=False,native_executed=False))
start=time.monotonic();p=None;error=None;timed=False
so=open(out/"stdout.log","xb");se=open(out/"stderr.log","xb")
try:
 p=subprocess.Popen(command,cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
 try:p.wait(timeout=90)
 except subprocess.TimeoutExpired:timed=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
finally:so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno());so.close();se.close()
r=dict(schema="r47.latest7f.failed-record-readback.actual.v1",request=q,supervisor_pid=os.getpid(),pid=p.pid if p else None,exit_code=p.returncode if p else None,elapsed_seconds=time.monotonic()-start,supervisor_timeout=timed,error=error,output_complete=p is not None and p.poll()is not None,stdout=dict(path=str(out/"stdout.log"),**pin((out/"stdout.log").read_bytes())),stderr=dict(path=str(out/"stderr.log"),**pin((out/"stderr.log").read_bytes())),cold_qualification=False,native_executed=False)
a=put("ACTUAL.json",r);h=put("HANDOFF.json",dict(actual=a,original_task_kind="record-readback-only",native_qualification=None));print(json.dumps(dict(actual=a,handoff=h,exit_code=r["exit_code"]),sort_keys=True),flush=True)
raise SystemExit(0 if p is not None and p.returncode==0 and error is None and not timed else 1)
