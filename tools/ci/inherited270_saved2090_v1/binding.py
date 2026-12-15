#!/usr/bin/env python3
"""Bind the actual2090 formal SOURCE, both cold builds and original270 image.

The actual image is discovered from the same-run original pair, then frozen in
an exclusive activation file. No old ELF pin or diagnostic result activates it.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=6586178,sha256='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df',git_blob_sha1='f2cd1aca73386a500e13656e6d0cb3c2eb06046a')
REBIND=dict(bytes=23635,sha256='ad9f7861ec8b3805c8be805513c2d698210410e2d112a694e6a448dd61708ea7',git_blob_sha1='65cf476e394af5d64d8b2e7ea8e7f38d8b946eb6')
STATE='BOUND_FROM_COMPLETE_SAME_RUN_2090_SOURCE_AND_DUAL_COLD'

def need(ok, rule):
    if not ok:
        raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def signature(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def read(path, expected=None):
    path=Path(os.path.abspath(path))
    need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical complete input')
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'single-link ordinary complete input')
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb') as stream:
        need(signature(os.fstat(stream.fileno()))==signature(before),'original opened input identity')
        raw=stream.read()
        need(stream.read(1)==b'' and signature(os.fstat(stream.fileno()))==signature(before),'whole opened input through EOF')
    need(signature(path.lstat())==signature(before) and len(raw)==before.st_size,'stable full pathname identity')
    value=pin(raw)
    if expected is not None:
        target={'sha256':expected} if isinstance(expected,str) else expected
        need(all(value[k]==v for k,v in target.items() if k in value),'entire fixed input')
    return raw,dict(path=str(path),**value,mode=stat.S_IMODE(before.st_mode),physical=signature(before))

def module(path, name, expected):
    raw,_=read(path,expected)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec); sys.modules[name]=value
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value

def context(repository, formal_source, first, second, pair_path, expected_pair_sha256):
    repository=Path(os.path.abspath(repository))
    need(repository.resolve(strict=True)==repository and HERE.parents[2]==repository,
         'actual canonical source checkout and independent270 helper path')
    pair_raw,pair_record=read(pair_path,expected_pair_sha256)
    rebinder=module(HERE/'formal_rebind.py','inherited270_saved2090_frozen_complete_pair_reader',REBIND)
    actual=rebinder.inspect(repository,formal_source,first,second,pair_path)
    need(actual==json.loads(pair_raw) and actual['source']==SOURCE
         and actual['functions']==2090 and actual['units_per_build']==38
         and actual['compile_link_processes']==78 and actual['equal_complete_artifacts']==120
         and actual['candidate_executed'] is False and actual['runtime_qualified'] is False,
         'entire same-run formal SOURCE and both120-artifact cold reports')
    binary=Path(first).resolve(strict=True)/'native/heptatorch'
    image,elf=read(binary)
    need(image.startswith(b'\x7fELF') and 0<len(image)<=8<<20 and elf['mode']==0o500
         and actual['native']=={k:elf[k] for k in ('bytes','sha256')}
         and actual['actual_native_artifact_records'][0]['heptatorch']==elf,
         'actual complete first ELF including its original full physical identity')
    receipts={name:read(path)[1] for name,path in (
        ('source',Path(formal_source)/'report.json'),('first',Path(first)/'report.json'),
        ('second',Path(second)/'report.json'),('pair',Path(pair_path)))}
    need(read(pair_path)==(pair_raw,pair_record),'original pair unchanged after whole rebind')
    cold=json.loads(read(Path(first)/'report.json')[0])
    cold_python=cold['stages'][0]['command'][0]
    need(Path(cold_python).is_absolute() and str(Path(cold_python).resolve(strict=True))==cold['interpreter'],
         'real original absolute cold Python invocation')
    cold_python_record=read(Path(cold_python).resolve(strict=True))[1]
    return dict(cold_python=cold_python,cold_interpreter=cold['interpreter'],cold_python_version=cold['python'],
        cold_python_record=cold_python_record,repository=str(repository),formal_source=str(Path(formal_source).resolve(strict=True)),
        first=str(Path(first).resolve(strict=True)),second=str(Path(second).resolve(strict=True)),
        pair_path=str(Path(pair_path).resolve(strict=True)),source=SOURCE,actual_elf=elf,
        complete_receipts=receipts,full_pair=actual)

def activation(value):
    return dict(schema='heptatorch.inherited270.saved2090.actual-execution-binding.v1',state=STATE,
        repository=value['repository'],formal_source=value['formal_source'],first=value['first'],
        second=value['second'],pair_path=value['pair_path'],source=SOURCE,
        cold_python=value['cold_python'],cold_interpreter=value['cold_interpreter'],
        cold_python_version=value['cold_python_version'],cold_python_record=value['cold_python_record'],
        actual_elf={k:value['actual_elf'][k] for k in ('bytes','sha256','git_blob_sha1')},
        complete_receipts=value['complete_receipts'],functions=2090,units_per_build=38,
        dual_compile_link_processes=78,complete_artifacts=120,
        inherited_group='base270',cases=270,frames=284,native_sessions=270,
        original_refusal_pairs=14,oracle_provenance_checks=11,
        actual_original270=None,all35_groups_qualified=False,F64_view1124_qualified=False,
        default_runtime_changed=False,original_public_state283='OPEN_UNCHANGED')

def checked_bind(path,expected,bind):
    raw,current=read(path,expected)
    need(bind(Path(path),current['sha256'])==raw,'same full input in original270 tracker')
    return raw,current

def replay_context(bound,binding_path,config_path,expected_tools,bind):
    """Never impersonate the cold interpreter inside the private Torch process."""
    if (str(sys.executable)==bound['cold_python'] and sys.version==bound['cold_python_version']
            and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        value=context(bound['repository'],bound['formal_source'],bound['first'],bound['second'],
                      bound['pair_path'],bound['complete_receipts']['pair']['sha256'])
        need(activation(value)==bound,'whole direct original cold-interpreter replay')
        return value
    config_raw,config_record=checked_bind(config_path,expected_tools['config.json'],bind)
    config=json.loads(config_raw)
    need(config['schema']=='heptatorch.inherited270.saved2090.preparation-config.v1',
         'explicit original270 recheck source contract')
    repository=Path(bound['repository'])
    cold_python=Path(bound['cold_python'])
    need(str(cold_python.resolve(strict=True))==bound['cold_interpreter']
         and read(cold_python.resolve(strict=True))[1]==bound['cold_python_record'],
         'same whole original cold interpreter, no substituted private interpreter')
    supervisor_path=repository/'tests/current_runtime_process.py'
    process=module(supervisor_path,'inherited270_original_readonly_supervisor',
                   config['repository_inputs']['tests/current_runtime_process.py'])
    checked_bind(supervisor_path,config['repository_inputs']['tests/current_runtime_process.py'],bind)
    checked_bind(HERE/'recheck.py',expected_tools['recheck.py'],bind)
    parent=Path(bound['pair_path']).parent.parent
    need(parent.resolve(strict=True)==parent and not parent.is_relative_to(repository)
         and all(not parent.is_relative_to(Path(bound[k]))for k in ('formal_source','first','second')),
         'new recheck outputs outside the frozen source, both cold directories and repository')
    directory=Path(tempfile.mkdtemp(prefix='original270-admission-',dir=parent))
    process_output=directory/'process';process_output.mkdir()
    output=directory/'result.json'
    binding_raw,binding_record=read(binding_path)
    command=[bound['cold_python'],'-I','-S','-B',str(HERE/'recheck.py'),
        '--repository',str(repository),'--binding',str(binding_path),
        '--expected-binding-sha256',pin(binding_raw)['sha256'],'--config',str(config_path),
        '--expected-config-sha256',config_record['sha256'],'--output',str(output)]
    actual=process.execute(command,process_output,1800,cwd=repository)
    runner_raw,_=checked_bind(process_output/'runner.json',None,bind)
    need(json.loads(runner_raw)==actual and actual['argv']==command
         and actual['timeout_seconds']==1800 and actual['started'] is True and actual['exit_code']==0
         and actual['stdout_EOF'] is True and actual['stderr_EOF'] is True
         and actual['stderr_bytes']==0 and not actual.get('timed_out')
         and not actual.get('forced_cleanup') and not actual.get('execution_error')
         and not actual.get('error') and not actual.get('cleanup_errors')
         and not actual.get('running_descendants_after_cleanup'),
         'real original cold-Python read-only child, full exit/EOF and unchanged outer270 deadline')
    for stream in ('stdout','stderr'):
        raw,_=checked_bind(process_output/('runner.'+stream),actual[stream+'_sha256'],bind)
        need(len(raw)==actual[stream+'_bytes'],'complete original read-only child stream')
    result_raw,result_record=checked_bind(output,None,bind)
    receipt=json.loads(read(process_output/'runner.stdout')[0])
    result=json.loads(result_raw)
    need(receipt==dict(status='PASS_COMPLETE_FORMAL_PAIR_READ_ONLY',result=result_record)
         and result['schema']=='heptatorch.inherited270.saved2090.readonly-context.v1'
         and result['status']=='PASS_COMPLETE_FORMAL_PAIR_READ_ONLY'
         and result['argv']==command[4:]
         and result['orig_argv']==command and result['interpreter']==bound['cold_interpreter']
         and result['python']==bound['cold_python_version']
         and result['original_binding_sha256']==pin(binding_raw)['sha256']
         and result['candidate_executed'] is False and result['Torch_executed'] is False
         and activation(result['complete_actual_context'])==bound,
         'whole child proof and truthful original argv, without fake execution metadata')
    need(read(binding_path)==(binding_raw,binding_record),'original activation unchanged through child')
    return result['complete_actual_context']

def admit_context(directory,bind,binding_path,expected_tools):
    directory=Path(directory).resolve(strict=True)
    raw,binding_record=checked_bind(binding_path,None,bind);bound=json.loads(raw)
    need(bound.get('schema')=='heptatorch.inherited270.saved2090.actual-execution-binding.v1'
         and bound.get('state')==STATE,'only own formal SOURCE and dual-cold activate original270')
    need(directory==Path(bound['first'])/'native','exact first2090 native directory')
    for name,expected in expected_tools.items():checked_bind(HERE/name,expected,bind)
    actual=replay_context(bound,binding_path,HERE/'config.json',expected_tools,bind)
    need(activation(actual)==bound,'complete current original SOURCE and dual-cold activation')
    for name,expected in actual['full_pair']['complete_rechecked_records'].items():
        _,current=checked_bind(Path(name),expected,bind)
        need(current==expected,'whole actual input/stream/artifact identity and nanosecond record '+name)
    checked_bind(bound['pair_path'],bound['complete_receipts']['pair'],bind)
    source_bridge=module(HERE/'source_bridge.py','inherited270_full800_2044_2090_ancestry',expected_tools['source_bridge.py'])
    proof,bodies=source_bridge.verify(bound['repository'],bind)
    manifest_path=Path(bound['first'])/'partition/manifest.json'
    manifest_raw,_=checked_bind(manifest_path,None,bind)
    need(read(binding_path)==(raw,binding_record),'same original activation after full recheck')
    return dict(source_relation=proof,functions=len(bodies),actual_context=actual,
        manifest_path=manifest_path,manifest_raw=manifest_raw,manifest=json.loads(manifest_raw))
