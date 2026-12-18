#!/usr/bin/env python3
"""Freeze an independent 3368 empty48 consumer through complete earlier inverses."""
import copy, hashlib, json
from pathlib import Path

ROOT = Path('/tmp/heptatorch-root-empty48-primary-v1/repository')
RECOVERY = ROOT.parent / 'recovery'
OLD = ROOT / 'tests/training_rankn3271_empty48_v1'
NEW = ROOT / 'tests/training_joint3368_empty48_v1'
SHARED = ROOT / 'tests/training_joint3368_shared_v1'
SOURCE = {'bytes': 11037028, 'sha256': '5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'}
PROFILE = {'bytes': 1202, 'sha256': 'c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35'}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def put(path, raw):
    if isinstance(raw, str):
        raw = raw.encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(path.read_bytes() == raw, 'existing output differs: ' + str(path))
    else:
        with path.open('xb') as f:
            f.write(raw)

def dump(path, value):
    put(path, json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def apply(raw, edits, label):
    text = raw.decode()
    for e in edits:
        before, after, count = e['before'], e['after'], e['count']
        need(before != after and text.count(before) == count and after not in text, label + ': forward cardinality')
        text = text.replace(before, after)
    inverse = text
    for e in reversed(edits):
        need(inverse.count(e['after']) == e['count'], label + ': inverse cardinality')
        inverse = inverse.replace(e['after'], e['before'])
    need(inverse.encode() == raw, label + ': whole original inverse')
    return text.encode()

def edit(before, after, count=1):
    return dict(before=before, after=after, count=count)

observed_raw = (SHARED / 'execution-lock.json').read_bytes()
need(pin(observed_raw) == PROFILE, 'entire actual observer profile')
observed = json.loads(observed_raw)
need(observed['status'] == 'PASS_OBSERVED_COMPLETE_PAIR' and observed['source'] == SOURCE
     and observed['native'] == {'bytes': 12451840, 'sha256': '8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee'}
     and observed['units'] == 28 and observed['products'] == 91 and observed['functions'] == 3368,
     'actual complete3368 image, never inherited numerical qualification')
need(not observed['native_application_executed'] and not observed['Torch_executed']
     and not observed['numerical_qualification_transferred'], 'original cold-only scope')
shared_binding = pin((SHARED / 'binding.py').read_bytes())
shared_derive = pin((SHARED / 'derive.py').read_bytes())
need(shared_derive['sha256'] == '3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6', 'unchanged whole derivation helper')

edits = {
 'binding.py': [
    edit('SOURCE="88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55"', 'SOURCE="' + SOURCE['sha256'] + '"'),
    edit('complete observed3271 cold profile', 'complete observed3368 cold profile')],
 'admission.py': [
    edit('both whole3271 cold builds', 'both whole3368 cold builds'),
    edit("COLD=HERE.parent/'training_rankn3271_shared_v1'", "COLD=HERE.parent/'training_joint3368_shared_v1'"),
    edit('3f4071527f7c6e19c68264e7dcc0601d97f83513b211499336ba09136e30ad04', shared_binding['sha256']),
    edit('empty48_complete3271_cold_binding', 'empty48_complete3368_cold_binding'),
    edit('same real complete3271 candidate', 'same real complete3368 candidate'),
    edit('entire actually observed3271 ELF', 'entire actually observed3368 ELF')],
 'check_consumer.py': [edit('same actual3271 source', 'same actual3368 source')]
}
old_block = " admission.cold.native_admission().validate_inverse()\n import run,gate_stage,engine,reader3152\n"
new_block = """ current_upgrade=json.loads(binding.read(HERE/'upgrade3271-inverse.json'))
 for step in current_upgrade['derived']:
  basis=binding.read(HERE/step['basis'],step['original'])
  text,inverse=admission.cold.derive.apply(basis,[(e['before'],e['after'],e['count']) for e in step['edits']],'complete prior3271 consumer inverse')
  binding.need(text.encode()==binding.read(HERE/step['path'],step['derived']) and inverse['whole_original_source_inverse'],'complete prior3271 whole file preserved')
 admission.cold.native_admission().validate_inverse()
 import run,gate_stage,engine,reader3152
"""
edits['check_consumer.py'].append(edit(old_block, new_block))
skip = set(edits) | {'README.md', 'consumer-derivation.json', 'upgrade-inverse.json', 'check-consumer-inverse.json', 'native-source-lock.json'}
for path in sorted(OLD.iterdir()):
    if path.is_file() and path.name not in skip:
        put(NEW / path.name, path.read_bytes())
rows = []
for name, steps in edits.items():
    basis = (OLD / name).read_bytes()
    current = apply(basis, steps, name)
    basis_name = 'basis-' + name.replace('.py', '3271.py')
    put(NEW / basis_name, basis)
    put(NEW / name, current)
    rows.append(dict(path=name, basis=basis_name, original=pin(basis), derived=pin(current), edits=steps, whole_original_inverse=True))

for name in ('consumer-derivation.json', 'upgrade-inverse.json', 'check-consumer-inverse.json'):
    put(NEW / ('basis3271-' + name), (OLD / name).read_bytes())
consumer = json.loads((OLD / 'consumer-derivation.json').read_bytes())
consumer['schema'] = 'heptatorch.training3368.empty48.consumer-inverse.v1'
consumer['source'] = SOURCE
for row in consumer['derived']:
    row['edits'] += edits[row['path']]
    row['derived'] = pin((NEW / row['path']).read_bytes())
    original = (ROOT / row['original_path']).read_bytes()
    need(pin(original) == row['original'] and apply(original, row['edits'], 'complete original3152 to3368 ' + row['path']) == (NEW / row['path']).read_bytes(), '3152 whole original source')
dump(NEW / 'consumer-derivation.json', consumer)
upgrade = json.loads((OLD / 'upgrade-inverse.json').read_bytes())
upgrade['schema'] = 'heptatorch.training3368.empty48.whole3168-consumer-inverses.v1'
for row in upgrade['derived']:
    row['edits'] += edits[row['path']]
    row['derived'] = pin((NEW / row['path']).read_bytes())
    original = (NEW / row['basis']).read_bytes()
    need(pin(original) == row['original'] and apply(original, row['edits'], 'complete original3168 to3368 ' + row['path']) == (NEW / row['path']).read_bytes(), '3168 whole original source')
dump(NEW / 'upgrade-inverse.json', upgrade)
check_inverse = json.loads((OLD / 'check-consumer-inverse.json').read_bytes())
check_inverse['edits'] += edits['check_consumer.py']
check_inverse['derived'] = pin((NEW / 'check_consumer.py').read_bytes())
original_checker = (NEW / 'basis-check-consumer3168.py').read_bytes()
need(pin(original_checker) == check_inverse['original'] and apply(original_checker, check_inverse['edits'], 'complete original3168 checker') == (NEW / 'check_consumer.py').read_bytes(), 'whole checker inverse')
dump(NEW / 'check-consumer-inverse.json', check_inverse)
dump(NEW / 'upgrade3271-inverse.json', dict(schema='heptatorch.training3368.empty48.whole3271-consumer-inverses.v1', derived=rows, all_original_numeric_Owner_model_reference_resource_and_pure_files_unchanged=True, native_executed=False, qualification_transferred=False))
for name, expected in consumer['unchanged_original_files'].items():
    need(pin((NEW / name).read_bytes()) == expected and (NEW / name).read_bytes() == (ROOT / 'tests/f64_sgd_empty_commit_v2' / name).read_bytes(), 'unchanged complete original observer: ' + name)

put(NEW / 'README.md', '# Empty-gradient SGD on the actual3368 image\n\nThis consumer retains all13 original3152 numeric, Owner, model, reference, protocol, resource and pure-coordinator files byte for byte. Complete3152,3168 and3271 binding inverses are checked before execution. The fixed source is ' + SOURCE['sha256'] + '. The ELF identity comes from the full actual3368 observer profile; no previous numerical qualification is inherited.\n\nEach native or pure run performs the full current3368 paired-product admission and the entire frozen source census. The original48 cases,144 SGD calls,336 prefix rollbacks,96 stale rejections and original3600-second gate are retained. Source-only admission is separate from actual native and pure outcomes.\n')

lock = json.loads((OLD / 'native-source-lock.json').read_bytes())
for relative, expected in lock['files'].items():
    need(pin((ROOT / relative).read_bytes()) == expected, 'all complete original frozen inputs: ' + relative)
for folder in (NEW, SHARED):
    for path in sorted(folder.iterdir()):
        if path.is_file() and path != NEW / 'native-source-lock.json':
            lock['files'][str(path.relative_to(ROOT))] = pin(path.read_bytes())
lock['source'] = SOURCE
lock['native_sha256_from_complete_observed_profile'] = PROFILE
lock['all_original_numerical_Owner_reference_resource_and_failure_predicates_unchanged'] = True
dump(NEW / 'native-source-lock.json', lock)
for relative, expected in lock['files'].items():
    need(pin((ROOT / relative).read_bytes()) == expected, 'all complete current frozen inputs: ' + relative)
report = dict(schema='heptatorch.training3368.empty48.preparation.v1', status='PASS_COMPLETE_SOURCE_PREPARATION', source=SOURCE, actual_profile=PROFILE, source_lock=pin((NEW / 'native-source-lock.json').read_bytes()), files=len(lock['files'])+1, own_files=len([p for p in NEW.iterdir() if p.is_file()]), unchanged_original_files=len(consumer['unchanged_original_files']), complete_original3152_and3168_binding_inverses=True, complete3271_inverses=rows, original_reference_population=48, original_sgd_calls=144, original_prefix_rollbacks=336, original_stale_rejections=96, source_check_executed=False, native_executed=False, Torch_executed=False, previous_numerical_qualification_transferred=False)
dump(RECOVERY / 'joint3368-empty48-preparation.json', report)
print(json.dumps({k:report[k] for k in ('status','files','own_files','unchanged_original_files','source_lock','native_executed')}))
