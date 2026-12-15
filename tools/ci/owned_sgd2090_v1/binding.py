#!/usr/bin/env python3
"""Bind the actual2090 formal SOURCE, both cold builds and exact owned-SGD image.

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
         'actual canonical source checkout and owned-SGD helper path')
    pair_raw,pair_record=read(pair_path,expected_pair_sha256)
    rebinder=module(HERE/'formal_rebind.py','owned_sgd2090_frozen_complete_pair_reader',REBIND)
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
    return dict(repository=str(repository),formal_source=str(Path(formal_source).resolve(strict=True)),
        first=str(Path(first).resolve(strict=True)),second=str(Path(second).resolve(strict=True)),
        pair_path=str(Path(pair_path).resolve(strict=True)),source=SOURCE,actual_elf=elf,
        complete_receipts=receipts,full_pair=actual)

def activation(value):
    return dict(schema='heptatorch.owned-sgd2090.actual-execution-binding.v1',state=STATE,
        repository=value['repository'],formal_source=value['formal_source'],first=value['first'],
        second=value['second'],pair_path=value['pair_path'],source=SOURCE,
        actual_elf={k:value['actual_elf'][k] for k in ('bytes','sha256','git_blob_sha1')},
        complete_receipts=value['complete_receipts'],functions=2090,units_per_build=38,
        dual_compile_link_processes=78,complete_artifacts=120,original_reference_cases=24,
        selected_native_cases=16,original_schedules=5,scheduled_steps=288,
        actual_native16=None,actual_long5=None,actual_pure=None,actual_official_comparison=None,
        original_public_state283='OPEN_UNCHANGED',Version_exceptions_allowed=0)

def bind_build(directory, expected_build_sha256, inputs, binding_path, policy_path, expected_tools):
    raw,binding_record=read(binding_path)
    bound=json.loads(raw)
    need(bound.get('schema')=='heptatorch.owned-sgd2090.actual-execution-binding.v1'
         and bound.get('state')==STATE,'only real own SOURCE and dual-cold activate this candidate')
    directory=Path(directory).resolve(strict=True)
    need(directory==Path(bound['first'])/'native','exact first native output directory')
    for name,expected in expected_tools.items():
        inputs.bind(HERE/name,expected)
    actual=context(bound['repository'],bound['formal_source'],bound['first'],bound['second'],
                   bound['pair_path'],bound['complete_receipts']['pair']['sha256'])
    need(activation(actual)==bound,'all immutable actual activation fields and receipts remain equal')
    for name,expected in actual['full_pair']['complete_rechecked_records'].items():
        body=inputs.bind(Path(name),{k:expected[k] for k in ('bytes','sha256','git_blob_sha1')})
        _,current=read(Path(name))
        need(current==expected,'complete same current source/build/stream inode and nanosecond identity')
    inputs.bind(Path(bound['pair_path']),{k:bound['complete_receipts']['pair'][k] for k in ('bytes','sha256','git_blob_sha1')})
    inputs.bind(binding_path,pin(raw))
    source_bridge=module(HERE/'source_bridge.py','owned_sgd2090_complete_HIA_ancestry',expected_tools['source_bridge.py'])
    policy_raw=inputs.bind(policy_path,expected_tools['source-policy.json'])
    parent=inputs.bind(Path(bound['repository'])/source_bridge.PARENT,source_bridge.PARENT_PIN)
    candidate=inputs.bind(Path(bound['repository'])/source_bridge.CANDIDATE,SOURCE)
    proof,bodies=source_bridge.verify(parent,candidate,json.loads(policy_raw))
    report=inputs.json(directory/'build.json',expected_build_sha256)
    need(report['source_sha256']==SOURCE['sha256'] and report['native_sha256']==bound['actual_elf']['sha256']
         and report['native_bytes']==bound['actual_elf']['bytes'] and report['functions']==len(bodies)==2090
         and report['units_planned']==len(report['units'])==38 and len(report['processes'])==39,
         'same full2090 original build report, source and actual native image')
    need(read(binding_path)==(raw,binding_record) and inputs.recheck()==[],
         'full real source/cold/input bindings unchanged through admission')
    return report,bodies,proof
