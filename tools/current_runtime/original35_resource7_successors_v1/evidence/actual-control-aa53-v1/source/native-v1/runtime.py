"""Exact source-only derivations of the original resource7 driver and adapter."""
from pathlib import Path
import ast
import hashlib
import json
import sys
import types

HERE = Path(__file__).resolve().parent
REPO = Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
BUILD = Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first')
SOURCE = '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
BUILD_SHA = '54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'
ORIGINAL = REPO / 'tests/current_runtime_resources'
PINS = {'adapter': 'f45579a304c51ea5d057e518aa455e07a64ebcf8d256d6d1c9044c7d238a087e',
        'qualify': '5beb5d4d40267b6ee332b9e3ce4f22b9eb372235b382e807d6ae9b82f4cf73cf'}

def need(ok, message):
    if not ok:
        raise ValueError('resource7 successor transport: ' + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def js(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def module(raw, path, name, inject=None):
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    if inject:
        mod.__dict__.update(inject)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), mod.__dict__)
    return mod

def bind_package(bind):
    lock_raw = bind(HERE / 'source-lock.json')
    lock = json.loads(lock_raw)
    need(lock['schema'] == 'heptatorch.original-resource7.successor-source.v1', 'closed explicit package')
    need({p.name for p in HERE.iterdir()} == set(lock['files']) | {'source-lock.json'}, 'closed complete source population')
    for name, row in lock['files'].items():
        path = HERE / name
        raw = bind(path, row['sha256'])
        need(len(raw) == row['bytes'] and path.stat().st_mode & 511 == row['mode'], 'whole source bytes and mode')
    return dict(bytes=len(lock_raw), sha256=sha(lock_raw))

def extended_source(source, canonical, bind):
    bind_package(bind)
    proof = module(bind(HERE / 'source-proof.py'), HERE / 'source-proof.py', 'resource7_complete_successor_source')
    base = REPO / 'tools/current_runtime/successor_admission/command_domains_v1'
    derive_path, basis_path = base / 'guard.py', base / 'basis/bounded_guard.py'
    derive = module(bind(derive_path, '0571e0d2783912bfade9d405ade7b560f50ca43ff48dec098e2a99de62146a08'), derive_path, 'resource7_original_guard_derivation')
    G = derive.derive(bind(basis_path, '573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6'), basis_path)
    lookup_path = base / 'lookup.py'
    lookup = module(bind(lookup_path, 'd21b78af1a438b0cd3668f37a2d608ed82a06d3e453fbfc98a7c275460286eef'), lookup_path, 'resource7_original_complete_lookup')
    return proof.prove(source, canonical, G, lookup.prove(proof.functions(source), proof.functions(canonical), G))

def setup(adapter, canonical, derivation):
    adapter.resource7_source_proof = extended_source(adapter.bind(adapter.build / 'runtime.hepta', SOURCE), canonical, adapter.bind)
    (adapter.out / 'complete-resource7-source-proof.json').write_bytes(js(adapter.resource7_source_proof))
    derived = bytes.fromhex(derivation['derived_hex'])
    (adapter.out / 'complete-successor-adapter.py').write_bytes(derived)
    row = {key: value for key, value in derivation.items() if key != 'derived_hex'}
    row['derived_path'] = 'complete-successor-adapter.py'
    adapter.edits.append(row)
    (adapter.out / 'adapter-successor-inverse.json').write_bytes(js(row))

def obligation(adapter, parsed, name, old_pin):
    proof = adapter.resource7_source_proof['obligations']
    if name not in proof:
        return False
    row = proof[name]
    need(row['actual_sha256'] == sha(parsed[name]) and row['canonical_sha256'] == old_pin,
         'entire actual and original obligation identities: ' + name)
    adapter.obligations.append(dict(name=name, actual_sha256=sha(parsed[name]), original_sha256=old_pin,
        relation='explicit complete original-domain source successor; actual domain must independently pass',
        complete_source_proof=row, numeric_or_resource_assertions_modified=False))
    return True

def r3_obligation(adapter, parsed, name, old_pin, facts, target):
    need(name in ('typed_descriptor', 'incoming_mark_preserve_targets'), 'only two original R3 source wrappers')
    proof = adapter.resource7_source_proof
    need(all(row['dtype'] == 0 and row['op'] in (0, 44) for row in facts), 'actual original R3 live descriptor domain')
    relation = proof['obligations'][name]
    prior = relation if name == 'typed_descriptor' else proof['obligations']['scalar_previous_incoming_mark_preserve_targets']
    need(prior['complete_original_R3_sha256'] == old_pin and relation['actual_sha256'] == sha(parsed[name]), 'entire original R3 allocation body relation')
    names = ('typed_descriptor', 'unifiedhalf2876_previous_typed_descriptor', 'f64ad_previous_typed_descriptor',
             'scalar_previous_typed_descriptor') if name == 'typed_descriptor' else (
             'incoming_mark_preserve_targets', 'layout_previous_incoming_mark_preserve_targets',
             'scalar_previous_incoming_mark_preserve_targets', *relation['complete_nonallocating_merge_closure'])
    for item in sorted(set(names)):
        path = target / (item + '.hepta')
        raw = parsed[item]
        if path.exists():
            need(path.read_bytes() == raw, 'same complete actual proof body')
        else:
            path.write_bytes(raw)
    return dict(name=name, actual_sha256=sha(parsed[name]), original_sha256=old_pin,
        complete_source_proof=relation, original_numeric_budget_unchanged=True,
        original_allocation_and_owner_assertions_unchanged=True, actual_F32_op0_op44_domain=True,
        whole_original_R3_body_inverse=prior, no_old_function_bytes_substituted=True)

def definition_map(raw):
    text = raw.decode()
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            result[node.name] = ast.get_source_segment(text, node).encode()
            if isinstance(node, ast.ClassDef):
                for method in node.body:
                    if isinstance(method, ast.FunctionDef):
                        result[node.name + '.' + method.name] = ast.get_source_segment(text, method).encode()
    return result

def derive(role, bind):
    path = ORIGINAL / (role + '.py')
    before = bind(path, PINS[role])
    after, edits = before, []
    def edit(label, old, new):
        nonlocal after
        old, new = old.encode(), new.encode()
        need(after.count(old) == 1 and old != new, 'one exact original edit: ' + label)
        after = after.replace(old, new, 1)
        edits.append(dict(label=label, before_hex=old.hex(), after_hex=new.hex(), count=1))
    if role == 'adapter':
        anchor = "                'the original canonical800 resource proof remains an explicit historical subject')\n"
        edit('additional complete actual source proof', anchor, anchor + '        resource7_successor_setup(self, canonical)\n')
        anchor = '    def r4_obligation(self, parsed, name, old_pin):\n'
        edit('source-only explicit additional obligations', anchor, anchor +
            '        if resource7_successor_obligation(self, parsed, name, old_pin):\n            return\n')
        anchor = "             \"guard(obligations['source_sha256']==resource7_original_source,'source-obligations-pin')\", 1)]\n"
        edit('retain complete backward source checks via explicit successor', anchor,
            "             \"guard(obligations['source_sha256']==resource7_original_source,'source-obligations-pin')\", 1),\n"
            "            ('complete backward allocation source successor',\n"
            "             \"            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\\n\",\n"
            "             '            resource7_backward_obligation(functions,name,pin)\\n', 1)]\n")
        anchor = 'dict(resource7_original=original, resource7_original_source=R4_SOURCE))'
        edit('bind the exact same backward obligation callback', anchor,
            'dict(resource7_original=original, resource7_original_source=R4_SOURCE,\n'
            '                               resource7_backward_obligation=self.r4_obligation))')
        start = after.index(b'            alias,wrapper_pin,alias_pin = wrappers[name]\n')
        stop = after.index(b'            rows.append(row)\n', start) + len(b'            rows.append(row)\n')
        edit('only R3 source wrapper admission; retain every numeric and live-owner check', after[start:stop].decode(),
            '            row = resource7_successor_r3(self, parsed, name, pin, facts, target)\n'
            '            rows.append(row)\n')
        anchor = '            actual_current_source_inverse=self.actual_current_inverse,\n'
        edit('record complete additional proof explicitly', anchor,
            anchor + '            resource7_extended_source_proof=self.resource7_source_proof,\n')
        expected_changes = {'Adapter', 'Adapter.__init__', 'Adapter.r4_obligation',
            'Adapter.backward_driver', 'Adapter.r3_budget_proof', 'Adapter.finish'}
    else:
        need(role == 'qualify', 'closed original driver roles')
        edit('only adapter executable binding', "str(HERE/'adapter.py')", "str(resource7_successor_package/'adapter.py')")
        anchor = "    try:\n        for path in sorted(HERE.glob('*.py')):\n"
        edit('bind explicit new source before unchanged original driver', anchor,
            "    try:\n        resource7_successor_bind_package(bind)\n"
            "        (out/'complete-successor-qualify.py').write_bytes(resource7_successor_derived_bytes)\n"
            "        dump(out/'qualify-successor-inverse.json', resource7_successor_derivation)\n"
            "        for path in sorted(HERE.glob('*.py')):\n")
        expected_changes = {'main'}
    restored = after
    for row in reversed(edits):
        old, new = bytes.fromhex(row['before_hex']), bytes.fromhex(row['after_hex'])
        need(restored.count(new) == row['count'], 'one complete whole-file inverse anchor')
        restored = restored.replace(new, old, row['count'])
    need(restored == before, 'entire original driver/adapter inverse')
    old_defs, new_defs = definition_map(before), definition_map(after)
    need(old_defs.keys() == new_defs.keys(), 'all original definitions retained')
    changed = {name for name in old_defs if old_defs[name] != new_defs[name]}
    need(changed == expected_changes, 'all and only declared source admission methods changed')
    row = dict(original_path=str(path), original_sha256=sha(before), derived_sha256=sha(after),
        edits=edits, whole_byte_inverse_exact=True, changed_definitions=sorted(changed),
        unchanged_definitions={name: sha(raw) for name, raw in old_defs.items() if name not in changed},
        derived_hex=after.hex())
    inject = dict(resource7_successor_obligation=obligation, resource7_successor_r3=r3_obligation,
        resource7_successor_package=HERE, resource7_successor_bind_package=bind_package,
        resource7_successor_derived_bytes=after,
        resource7_successor_derivation={key: value for key, value in row.items() if key != 'derived_hex'})
    inject['resource7_successor_setup'] = lambda adapter, canonical: setup(adapter, canonical, row)
    return module(after, path, 'resource7_explicit_successor_' + role, inject), row

def execute(role):
    def bind(path, pin=None):
        raw = Path(path).read_bytes()
        need(pin is None or sha(raw) == pin, 'whole original loader input')
        return raw
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated interpreter and assertions')
    bind_package(bind)
    mod, _ = derive(role, bind)
    return mod.main()
