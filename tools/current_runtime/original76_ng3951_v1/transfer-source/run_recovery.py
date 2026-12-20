import sys,subprocess,json,time,hashlib,os
from pathlib import Path
control=Path(sys.argv[1]);control.mkdir(parents=True,exist_ok=False)
argv=sys.argv[2:]
start=time.monotonic()
(control/'request.json').write_text(json.dumps({'argv':argv,'wall_timeout_added':False,'source':str(Path(__file__).resolve())},sort_keys=True,indent=2)+'\n')
(control/'supervisor.executed.py').write_bytes(Path(__file__).read_bytes())
with (control/'stdout').open('xb') as out,(control/'stderr').open('xb') as err:
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
 rc=p.wait()
 out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
r={'argv':argv,'pid':p.pid,'exit_code':rc,'elapsed_seconds':time.monotonic()-start,'stdout_EOF':True,'stderr_EOF':True,'forced_cleanup':False}
for name in ('stdout','stderr'):
 b=(control/name).read_bytes();r[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(control/'terminal.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(r,sort_keys=True),flush=True)
sys.exit(0 if rc==0 else 1)
