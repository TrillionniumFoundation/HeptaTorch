"""Synthetic case/process joins over actual unchanged-client child transports.

No original resource recipe, HIA tensor, Owner predicate or Torch is executed.
Only the case metadata is synthetic; child PIDs, birth ticks, finish results and
all complete request/response streams come from the original pinned client.
"""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'controls-v1'
OUT.mkdir(exist_ok=False)
ACTUAL=OUT/'actual'
ACTUAL.mkdir()
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
identity=load('original_identity_for_join_control',ROOT/'resource_process_identity.py')
join=load('complete_original_process_join_control',ROOT/'resource_process_sources.py')
wire=load('original_wire_for_join_control',ROOT/'original/protocol.py')
def bind(path,pin=None):
    raw=Path(path).read_bytes()
    assert pin is None or hashlib.sha256(raw).hexdigest()==pin
    return raw
def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
image=ROOT/'framed-transport-fixture.py'
image_sha=hashlib.sha256(image.read_bytes()).hexdigest()
identity.bind_session(wire,capture_directory=OUT/'capture',expected_image_sha256=image_sha,bind=bind)
first=b'HTORCH03'+struct.pack('<3Q',0,32,0)
second=b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',53,0,0,0,0,0,0,0)
names=[]
def child(name):
    case=ACTUAL/name;case.mkdir()
    s=wire.Session(image,directory=case/'transport')
    for raw in (first,first,second):
        assert wire.parse(s.exchange(raw))==(0,[])
    assert s.finish() is None
    names.append(name)
    return identity.readback(OUT/'capture',bind)
def original_rows(certificate):
    cases=[];transports=[]
    for name,session in zip(names,certificate['sessions'],strict=True):
        ledger=session['transport']
        cases.append(dict(name=name,status='PASS',EOF_exit_code=ledger['exit_code'],
                          frames_before_EOF=ledger['frames'],synthetic_case_metadata_only=True))
        transports.append(dict(case=name,pid=ledger['pid'],exit_code=ledger['exit_code'],
            frames=ledger['frames'],response_frames=ledger['frames'],response_rows_exact=True,
            requests_sha256=session['files']['requests']['sha256'],
            responses_sha256=session['files']['responses']['sha256']))
    report=dict(status='PASS',native_executed=True,cases=cases,case_count=len(cases),passed=len(cases),
                synthetic_case_metadata_only=True,original7_executed=False,HIA_executed=False)
    return report,transports

one=child('synthetic-original-case-a')
case1,transport1=original_rows(one)
positive1=join.join_original_cases(one,case1,ACTUAL,transport1,bind)
assert positive1['complete_native_processes']==positive1['original_cases']==1
save(OUT/'one-child-case-join-before-second-child.json',positive1)
two=child('synthetic-original-case-b')
case2,transport2=original_rows(two)
positive2=join.join_original_cases(two,case2,ACTUAL,transport2,bind)
assert positive2['complete_native_processes']==positive2['original_cases']==2
assert sum(x['minimum_entry_calls']for x in positive2['expected_native_processes'])==6
save(OUT/'complete-original-client-identity.json',two)
save(OUT/'two-child-case-join.json',positive2)
save(OUT/'synthetic-case-rows.json',case2)
save(OUT/'independently-read-original-transport-rows.json',transport2)
controls=[]
def refuse(label,fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,FileNotFoundError) as error:
        controls.append(dict(name=label,status='PASS_EXPECTED_REFUSAL',error=repr(error)))
    else:raise AssertionError('join accepted corrupted population: '+label)
refuse('complete-successful-extra-child-and-real-ledger-beyond-original-case-population',
       lambda:join.join_original_cases(two,case1,ACTUAL,transport1,bind))
v=copy.deepcopy(two);v['sessions']=v['sessions'][:1];v['expected_native_processes']=v['expected_native_processes'][:1];v['complete_native_processes']=1
refuse('missing-original-child',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(case2);v['cases'][1]['name']=v['cases'][0]['name']
refuse('duplicate-original-case',lambda:join.join_original_cases(two,v,ACTUAL,transport2,bind))
refuse('changed-original-case-order',lambda:join.join_original_cases(two,case2,ACTUAL,list(reversed(transport2)),bind))
v=copy.deepcopy(two);v['identity_from_hardware_trace']=True
refuse('hardware-trace-cannot-supply-original-birth',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(two);v['sessions'][0]['identity']['pid']+=1
refuse('wrong-original-PID',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(two);v['sessions'][0]['identity']['start_ticks']+=1
refuse('wrong-original-birth-tick',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(two);v['sessions'][0]['expected_native_process']['image_sha256']='0'*64
refuse('wrong-original-executable',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(transport2);v[0]['requests_sha256']='0'*64
refuse('wrong-whole-request-stream',lambda:join.join_original_cases(two,case2,ACTUAL,v,bind))
v=copy.deepcopy(transport2);v[0]['responses_sha256']='0'*64
refuse('wrong-whole-response-stream',lambda:join.join_original_cases(two,case2,ACTUAL,v,bind))
v=copy.deepcopy(transport2);v[0]['frames']-=1
refuse('omitted-original-frame',lambda:join.join_original_cases(two,case2,ACTUAL,v,bind))
v=copy.deepcopy(transport2);v[0]['response_rows_exact']=False
refuse('original-receive-rows-not-exact',lambda:join.join_original_cases(two,case2,ACTUAL,v,bind))
v=copy.deepcopy(case2);v['cases'][0]['EOF_exit_code']=1
refuse('original-case-finish-failure',lambda:join.join_original_cases(two,v,ACTUAL,transport2,bind))
v=copy.deepcopy(case2);v['status']='FAIL'
refuse('original-case-suite-failure',lambda:join.join_original_cases(two,v,ACTUAL,transport2,bind))
extra=ACTUAL/'unattributed-extra/transport';extra.mkdir(parents=True)
(extra/'transport.json').write_bytes((ACTUAL/names[0]/'transport/transport.json').read_bytes())
try:
    refuse('extra-real-ledger-without-identity',lambda:join.join_original_cases(two,case2,ACTUAL,transport2,bind))
finally:
    (extra/'transport.json').unlink();extra.rmdir();extra.parent.rmdir()
path=ACTUAL/names[0]/'transport/transport.json'
raw=path.read_bytes();held=path.with_name('held-original-ledger.json');path.rename(held)
try:
    refuse('missing-actual-original-ledger',lambda:join.join_original_cases(two,case2,ACTUAL,transport2,bind))
finally:
    held.rename(path)
assert path.read_bytes()==raw
outside=OUT/'outside-root-transport.json';outside.write_bytes(raw)
v=copy.deepcopy(two);v['sessions'][0]['files']['transport']['path']=str(outside)
refuse('original-ledger-outside-actual-root',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
v=copy.deepcopy(two);v['expected_native_processes']=list(reversed(v['expected_native_processes']))
refuse('independent-original-identity-order-mismatch',lambda:join.join_original_cases(v,case2,ACTUAL,transport2,bind))
assert two==identity.readback(OUT/'capture',bind)
assert positive2==join.join_original_cases(two,case2,ACTUAL,transport2,bind)
report=dict(schema='heptatorch.original7.independent-case-process-join.controls.v1',
    status='PASS_SYNTHETIC_CASES_WITH_COMPLETE_ACTUAL_ORIGINAL_CLIENT_TRANSPORTS_ONLY',
    source=identity.whole(ROOT/'resource_process_sources.py')[1],
    identity_producer=identity.whole(ROOT/'resource_process_identity.py')[1],
    positive_joins=[dict(cases=1,actual_original_child_processes=1),dict(cases=2,actual_original_child_processes=2)],
    actual_original_child_processes=2,actual_original_requests=6,refusal_controls=len(controls),controls=controls,
    extra_complete_successful_process_and_ledger_explicitly_refused=True,
    all_final_original_client_identity_and_case_join_fields_replayed_equal=True,
    synthetic_case_metadata_only=True,native_HIA_executed=False,Torch_executed=False,original7_executed=False,
    original35_qualified=False,full_pytorch_rewrite_complete=False)
save(OUT/'report.json',report)
print(json.dumps({k:report[k]for k in ('status','actual_original_child_processes','actual_original_requests','refusal_controls','original7_executed')}))
