#!/usr/bin/env python3
"""Execute full source-tag delegation proof and both complete original inverses."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ACTUAL = Path('/tmp/HeptaTorch-fma3395-int64-argument-paired-v1/build/composed/aggregate.hepta')

def need(value, message):
    if not value:
        raise ValueError('complete original tag source: ' + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--expected-source-lock-sha256',required=True)
    parser.add_argument('--actual-source',type=Path,default=ACTUAL)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated source semantics')
    need(not args.output.exists(),'independent new source result')
    inputs={}; keys=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
    def read(path,expected=None):
        path=Path(path);a=path.lstat()
        need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,
             'complete ordinary source')
        raw=path.read_bytes();z=path.lstat()
        need(all(getattr(a,k)==getattr(z,k)for k in keys),'unchanged physical read')
        row=dict(**pin(raw),mode=stat.S_IMODE(z.st_mode),physical={k:getattr(z,k)for k in keys})
        if expected is not None:need(all(row[k]==v for k,v in expected.items()),'fixed entire source '+str(path))
        need(str(path)not in inputs or inputs[str(path)]==row,'unchanged repeated input')
        inputs[str(path)]=row;return raw
    lock=json.loads(read(HERE/'source-lock.json',dict(sha256=args.expected_source_lock_sha256)))
    sources={name:read(HERE/name,row)for name,row in lock['files'].items()}
    inverse_proofs={}
    for old,current,proof_name in [('basis-observer.py','prepared-observer.py','observer-inverse.json'),
                                  ('basis-prepare_execution.py','prepare_execution.py','prepare-inverse.json')]:
        proof=json.loads(sources[proof_name]);raw=sources[old]
        need(pin(raw)==dict(bytes=proof['before_bytes'],sha256=proof['before_sha256']) and
             pin(sources[current])==dict(bytes=proof['after_bytes'],sha256=proof['after_sha256']), 'complete inverse input pins')
        for row in proof['edits']:
            a,b=row['before'].encode(),row['after'].encode();need(row['count']==1 and raw.count(a)==1,'unique forward anchor')
            raw=raw.replace(a,b,1)
        need(raw==sources[current],'entire derived source equality')
        for row in reversed(proof['edits']):
            a,b=row['before'].encode(),row['after'].encode();need(raw.count(b)==1,'unique inverse anchor')
            raw=raw.replace(b,a,1)
        need(raw==sources[old],'entire original file recovered')
        inverse_proofs[current]=proof
    for name,raw in sources.items():
        if name.endswith('.py'):compile(raw,str(HERE/name),'exec',dont_inherit=True,optimize=0)
    spec=importlib.util.spec_from_file_location('full_actual_tag_domain',HERE/'source_tags.py')
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    capture_raw=sources['complete-inputs.json'];need(pin(capture_raw)['sha256']==helper.CAPTURE,'complete physical capture')
    capture=json.loads(capture_raw)
    actual=read(args.actual_source,dict(bytes=11118177,sha256=helper.SOURCE))
    matches=list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',actual))
    need(len(matches)==3395 and helper.HEADER+b''.join(m[0]for m in matches)==actual,'whole actual3395 without omitted bytes')
    bodies={m[1].decode():m[0]for m in matches};need(len(bodies)==3395,'unique functions')
    domain=helper.prove(bodies,capture)
    original=helper.function_bytes(sources['basis-observer.py'],'source_tag')
    need(original==helper.function_bytes(sources['prepared-observer.py'],'source_tag') and
         pin(original)['sha256']==helper.ORIGINAL_TAG_FUNCTION_SHA,'entire original tag reader unchanged')
    scope={'re':re,'require':need};exec(compile(original,'<whole-original-source-tag>','exec'),scope)
    try:scope['source_tag'](bodies,'init_state','state_header')
    except ValueError as error:old_failure=str(error)
    else:raise ValueError('original missing-literal failure was not reproduced')
    tags=dict(state=scope['source_tag'](bodies,'init_state','ua2019_state_header').decode(),
              backing=scope['source_tag'](bodies,'so_state_init','so_state_header').decode())
    refusals=[]
    for label,name,a,b in [
        ('wrong_public_callee','state_header',b'ua2019_state_header',b'so_state_header'),
        ('reject_bypass','state_header',b'previous(v1)',b'empty()'),
        ('wrong_family','state_header',b'{"value":217}',b'{"value":218}'),
        ('wrong_original_magic','ua2019_state_header',b'3616483195992888392',b'3616483195992888393'),
        ('wrong_producer_magic','init_state',b'3616483195992888392',b'3616483195992888393'),
        ('callee_write','getw',b'buffer.load',b'buffer.store'),
        ('dropped_closure','so_state_size',b'so_data_base',b'so_slot_at')]:
        damaged=dict(bodies);need(a in damaged[name],'actual refusal anchor');damaged[name]=damaged[name].replace(a,b,1)
        try:helper.prove(damaged,capture)
        except ValueError as error:refusals.append(dict(name=label,rejected=True,error=str(error)))
        else:raise ValueError('damaged source accepted: '+label)
    damaged=dict(capture);damaged['source']=dict(capture['source'],sha256='0'*64)
    try:helper.prove(bodies,damaged)
    except ValueError as error:refusals.append(dict(name='wrong_full_source_identity',rejected=True,error=str(error)))
    else:raise ValueError('wrong identity accepted')
    for path,row in list(inputs.items()):read(Path(path),{k:row[k]for k in ('bytes','sha256','mode')})
    result=dict(schema='heptatorch.actual-owner-tag-complete-source-check.v1',status='PASS_SOURCE_ONLY',
                complete_original_inverses=inverse_proofs,full_u64_domain=domain,original_magic_tags=tags,
                original_failure_preserved=old_failure,refusals=refusals,inputs=inputs,all_inputs_unchanged=True,
                native_executed=False,Torch_executed=False,original33_executed=False,numerical_qualification_transferred=False)
    args.output.mkdir(parents=True);raw=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
    with(args.output/'report.json').open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(dict(status=result['status'],report=pin(raw),partitions=16,refusals=len(refusals),inputs=len(inputs)),sort_keys=True))

if __name__=='__main__':main()
