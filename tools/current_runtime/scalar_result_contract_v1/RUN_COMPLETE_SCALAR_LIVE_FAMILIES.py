#!/usr/bin/env python3
"""Supervise the complete Scalar live-family diagnostic and preserve every input/output."""
import argparse,hashlib,json,os,selectors,shutil,signal,subprocess,sys,time,traceback,zipfile
from pathlib import Path
INNER=1500
OUTER=1800
ARCHIVE_CAP=12*1024*1024
RESERVE=4*1024*1024
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,j):
 b=(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete durable report inverse')
def physical(p):
 s=p.lstat();need(p.is_file()and not p.is_symlink()and s.st_nlink==1,'whole ordinary input');raw=p.read_bytes();t=p.lstat();fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
 need(tuple(getattr(s,x)for x in fields)==tuple(getattr(t,x)for x in fields),'complete stable input')
 return {'path':str(p.resolve()),**pin(raw),'physical':[getattr(s,x)for x in fields]}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('observer','original-observer','owner-root','scalar-basis','population','family-overlay','reference-archive','binary','output','durable-archive'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--require-aggregate-memory-max',action='store_true');a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated actual supervisor')
 need(not a.output.exists()and not a.durable_archive.exists()and not a.durable_archive.with_suffix('.partial.zip').exists(),'fresh complete output and durable target')
 a.output.mkdir(parents=True);a.durable_archive.parent.mkdir(parents=True,exist_ok=True);out=a.output
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 initial_space=shutil.disk_usage(a.durable_archive.parent).free
 need(initial_space>=ARCHIVE_CAP+RESERVE,'at least16MiB persistent headroom before any child;12MiB complete archive plus4MiB reserve')
 argv=[sys.executable,'-I','-S','-B',str(a.observer)]
 for key in('original-observer','owner-root','scalar-basis','population','family-overlay','reference-archive','binary'):argv.extend(['--'+key,str(getattr(a,key.replace('-','_')))])
 argv.extend(['--output',str(out/'native')])
 if a.require_aggregate_memory_max:argv.append('--require-aggregate-memory-max')
 env={k:v for k,v in os.environ.items()if k not in('PYTHONPATH','PYTHONHOME')};env.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
 singles={'observer.py':a.observer,'scalar-basis.py':a.scalar_basis,'population.py':a.population,'family-overlay.py':a.family_overlay,'reference.zip':a.reference_archive,'heptatorch':a.binary,'supervisor.py':Path(__file__)}
 inputs={}
 for label,path in singles.items():inputs['inputs/'+label]=physical(path)
 for label,root in(('original-observer',a.original_observer),('owner-root',a.owner_root)):
  for path in sorted(root.rglob('*')):
   if path.is_file():inputs['inputs/'+label+'/'+path.relative_to(root).as_posix()]=physical(path)
 request={'schema':'heptatorch.scalar-result.live-family-actual-request.v1','argv':argv,'cwd':str(out.resolve()),'environment_overrides':{k:env[k]for k in('PYTHONDONTWRITEBYTECODE','OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},'stdin':'closed /dev/null','inner_seconds':INNER,'outer_seconds':OUTER,'nice':os.getpriority(os.PRIO_PROCESS,0),'aggregate4GiB_required':a.require_aggregate_memory_max,'local_address_space_limit_substitution':False,'persistent_space_before':initial_space,'archive_cap':ARCHIVE_CAP,'reserve':RESERVE,'inputs':inputs}
 dump(out/'REQUEST.json',request);started=time.monotonic();child=None;failure=None;exit_code=None;eof={'stdout':False,'stderr':False};totals={'stdout':0,'stderr':0};actions=[]
 streams={name:(out/(name+'.bin')).open('xb')for name in eof}
 try:
  child=subprocess.Popen(argv,cwd=out,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);selector=selectors.DefaultSelector()
  for name,pipe in(('stdout',child.stdout),('stderr',child.stderr)):os.set_blocking(pipe.fileno(),False);selector.register(pipe,selectors.EVENT_READ,name)
  while selector.get_map():
   if time.monotonic()-started>=OUTER:
    actions.append('SIGTERM owned child process group at outer deadline');os.killpg(child.pid,signal.SIGTERM)
    try:child.wait(timeout=5)
    except subprocess.TimeoutExpired:actions.append('SIGKILL owned child process group after5seconds');os.killpg(child.pid,signal.SIGKILL);child.wait()
    failure='outer1800-second deadline'
   for key,mask in selector.select(0.25):
    block=os.read(key.fileobj.fileno(),65536)
    if block:streams[key.data].write(block);totals[key.data]+=len(block)
    else:eof[key.data]=True;selector.unregister(key.fileobj);key.fileobj.close()
   if failure and time.monotonic()-started>OUTER+15:raise TimeoutError('complete EOF unavailable after owned process-group termination')
  selector.close();exit_code=child.wait(timeout=5)
 except BaseException:
  failure=(failure or '')+'\n'+traceback.format_exc()
  if child is not None and child.poll()is None:
   try:os.killpg(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   exit_code=child.wait()
 finally:
  for f in streams.values():f.flush();os.fsync(f.fileno());f.close()
 terminal={'schema':'heptatorch.scalar-result.live-family-actual-terminal.v1','pid':child.pid if child else None,'returncode':exit_code,'reaped':child is not None and child.poll()is not None,'elapsed_seconds':time.monotonic()-started,'EOF':eof,'stream_bytes':totals,'stream_pins':{n:pin((out/(n+'.bin')).read_bytes())for n in eof},'termination_actions':actions,'failure':failure,'actual_inner_seconds':INNER,'actual_outer_seconds':OUTER,'aggregate4GiB_required':a.require_aggregate_memory_max,'native_or_Torch_results_inherited':False}
 dump(out/'TERMINAL.json',terminal)
 for name,w in inputs.items():need(physical(Path(w['path']))==w,'all complete physical source and native inputs unchanged')
 partial=a.durable_archive.with_suffix('.partial.zip')
 with zipfile.ZipFile(partial,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for path in sorted(out.rglob('*')):
   if path.is_file():need(not path.is_symlink(),'ordinary complete result');z.write(path,'output/'+path.relative_to(out).as_posix())
  for name,w in inputs.items():z.write(w['path'],name)
 need(partial.stat().st_size<=ARCHIVE_CAP,'complete archive within12MiB reservation; oversized unique partial retained')
 members=[]
 with zipfile.ZipFile(partial)as z:
  infos=z.infolist();need(len({i.filename for i in infos})==len(infos),'unique whole archive names')
  for i in infos:
   raw=z.read(i);need(len(raw)==i.file_size,'every complete archive member CRC and EOF')
   members.append({'path':i.filename,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'CRC32':i.CRC,'compressed_bytes':i.compress_size})
 archive_pin=pin(partial.read_bytes());os.replace(partial,a.durable_archive)
 need(pin(a.durable_archive.read_bytes())==archive_pin,'whole durable archive inverse');census={'schema':'heptatorch.scalar-result.live-family-complete-archive-census.v1','archive':{'path':str(a.durable_archive),**archive_pin},'members':members,'member_count':len(members),'decoded_bytes':sum(x['bytes']for x in members),'all_full_member_CRC_SHA256_GitSHA_EOF':True,'terminal':terminal,'runtime_qualified':False}
 dump(a.durable_archive.with_suffix('.census.json'),census)
 print(json.dumps({'archive':census['archive'],'members':len(members),'decoded_bytes':census['decoded_bytes'],'returncode':exit_code,'complete_EOF':eof,'failure':failure}),flush=True)
 return int(exit_code!=0 or failure is not None or not all(eof.values()))
if __name__=='__main__':raise SystemExit(main())
