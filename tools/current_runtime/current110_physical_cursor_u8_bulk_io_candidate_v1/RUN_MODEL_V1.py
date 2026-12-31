"""Run the complete current bulk-IO source model under the original bounded model budget."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
ROOT=Path(__file__).resolve().parent
CHECK=ROOT/'CHECK_BULK_IO_CURRENT_V1.py'
raw=CHECK.read_bytes()
assert len(raw)==20946 and hashlib.sha256(raw).hexdigest()=='cc94df6ab94640fd4a562f63ec78bcf919ed0f38705ae73b170763232bc794b2'
helper=(ROOT/'VERIFY_QUERY_JOURNAL_WRITESET.py').read_bytes()
assert len(helper)==17650 and hashlib.sha256(helper).hexdigest()=='f5f6da04a2f6ba6e31f820038bb7ab7c9c9127801068b1059710afed729314e9'
P=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/source/package/source82/tools/current_runtime/source')
argv=[sys.executable,'-I','-S','-B','-u',str(CHECK),'--runtime',str(P/'runtime.hepta'),'--old-owner',str(P/'units/owners.hepta'),'--new-owner',str(ROOT/'OWNERS.hepta'),'--output','/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/model-v1']
start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed=False
try:out,err=p.communicate(timeout=100)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for n,b in [('MODEL_V1.stdout',out),('MODEL_V1.stderr',err)]:
 with(ROOT/n).open('xb')as f:f.write(b)
report=dict(schema='heptatorch.physical-u8.bulk-io.actual-model-process.v1',argv=argv,exit_code=p.returncode,outer_timeout=timed,wall_seconds=time.monotonic()-start,child_user_cpu_seconds=after.ru_utime-before.ru_utime,child_system_cpu_seconds=after.ru_stime-before.ru_stime,stdout=pin(out),stderr=pin(err),stdout_eof=True,stderr_eof=True,child_reaped=p.poll()is not None,model_controller=pin(raw),original_cpu_seconds=60,original_wall_seconds=90,original_address_space_bytes=1<<30,outer_guard_seconds=100)
with(ROOT/'MODEL_V1_PROCESS.json').open('xb')as f:f.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(report,sort_keys=True));print(err.decode(errors='replace'));raise SystemExit(0 if p.returncode==0 else 1)
