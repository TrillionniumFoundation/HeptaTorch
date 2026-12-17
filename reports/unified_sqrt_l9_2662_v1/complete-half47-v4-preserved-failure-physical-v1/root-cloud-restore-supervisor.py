import hashlib,json,os,subprocess,sys,time
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
script=Path(sys.argv[1]).resolve(strict=True);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
raw=script.read_bytes();argv=[sys.executable,'-I','-S','-B',str(script)];start=time.time_ns()
with (out/'stdout.bin').open('xb') as stdout,(out/'stderr.bin').open('xb') as stderr:
 process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
 pid=process.pid;code=process.wait(timeout=1200)
 stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
assert script.read_bytes()==raw
a=(out/'stdout.bin').read_bytes();b=(out/'stderr.bin').read_bytes()
result=dict(schema='heptatorch.root.cloud-independent-Git-restore-terminal.v1',argv=argv,pid=pid,start_ns=start,finish_ns=time.time_ns(),exit_code=code,source=pin(raw),stdout=pin(a),stderr=pin(b),process_exited=True,complete_stdout_read=True,complete_stderr_read=True,original_desktop_job_restarted=False)
(out/'terminal.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True));raise SystemExit(code)
