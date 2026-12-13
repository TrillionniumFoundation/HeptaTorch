#!/usr/bin/env python3
"""Install one exact frozen finite3 source package and run its source-only gate."""
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
Q=B/'HeptaTorch/tools/current_runtime/data_alias1493_fixed3_qualification_v1'
O=B/'tensor-data-alias1493-fixed3-qualification-v1/source-v1'
PAYLOAD=B/'continuation-inputs/data-alias1493-fixed3-qualification-source-payload-v1.json'

def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,'duplicate JSON key');result[key]=value
 return result
def read(path,expected=None,size=None,mode=None):
 path=Path(path)
 for component in(path,*path.parents):need(not component.is_symlink(),'no symlinked fixed source path')
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link whole source')
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size,'stable complete physical source')
 need(expected is None or sha(raw)==expected,'whole physical source SHA')
 need(size is None or len(raw)==size,'whole physical source size')
 need(mode is None or stat.S_IMODE(a.st_mode)==mode,'whole physical source mode')
 return raw
def deny(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp',
              'resource.prlimit','resource.setrlimit'):
  raise RuntimeError('source-only installer refuses process execution or resource changes')
 if event=='import'and args and(args[0]=='torch'or args[0].startswith('torch.')):
  raise RuntimeError('source-only installer refuses Torch')

def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site
      and sys.dont_write_bytecode and not sys.flags.optimize and __debug__,'fixed isolated Python3.12')
 os.umask(0o077);sys.addaudithook(deny)
 cfg_raw=sys.stdin.buffer.read(1048577)
 need(len(sys.argv)==2 and len(cfg_raw)<=1048576 and sha(cfg_raw)==sys.argv[1],'one exact whole bounded configuration')
 cfg=json.loads(cfg_raw,object_pairs_hook=unique)
 need(set(cfg)=={'schema','package','output','source_contract_sha256','source_manifest_sha256','payload'}
      and cfg['schema']=='heptatorch.data-alias1493.fixed3-source-install-config.v1'
      and cfg['package']==str(Q)and cfg['output']==str(O),'fixed source-only install namespace')
 pin=cfg['payload']
 need(set(pin)=={'path','bytes','sha256','mode'}and pin['path']==str(PAYLOAD)and pin['mode']==0o600
      and type(pin['bytes'])is int and 0<pin['bytes']<=8*(1<<20),'exact one bounded complete payload')
 raw=read(PAYLOAD,pin['sha256'],pin['bytes'],pin['mode'])
 payload=json.loads(raw,object_pairs_hook=unique)
 need(set(payload)=={'schema','package','source_contract_sha256','files'}
      and payload['schema']=='heptatorch.data-alias1493.fixed3-source-payload.v1'
      and payload['package']==str(Q)and payload['source_contract_sha256']==cfg['source_contract_sha256'],
      'complete immutable payload identity')
 files=payload['files']
 need(type(files)is dict and 'source-contract.json'in files and 'source-manifest.json'in files,
      'complete frozen source and manifest')
 manifest=json.loads(files['source-manifest.json']['text'],object_pairs_hook=unique)
 contract=json.loads(files['source-contract.json']['text'],object_pairs_hook=unique)
 need(manifest['schema']=='heptatorch.data-alias1493.fixed3-package-manifest.v1'
      and set(files)==set(manifest['files'])|{'source-manifest.json'}
      and set(contract['local_inputs'])|{'source-contract.json'}==set(manifest['files'])
      and sha(files['source-contract.json']['text'].encode())==cfg['source_contract_sha256']
      and sha(files['source-manifest.json']['text'].encode())==cfg['source_manifest_sha256'],
      'every complete frozen source contract and manifest row')
 for name,row in files.items():
  relative=Path(name);body=row['text'].encode()
  need(type(name)is str and name and str(relative)==name and not relative.is_absolute()
       and '..'not in relative.parts and '\\'not in name,'normalized relative source filename')
  need(set(row)=={'bytes','sha256','git_blob_sha1','mode','text'}
       and row['bytes']==len(body)and row['sha256']==sha(body)and row['git_blob_sha1']==git(body)
       and row['mode']==0o600,'whole frozen file identity '+name)
  if name!='source-manifest.json':
   need({k:row[k]for k in('bytes','sha256','git_blob_sha1','mode')}==manifest['files'][name],
        'complete manifest file binding '+name)
  if name not in('source-contract.json','source-manifest.json'):
   need(manifest['files'][name]==contract['local_inputs'][name],'complete contract file binding '+name)
  if name.endswith('.py'):compile(body,str(Q/name),'exec',dont_inherit=True,optimize=0)
 need(not Q.exists()and not O.exists(),'fresh source package and fresh SOURCE evidence output')
 for parent in(Q.parent,*Q.parent.parents):need(not parent.is_symlink(),'unchanged ordinary source parents')
 Q.mkdir(parents=True,exist_ok=False)
 for name,row in files.items():
  path=Q/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb')as stream:stream.write(row['text'].encode())
  path.chmod(0o600)
  need(read(path,row['sha256'],row['bytes'],row['mode'])==row['text'].encode(),
       'whole create-only source readback '+name)
 need(read(PAYLOAD,pin['sha256'],pin['bytes'],pin['mode'])==raw,'whole input payload unchanged after installation')
 sys.path.insert(0,str(Q))
 code=read(Q/'source_controller.py',contract['local_inputs']['source_controller.py']['sha256'])
 module=types.ModuleType('fixed3_source_controller');module.__file__=str(Q/'source_controller.py')
 sys.modules[module.__name__]=module
 exec(compile(code,module.__file__,'exec',dont_inherit=True,optimize=0),module.__dict__)
 return module.main(cfg['source_contract_sha256'],O,pin)

if __name__=='__main__':raise SystemExit(main())
