from pathlib import Path
import hashlib
import json
import sys
import types

ROOT = Path('/tmp/heptatorch-resource7-source-v6/repository')
HERE = ROOT / 'tools/current_runtime/successor_image16_v1'
OUTPUT = Path(sys.argv[1])
SOURCE = Path('/tmp/root-runtime-recovery-c10d-v3/base-originals/cold-a-v1/aggregate.hepta')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, label, bind):
    module = types.ModuleType(label)
    module.__file__ = str(path)
    sys.modules[label] = module
    exec(compile(bind(path), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

assert not OUTPUT.exists()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
initial = load(HERE / 'prepare_resource7.py', 'full37_physical_input_binder', lambda p:p.read_bytes())
inputs = initial.Inputs()
inputs.bind(Path(__file__).resolve())
inputs.bind(HERE / 'prepare_resource7.py')
subject = inputs.bind(SOURCE, initial.SOURCE)
inverse_module = load(HERE / 'source_inverse.py', 'full37_entire_actual_source_inverse', inputs.bind)
canonical, inverse = inverse_module.verify(subject, inputs.bind)
runtime = load(ROOT / 'tools/current_runtime/canonical933_admission/runtime.py',
               'full37_original_complete_read_function', inputs.bind)
domain = load(HERE / 'command_route_domain.py', 'full37_actual_source_join', inputs.bind)
proof = domain.prove_resource_sources(subject, canonical, runtime, inputs.bind, inverse)
assert proof['complete_actual_original37_obligations']['original_obligations'] == 37
assert proof['complete_actual_original37_obligations']['explicitly_admitted_changed_bodies'] == 10
assert proof['complete_actual_original37_obligations']['unchanged_complete_original_bodies'] == 27
assert len(proof['obligations']) == 10
assert proof['conditional_source_verified'] and proof['family_trace_required']
assert not proof['full_resource7_qualification_complete']
inputs.recheck()
report = dict(schema='heptatorch.actual2831.original37-complete-source-preflight.v1',
    status='PASS_COMPLETE_ORIGINAL37_CONDITIONAL_SOURCE_PREFLIGHT_ONLY',
    proof=proof, all_inputs=inputs.records, all_inputs_rechecked=True,
    native_executed=False, Torch_executed=False, actual7_qualified=False)
OUTPUT.mkdir()
raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
(OUTPUT/'report.json').write_bytes(raw)
print(json.dumps(dict(status=report['status'], bytes=len(raw), sha256=sha(raw),
                     complete_original_obligations=37, changed=10, unchanged=27,
                     physical_inputs=len(inputs.records), native_executed=False), sort_keys=True))
