#!/usr/bin/env python3
"""Materialize immutable Git inputs on the configured desktop, then execute exact2743."""
import ast,base64,concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
REPOSITORY='TrillionniumFoundation/HeptaTorch'
CONFIG_PIN={"bytes":29106,"sha256":"e33219255d5d0796babc76a2a5b681b94d228051f23a4faf0cb198cc400ee6e4","blob":"101131375565c2b88cdff36d65649639fad8ef31"}
ROOT=Path('/data/heptatorch-root26f138-r33-native2743')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def need(value,message):
 if not value:raise AssertionError(message)
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def fetch(want,directory):
 command=['/usr/bin/gh','api','repos/'+REPOSITORY+'/git/blobs/'+want['blob']]
 started=time.monotonic()
 with (directory/'stdout.json').open('xb') as out,(directory/'stderr').open('xb') as err:
  child=subprocess.Popen(command,stdout=out,stderr=err)
  code=child.wait(timeout=180)
 stdout=(directory/'stdout.json').read_bytes();stderr=(directory/'stderr').read_bytes()
 receipt=dict(argv=command,pid=child.pid,exit_code=code,elapsed_seconds=time.monotonic()-started,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,environment_policy='unchanged actual inherited host environment; values not read or recorded')
 (directory/'process.json').write_bytes(encode(receipt))
 need(code==0 and not stderr,'whole original gh response and clean process completion')
 value=json.loads(stdout)
 need(value['sha']==want['blob'] and value['encoding']=='base64','explicit immutable Git response')
 raw=base64.b64decode(''.join(value['content'].split()),validate=True)
 got=pin(raw)
 need(got=={key:want[key] for key in ('bytes','sha256','blob')},'complete pinned Git bytes')
 need(value['size']==len(raw),'complete reported Git size')
 return raw,receipt
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual unoptimized isolated bootstrap')
 need(sys.version_info[:2]==(3,12),'actual operator Python3.12')
 ROOT.mkdir(parents=True,exist_ok=False)
 (ROOT/'git-transport').mkdir()
 initial=ROOT/'git-transport/config';initial.mkdir()
 raw,_=fetch(CONFIG_PIN,initial);config=json.loads(raw)
 need(config['host']=='desktop' and config['root']==str(ROOT) and config['repository']==REPOSITORY,'bounded operator target')
 (ROOT/'input-map.json').write_bytes(raw)
 groups=config['source_groups'];names=[row['path'] for rows in groups.values() for row in rows]
 need(len(names)==len(set(names)),'unique immutable repository inputs')
 work=[]
 for group,rows in groups.items():
  for row in rows:work.append((group,row))
 def one(item):
  group,row=item;relative=Path(row['path'])
  need(not relative.is_absolute() and '..' not in relative.parts,'contained source pathname')
  directory=ROOT/'git-transport'/group/relative;directory.mkdir(parents=True,exist_ok=False)
  body,receipt=fetch(row,directory)
  target=ROOT/'repository'/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as out:out.write(body)
  target.chmod(row['mode'])
  need(target.read_bytes()==body and target.stat().st_mode&0o777==row['mode'],'complete local readback and mode')
  return group,dict(row,local_path=str(target),complete_local_readback_equal=True,git_transport_process=receipt)
 results={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  for number,(group,row) in enumerate(pool.map(one,work),1):
   results.setdefault(group,[]).append(row)
   if number%16==0:print(json.dumps(dict(stage='whole-Git-materialization',files=number,total=len(work))),flush=True)
 for group,rows in results.items():
  (ROOT/(group+'-readback.json')).write_bytes(encode(dict(files=rows,complete_bytes=sum(x['bytes'] for x in rows),native_executed=False)))
 directory=ROOT/'git-transport/controller';directory.mkdir()
 controller,_=fetch(config['controller'],directory)
 controller_path=ROOT/'root-controller.py';controller_path.write_bytes(controller)
 for path in sorted((ROOT/'repository/tools/current_runtime/streamed_normal4_restore_v1').glob('*.py')):
  body=path.read_bytes();ast.parse(body);compile(body,str(path),'exec',dont_inherit=True,optimize=0)
 ast.parse(controller);compile(controller,str(controller_path),'exec',dont_inherit=True,optimize=0)
 (ROOT/'bootstrap-source-compile.json').write_bytes(encode(dict(status='PASS_ALL93_IMMUTABLE_SOURCE_BYTES_AND_ACTUAL_PYTHON_COMPILE',files=len(work),controller=pin(controller),actual_python=sys.version)))
 command=[sys.executable,'-I','-S','-B',str(controller_path)]
 started=time.monotonic()
 with (ROOT/'controller.stdout').open('xb') as out,(ROOT/'controller.stderr').open('xb') as err:
  child=subprocess.Popen(command,stdout=out,stderr=err,cwd=ROOT/'repository')
  code=child.wait(timeout=7200)
 (ROOT/'controller-process.json').write_bytes(encode(dict(argv=command,pid=child.pid,exit_code=code,elapsed_seconds=time.monotonic()-started,stdout=pin((ROOT/'controller.stdout').read_bytes()),stderr=pin((ROOT/'controller.stderr').read_bytes()),stdout_EOF=True,stderr_EOF=True)))
 print(json.dumps(dict(stage='actual-root-controller',exit_code=code,root=str(ROOT))),flush=True)
 return code
if __name__=='__main__':raise SystemExit(main())
