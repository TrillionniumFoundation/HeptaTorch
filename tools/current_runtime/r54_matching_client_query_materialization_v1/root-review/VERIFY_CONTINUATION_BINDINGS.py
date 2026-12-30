"""Verify frozen Client/Query launch boundaries and complete source inverses."""
import ast, base64, copy, hashlib, json, zlib
from pathlib import Path

HERE = Path(__file__).parent
CLIENT = Path('/dev/shm/heptatorch-d5c0a953b5f8-work/source/publication')
QUERY = Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind')
LEDGERS = json.loads((HERE / 'FROZEN_LEDGERS.json').read_bytes())
def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def ident(row):
    return {key: row[key] for key in ('bytes', 'sha256')}
def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
def read(package, name):
    root = CLIENT if package == 'client' else QUERY
    row = next(r for r in LEDGERS[package]['files'] if r.get('name', r.get('path')) == name)
    raw = (root / name).read_bytes()
    assert pin(raw) == ident(row), name
    sha = row.get('sha', row.get('git_blob', row.get('git_blob_sha')))
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == sha, name
    return raw
def unpack(raw):
    row = json.loads(raw)
    packed = base64.b64decode(row['data_base64'], validate=True)
    assert pin(packed) == ident(row['compressed'])
    decoder = zlib.decompressobj()
    plain = decoder.decompress(packed, row['decoded']['bytes'] + 1)
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert pin(plain) == ident(row['decoded'])
    return plain
def endpoint(row):
    raw = row['whole_utf8'].encode()
    assert pin(raw) == ident(row)
    return raw
def inverse(row):
    old, new = endpoint(row['before']), endpoint(row['after'])
    current = old
    for edit in row['edits']:
        before = edit.get('before', edit.get('before_utf8')).encode()
        after = edit.get('after', edit.get('after_utf8')).encode()
        assert current.count(before) == 1 and current.index(before) == edit['offset']
        assert pin(current) == edit['whole_before']
        current = current.replace(before, after, 1)
        assert pin(current) == edit['whole_after']
    assert current == new
    for edit in reversed(row['edits']):
        before = edit.get('before', edit.get('before_utf8')).encode()
        after = edit.get('after', edit.get('after_utf8')).encode()
        assert current.count(after) == 1 and pin(current) == edit['whole_after']
        current = current.replace(after, before, 1)
        assert pin(current) == edit['whole_before']
    assert current == old
    return old, new
def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {n.name: b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
def metadata_inverse(row):
    before, after = endpoint(row['before']), endpoint(row['after'])
    value = json.loads(before)
    edits = row['edits'] if 'edits' in row else row['changes']
    for edit in edits:
        parent = value
        for key in edit['path'][:-1]: parent = parent[key]
        key = edit['path'][-1]
        assert parent[key] == edit['before']
        parent[key] = copy.deepcopy(edit['after'])
    assert encode(value) == after
    for edit in reversed(edits):
        parent = value
        for key in edit['path'][:-1]: parent = parent[key]
        key = edit['path'][-1]
        assert parent[key] == edit['after']
        parent[key] = copy.deepcopy(edit['before'])
    assert encode(value) == before
    return before, after

factory = read('client', 'CLIENT_INPUT_FACTORY.pure.v1.py')
controller = read('client', 'MATERIALIZE_CLIENT_INPUTS.v1.py')
request = read('client', 'CLIENT_INPUT_REQUEST.v1.json')
launch = read('client', 'CLIENT_INPUT_EXECUTION_ARGS.v1.json')
assert controller.startswith(factory)
client_inverses = []
for name, expected in [('CLIENT_FACTORY_ADDITIVE_WHOLE_SOURCE_INVERSE.json.zlib_base64.json', controller), ('REQUEST_ADDITIVE_WHOLE_TEXT_INVERSE.json.zlib_base64.json', request)]:
    row = json.loads(unpack(read('client', name)))
    before, after = inverse(row)
    assert before == b'' and after == expected
    client_inverses.append({'name': name, 'edits': len(row['edits']), 'before': pin(before), 'after': pin(after)})
    if expected == controller:
        old_defs, new_defs = definitions(factory), definitions(controller)
        unchanged = sorted(old_defs)
        assert unchanged == sorted(name for name in new_defs if name != 'main')
        assert len(unchanged) == 10 and all(old_defs[name] == new_defs[name] for name in unchanged)
launch_inverse = json.loads(unpack(read('client', 'EXECUTION_ARGUMENTS_WHOLE_METADATA_INVERSE.json.zlib_base64.json')))
old_launch, actual_launch = metadata_inverse(launch_inverse)
assert actual_launch == launch
assert [r['path'] for r in launch_inverse['edits']] == [['args'], ['idempotency_key'], ['stdin']]
q, actual = json.loads(request), json.loads(launch)
assert actual['args'] == ['-I','-S','-B','-c',controller.decode()] and actual['stdin'].encode() == request
assert actual['host'] == 'ai395' and actual['executable'] == '/usr/bin/python3'
assert actual['timeout_seconds'] == 35 and actual['memory_max_bytes'] == 268435456 and actual['nice'] == 19
assert 'cpu_quota_percent' not in actual
assert q['resources'] == dict(cpu_seconds=15, alarm_seconds=30, timeout_seconds=35, memory_max_bytes=268435456)
assert len(q['input_plan']) == len({r['path'] for r in q['input_plan']}) == 248
assert sum(r['bytes'] for r in q['input_plan']) == 88121755
source_assignments = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(factory).body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('SOURCE110_TEXT', 'SOURCE110_PIN')}
assert pin(source_assignments['SOURCE110_TEXT'].encode()) == source_assignments['SOURCE110_PIN']
model_inverse = json.loads(read('client', 'expected/EXPECTED_MODEL_WHOLE_INVERSE.json'))
model_versions = []
for key in ('before','after'):
    row = model_inverse[key]
    packed = base64.b64decode(row['data_base64'], validate=True)
    assert pin(packed) == row['compressed']
    decoder = zlib.decompressobj(); raw = decoder.decompress(packed, row['decoded']['bytes']+1)
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw) == row['decoded']
    model_versions.append(raw)
old_model, new_model = model_versions
assert len(old_model) == len(new_model) == 14845600
current = old_model.decode()
for row in sorted(model_inverse['complete_support_block_edits'], key=lambda r: r['before']['start'], reverse=True):
    old, new = row['before'], row['after']
    assert current[old['start']:old['end']] == old['whole_utf8']
    current = current[:old['start']] + new['whole_utf8'] + current[old['end']:]
assert current.encode() == new_model
for row in sorted(model_inverse['complete_support_block_edits'], key=lambda r: r['after']['start'], reverse=True):
    old, new = row['before'], row['after']
    assert current[new['start']:new['end']] == new['whole_utf8']
    current = current[:new['start']] + old['whole_utf8'] + current[new['end']:]
assert current.encode() == old_model

query_inverses = []
for name, endpoint_name, count in [('prepared/WHOLE_INTEGRATION_INVERSE.json', 'prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py',24), ('prepared/WHOLE_TASK_INVERSE.json', 'prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py',10), ('prepared/MATERIALIZER_WHOLE_INVERSE.json','prepared/MATERIALIZE.py',9)]:
    row = json.loads(read('query', name)); before, after = inverse(row)
    assert after == read('query', endpoint_name) and len(row['edits']) == count
    query_inverses.append({'name': name, 'edits': count, 'before': pin(before), 'after': pin(after)})
for name,count in [('prepared/LAUNCH_WHOLE_METADATA_INVERSE.json',4),('prepared/REQUEST_WHOLE_METADATA_INVERSE.json',10)]:
    row=json.loads(read('query',name)); metadata_inverse(row); assert len(row['changes'])==count
query_launch=json.loads(read('query','prepared/LAUNCH.json'))
assert query_launch['host']=='ai395' and query_launch['executable']=='/usr/bin/python3'
assert query_launch['timeout_seconds']==35 and query_launch['memory_max_bytes']==536870912 and query_launch['nice']==19
assert query_launch['args'][:3]==['-I','-S','-B'] and 'cpu_quota_percent' not in query_launch
report=dict(schema='r54.matching-inspection.root-complete-binding-review.v1',status='PASS_COMPLETE_CLIENT_QUERY_SOURCE_AND_LAUNCH_BINDINGS',client_inverses=client_inverses,client_launch_metadata_edits=3,ten_client_helpers_whole_equal=True,client_input_count=248,client_input_bytes=88121755,complete_expected_model_bytes=len(new_model),all_model_non_support_bytes_recovered=True,query_inverses=query_inverses,full_SOURCE_admission=None,model_execution=False,native_execution=False)
out=HERE/'ROOT_BINDING_REVIEW.json'; out.write_bytes(encode(report))
print(json.dumps({'status':report['status'],'report':dict(path=str(out),**pin(out.read_bytes()))},sort_keys=True))
