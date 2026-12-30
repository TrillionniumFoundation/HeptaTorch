"""Repair the exact readonly adaptation population and retain the failed v1."""
import ast
import hashlib
import json
from pathlib import Path
import runpy
import types

WORK = Path('/workspace/scratch/d5c0a953b5f8')
OLD = Path('/tmp/heptatorch-root-logical-not-readonly-v1')
ROOT = Path('/tmp/heptatorch-root-logical-not-readonly-v2')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def put(name, raw):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(raw)
    assert path.read_bytes() == raw

original_bundle = (OLD / 'INPUT_BUNDLE.json').read_bytes()
assert pin(original_bundle) == dict(bytes=2724761, sha256='70996fc858c542b5d51762d6f19b955f2d62c450742121f13a44231529904b26')
original = json.loads(original_bundle)
files = {}
for name, row in original['files'].items():
    raw = row['whole_utf8'].encode()
    assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}
    files[name] = raw
assert len(files) == 46
F = types.ModuleType('_whole_readonly_inverse_helpers')
exec(compile(files['template/MACHINE_BINDING_FACTORY.py'], 'MACHINE_BINDING_FACTORY.py', 'exec'), F.__dict__)
relations = {}

def adapt(name, inverse_name, substitutions):
    before = files[name]
    value = before
    edits = []
    for old, new, label in substitutions:
        value, edit = F.replacement(value, old.encode(), new.encode(), label)
        edits.append(edit)
    prior = json.loads(files[inverse_name])
    assert prior['after']['whole_utf8'].encode() == before
    cumulative = F.source_inverse(prior['before']['whole_utf8'].encode(), value,
                                 prior['edits'] + edits, prior['schema'])
    direct = F.source_inverse(before, value, edits,
                              'r54.logical-not.readonly-v2.exact-repair.v1')
    files[name], files[inverse_name] = value, enc(cumulative)
    relations[name] = dict(direct=direct, cumulative_edits=len(cumulative['edits']))
    ast.parse(value)
    return value

adaptation = json.loads(files['machine/prepared/MACHINE_ADAPTATION.json'])
assert len(adaptation['preserved_blocks']) == 4 and len(adaptation['replacements']) == 129
adapt('template/CURRENT_READONLY_MACHINE_BINDING.unbound.py',
      'template/READONLY_WHOLE_INVERSE.unbound.json', [
    ('len(adaptation["replacements"])==102', 'len(adaptation["replacements"])==129',
     'exact complete current129 adaptation population, original four blocks retained'),
])
factory_old = files['template/READONLY_BINDING_FACTORY.unbound.py'].decode()
locks_line = next(line for line in factory_old.splitlines(keepends=True) if line.startswith('LOCKS = '))
locks = ast.literal_eval(ast.parse(locks_line).body[0].value)
for name, row in locks.items():
    if '/r54-logical-not-readonly-machine-controls-v1/' in row['path']:
        filename = row['path'].rsplit('/', 1)[1]
        locks[name] = dict(path=row['path'].replace('readonly-machine-controls-v1', 'readonly-machine-controls-v2'),
                          **pin(files['template/' + filename]))
root_line = next(line for line in factory_old.splitlines(keepends=True) if line.startswith('OUTPUT_ROOT = '))
adapt('template/READONLY_BINDING_FACTORY.unbound.py',
      'template/FACTORY_WHOLE_INVERSE.unbound.json', [
    (locks_line, 'LOCKS = ' + repr(locks) + '\n', 'all five installed dependency rows retain complete byte identities'),
    (root_line, root_line.replace('readonly-machine-controls-v1', 'readonly-machine-controls-v2'),
     'fresh create-only controls retain failed v1'),
    ('whole_inverse(original, unbound, old_inverse, 8)', 'whole_inverse(original, unbound, old_inverse, 9)',
     'all nine unbound whole edits including corrected exact population'),
    ('whole_inverse(original, ready, inverse, 9)', 'whole_inverse(original, ready, inverse, 10)',
     'all ten ready whole edits including actual endpoint'),
])
assert relations['template/CURRENT_READONLY_MACHINE_BINDING.unbound.py']['cumulative_edits'] == 9
assert relations['template/READONLY_BINDING_FACTORY.unbound.py']['cumulative_edits'] == 28

request_before = files['template/FACTORY_REQUEST.unbound.json']
request = json.loads(request_before)
request['output_root'] = request['output_root'].replace('readonly-machine-controls-v1', 'readonly-machine-controls-v2')
for name, row in request['inputs'].items():
    if row and '/r54-logical-not-readonly-machine-controls-v1/' in row['path']:
        filename = row['path'].rsplit('/', 1)[1]
        request['inputs'][name] = dict(path=request['output_root'] + '/' + filename,
                                      **pin(files['template/' + filename]))
files['template/FACTORY_REQUEST.unbound.json'] = enc(request)
relations['factory_request'] = F.metadata_inverse(request_before, enc(request),
    'r54.logical-not.readonly-v2.factory-request.whole-inverse.v1')

replay_before = files['template/REPLAY_REQUEST.unbound.json']
replay = json.loads(replay_before)
replay['output'] = replay['output'].replace('readonly-machine-actual-v1', 'readonly-machine-actual-v2')
for name in ('replay_controller', 'wrapper_inverse'):
    replay[name]['path'] = replay[name]['path'].replace('readonly-machine-controls-v1', 'readonly-machine-controls-v2')
files['template/REPLAY_REQUEST.unbound.json'] = enc(replay)
prior = json.loads(files['template/REPLAY_REQUEST_WHOLE_INVERSE.unbound.json'])
files['template/REPLAY_REQUEST_WHOLE_INVERSE.unbound.json'] = enc(F.metadata_inverse(
    prior['before']['whole_utf8'].encode(), enc(replay), prior['schema']))
relations['replay_request'] = F.metadata_inverse(replay_before, enc(replay),
    'r54.logical-not.readonly-v2.replay-request.whole-inverse.v1')

preparation = json.loads(files['template/PREPARATION.json'])
preparation.update(factory_edits=28, readonly_edits=9,
                   current_factory=pin(files['template/READONLY_BINDING_FACTORY.unbound.py']),
                   current_readonly=pin(files['template/CURRENT_READONLY_MACHINE_BINDING.unbound.py']))
for name in preparation['outputs']:
    preparation['outputs'][name] = pin(files['template/' + name])
files['template/PREPARATION.json'] = enc(preparation)
bundle = dict(schema='r54.logical-not.readonly-v2.exact-local-input-bundle.v1',
              files={name: dict(**pin(raw), whole_utf8=raw.decode()) for name, raw in files.items()})
bundle_raw = enc(bundle)
assert not ROOT.exists(), 'fresh repair output'
ROOT.mkdir()
put('INPUT_BUNDLE.json', bundle_raw)
put('TEMPLATE_REPAIR_WHOLE_RELATIONS.json', enc(dict(
    original_bundle=pin(original_bundle), repaired_bundle=pin(bundle_raw),
    exact_current_adaptation=pin(files['machine/prepared/MACHINE_ADAPTATION.json']),
    preserved_blocks=4, required_replacements=129, relations=relations,
    failed_v1_retained=True, actual_readonly_replay=None)))

def prepare_script(source, target, substitutions):
    before = source.read_bytes()
    value = before
    edits = []
    for old, new, label in substitutions:
        value, change = F.replacement(value, old.encode(), new.encode(), label)
        edits.append(change)
    ast.parse(value)
    put(target, value)
    put(target + '.whole_inverse.json', enc(F.source_inverse(before, value, edits,
        'r54.logical-not.readonly-v2.root-preparer.whole-inverse.v1')))
    runpy.run_path(str(ROOT / target), run_name='__main__')

binding_insert = '''replace('U.whole_inverse(factory_original, factory, factory_whole, 26)', 'U.whole_inverse(factory_original, factory, factory_whole, 30)')
replace('factory_whole_edits=26', 'factory_whole_edits=30')
restored=value
'''
prepare_script(WORK / 'root-readonly-source-v1/PREPARE_BINDING.py', 'PREPARE_BINDING_V2.py', [
    ("ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v1')", "ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v2')", 'new local root'),
    ("dict(bytes=2724761,sha256='70996fc858c542b5d51762d6f19b955f2d62c450742121f13a44231529904b26')", repr(pin(bundle_raw)), 'exact complete repaired bundle'),
    ('r54-logical-not-readonly-machine-controls-v1', 'r54-logical-not-readonly-machine-controls-v2', 'new controls'),
    ('r54-logical-not-readonly-machine-actual-v1', 'r54-logical-not-readonly-machine-actual-v2', 'new actual replay output'),
    ('r54-logical-not-original64-readonly-replay-v1', 'r54-logical-not-original64-readonly-replay-v2', 'unique actual launch'),
    ('restored=value\n', binding_insert, 'exact complete30 factory derivation including original24, four repairs and two actual bindings'),
])
installer_insert = '''change_once('r54-logical-not-readonly-machine-controls-v1', 'r54-logical-not-readonly-machine-controls-v2')
change_once('r54-logical-not-readonly-exact35-controls-install-v1', 'r54-logical-not-readonly-exact35-controls-install-v2')
back=value
'''
prepare_script(WORK / 'root-readonly-source-v1/PREPARE_INSTALLER.py', 'PREPARE_INSTALLER_V2.py', [
    ("ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v1')", "ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v2')", 'new local root'),
    ('back=value\n', installer_insert, 'fresh installation namespace and idempotency'),
])
summary = dict(status='PASS_EXACT129_REPAIR_AND_COMPLETE_ACTUAL_ARCHIVE_BINDING_ONLY',
               source=pin(Path(__file__).read_bytes()), input_bundle=pin(bundle_raw),
               repaired_adaptation_count=129, original_preserved_blocks=4,
               unbound_readonly_edits=9, ready_readonly_edits=10,
               unbound_factory_edits=28, actual_factory_edits=30,
               installed_controls=35, original_actual_machine_job='1a2c85d6857-49c7-268a2',
               full_SOURCE_admission=None, native_execution=False, actual_readonly_replay=None)
put('ROOT_PREPARATION.json', enc(summary))
print(json.dumps(summary, sort_keys=True))
