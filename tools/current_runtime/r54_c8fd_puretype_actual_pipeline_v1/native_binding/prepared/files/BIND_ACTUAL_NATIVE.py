"""Bind real INSTALL bytes to the existing native phase runner, without running it."""
import copy, hashlib, json, os
from pathlib import Path

BASE = Path('/workspace/scratch/d5c0a953b5f8')
REVIEW = BASE / 'type54-phase-review-v1'
INPUTS = REVIEW / 'inputs/puretype-bind-controls-v1'
OUT = REVIEW / 'ready-native-v1'
ROOT = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1'
ROW = {'path': ROOT + '/MATERIALIZATION_REPORT.json', 'bytes': 154010,
       'sha256': '7dacfd2c8b4c83a425924d13deee1858e555c3c4321ecf727a54385f613745ae'}

def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def enc(x): return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def get(p, wanted=None):
    raw = p.read_bytes()
    if wanted is not None:
        assert pin(raw) == wanted
    return raw
def put(n, b):
    p = OUT / n
    with p.open('xb') as f:
        assert f.write(b) == len(b); f.flush(); os.fsync(f.fileno())
    assert p.read_bytes() == b
    return dict(path=str(p), **pin(b), git_blob=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())

installed = get(REVIEW / 'INSTALLATION_REPORT.actual.raw.json', {k: ROW[k] for k in ('bytes', 'sha256')})
assert hashlib.sha1(b'blob ' + str(len(installed)).encode() + b'\0' + installed).hexdigest() == '426c2f60fa4ccd9774f2f26aa9b2e1827fa49b13'
rf_raw = get(BASE / 'type54-reference-bind/BIND_REFERENCE_TRANSPORT.py',
             dict(bytes=7431, sha256='651184281d53faa44948130bbfa80947123523802bc9c0c2212687a8bf6b0fdc'))
rf = {'__name__': 'frozen_exact_install_report_validator'}
exec(compile(rf_raw, '<immutable complete installation validator>', 'exec'), rf)
expect = get(BASE / 'type54-reference-bind/INSTALL_EXPECTATIONS.json',
             dict(bytes=151465, sha256='fbb17e3e6cff26eb9430a2ea9b89a9f20984ae33a1665bfd3403311c5fb54389'))
# Reuse this existing pure complete-report validator. Its raw-copy request outputs
# are not written, run, or used as native evidence.
checked = rf['derive'](installed, ROW, expect,
    get(BASE / 'type54-reference-bind/ORIGINAL_REQUEST.unbound.json'),
    get(BASE / 'type54-reference-bind/ORIGINAL_LAUNCH.unbound.json'))
install_proof = rf['rf_parse'](checked['BINDING_PROOF.json'])
assert (install_proof['installed_rows'], install_proof['complete_input_records'],
        install_proof['python_syntax'], install_proof['whole_inverse_records']) == (133, 153, 63, 11)
report = rf['rf_parse'](installed)
assert enc(report) == installed
large_ints = [v for row in report['complete_inputs'] for v in row['identity'] if abs(v) > (1 << 53)]
assert large_ints and all(type(v) is int for v in large_ints)

helper_raw = get(REVIEW / 'BIND_FIRST_NATIVE_FROM_ACTUAL_INSTALL.py')
helper = {'__name__': 'fixed_first_native_metadata_derivation'}
exec(compile(helper_raw, '<pure first native metadata helper>', 'exec'), helper)
request_raw = get(INPUTS / 'BIND_NATIVE_REQUEST.unbound.json',
                  dict(bytes=422, sha256='af46115fbec7b9a3bbb93329b947daa182f9774b29bf912cb4a9def6d743a330'))
launch_raw = get(INPUTS / 'BIND_NATIVE_LAUNCH.unbound.json',
                 dict(bytes=1015, sha256='e5a9fd4c7097f93defd65c46b36fcb5d01fbfa0d4af2dc741dfac626be377401'))
outputs = helper['derive'](installed, ROW, request_raw, launch_raw)
assert set(outputs) == {'BIND_NATIVE_REQUEST.ready.json', 'BIND_NATIVE_LAUNCH.ready.json',
    'BIND_NATIVE_REQUEST_READY_WHOLE_INVERSE.json', 'BIND_NATIVE_LAUNCH_READY_WHOLE_INVERSE.json', 'FIRST_NATIVE_BINDING_PROOF.json'}
ready = json.loads(outputs['BIND_NATIVE_REQUEST.ready.json'])
launch = json.loads(outputs['BIND_NATIVE_LAUNCH.ready.json'])
original = json.loads(request_raw); original_launch = json.loads(launch_raw)
assert ready['factory_request']['report'] == ROW and ready['factory_request']['terminal'] is None and ready['factory_request']['summary'] is None
restored = copy.deepcopy(ready)
restored['ready'] = False; restored['factory_request']['ready'] = False; restored['factory_request']['report'] = None
assert enc(restored) == request_raw
forward = copy.deepcopy(original)
forward['ready'] = True; forward['factory_request']['ready'] = True; forward['factory_request']['report'] = ROW
assert enc(forward) == outputs['BIND_NATIVE_REQUEST.ready.json']
assert launch['stdin'].encode() == outputs['BIND_NATIVE_REQUEST.ready.json']
restored_launch = copy.deepcopy(launch); restored_launch['stdin'] = original_launch['stdin']
assert enc(restored_launch) == launch_raw and set(launch) == set(original_launch)
assert {k: launch[k] for k in launch if k != 'stdin'} == {k: original_launch[k] for k in original_launch if k != 'stdin'}
assert ready['resource'] == dict(cpu_seconds=30, wall_alarm_seconds=60, outer_timeout_seconds=65, memory_max_bytes=536870912)
assert launch['timeout_seconds'] == 65 and launch['memory_max_bytes'] == 536870912 and launch['nice'] == 19
assert launch['args'] == ['-I', '-S', '-B', ROOT + '/puretype-bind-controls-v1/RUN_BIND_PHASE.py']
assert launch['idempotency_key'] == 'r54-c8fd-puretype-bind-native-v1' and not any('quota' in k.lower() for k in launch)
for inverse_name, expected_count in [('BIND_NATIVE_REQUEST_READY_WHOLE_INVERSE.json', 3), ('BIND_NATIVE_LAUNCH_READY_WHOLE_INVERSE.json', 1)]:
    inverse = json.loads(outputs[inverse_name])
    assert len(inverse['edits']) == expected_count
    assert pin(inverse['before']['whole_utf8'].encode()) == {k: inverse['before'][k] for k in ('bytes', 'sha256')}
    assert pin(inverse['after']['whole_utf8'].encode()) == {k: inverse['after'][k] for k in ('bytes', 'sha256')}

assert not OUT.exists(); OUT.mkdir()
written = {name: put(name, raw) for name, raw in outputs.items()}
verification = dict(schema='r54.c8fd.puretype.actual-install-first-native-metadata-verification.v1',
    status='PASS_REAL_INSTALL_REPORT_BOUND_TO_EXISTING_NATIVE_PHASE_RUNNER_ONLY',
    actual_INSTALL_report=ROW, actual_INSTALL_report_git_blob='426c2f60fa4ccd9774f2f26aa9b2e1827fa49b13',
    actual_INSTALL_job_as_provided_by_root='1a2c562d876-49c7-1d710',
    root_supplied_terminal=dict(exit_code=0, timed_out=False, durable=True),
    receipt_source='Root whole-read original H report; no new status or H call by this review',
    exact_report_raw_bytes_retained=True, complete_raw_Python_JSON_roundtrip=True,
    full_133_installed_rows_equal=True, full_153_input_rows_equal=True, AST63_order_equal=True,
    whole11_inverse_outcomes_equal=True, lossless_integer_identity_values_above_2_53=len(large_ints),
    request_data_changes=3, launch_data_changes=1, original_resources_unchanged=True,
    original_phase_binder=dict(path=ROOT + '/puretype-bind-controls-v1/BIND_CURRENT_PHASE.py', bytes=22214,
        sha256='5c5e1f579cf9c85aa4b71614556a0bb4406a5ad7e479481863a5024836a35a28'),
    original_phase_runner=dict(path=ROOT + '/puretype-bind-controls-v1/RUN_BIND_PHASE.py', bytes=5349,
        sha256='de4f019b298b9b4e082ba9d01282f5075de1c96b8e50371133ba57c6c982d625'),
    output=written, next_expected_output_root=ROOT + '/bind-native-v1',
    original_phase_full_107_input_readback_executed_here=False,
    H_process_started=False, native_executed=False, reference_copy_added_as_native_gate=False,
    full_contract_qualified=None, global_registry_modified=False)
vr = put('ACTUAL_BINDING_VERIFICATION.json', enc(verification))
print(json.dumps(dict(status=verification['status'], report=vr, files=written), sort_keys=True))
