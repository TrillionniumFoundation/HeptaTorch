#!/usr/bin/env python3
"""Preserve actual local pure-read process source, streams, terminal and EOF.

This local control does not substitute RLIMIT_AS for aggregate MemoryMax and
does not grant the formal runtime qualification.
"""
import argparse,hashlib,json,os,selectors,shutil,signal,subprocess,sys,time,traceback
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole durable process record inverse')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('reader','capsule','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--mode',choices=('complete','historical-v1-prefix'),required=True);a=p.parse_args();need(not a.output.exists(),'fresh diagnostic process capture');need(shutil.disk_usage(a.output.parent).free>=16777216,'original16MiB durable preflight retained');a.output.mkdir();source=a.output/'source';source.mkdir();rows=[]
 paths=list(a.reader.parent.glob('*.py'))+list((a.reader.parent/'basis').iterdir())+[a.reader.parent/'ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json']
 for path in sorted(paths):
  if not path.is_file():continue
  relative=path.relative_to(a.reader.parent);need(not path.is_symlink(),'ordinary full reader source');raw=path.read_bytes();target=source/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);need(target.read_bytes()==raw,'full actual source copy');rows.append({'path':str(relative),**pin(raw)})
 argv=[sys.executable,'-I','-S','-B',str(source/a.reader.name),'--capsule',str(a.capsule),'--output',str(a.output/'reader-output'),'--mode',a.mode];env={k:v for k,v in os.environ.items()if k not in('PYTHONHOME','PYTHONPATH')};env['PYTHONDONTWRITEBYTECODE']='1';save(a.output/'REQUEST.json',{'argv':argv,'cwd':str(a.output),'mode':a.mode,'capsule':{'path':str(a.capsule),**pin(a.capsule.read_bytes())},'source':rows,'inner_seconds':1500,'outer_seconds':1800,'local_diagnostic_only':True,'native_executed':False,'RLIMIT_AS_substitution_used':False})
 started=time.monotonic();process=None;error=None;code=None;EOF={'stdout':False,'stderr':False};sizes={k:0 for k in EOF};actions=[];streams={k:(a.output/(k+'.bin')).open('xb')for k in EOF}
 try:
  process=subprocess.Popen(argv,cwd=a.output,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);poll=selectors.DefaultSelector()
  for name,pipe in(('stdout',process.stdout),('stderr',process.stderr)):os.set_blocking(pipe.fileno(),False);poll.register(pipe,selectors.EVENT_READ,name)
  while poll.get_map():
   if time.monotonic()-started>1800:
    actions.append('SIGKILL owned diagnostic process group at1800');os.killpg(process.pid,signal.SIGKILL);process.wait();raise TimeoutError('actual reader outer1800-second deadline')
   for key,mask in poll.select(0.25):
    block=os.read(key.fileobj.fileno(),65536)
    if block:streams[key.data].write(block);sizes[key.data]+=len(block)
    else:EOF[key.data]=True;poll.unregister(key.fileobj);key.fileobj.close()
  code=process.wait(timeout=5);poll.close()
 except BaseException:
  error=traceback.format_exc()
  if process is not None and process.poll()is None:os.killpg(process.pid,signal.SIGKILL);code=process.wait()
 finally:
  for stream in streams.values():stream.flush();os.fsync(stream.fileno());stream.close()
 terminal={'pid':process.pid if process else None,'returncode':code,'reaped':process is not None and process.poll()is not None,'elapsed_seconds':time.monotonic()-started,'EOF':EOF,'stream_bytes':sizes,'stream_pins':{k:pin((a.output/(k+'.bin')).read_bytes())for k in EOF},'failure':error,'termination_actions':actions,'formal_aggregate_MemoryMax_gate_observed':False,'native_executed':False,'Torch_executed':False};save(a.output/'TERMINAL.json',terminal);print(json.dumps(terminal,sort_keys=True),flush=True);return int(code!=0 or error is not None or not all(EOF.values()))
if __name__=='__main__':raise SystemExit(main())
