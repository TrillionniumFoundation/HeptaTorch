#!/usr/bin/env python3
"""Preserve a fixed pure-reader diagnostic; no aggregate MemoryMax claim."""
import argparse,hashlib,json,os,selectors,shutil,signal,subprocess,sys,time,traceback
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole local diagnostic report inverse')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--script',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('arguments',nargs=argparse.REMAINDER);a=p.parse_args();need(not a.output.exists(),'fresh full local diagnostic');need(shutil.disk_usage(a.output.parent).free>=16777216,'original16MiB capture preflight');a.output.mkdir();source=a.output/'source';source.mkdir();rows=[]
 for path in sorted(a.package.rglob('*')):
  if not path.is_file():continue
  need(not path.is_symlink(),'ordinary full package source');relative=path.relative_to(a.package);raw=path.read_bytes();target=source/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);need(target.read_bytes()==raw,'every full source snapshot inverse');rows.append({'path':str(relative),**pin(raw)})
 selected=source/a.script.relative_to(a.package);body=selected.read_bytes();args=a.arguments[1:]if a.arguments[:1]==['--']else a.arguments;argv=[sys.executable,'-I','-S','-B',str(source/'NO_NATIVE_PROCESS_BOOTSTRAP.py'),'--script',str(selected),'--bytes',str(len(body)),'--sha256',pin(body)['sha256'],'--',*args];env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'};save(a.output/'REQUEST.json',{'argv':argv,'environment':env,'source':rows,'cwd':str(a.output),'outer_seconds':1800,'child_seconds':1500,'native_process_creation_denied_by_bootstrap':True,'formal_aggregate_MemoryMax_observed':False})
 started=time.monotonic();process=None;code=None;failure=None;EOF={'stdout':False,'stderr':False};sizes={k:0 for k in EOF};actions=[];streams={k:(a.output/(k+'.bin')).open('xb')for k in EOF}
 try:
  process=subprocess.Popen(argv,cwd=a.output,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);poll=selectors.DefaultSelector()
  for name,pipe in(('stdout',process.stdout),('stderr',process.stderr)):os.set_blocking(pipe.fileno(),False);poll.register(pipe,selectors.EVENT_READ,name)
  while poll.get_map():
   if time.monotonic()-started>1500:actions.append('SIGKILL owned pure-reader process group at1500');os.killpg(process.pid,signal.SIGKILL);process.wait();raise TimeoutError('actual pure-reader1500 deadline')
   for key,mask in poll.select(0.25):
    block=os.read(key.fileobj.fileno(),65536)
    if block:streams[key.data].write(block);sizes[key.data]+=len(block)
    else:EOF[key.data]=True;poll.unregister(key.fileobj);key.fileobj.close()
  code=process.wait(timeout=5);poll.close()
 except BaseException:
  failure=traceback.format_exc()
  if process is not None and process.poll()is None:os.killpg(process.pid,signal.SIGKILL);code=process.wait()
 finally:
  for stream in streams.values():stream.flush();os.fsync(stream.fileno());stream.close()
 terminal={'pid':process.pid if process else None,'returncode':code,'reaped':process is not None and process.poll()is not None,'elapsed_seconds':time.monotonic()-started,'EOF':EOF,'stream_bytes':sizes,'streams':{k:pin((a.output/(k+'.bin')).read_bytes())for k in EOF},'failure':failure,'termination_actions':actions,'formal_aggregate_MemoryMax_observed':False,'native_executed':False,'Torch_executed':False};save(a.output/'TERMINAL.json',terminal);print(json.dumps(terminal,sort_keys=True),flush=True);return int(code!=0 or failure is not None or not all(EOF.values()))
if __name__=='__main__':raise SystemExit(main())
