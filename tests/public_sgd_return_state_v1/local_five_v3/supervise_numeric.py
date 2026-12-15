#!/usr/bin/env python3
"""Supervise the one local, fixed-wheel, complete288 numerical comparison."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
R=Path('/dev/shm/heptatorch_native_public_state_migration_v2')
script=R/'compare_actual_torch.py'
assert hashlib.sha256(script.read_bytes()).hexdigest()=='ef1c177ac10a431e9102e15fb92d4c27a0ddbb9fe7abef3ae7a40b654284dcb4'
out=R/'actual-torch-supervisor-v1';out.mkdir(exist_ok=False)
argv=['/tmp/heptatorch_d911/torch-recovery-2/venv/bin/python','-I','-B',str(script)]
env=dict(os.environ,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def bounds():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 resource.setrlimit(resource.RLIMIT_CPU,(600,600))
 resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
start=time.monotonic()
with (out/'stdout.bin').open('xb')as stdout,(out/'stderr.bin').open('xb')as stderr:
 child=subprocess.Popen(argv,stdout=stdout,stderr=stderr,env=env,start_new_session=True,preexec_fn=bounds,cwd='/')
 first=dict(argv=argv,pid=child.pid,timeout_seconds=600,address_limit_bytes=4<<30,cpu_seconds=600,file_limit_bytes=64<<20)
 (out/'first.json').write_text(json.dumps(first,sort_keys=True,indent=2)+'\n')
 timeout=False
 try:code=child.wait(timeout=600)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
row=dict(first,exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True)
for name in ('stdout','stderr'):
 raw=(out/(name+'.bin')).read_bytes();row[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode())
(out/'terminal.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
print(json.dumps(row,sort_keys=True),flush=True)
raise SystemExit(1 if timeout or code!=0 else 0)
