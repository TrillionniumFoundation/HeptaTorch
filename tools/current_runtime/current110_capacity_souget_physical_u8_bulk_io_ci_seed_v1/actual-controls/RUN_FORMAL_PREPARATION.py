"""Run the isolated formal preparation and exact checker finalization."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
W=Path('/workspace/heptatorch-physical-cursor-u8-bulk-formal-v1')
B=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def lim():
 os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
def run(name,script,args):
 out=W/'actual-preparation'/name;out.mkdir(parents=True)
 before=script.read_bytes();start=time.monotonic();old=resource.getrusage(resource.RUSAGE_CHILDREN);timeout=False
 argv=[sys.executable,'-I','-S','-B',str(script),*args]
 with (out/'stdout.log').open('xb')as so,(out/'stderr.log').open('xb')as se,open('/dev/null','rb')as no:
  p=subprocess.Popen(argv,cwd='/tmp',stdin=no,stdout=so,stderr=se,preexec_fn=lim)
  try:p.wait(timeout=180)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
 new=resource.getrusage(resource.RUSAGE_CHILDREN);stdout=(out/'stdout.log').read_bytes();stderr=(out/'stderr.log').read_bytes();assert script.read_bytes()==before
 r=dict(schema='heptatorch.bulk-io.formal-preparation-process.v1',name=name,argv=argv,script=pin(before),elapsed_seconds=time.monotonic()-start,observed_child_user_seconds=new.ru_utime-old.ru_utime,observed_child_system_seconds=new.ru_stime-old.ru_stime,exit_code=p.returncode,timed_out=timeout,child_reaped=True,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,limits=dict(cpu_seconds=120,wall_seconds=180,address_space_bytes=2*1024**3),native_executed=False,formal_CI_resources_changed=False)
 (out/'PROCESS.json').write_bytes(enc(r));print(json.dumps(dict(stage=name,exit_code=p.returncode,timed_out=timeout,stdout=stdout.decode(),stderr=stderr.decode()),sort_keys=True),flush=True)
 if p.returncode!=0 or timeout:raise SystemExit(p.returncode or 1)
 return r
def main():
 rows=[run('prepare',W/'PREPARE_FORMAL_BULK_IO.py',[])]
 raw=(B/'formal-combined/REPORT.json').read_bytes()
 with (W/'ACTUAL_FORMAL_PREPARATION.json').open('xb')as f:f.write(raw)
 rows.append(run('finalize',W/'FINALIZE_FORMAL_BULK_IO.py',['--prepared',str(B/'formal-combined'),'--originals','/workspace/heptatorch-owner-bulk-formal-v3/original','--template',str(W/'CHECK_FORMAL_BULK_IO.template.py')]))
 with (W/'ACTUAL_PREPARATION_PROCESSES.json').open('xb')as f:f.write(enc(dict(status='PASS_FORMAL_PREPARATION_AND_CHECKER_FINALIZATION',stages=rows,preparation=pin(raw),native_executed=False)))
if __name__=='__main__':main()

