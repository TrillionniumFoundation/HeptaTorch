import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--timeout',type=float,required=True);p.add_argument('argv',nargs=argparse.REMAINDER);a=p.parse_args()
if a.argv and a.argv[0]=='--':a.argv.pop(0)
assert a.argv;a.output.mkdir(parents=True,exist_ok=False)
(a.output/'executed-controller.py').write_bytes(Path(__file__).read_bytes())
(a.output/'request.json').write_bytes(enc({'argv':a.argv,'cwd':'/tmp','timeout_seconds':a.timeout,'stdin_bytes':0}))
begin=time.monotonic();error=None;rc=None
with (a.output/'stdout.bin').open('xb') as out,(a.output/'stderr.bin').open('xb') as err:
 try:
  child=subprocess.Popen(a.argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=out,stderr=err)
  (a.output/'started.json').write_bytes(enc({'pid':child.pid}))
  try:rc=child.wait(timeout=a.timeout)
  except subprocess.TimeoutExpired:
   child.kill();rc=child.wait();error='timeout'
 except Exception as ex:error=repr(ex)
 out.flush();err.flush();os.fsync(out.fileno());os.fsync(err.fileno())
r={'exit_code':rc,'error':error,'elapsed_seconds':time.monotonic()-begin,'stdout':pin((a.output/'stdout.bin').read_bytes()),'stderr':pin((a.output/'stderr.bin').read_bytes()),'stdout_eof':True,'stderr_eof':True,'native_qualification':False}
(a.output/'terminal.json').write_bytes(enc(r));print(json.dumps(r,sort_keys=True));sys.exit(0 if rc==0 and error is None else 1)
