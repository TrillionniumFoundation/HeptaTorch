#!/usr/bin/env python3
"""Admission for the actual same-run formal Saved2090 image, without native execution."""
from pathlib import Path
import hashlib,json,os,stat,sys,types
SOURCE={'bytes': 6586178, 'sha256': 'aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df', 'git_blob_sha1': 'f2cd1aca73386a500e13656e6d0cb3c2eb06046a'}
REBIND={'bytes': 23635, 'sha256': 'ad9f7861ec8b3805c8be805513c2d698210410e2d112a694e6a448dd61708ea7', 'git_blob_sha1': '65cf476e394af5d64d8b2e7ea8e7f38d8b946eb6'}
STATE='BOUND_FROM_COMPLETE_SAME_RUN_SOURCE_AND_DUAL_COLD'
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def physical(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path,expected=None):
 path=Path(os.path.abspath(path));need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical regular input')
 before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'single-link complete input')
 with path.open('rb')as stream:
  need(physical(os.fstat(stream.fileno()))==physical(before),'same complete opened input')
  raw=stream.read();need(physical(os.fstat(stream.fileno()))==physical(before),'same full input through EOF')
 need(physical(path.lstat())==physical(before)and len(raw)==before.st_size,'whole stable input')
 actual=pin(raw)
 if expected is not None:need(actual==expected,('entire three-field immutable input',str(path)))
 return raw,dict(path=str(path),**actual,mode=stat.S_IMODE(before.st_mode),physical=physical(before))
def module(path,expected,name):
 raw,_=read(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def context(repository,source,first,second,pair_path,rebind_path):
 repository=Path(repository).resolve(strict=True)
 original_pair,original_meta=read(pair_path)
 rebinder=module(rebind_path,REBIND,'saved2090_full_original_formal_rebind')
 result=rebinder.inspect(repository,source,first,second,pair_path)
 need(result==json.loads(original_pair),'unabridged original SOURCE and dual-cold report')
 need(result['source']==SOURCE and result['functions']==2090
      and result['units_per_build']==38 and result['compile_link_processes']==78
      and result['equal_complete_artifacts']==120
      and result['candidate_executed']is False and result['runtime_qualified']is False,
      'same finite source/cold, no inherited numerical credit')
 binary=Path(first).resolve(strict=True)/'native/heptatorch';raw,elf=read(binary)
 need(elf['mode']==0o500 and result['native']=={k:elf[k]for k in ('bytes','sha256')},
      'original pair uses exactly two ELF fields; complete executable separately has all three')
 need(result['actual_native_artifact_records'][0]['heptatorch']==
      dict(path=str(binary),**pin(raw),mode=elf['mode'],
           physical=[elf['physical'][0],elf['physical'][1],elf['physical'][2],elf['physical'][3],
                     elf['physical'][4],elf['physical'][5],elf['physical'][6]]),
      'actual formal pair binds this exact executable inode and complete bytes')
 receipts={name:read(path)[1]for name,path in (
  ('source',Path(source)/'report.json'),('first',Path(first)/'report.json'),
  ('second',Path(second)/'report.json'),('pair',Path(pair_path)))}
 need(read(pair_path)==(original_pair,original_meta),'pair stable throughout complete rebind')
 return dict(schema='heptatorch.saved2090.actual-formal-execution-context.v1',
  repository=str(repository),formal_source=str(Path(source).resolve(strict=True)),
  first=str(Path(first).resolve(strict=True)),second=str(Path(second).resolve(strict=True)),
  pair_path=str(Path(pair_path).resolve(strict=True)),source=SOURCE,elf=elf,
  complete_receipts=receipts,full_pair=result,native_executed=False,Torch_executed=False)
def binding_from_context(value):
 return dict(schema='heptatorch.saved2090.original36.execution-binding.v1',state=STATE,
  repository=value['repository'],formal_source=value['formal_source'],first=value['first'],
  second=value['second'],pair_path=value['pair_path'],source=SOURCE,
  actual_elf={k:value['elf'][k]for k in ('bytes','sha256','git_blob_sha1')},
  complete_receipts=value['complete_receipts'],formal_functions=2090,units=38,
  dual_compile_link_processes=78,complete_artifacts=120,original_cases=36,
  full_native_reference_comparison=None,numerical_success_not_predicted=True)
def bind(build,binding_path):
 raw,binding_meta=read(binding_path);bound=json.loads(raw)
 need(bound.get('schema')=='heptatorch.saved2090.original36.execution-binding.v1'
      and bound.get('state')==STATE,'only actual same-run SOURCE/cold can activate the native capture')
 need(Path(build).resolve(strict=True)==Path(bound['first']),'exact admitted first cold root')
 local=Path(__file__).resolve().parent
 actual=context(bound['repository'],bound['formal_source'],bound['first'],bound['second'],
                bound['pair_path'],local/'formal_rebind.py')
 need(binding_from_context(actual)==bound,'all actual execution slots, complete receipts and physical facts remain exact')
 need(read(binding_path)==(raw,binding_meta),'stage authority unchanged')
 return Path(actual['elf']['path']),dict(schema='heptatorch.saved2090.original36.current-admission.v1',
  actual_context=actual,execution_binding=binding_meta,current_physical_observation=True,
  historical_inode_is_not_fabricated_from_restored_files=True)
