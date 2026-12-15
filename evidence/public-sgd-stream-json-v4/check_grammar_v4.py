#!/usr/bin/env python3
"""Finite JSON grammar regression and complete valid-record comparison only."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'source'
OLD=ROOT/'before/stream_inputs.py'
NEW=SOURCE/'stream_inputs.py'
EXPECTED_FIXTURE={'bytes':280547,'sha256':'6d393d39295d1b88bc0bd7a8fbebc76b9d6f8d5865d7a841233d50f60280d428'}
OLD_SHA='22d4b2cdd39e02df52edd6e194db1c992bff0112122180cf1d52e9820647d078'
NEW_SHA='c2f734bd07d9d4f7eb0b55cab2e40500f9ce87fcd3ad4ee1208e5cb30a1d0b95'
blocked=[]
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.posix_spawn','os.exec','socket.connect','socket.getaddrinfo'):
        blocked.append(event)
        raise RuntimeError('record-only regression prohibits '+event)
sys.addaudithook(audit)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def write(path,raw):
    with path.open('xb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    assert path.read_bytes()==raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m

before={str(p):pin(p.read_bytes()) for p in (OLD,NEW,SOURCE/'stream_rows.py',
    SOURCE/'run_one_bounded.py',SOURCE/'check_streaming_original.py')}
assert before[str(OLD)]['sha256']==OLD_SHA and before[str(NEW)]['sha256']==NEW_SHA
sys.path.insert(0,str(SOURCE/'repository/tests/public_sgd_owned_state_v1'))
sys.path.insert(0,str(SOURCE))
parent=module(OLD,'grammar_parent_inputs')
candidate=module(NEW,'grammar_candidate_inputs')
from stream_rows import encoded,DiskRows
fixture=ROOT/'grammar-fixtures'
fixture.mkdir()
cases=[
('outer',b'{"frames":[],"owners":[],"structural":[],"readonly_bytes":0,"rollback_bytes":0,}',
 'no trailing comma in original observation object'),
('structural',b'{"frames":[],"owners":[],"structural":[{},],"readonly_bytes":0,"rollback_bytes":0}',
 'no trailing comma in original structural array')]
rejections=[]
for name,raw,message in cases:
    path=fixture/(name+'.json');write(path,raw)
    try:json.loads(raw)
    except json.JSONDecodeError:strict_rejected=True
    else:strict_rejected=False
    original=parent.observations(path)
    assert set(original)=={'frames','owners','structural','readonly_bytes','rollback_bytes'}
    list(original['structural'])
    try:candidate.observations(path)
    except AssertionError as error:
        assert str(error)==message
        candidate_error=dict(type=type(error).__name__,message=str(error))
    else:raise AssertionError('candidate accepted original malformed '+name)
    assert strict_rejected
    rejections.append(dict(case=name,identity=pin(raw),raw_utf8=raw.decode(),
        parent_accepted=True,strict_json_rejected=True,candidate_error=candidate_error))

old_fixture=Path('/dev/shm/heptatorch_runtime_newstate5_peer_v1/record-fixtures/observations.json')
raw=old_fixture.read_bytes()
assert all(pin(raw)[k]==v for k,v in EXPECTED_FIXTURE.items())
valid=fixture/'valid-original.json';write(valid,raw)
p=parent.observations(valid)
inputs=candidate.StreamInputs([valid]);v=inputs.json(valid,pin(raw))
assert set(p)==set(v)
assert list(p['structural'])==list(v['structural'])
for k in p:
    if k!='structural':assert p[k]==v[k]
assert b''.join(encoded(p))==raw==b''.join(encoded(v))
disk=DiskRows(fixture/'valid-structural.zrows')
for row in v['structural']:disk.append(row)
disk.finish()
assert disk==v['structural']
assert b''.join(encoded(dict(v,structural=disk)))==raw
assert inputs.recheck()==[]

# Inspect exact frozen-hash assignments without invoking either executable main.
tree=ast.parse((SOURCE/'run_one_bounded.py').read_bytes())
stream=[ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=='STREAM' for t in n.targets)]
assert len(stream)==1 and stream[0]['stream_inputs.py']==NEW_SHA
check_tree=ast.parse((SOURCE/'check_streaming_original.py').read_bytes())
wanted=[ast.literal_eval(n.value) for n in ast.walk(check_tree) if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=='wanted' for t in n.targets)]
assert len(wanted)==1 and wanted[0]['stream_inputs.py']==NEW_SHA
assert {str(p):pin(p.read_bytes()) for p in map(Path,before)}==before
assert not blocked
report=dict(schema='heptatorch.public-new-state-five.stream-json-v4.regression',
    status='PASS_TWO_ORIGINAL_MALFORMED_REJECTED_AND_ALL_VALID_BYTES_EQUAL',
    original_failures_preserved=rejections,
    valid_fixture=dict(identity=pin(raw),structural_rows=len(v['structural']),
        parent_candidate_values_equal=True,whole_encoded_bytes_equal=True,disk_encoded_bytes_equal=True),
    frozen_STREAM_hash=stream[0]['stream_inputs.py'],
    original_full_validator_hash=wanted[0]['stream_inputs.py'],
    source_inputs=before,source_inputs_unchanged=True,
    native_executed=False,Torch_imported=False,UNKNOWN_replayed=False,product_executed=False)
out=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
write(ROOT/'grammar-regression-result.json',out)
print(json.dumps(dict(status=report['status'],result=pin(out),malformed_cases=len(rejections),
    valid_bytes=len(raw),native_executed=False,Torch_imported=False),sort_keys=True))
