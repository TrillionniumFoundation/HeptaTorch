#!/usr/bin/env python3
"""Derive a capacity-only SGD worker binding; original canonical assets stay unchanged."""
import ast
import copy
import hashlib
import json
from pathlib import Path

BASE = Path('/workspace/heptatorch-precision-capacity-applications-v2/final/prepared')
ACTUAL = Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1/actual/capacity-sgd-lifecycle/result')
OUT = Path('/workspace/heptatorch-precision-capacity-sgd-failure-v1/repair')

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def git(b):
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()

def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def put(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
    assert path.read_bytes() == raw
    return dict(name=name, **pin(raw), git=git(raw))

def defs(b):
    lines = b.splitlines(keepends=True)
    return {n.name: b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(b).body
            if isinstance(n, (ast.FunctionDef, ast.ClassDef))}

def edit(raw, old, new, label):
    assert old != new and raw.count(old) == 1, label
    at = raw.index(old)
    after = raw[:at] + new + raw[at+len(old):]
    return after, dict(label=label, offset=at, removed=old.decode(), inserted=new.decode(),
                       before=pin(raw), after=pin(after))

def reverse(proof):
    before = proof['before']['whole_utf8'].encode()
    after = proof['after']['whole_utf8'].encode()
    assert pin(before) == {k: proof['before'][k] for k in ('bytes', 'sha256')}
    assert pin(after) == {k: proof['after'][k] for k in ('bytes', 'sha256')}
    cur = before
    for s in proof['steps']:
        a, b = s['removed'].encode(), s['inserted'].encode()
        assert pin(cur) == s['before'] and cur.count(a) == 1 and cur.index(a) == s['offset']
        cur = cur[:s['offset']] + b + cur[s['offset']+len(a):]
        assert pin(cur) == s['after']
    assert cur == after
    for s in reversed(proof['steps']):
        a, b, at = s['removed'].encode(), s['inserted'].encode(), s['offset']
        assert pin(cur) == s['after'] and cur[at:at+len(b)] == b
        cur = cur[:at] + a + cur[at+len(b):]
        assert pin(cur) == s['before']
    assert cur == before

def relation(before, after, steps, original=None):
    proof = copy.deepcopy(original) if original is not None else dict(
        schema='heptatorch.capacity.sgd-bridge-whole-inverse.v1')
    proof.update(before=dict(whole_utf8=before.decode(), **pin(before)),
                 after=dict(whole_utf8=after.decode(), **pin(after)), steps=steps,
                 whole_forward_equal=True, whole_inverse_equal=True)
    if original is not None and 'unchanged_original_definitions' in original:
        a, b = defs(before), defs(after)
        proof.update(unchanged_original_definitions={n: pin(v) for n, v in a.items() if b.get(n) == v},
                     changed_original_definitions=sorted(n for n, v in a.items() if b.get(n) != v),
                     new_definitions=sorted(set(b)-set(a)))
    reverse(proof)
    return proof

def assign(raw, name, value, label):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    old = b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    return edit(raw, old, (name+' = '+repr(value)+'\n').encode(), label)

def main():
    OUT.mkdir(parents=True, exist_ok=False)
    rows = []
    old_worker = (ACTUAL/'original-repository/tests/integrated_sgd_names_r54_v1/run.py').read_bytes()
    original = (ACTUAL/'ORIGINAL_SGD_RUN.py').read_bytes()
    old_proof_raw = (ACTUAL/'SGD_RUN_WHOLE_INVERSE.json').read_bytes()
    old_proof = json.loads(old_proof_raw)
    reverse(old_proof)
    assert old_proof['before']['whole_utf8'].encode() == original
    assert old_proof['after']['whole_utf8'].encode() == old_worker
    assert pin(old_worker) == dict(bytes=9449, sha256='f7ddfe517900fa177e43f28e1350e026260b4f189734752e13a3f48df09c0a94')
    assert pin(original) == dict(bytes=8362, sha256='f08d5f81c6ef57686ba82b4ec5dbf23fd12f96c4b1e14be29b11d847b33a2f64')
    bridge = (BASE/'CI_BRIDGE.py').read_bytes()
    assert pin(bridge) == dict(bytes=7627, sha256='cd7a5df6584bc190723f7bb2e359390148d40a7b860855f8e6c8c719a8d6b4d0')
    old_pin = b'{"bytes":7503,"sha256":"62f0b8343bcd5defee23d0b039f3e2e4c23a82f7364d406f10dce2c361234904"}'
    new_pin = json.dumps(pin(bridge), separators=(',', ':')).encode()
    worker, worker_step = edit(old_worker, old_pin, new_pin, 'exact_capacity_bridge_identity_only')
    new_steps = []
    cur = original
    changed_insertions = []
    for i, step in enumerate(old_proof['steps']):
        a, b = step['removed'].encode(), step['inserted'].encode()
        if old_pin in b:
            assert b.count(old_pin) == 1
            b = b.replace(old_pin, new_pin)
            changed_insertions.append(i)
        cur, fresh = edit(cur, a, b, step['label'])
        assert fresh['offset'] == step['offset']
        new_steps.append(fresh)
    assert len(old_proof['steps']) == len(new_steps) == 4 and changed_insertions == [0]
    assert cur == worker
    proof = relation(original, worker, new_steps, old_proof)
    proof_raw = enc(proof)
    rows.append(put('prepared/SGD_RUN.py', worker))
    rows.append(put('prepared/SGD_RUN_WHOLE_INVERSE.json', proof_raw))
    rows.append(put('proofs/WORKER_DIRECT_INVERSE.json', enc(relation(old_worker, worker, [worker_step]))))
    rows.append(put('inputs/SGD_RUN.original.py', old_worker))
    rows.append(put('inputs/SGD_RUN_WHOLE_INVERSE.original.json', old_proof_raw))

    controller = (BASE/'current110_capacity_sgd_lifecycle.py').read_bytes()
    assert controller == (ACTUAL/'CONTROLLER.py').read_bytes()
    old_controller = controller
    scope = {}
    for node in ast.parse(controller).body:
        if isinstance(node, ast.Assign) and any(isinstance(n, ast.Name) and n.id == 'FIXED' for n in node.targets):
            fixed = ast.literal_eval(node.value)
    assert fixed['worker'] == pin(old_worker) and fixed['inverse'] == pin(old_proof_raw)
    fixed['worker'], fixed['inverse'] = pin(worker), pin(proof_raw)
    controller, s1 = assign(controller, 'FIXED', fixed, 'bind_complete_capacity_worker_and_four_step_inverse')
    old_reads = b"        worker=read(dict(path=str(controls/'SGD_RUN.py'),**FIXED['worker']))\n        invraw=read(dict(path=str(controls/'SGD_RUN_WHOLE_INVERSE.json'),**FIXED['inverse']))\n"
    new_reads = b"        worker=read(dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/SGD_RUN.py'),**FIXED['worker']))\n        invraw=read(dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/SGD_RUN_WHOLE_INVERSE.json'),**FIXED['inverse']))\n"
    controller, s2 = edit(controller, old_reads, new_reads, 'read_two_capacity_specific_worker_assets')
    old_inverse = json.loads((BASE/'inverses/current110_capacity_sgd_lifecycle.py.json').read_bytes())
    reverse(old_inverse)
    assert old_inverse['after']['whole_utf8'].encode() == old_controller
    cumulative = relation(old_inverse['before']['whole_utf8'].encode(), controller,
                          old_inverse['steps']+[s1, s2], old_inverse)
    assert cumulative['changed_original_definitions'] == ['main']
    assert defs(old_controller)['whole_inverse'] == defs(controller)['whole_inverse']
    rows.append(put('prepared/current110_capacity_sgd_lifecycle.py', controller))
    rows.append(put('prepared/inverses/current110_capacity_sgd_lifecycle.py.json', enc(cumulative)))
    rows.append(put('proofs/CONTROLLER_DIRECT_INVERSE.json', enc(relation(old_controller, controller, [s1, s2]))))

    old_assets = (BASE/'APPLICATION_ASSETS.json').read_bytes()
    assets = json.loads(old_assets)
    expected_old = pin(old_controller)
    assert {k: assets['runtime']['tools/current_runtime/current110_capacity_sgd_lifecycle.py'][k] for k in expected_old} == expected_old
    for name, raw in [('tools/current_runtime/current110_capacity_sgd_lifecycle.py', controller),
                      ('tools/current_runtime/current110_capacity_apps/SGD_RUN.py', worker),
                      ('tools/current_runtime/current110_capacity_apps/SGD_RUN_WHOLE_INVERSE.json', proof_raw)]:
        assets['runtime'][name] = dict(**pin(raw), git_blob=git(raw))
    assert len(assets['runtime']) == 10
    assets_raw = enc(assets)
    _, step = edit(old_assets, old_assets, assets_raw, 'one_controller_identity_and_two_fixed_capacity_worker_assets')
    rows.append(put('prepared/APPLICATION_ASSETS.json', assets_raw))
    rows.append(put('proofs/ASSETS_WHOLE_INVERSE.json', enc(relation(old_assets, assets_raw, [step]))))
    old_outer = (BASE/'current110_capacity_apps_ci.py').read_bytes()
    outer, step = assign(old_outer, 'ASSETS_PIN', pin(assets_raw), 'bind_complete_application_asset_set')
    assert defs(old_outer) == defs(outer)
    rows.append(put('prepared/current110_capacity_apps_ci.py', outer))
    rows.append(put('proofs/OUTER_WHOLE_INVERSE.json', enc(relation(old_outer, outer, [step]))))

    assert defs(old_worker).keys() == defs(worker).keys()
    assert [n for n in defs(worker) if defs(old_worker)[n] != defs(worker)[n]] == ['ci_build']
    for n in defs(old_controller):
        if n != 'main': assert defs(old_controller)[n] == defs(controller)[n]
    facts = dict(schema='r56.capacity-named-sgd-bridge-repair.v1',
                 original_actual_failure_preserved=True, original_run=52896692923,
                 original_job=163761457244, original_worker=pin(original),
                 old_derived_worker=pin(old_worker), repaired_worker=pin(worker),
                 actual_bridge=pin(bridge), direct_worker_edits=1,
                 original_worker_transformations=4, changed_transform_insertion=0,
                 controller_direct_edits=2, controller_cumulative_edits=len(cumulative['steps']),
                 all_original_controller_helpers_unchanged=True, all_outer_definitions_unchanged=True,
                 worker_only_changed_definition='ci_build', runtime_assets=10,
                 cases={'named':112,'lifecycle':52}, roles=['client14','canonical-client14'],
                 all_original_resources_unchanged=True, active_PROFILE_modified=False,
                 native_executed=False, candidate_application_qualification=None)
    rows.append(put('STRUCTURAL_REVIEW.json', enc(facts)))
    put('PREPARED_ROWS.json', enc(rows))
    print(json.dumps(facts, sort_keys=True))

if __name__ == '__main__':
    main()
