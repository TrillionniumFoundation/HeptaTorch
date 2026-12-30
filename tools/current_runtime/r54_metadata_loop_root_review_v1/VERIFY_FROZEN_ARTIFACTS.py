"""Read every frozen source member and complete compressed local result."""
from pathlib import Path
import base64
import hashlib
import json
import re
import zlib

D = Path('/dev/shm/heptatorch-copy112-compact8-v1')
OUT = Path(__file__).resolve().parent
BASE = Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


index_raw = (D / 'original/SOURCE_INDEX.actual.json').read_bytes()
assert pin(index_raw) == {'bytes': 43040, 'sha256': 'e1bc1fa97cebdde604129cff5dbf4cade487412b3d4f1df23cb25ca8a391a050'}
index = json.loads(index_raw)
expected = {directory + '/' + name: row for group, directory in [('source82', 'source82'), ('client14', 'client14'), ('canonical_client14', 'canonical-client14')] for name, row in index[group].items()}
relation_raw = (D / 'prepared/COMPLETE110_RELATION.json').read_bytes()
assert pin(relation_raw) == {'bytes': 228269, 'sha256': 'fa5d692943aa0cf0e45534cded3f36da33ef10bb4a487b908b6b1f8ba032cf64'}
relation = json.loads(relation_raw)
members = {row['member']: row for row in relation['members']}
assert len(expected) == len(members) == 110 and set(expected) == set(members)
for root in [BASE, D / 'candidate']:
    assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()} == set(expected)
before, after, checks = {}, {}, []
for name in sorted(expected):
    a, b = (BASE / name).read_bytes(), (D / 'candidate' / name).read_bytes()
    assert pin(a) == {k: expected[name][k] for k in ('bytes', 'sha256')} == members[name]['before']
    assert pin(b) == members[name]['after'] and (a != b) is members[name]['changed']
    before[name], after[name] = a, b
    checks.append({'name': name, 'before': pin(a), 'after': pin(b), 'equal': a == b})
patch_raw = (D / 'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes()
assert pin(patch_raw) == {'bytes': 564008, 'sha256': '04a3e09b05ec08e2b4467fd53c381ff61409169f06c63fcd2e709eebefc19116'}
patch = json.loads(patch_raw)
assert sorted(k for k in expected if before[k] != after[k]) == sorted(patch['files'])
runtime = 'source82/tools/current_runtime/source/runtime.hepta'
def functions(raw):
    return {m[1].decode(): m.group() for m in re.finditer(rb'^fn (\w+)[^\n]* entry\([^\n]*\)\n.*?^end\n', raw, re.M | re.S)}
old, new = functions(before[runtime]), functions(after[runtime])
assert len(old) == len(new) == 4470 and set(old) == set(new)
assert sorted(k for k in old if old[k] != new[k]) == sorted(patch['functions'])
for group in ['preserved_copy_functions', 'preserved_complex_functions']:
    for name, row in patch[group].items():
        assert row['whole_utf8'].encode() == old[name] == new[name]
        assert pin(old[name]) == row['pin']
manifest_name = 'source82/tools/current_runtime/source/manifest.json'
original_manifest, current_manifest = json.loads(before[manifest_name]), json.loads(after[manifest_name])
differences = []
def walk(a, b, path):
    if type(a) is dict and type(b) is dict:
        assert a.keys() == b.keys()
        for key in a:
            walk(a[key], b[key], path + [key])
    elif type(a) is list and type(b) is list:
        assert len(a) == len(b)
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, path + [i])
    elif a != b:
        differences.append({'path': path, 'before': a, 'after': b})
walk(original_manifest, current_manifest, [])
assert len(differences) == 4
assert sorted(d['path'] for d in differences) == [['runtime', 'blocks'], ['runtime', 'instructions'], ['runtime', 'sha256'], ['units', 1, 'sha256']]
assert original_manifest['runtime']['blocks'] == relation['baseline']['blocks'] == 44425
assert current_manifest['runtime']['blocks'] == relation['candidate']['blocks'] == 44441
assert original_manifest['runtime']['instructions'] == relation['baseline']['instructions'] == 211740
assert current_manifest['runtime']['instructions'] == relation['candidate']['instructions'] == 210404
assert current_manifest['runtime']['sha256'] == pin(after[runtime])['sha256']
assert current_manifest['units'][1]['sha256'] == pin(after['source82/tools/current_runtime/source/units/scan3920v1_00.hepta'])['sha256']
envelope_raw = (D / 'review-freeze-v1/COMPLETE_ORDERED_COMPACTION_CHECK.gzip-base64.json').read_bytes()
envelope = json.loads(envelope_raw)
packed = base64.b64decode(envelope['data_base64'], validate=True)
assert pin(packed) == envelope['compressed']
decoder = zlib.decompressobj(31)
raw = decoder.decompress(packed) + decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
assert pin(raw) == envelope['decoded'] == {'bytes': 27939787, 'sha256': '163feb75018651eb2aa687c8131d860a488d4bc413da04e1bdead6b7e6d4a228'}
report = json.loads(raw)
assert report['compiled'] is False and report['native_executed'] is False
assert len(report['functions']) == 8 and len(report['negative_mutants']) == 22
for entry in report['functions']:
    name = entry['function']
    assert entry['whole_before'] == pin(old[name]) and entry['whole_after'] == pin(new[name])
    assert len(entry['complete_symbolic_boundaries']) == 10
    assert len(entry['all_external_trap_prefixes']) == 51
    assert len(entry['concrete_boundaries']) == 222
result = {'schema': 'r54.root.complete110-and-full-local-result-read.v1', 'status': 'PASS', 'actual_parent_index': pin(index_raw), 'complete_member_checks': checks, 'complete_functions': 4470, 'changed_functions': sorted(patch['functions']), 'whole_copy_and_complex_preserved': 10, 'manifest_only_exact_pin_and_population_updates': differences, 'complete_local_result': pin(raw), 'compressed_result': pin(packed), 'strict_gzip_end_of_stream': True, 'all_eight_full_local_results_read': True, 'local_counts': {'symbolic_boundaries': 80, 'trap_prefixes': 408, 'concrete_cases': 1776, 'typed_mutants': 22}, 'native_qualification': None}
(OUT / 'COMPLETE_FROZEN_ARTIFACTS_REVIEW.json').write_bytes(encode(result))
files = []
for name in ['VERIFY_ORDERED_READS.py', 'COMPLETE_ROOT_SYMBOLIC_REVIEW.json', 'VERIFY_FROZEN_ARTIFACTS.py', 'COMPLETE_FROZEN_ARTIFACTS_REVIEW.json']:
    path = OUT / name
    data = path.read_bytes()
    git_sha = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    files.append({'name': name, 'path': str(path), **pin(data), 'git_blob_sha1': git_sha})
ledger = {'schema': 'r54.root.compact8-review.local-ledger.v1', 'files': files}
(OUT / 'LOCAL_LEDGER.json').write_bytes(encode(ledger))
print(json.dumps({'status': 'PASS', 'complete_members': 110, 'whole_functions': 4470, 'unchanged_functions': 4462, 'whole_copy_and_complex_preserved': 10, 'full_local_report_bytes': len(raw), 'result': pin(encode(result)), 'ledger': ledger}, sort_keys=True))
