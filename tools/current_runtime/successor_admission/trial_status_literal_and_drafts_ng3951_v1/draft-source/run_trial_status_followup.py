import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
Q=Path(__file__).resolve().parent;W=Path('/run/heptatorch-trial-status-followup-v1');INPUTS=Path('/run/heptatorch-release-callers-recovery-v2/trial-callers-v1')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
a=argparse.ArgumentParser();a.add_argument('--name',required=True);a.add_argument('--program',required=True);v=a.parse_args();assert v.name.replace('-','').isalnum()and v.program.replace('_','').isalnum();out=W/v.name;out.mkdir(exist_ok=False);program=Q/'trial-status-followup-source-v1'/(v.program+'.py');source=program.read_bytes();put(out/'executed-wrapper.py',Path(__file__).read_bytes());put(out/'executed-program.py',source)
exe=Path(sys.executable).resolve();argv=[str(exe),'-I','-S','-B',str(program),'--inputs',str(INPUTS),'--output',str(out/'result')];put(out/'request.json',enc(dict(argv=argv,cwd=str(W),timeout_seconds=120,python=pin(exe.read_bytes()),python_version=sys.version,program=pin(source),new_identity=True)));t=time.monotonic();timed_out=False
try:p=subprocess.run(argv,cwd=W,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120);code=p.returncode;stdout=p.stdout;stderr=p.stderr
except subprocess.TimeoutExpired as e:code=None;timed_out=True;stdout=e.stdout or b'';stderr=e.stderr or b''
put(out/'stdout',stdout);put(out/'stderr',stderr);term=dict(exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-t,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=not timed_out,stderr_EOF=not timed_out,program_unchanged=program.read_bytes()==source);put(out/'terminal.json',enc(term));print(json.dumps(term,sort_keys=True));print(stdout.decode());print(stderr.decode());sys.exit(0 if code==0 else 1)
