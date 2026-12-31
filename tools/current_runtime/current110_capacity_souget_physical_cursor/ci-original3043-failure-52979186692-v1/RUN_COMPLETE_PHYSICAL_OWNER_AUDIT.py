"""Capture the independent full-byte ZIP audit without executing HIA programs."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time

ROOT=Path(__file__).resolve().parent
OUT=Path('/dev/shm/heptatorch-physical-owner-audit-process-v1')
def pin(p):
    b=p.read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(180,180))
    resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
def main():
    OUT.mkdir(exist_ok=False)
    argv=[sys.executable,'-I','-S','-B',str(ROOT/'VERIFY_COMPLETE_PHYSICAL_OWNER_ORIGINALS.py')]
    before=pin(ROOT/'VERIFY_COMPLETE_PHYSICAL_OWNER_ORIGINALS.py');context=pin(ROOT/'ACTUAL_COMPLETE_AUDIT_REPORT.json')
    env=dict(PATH=os.environ['PATH'],PYTHONHASHSEED='0')
    start=time.monotonic();timed_out=False
    with (OUT/'stdout.log').open('xb')as stdout,(OUT/'stderr.log').open('xb')as stderr:
        process=subprocess.Popen(argv,cwd='/tmp',env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
                                 start_new_session=True,preexec_fn=limits)
        try:process.wait(timeout=240)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(process.pid,signal.SIGKILL);process.wait()
    elapsed=time.monotonic()-start
    report_path=ROOT/'ACTUAL_COMPLETE_OWNER_AUDIT_REPORT.json'
    result=dict(schema='heptatorch.capacity-physical-cursor.complete-owner-audit-process.v1',argv=argv,cwd='/tmp',env=env,
        controller=before,context=context,controller_unchanged=pin(ROOT/'VERIFY_COMPLETE_PHYSICAL_OWNER_ORIGINALS.py')==before,
        exit_code=process.returncode,timed_out=timed_out,child_reaped=process.poll()is not None,
        elapsed_seconds=elapsed,limits=dict(cpu_seconds=180,wall_seconds=240,address_space_bytes=2<<30),
        capture='complete regular stdout/stderr files read after child reaping',stdout=pin(OUT/'stdout.log'),
        stderr=pin(OUT/'stderr.log'),report=pin(report_path)if report_path.exists()else None,
        native_processes_executed=0,original3043_pass=False)
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (OUT/'PROCESS.json').open('xb')as f:f.write(raw)
    assert (OUT/'PROCESS.json').read_bytes()==raw
    print(json.dumps(result,sort_keys=True),flush=True)
    if process.returncode!=0 or timed_out:raise SystemExit(1)
if __name__=='__main__':main()
