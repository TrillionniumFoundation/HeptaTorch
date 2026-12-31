from pathlib import Path
import hashlib,json,os,signal,subprocess,sys,time
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'diagnostic-control'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(n,j):(OUT/n).write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
def main():
 OUT.mkdir(exist_ok=False);snapshot=OUT/'complete-source-before';snapshot.mkdir()
 files=['ORIGINAL_HIA_EXTENSIONS.hepta','COMPACT_HIA_EXTENSIONS.hepta','COMPLETE_TWO_FUNCTION_INVERSE.json','PROVE_COMPACT_SOURCE_V2.js','CHECK_WITH_ORIGINAL_VM.py','DIAGNOSTIC_BOOTSTRAP.py','RUN_DIAGNOSTIC.py','basis/ORIGINAL_VM.py','basis/ORIGINAL_VALUE_CLOSURE.hepta','PROOF.json']
 before={};metadata={}
 for name in files:
  path=ROOT/name;stat=path.stat();raw=path.read_bytes()
  after=path.stat();physical=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
  if physical(stat)!=physical(after):raise RuntimeError('unstable input '+name)
  before[name]=raw;metadata[name]=dict(**pin(raw),physical=physical(stat))
  target=snapshot/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 interpreter=Path(sys.executable).resolve()
 request=dict(schema='heptatorch.scalar-compact.local-diagnostic-request.v1',command=[str(interpreter),'-I',str(ROOT/'DIAGNOSTIC_BOOTSTRAP.py')],cwd=str(ROOT),source_inputs=metadata,interpreter=dict(path=str(interpreter),**pin(interpreter.read_bytes())),outer_seconds=55,aggregate_memory_max_claimed=False)
 put('REQUEST.json',request)
 started=time.monotonic();p=subprocess.Popen(request['command'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 timed_out=False
 try:stdout,stderr=p.communicate(timeout=55)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=5)
 elapsed=time.monotonic()-started
 (OUT/'stdout.bin').write_bytes(stdout);(OUT/'stderr.bin').write_bytes(stderr)
 unchanged=all((ROOT/name).read_bytes()==raw for name,raw in before.items())
 terminal=dict(schema='heptatorch.scalar-compact.local-diagnostic-terminal.v1',pid=p.pid,exit_code=p.returncode,elapsed_seconds=elapsed,timed_out=timed_out,stdout_eof=True,stderr_eof=True,stdout=pin(stdout),stderr=pin(stderr),all_source_inputs_unchanged=unchanged,aggregate_memory_max_claimed=False)
 put('TERMINAL.json',terminal);print(json.dumps(terminal,sort_keys=True))
 if p.returncode!=0 or timed_out or not unchanged:sys.exit(1)
if __name__=='__main__':main()
