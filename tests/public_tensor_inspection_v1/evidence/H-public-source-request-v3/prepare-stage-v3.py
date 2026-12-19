#!/usr/bin/env python3
import ast, base64, hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = Path('/run/heptatorch-inspection-public-native-v2')
PREFIX = 'tests/public_tensor_inspection_v1/evidence/H-public-source-request-v3'
FAIL = 'tests/public_tensor_inspection_v1/evidence/actual-H-public-source-v2-failure'

def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def dump(p, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, sort_keys=True, indent=2) + '\n')

original = (OLD / 'stage-v2.py').read_bytes()
assert pin(original) == {'bytes':105894,'sha256':'8f869c21aca3e9bfb366a66a40df6714e8da4034d6a540c2c4ed12586d1f37cc'}
old = original.decode()
old_c = old.splitlines(keepends=True)[3]
assert old_c.startswith('C=')
expr = ast.parse(old_c).body[0].value
assert isinstance(expr, ast.Call) and ast.unparse(expr.func) == 'json.loads' and len(expr.args) == 1
c = json.loads(ast.literal_eval(expr.args[0]))
assert c['root'] == '/tmp/HeptaTorch-public-tensor-inspection172-source-H-v2'
c['root'] = '/tmp/HeptaTorch-public-tensor-inspection172-source-H-v3'
new_c = 'C=json.loads(' + repr(json.dumps(c,sort_keys=True)) + ')\n'
edits = [
    {'before':old_c,'after':new_c},
    {'before':"assert set(files)==set(C['source_files']) and len(files)==30\n",
     'after':"assert set(files)==set(C['source_files']) and len(files)==35\n"},
]
new = old
for e in edits:
    assert new.count(e['before']) == 1
    new = new.replace(e['before'], e['after'], 1)
back = new
for e in reversed(edits):
    assert back.count(e['after']) == 1
    back = back.replace(e['after'], e['before'], 1)
assert back == old
compile(new, 'stage-v3.py', 'exec')
prefix = new.split("root=pathlib.Path(C['root'])", 1)[0]
ns = {}
exec(compile(prefix, 'stage-v3-materialization-prefix.py', 'exec'), ns)
assert len(ns['files']) == 35
for name, text in ns['files'].items():
    assert pin(text.encode()) == c['source_files'][name]
    assert (OLD/'package'/name).read_bytes() == text.encode()
try:
    exec(compile(old.split("root=pathlib.Path(C['root'])",1)[0], 'old-stage', 'exec'), {})
except AssertionError:
    old_refused = True
else:
    raise AssertionError('old stage did not reproduce complete population refusal')

pub = HERE/'publication'
dest = pub/PREFIX
dest.mkdir(parents=True, exist_ok=True)
(dest/'basis-stage-v2.py').write_bytes(original)
(dest/'stage-v3.py').write_text(new)
dump(dest/'stage-plan-v3.json', c)
dump(dest/'stage-inverse-v3.json', {
    'schema':'complete-stage-inverse-v1','old':pin(original),'new':pin(new.encode()),
    'edits':edits,'whole_forward_equal':True,'whole_reverse_equal':True,
    'source_package_35_unchanged':True,'source_commit':c['source_commit'],
    'all_resource_and_numerical_predicates_unchanged':True,
})
dump(dest/'actual-local-stage-check.json', {
    'status':'PASS_COMPLETE_35_SOURCE_STAGE_ONLY',
    'source_files':35,'source_lock':c['source_lock'],
    'complete_original_failure_reproduced':old_refused,
    'whole_forward_inverse':True,'whole_reverse_inverse':True,
    'all_embedded_files_equal_frozen_35':True,
    'Torch_executed':False,'native_executed':False,
})
payload = json.loads((HERE/'original-7b20.json').read_text())
fd = pub/FAIL
dump(fd/'original-authority-sdk.json', payload['authority'])
dump(fd/'original-stream-operation-sdk.json', payload['operation'])
dump(fd/'original-stream-operation-result-sdk.json', payload['operation_result'])
dump(fd/'original-streams-sdk.json', payload['original_streams_sdk'])
dump(fd/'original-streams.json', payload['streams'])
(fd/'stdout.bin').write_bytes(bytes.fromhex(payload['streams']['stdout']['bytes_hex']))
(fd/'stderr.txt').write_bytes(bytes.fromhex(payload['streams']['stderr']['bytes_hex']))
dump(fd/'scope.json', {
    'job_id':'1a28d31e632-774e-7b20',
    'digest':'bd2b6d488d8df76f5be42f7b420d6060646ec2ad6296b01604f9d876e9e918d8',
    'status':'FAIL_STAGE_SOURCE_POPULATION_BEFORE_MATERIALIZATION',
    'expected_frozen_files':35,'stale_stage_count':30,
    'original_failure_preserved':True,'source_package_changed':False,
    'application_native_executed':False,'Torch_executed':False,
    'source_reference_admission_executed':False,
})
print(json.dumps({'publication_root':str(pub),'stage':pin(new.encode()),'files':len(list(pub.rglob('*'))),'source_count':len(ns['files'])},sort_keys=True))
