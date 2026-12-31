"""Run one bounded controller, then persist its entire completed output capsule."""
from pathlib import Path
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time

ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--stage',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--outer-seconds',type=int,required=True);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
    assert a.stage in ('source','native','model','fixed','paired')and a.command and a.command[0]=='--'
    command=a.command[1:];assert command and command[0]==sys.executable
    assert a.outer_seconds in (100,130,620)
    start=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:out,err=process.communicate(timeout=a.outer_seconds)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(process.pid,signal.SIGKILL);out,err=process.communicate()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    put(ROOT/(a.stage+'.stdout'),out);put(ROOT/(a.stage+'.stderr'),err)
    result=dict(schema='heptatorch.physical-cursor.recovered-stage-actual-process.v1',stage=a.stage,command=command,exit_code=process.returncode,outer_timeout=timed_out,outer_seconds=a.outer_seconds,wall_seconds=time.monotonic()-start,stdout=pin(out),stderr=pin(err),stdout_EOF=True,stderr_EOF=True,child_reaped=True,user_cpu_seconds=after.ru_utime-usage.ru_utime,system_cpu_seconds=after.ru_stime-usage.ru_stime)
    put(ROOT/(a.stage+'.PROCESS.json'),enc(result));print(json.dumps(result,sort_keys=True),flush=True)
    if a.output.exists():
        capture=subprocess.run([sys.executable,'/workspace/heptatorch-root-state-r56/CAPTURE_COMPLETE_DIRECTORY.py','--input',str(a.output),'--out',str(ROOT/(a.stage+'-capsule'))],capture_output=True)
        put(ROOT/(a.stage+'.CAPTURE.stdout'),capture.stdout);put(ROOT/(a.stage+'.CAPTURE.stderr'),capture.stderr)
        put(ROOT/(a.stage+'.CAPTURE_PROCESS.json'),enc(dict(exit_code=capture.returncode,stdout=pin(capture.stdout),stderr=pin(capture.stderr),whole_output_persistent=capture.returncode==0)))
        print(capture.stdout.decode(errors='replace'),flush=True)
        if capture.returncode:print(capture.stderr.decode(errors='replace'),flush=True);return 1
    return 0 if process.returncode==0 and not timed_out else 1
if __name__=='__main__':sys.exit(main())
