#!/usr/bin/env python3
"""Admission for the actual same-run formal SavedADleaf60001 image, without native execution."""
from pathlib import Path
import hashlib,json,os,stat,sys,types
SOURCE={'bytes': 7169339, 'git_blob_sha1': '317302cb5440a1c40785e44c04822de3d4fba1f6', 'sha256': '39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb'}
REBIND={'bytes': 23769, 'sha256': '49788577bbf73d5bd06f12e54d8b1acf17869e410fa9f17f432672c1d9c04a42', 'git_blob_sha1': 'f7f93b0ccb01ea9cee813741e80242b317b2f82b'}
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
 rebinder=module(rebind_path,REBIND,'saved_adleaf60001_main2296_full_original_formal_rebind')
 result=rebinder.inspect(repository,source,first,second,pair_path)
 need(result==json.loads(original_pair),'unabridged original SOURCE and dual-cold report')
 need(result['source']==SOURCE and result['functions']==2296
      and result['units_per_build']==42 and result['compile_link_processes']==86
      and result['equal_complete_artifacts']==132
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
 return dict(schema='heptatorch.saved_adleaf60001_main2296.actual-formal-execution-context.v1',
  repository=str(repository),formal_source=str(Path(source).resolve(strict=True)),
  first=str(Path(first).resolve(strict=True)),second=str(Path(second).resolve(strict=True)),
  pair_path=str(Path(pair_path).resolve(strict=True)),source=SOURCE,elf=elf,
  complete_receipts=receipts,full_pair=result,native_executed=False,Torch_executed=False)
def binding_from_context(value):
 return dict(schema='heptatorch.saved_adleaf60001_main2296.original20.execution-binding.v1',state=STATE,
  repository=value['repository'],formal_source=value['formal_source'],first=value['first'],
  second=value['second'],pair_path=value['pair_path'],source=SOURCE,
  actual_elf={k:value['elf'][k]for k in ('bytes','sha256','git_blob_sha1')},
  complete_receipts=value['complete_receipts'],formal_functions=2296,units=42,
  dual_compile_link_processes=86,complete_artifacts=132,original_cases=20,
  full_native_reference_comparison=None,numerical_success_not_predicted=True)
def bind(build,binding_path):
 raw,binding_meta=read(binding_path);bound=json.loads(raw)
 need(bound.get('schema')=='heptatorch.saved_adleaf60001_main2296.original20.execution-binding.v1'
      and bound.get('state')==STATE,'only actual same-run SOURCE/cold can activate the native capture')
 need(Path(build).resolve(strict=True)==Path(bound['first']),'exact admitted first cold root')
 local=Path(__file__).resolve().parent
 actual=context(bound['repository'],bound['formal_source'],bound['first'],bound['second'],
                bound['pair_path'],local/'formal_rebind.py')
 need(binding_from_context(actual)==bound,'all actual execution slots, complete receipts and physical facts remain exact')
 need(read(binding_path)==(raw,binding_meta),'stage authority unchanged')
 return Path(actual['elf']['path']),dict(schema='heptatorch.saved_adleaf60001_main2296.original20.current-admission.v1',
  actual_context=actual,execution_binding=binding_meta,current_physical_observation=True,
  historical_inode_is_not_fabricated_from_restored_files=True)
