"""Actual own-child transport controls; no HIA, Torch, tensor or Owner run."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'controls-v2'
OUT.mkdir(exist_ok=False)
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
m = load('resource_identity_controls', ROOT / 'resource_process_identity.py')
def wire(name):
    return load(name, ROOT / 'original/protocol.py')
def local_bind(path, pin=None):
    raw = Path(path).read_bytes()
    assert pin is None or hashlib.sha256(raw).hexdigest() == pin
    return raw
def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')
controls = []
def refuse(label, callback):
    try:
        callback()
    except (ValueError, AssertionError, KeyError) as error:
        controls.append(dict(name=label, status='PASS_EXPECTED_REFUSAL',
                             error=repr(error), tensor_or_HIA_execution=False))
    else:
        raise AssertionError('accepted corruption: ' + label)
def mutate(path, function, label):
    raw = path.read_bytes()
    try:
        path.write_bytes(function(raw))
        refuse(label, lambda: m.readback(OUT / 'capture'))
    finally:
        path.write_bytes(raw)
def change_json(key, value):
    def changed(raw):
        row = json.loads(raw)
        row[key] = value
        return (json.dumps(row, sort_keys=True, indent=2) + '\n').encode()
    return changed

image = OUT / 'framed-transport-fixture.py'
image.write_text('#!' + sys.executable + '\n' + r'''
import os,struct
def exact(n):
    out=b''
    while len(out)<n:
        b=os.read(0,n-len(out))
        if not b:break
        out+=b
    return out
while True:
    h=exact(16)
    if not h:break
    assert len(h)==16
    magic,size=struct.unpack('<8sQ',h)
    assert magic==b'HTOWNR01'
    data=exact(size);assert len(data)==size
    body=b'HTORSP03'+struct.pack('<3Q',3,0,0)
    os.write(1,b'HTOWNS01'+struct.pack('<Q',len(body))+body)
''')
image.chmod(0o700)
image_sha=m.sha(image.read_bytes())
w=wire('original_wire_positive')
original=w.Session
before=m.pin_wire(w,local_bind)
m.bind_session(w,capture_directory=OUT/'capture',expected_image_sha256=image_sha,bind=local_bind)
assert w.Session.__bases__ == (original,)
assert w.Session.run is original.run and w.Session.exchange is original.exchange
assert w.Session.owner is original.owner and w.Session.error is original.error
s=w.Session(image,directory=OUT/'original-transport')
observed_start=m.birth(Path('/proc/%d/stat'%s.pid).read_bytes(),s.pid,os.getpid())
body1=b'HTORCH03'+struct.pack('<3Q',0,32,0)
body2=b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',53,0,0,0,0,0,0,0)
for raw in (body1,body1,body2):
    assert w.parse(s.exchange(raw)) == (0,[])
assert s.finish() is None
proof=m.readback(OUT/'capture',local_bind)
assert proof == m.readback(OUT/'capture',local_bind)
expected=proof['expected_native_processes']
assert len(expected)==1 and expected[0]['pid']==observed_start['pid']
assert expected[0]['start_ticks']==observed_start['start_ticks']
assert expected[0]['minimum_entry_calls']==3
assert expected[0]['wire_sha256_counts']=={m.sha(body1):2,m.sha(body2):1}
assert proof['sessions'][0]['transport']['exit_code']==0
save(OUT/'actual-own-child-proof.json',proof)
session=OUT/'capture/sessions/000000'
mutate(session/'birth.proc-stat.bin',lambda raw:raw.replace(str(s.pid).encode()+b' ',b'999999999 ',1),'different-own-child-PID')
mutate(session/'launch.json',change_json('parent_pid',1 if os.getpid()!=1 else 2),'different-parent-PID')
mutate(session/'launch.json',lambda raw:raw.replace(b'"start_ticks": '+str(observed_start['start_ticks']).encode(),b'"start_ticks": 1',1),'different-start-ticks')
mutate(session/'terminal.json',change_json('original_finish_completed',False),'original-finish-failure-cannot-pass')
mutate(session/'terminal.json',change_json('original_finish_calls',2),'repeated-finish-cannot-pass')
mutate(OUT/'original-transport/transport.json',change_json('pid',999999999),'original-transport-PID-mismatch')
mutate(OUT/'original-transport/transport.json',change_json('exit_code',1),'original-transport-exit-mismatch')
mutate(OUT/'original-transport/transport.json',change_json('frames',True),'boolean-frame-count-rejected')
mutate(OUT/'original-transport/requests.frames.bin',lambda raw:raw[:-1],'truncated-request-body')
mutate(OUT/'original-transport/requests.frames.bin',lambda raw:raw+b'x','trailing-partial-request-header')
mutate(OUT/'original-transport/requests.frames.bin',lambda raw:raw[48:],'duplicate-wire-occurrence-cannot-disappear')
mutate(OUT/'original-transport/responses.frames.bin',lambda raw:raw[:-1],'truncated-response-body')
mutate(session/'proof.json',lambda raw:raw.replace(b'"minimum_entry_calls": 3',b'"minimum_entry_calls": 2',1),'summary-cannot-lower-entry-population')
mutate(OUT/'capture/installation.json',lambda raw:raw.replace(b'"original_loaded_method_codes": {',b'"original_loaded_method_codes": {"extra": {},',1),'source-method-census-cannot-change')
failure=session/'finish-failure-000001.json'
failure.write_text('{}\n')
try:
    refuse('failed-attempt-cannot-be-omitted',lambda:m.readback(OUT/'capture'))
finally:
    failure.unlink()
refuse('truncated-birth-before-field22',lambda:m.birth(b'1 (a name)) S 2 0\n',1,2))
valid=(session/'birth.proc-stat.bin').read_bytes()
close=valid.rfind(b')')
refuse('already-exited-child-not-live',lambda:m.birth(valid[:close+2]+b'Z'+valid[close+3:],s.pid,os.getpid()))
w2=wire('original_wire_mutation')
w2.Session.finish=lambda self,*a,**k:None
refuse('loaded-original-method-mutation-bypasses-no-disk-pin',lambda:m.pin_wire(w2,None))
w3=wire('original_wire_global_mutation')
w3.parse=lambda raw:(0,[])
refuse('loaded-original-helper-mutation-bypasses-no-disk-pin',lambda:m.pin_wire(w3,None))
assert proof == m.readback(OUT/'capture',local_bind)
# Retain a genuine original-finish assertion failure, with the same live client.
wf=wire('original_wire_finish_failure')
m.bind_session(wf,capture_directory=OUT/'failed-capture',expected_image_sha256=image_sha,bind=local_bind)
sf=wf.Session(image,directory=OUT/'failed-original-transport')
sf.exchange(body1)
try:
    sf.finish(expected=1)
except AssertionError as error:
    controls.append(dict(name='actual-original-finish-expected-exit-failure',
        status='PASS_EXPECTED_REFUSAL',error=repr(error),actual_exit_code=sf.exit_code,
        original_exception_preserved=True))
else:
    raise AssertionError('original finish assertion suppressed')
refuse('actual-original-finish-failure-readback',lambda:m.readback(OUT/'failed-capture'))
# Cleanup only this control's already-reaped test transport file descriptors.
for name in ('output','stderr','marker','ack','read_control'):
    value=getattr(sf,name)
    if value is not None:
        os.close(value);setattr(sf,name,None)
for name in ('requests','responses'):
    getattr(sf,name).close()
report=dict(schema='heptatorch.resource7.process-identity.controls.v1',
    status='PASS_COMPLETE_ORIGINAL_TRANSPORT_IDENTITY_CONTROLS_ONLY',
    positive_original_child_processes=1,positive_original_requests=3,
    distinct_positive_wires=2,duplicate_wire_occurrences=2,
    refusal_controls=len(controls),controls=controls,
    independent_birth_read_equal=True,complete_readback_before_after_equal=True,
    all_original_client_and_protocol_bytes_unchanged=True,
    sources=before,producer=m.whole(m.__file__)[1],
    own_child_fixture=m.whole(image)[1],
    real_original_finish_failure_retained=True,
    native_HIA_executed=False,Torch_executed=False,resource7_executed=False,
    original35_qualified=False,full_pytorch_rewrite_complete=False)
save(OUT/'report.json',report)
print(json.dumps({k:report[k]for k in ('status','positive_original_requests','refusal_controls','native_HIA_executed','resource7_executed')}))
