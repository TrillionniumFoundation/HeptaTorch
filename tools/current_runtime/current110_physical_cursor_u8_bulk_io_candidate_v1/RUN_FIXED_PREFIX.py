"""Run only the new candidate fixed prefix and retain the complete process terminal."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
ROOT=Path(__file__).resolve().parent
p=ROOT/'PROFILE_FIXED_FRAMES.py';script=p.read_bytes()
assert len(script)==14526 and hashlib.sha256(script).hexdigest()=='1a462227204dedeb14ad6fc374853e803eb5dff3438ff6834359bf123506640a'
argv=[sys.executable,'-I','-S','-B','-u',str(p),'candidate']
start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed=False
try:out,err=child.communicate(timeout=100)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for n,b in [('FIXED_PREFIX.stdout',out),('FIXED_PREFIX.stderr',err)]:
 with(ROOT/n).open('xb')as f:f.write(b)
native_report=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/fixed-prefix-candidate/REPORT.json')
rraw=native_report.read_bytes()if native_report.exists()else None
if rraw is not None:
 with(ROOT/'FIXED_PREFIX_REPORT.json').open('xb')as f:f.write(rraw)
report=dict(schema='heptatorch.physical-u8.bulk-io.actual-fixed-prefix-process.v1',argv=argv,exit_code=child.returncode,outer_timeout=timed,wall_seconds=time.monotonic()-start,child_user_cpu_seconds=after.ru_utime-before.ru_utime,child_system_cpu_seconds=after.ru_stime-before.ru_stime,stdout=pin(out),stderr=pin(err),stdout_eof=True,stderr_eof=True,profile_child_reaped=child.poll()is not None,controller=pin(script),complete_actual_report=pin(rraw)if rraw is not None else None,original_CPU_seconds=60,original_wall_seconds=90,original_address_space_bytes=4<<30,outer_guard_seconds=100,original_baseline_native_reexecuted=False)
with(ROOT/'FIXED_PREFIX_PROCESS.json').open('xb')as f:f.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(report,sort_keys=True));print(out.decode(errors='replace'));print(err.decode(errors='replace'));raise SystemExit(0 if child.returncode==0 else 1)
