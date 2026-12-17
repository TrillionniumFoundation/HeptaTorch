#!/usr/bin/env python3
"""Continue only missing immutable source transport after a terminal network failure."""
import ast,base64,concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path('/data/heptatorch-root26f138-r33-native2743')
REPOSITORY='TrillionniumFoundation/HeptaTorch'
CONFIG_PIN={'bytes':29106,'sha256':'e33219255d5d0796babc76a2a5b681b94d228051f23a4faf0cb198cc400ee6e4','blob':'101131375565c2b88cdff36d65649639fad8ef31'}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 with path.open('xb') as stream:stream.write(raw)
def fetch(want,directory):
 directory.mkdir(parents=True,exist_ok=False)
 command=['/usr/bin/gh','api','repos/'+REPOSITORY+'/git/blobs/'+want['blob']]
 attempts=[]
 for attempt in range(3):
  current=directory/('attempt-'+str(attempt));current.mkdir()
  started=time.monotonic();timed_out=False
  with (current/'stdout.json').open('xb') as out,(current/'stderr').open('xb') as err:
   child=subprocess.Popen(command,stdout=out,stderr=err)
   try:code=child.wait(timeout=180)
   except subprocess.TimeoutExpired:
    timed_out=True;child.kill();code=child.wait(timeout=30)
  stdout=(current/'stdout.json').read_bytes();stderr=(current/'stderr').read_bytes()
  receipt=dict(argv=command,pid=child.pid,exit_code=code,elapsed_seconds=time.monotonic()-started,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,timed_out=timed_out,forced_cleanup=timed_out,environment_policy='unchanged inherited environment; credential values not read or logged')
  put(current/'process.json',encode(receipt));attempts.append(receipt)
  if code==0 and not stderr and not timed_out:
   value=json.loads(stdout)
   need(value['sha']==want['blob'] and value['encoding']=='base64','immutable complete response')
   raw=base64.b64decode(''.join(value['content'].split()),validate=True)
   need(pin(raw)=={k:want[k] for k in ('bytes','sha256','blob')} and value['size']==len(raw),'whole input bytes')
   return raw,attempts
  # Retrying requires a completed recorded transport process. No numerical process is retried.
  if timed_out:raise RuntimeError('bounded transport timed out after terminal cleanup; retained all actual logs')
 raise RuntimeError('three terminal transport failures retained; no native process started')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I-S-B')
 need(sys.version_info[:2]==(3,12),'actual operator Python3.12')
 need(ROOT.is_dir() and not (ROOT/'actual').exists(),'existing source-only failed stage; native never started')
 initial=(ROOT/'input-map.json').read_bytes();need(pin(initial)==CONFIG_PIN,'entire immutable original input map')
 config=json.loads(initial);groups=config['source_groups']
 need(config['root']==str(ROOT) and config['host']=='desktop','bounded same configured host root')
 stage=ROOT/'git-transport-continuation-v3';stage.mkdir(exist_ok=False)
 work=[(group,row) for group,rows in groups.items() for row in rows]
 need(len(work)==93,'all original93 logical source inputs')
 def one(item):
  group,row=item;relative=Path(row['path'])
  need(not relative.is_absolute() and '..' not in relative.parts,'contained source path')
  target=ROOT/'repository'/relative;existing=target.exists()
  if existing:
   need(target.is_file() and not target.is_symlink(),'regular original source')
   raw=target.read_bytes();attempts=[]
  else:
   raw,attempts=fetch(row,stage/group/relative)
   target.parent.mkdir(parents=True,exist_ok=True);put(target,raw);target.chmod(row['mode'])
  need(pin(raw)=={k:row[k] for k in ('bytes','sha256','blob')},'complete existing or recovered input')
  need(target.read_bytes()==raw and target.stat().st_mode&0o777==row['mode'],'whole local readback and original mode')
  return group,dict(row,local_path=str(target),complete_local_readback_equal=True,reused_existing_complete_file=existing,new_complete_transport_attempts=attempts)
 results={};complete=0
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for group,row in pool.map(one,work):
   complete+=1;results.setdefault(group,[]).append(row)
   if complete%16==0:print(json.dumps(dict(stage='continue-missing-only',complete=complete,total=len(work))),flush=True)
 for group,rows in results.items():
  put(ROOT/(group+'-readback.json'),encode(dict(files=rows,complete_bytes=sum(r['bytes'] for r in rows),native_executed=False,source_only_transport_continuation=True)))
 raw,attempts=fetch(config['controller'],stage/'controller')
 put(ROOT/'root-controller.py',raw)
 ast.parse(raw);compile(raw,str(ROOT/'root-controller.py'),'exec',dont_inherit=True,optimize=0)
 for path in (ROOT/'repository/tools/current_runtime/streamed_normal4_restore_v1').glob('*.py'):
  body=path.read_bytes();ast.parse(body);compile(body,str(path),'exec',dont_inherit=True,optimize=0)
 report=dict(status='PASS_ALL93_COMPLETE_IMMUTABLE_INPUTS_ONLY',files=93,reused=sum(r['reused_existing_complete_file'] for rows in results.values() for r in rows),retrieved=sum(not r['reused_existing_complete_file'] for rows in results.values() for r in rows),original_failed_transport_retained=True,original_controller=config['controller'],controller_transport_attempts=attempts,native_executed=False,Torch_executed=False,actual_python=sys.version)
 put(ROOT/'transport-continuation-v3-report.json',encode(report))
 print(json.dumps({k:report[k] for k in ('status','files','reused','retrieved','native_executed')},sort_keys=True),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
