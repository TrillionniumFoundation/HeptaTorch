"""Independently diagnose proof representation; no native execution or PASS transfer."""
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import time
import types

BASE = Path(__file__).resolve().parent
ROOT = BASE / 'repository'
OUT = BASE / 'actual-encoding-diagnosis-v2'
assert not OUT.exists()
OUT.mkdir()
records = {}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def bind(path, expected=None):
    path = Path(path).absolute()
    assert path.resolve(strict=True) == path and not path.is_symlink()
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    assert stat.S_ISREG(after.st_mode) and after.st_nlink == 1
    assert all(getattr(before, name) == getattr(after, name) for name in fields)
    row = dict(bytes=len(raw), sha256=sha(raw), physical={n:getattr(after,n) for n in fields})
    assert expected is None or row['sha256'] == expected
    assert str(path) not in records or records[str(path)] == row
    records[str(path)] = row
    return raw

def load(path, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(bind(path), str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value

def differences(left, right):
    rows = []
    def visit(a, b, path):
        if type(a) != type(b):
            rows.append(dict(path=path, kind='type', original_type=type(a).__name__,
                loaded_type=type(b).__name__, original=repr(a)[:1024], loaded=repr(b)[:1024]))
            return
        if isinstance(a, dict):
            if a.keys() != b.keys():
                rows.append(dict(path=path, kind='keys', original_keys=[repr(x) for x in a],
                                 loaded_keys=[repr(x) for x in b]))
            for key in a.keys() & b.keys():
                visit(a[key], b[key], path+'/'+str(key))
        elif isinstance(a, (list, tuple)):
            if len(a) != len(b):
                rows.append(dict(path=path, kind='length', original=len(a), loaded=len(b)))
            for i in range(min(len(a), len(b))):
                visit(a[i], b[i], path+'/'+str(i))
        elif a != b:
            rows.append(dict(path=path, kind='value', original=a, loaded=b))
    visit(left, right, '')
    return rows

assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
bind(Path(__file__).resolve())
old_raw = bind(BASE/'original-source37-proof.json.gz',
    '005ca2f25708b8078c55b52840d4e33645f31ebbc19534099a1f96dd261ac439')
archival = json.loads(gzip.decompress(old_raw))
source = bind(BASE/'actual.hepta', 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963')
contract = load(ROOT/'tests/common2831_generator131_v1/source_contract.py', 'encoding_whole_actual_source_contract')
canonical, entire_inverse = contract.restore_canonical(ROOT, source, bind)
assert sha(canonical) == 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
assert entire_inverse['whole_inverse_exact'] and entire_inverse['whole_forward_roundtrip_exact']
assert len(entire_inverse['unchanged_original_numerical_core']) == 68
# This is an explicitly retained source-only input to the representation test.
# It does not claim a new physical two-cold runtime admission or an actual7 join.
inverse = archival['proof']['actual_current_source_inverse']
assert inverse['source_sha256'] == sha(source) and inverse['canonical_source_sha256'] == sha(canonical)
assert inverse['whole_round_trip_exact'] and inverse['all_definitions_and_order_accounted_for']
runtime = load(ROOT/'tools/current_runtime/canonical933_admission/runtime.py', 'encoding_original_whole_read_helper')
domain = load(ROOT/'tools/current_runtime/successor_image16_v1/command_route_domain.py', 'encoding_exact_original_source_join')
started = time.monotonic()
proof = domain.prove_resource_sources(source, canonical, runtime, bind, inverse)
proof_raw = encoded(proof)
loaded = json.loads(proof_raw)
delta = differences(proof, loaded)
assert proof == loaded and not delta, 'every full returned proof field equals the full JSON readback'
for path, row in list(records.items()):
    bind(Path(path), row['sha256'])
(OUT/'complete-new-source-proof.json.gz').write_bytes(gzip.compress(proof_raw, mtime=0))
report = dict(schema='heptatorch.resource7.complete-proof-json-representation-diagnosis.v1',
    status='COMPLETE_SOURCE_REPRESENTATION_DIAGNOSIS_ONLY', source_sha256=sha(source),
    full_current_source_inverse=entire_inverse, explicitly_retained_archival_inverse=inverse,
    exact_original_source_domain_sha256=sha(bind(ROOT/'tools/current_runtime/successor_image16_v1/command_route_domain.py')),
    full_proof_json_bytes=len(proof_raw), full_proof_json_sha256=sha(proof_raw),
    complete_equality=proof == loaded, every_representation_difference=delta,
    differences=len(delta), inputs=records, all_inputs_rechecked=True,
    original_desktop_diagnostic_restarted=False, original_desktop_report_read=False,
    native_executed=False, Torch_executed=False, actual7_qualified=False,
    actual35_qualified=False, elapsed_seconds=time.monotonic()-started)
(OUT/'report.json').write_bytes(encoded(report))
print(json.dumps(dict(status=report['status'], differences=len(delta),
    complete_equality=proof == loaded, first_differences=delta[:8],
    full_proof_json_sha256=sha(proof_raw), inputs=len(records)),sort_keys=True),flush=True)
