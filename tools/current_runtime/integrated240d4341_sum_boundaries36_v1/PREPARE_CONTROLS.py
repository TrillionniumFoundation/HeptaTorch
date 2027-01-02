#!/usr/bin/env python3
"""Derive a new native-only D7 identity; keep the complete original sum comparator."""
import argparse, ast, hashlib, json
from pathlib import Path

D = Path(__file__).resolve().parent
OLD = D.with_name('f32-sum-boundary-v1')
SOURCE = (16237479, '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
PREDECLARED = (5998, '39a0056364af9e4263fe987878abd9596d72d4abdf15e4b0e9113a1474ece93e')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def put(path, raw):
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw

def row(path):
    return dict(path=str(path), content=pin(path.read_bytes()))

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--binding', required=True, type=Path)
    p.add_argument('--binding-sha256', required=True)
    p.add_argument('--machine', required=True, type=Path)
    p.add_argument('--machine-sha256', required=True)
    a = p.parse_args()
    pre_raw = (D/'PREDECLARED.json').read_bytes()
    assert (len(pre_raw), pin(pre_raw)['sha256']) == PREDECLARED
    pre = json.loads(pre_raw)
    binding_raw = a.binding.read_bytes()
    machine_raw = a.machine.read_bytes()
    assert pin(binding_raw)['sha256'] == a.binding_sha256
    assert pin(machine_raw)['sha256'] == a.machine_sha256
    b, m = json.loads(binding_raw), json.loads(machine_raw)
    assert b['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
    assert (b['runtime']['content']['bytes'], b['runtime']['content']['sha256']) == SOURCE
    assert b['source_units'] == 64 and b['completed_native_processes'] == 65
    assert b['objects_reused'] is False and b['native_application_execution_inherited'] is False
    image = (b['image']['content']['bytes'], b['image']['content']['sha256'])
    assert image[0] <= 16777216
    assert m['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'
    assert m['native']['sha256'] == image[1] and m['all64_machine_frames_decoded'] is True
    assert type(m['imported_call_occurrences']) is int and m['imported_call_occurrences'] > 0
    for key in ('original_worker', 'original_outer', 'common', 'supervisor', 'native_helper', 'plan', 'client_manifest'):
        r = pre[key]
        assert pin(Path(r['path']).read_bytes()) == r['content']
    for cohort in pre['cohorts'].values():
        for key in ('reference', 'original_terminal'):
            r = cohort[key]
            assert pin(Path(r['path']).read_bytes()) == r['content']
    original = Path(pre['original_worker']['path']).read_text()
    text = original
    edits = []
    def change(before, after, count=1):
        nonlocal text
        assert before != after and text.count(before) == count, before
        text = text.replace(before, after)
        edits.append(dict(before=before, after=after, occurrences=count))
    change("IMAGE=(16359424,'f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4')", 'IMAGE='+repr(image))
    change("SOURCE=(16212284,'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2')", 'SOURCE='+repr(SOURCE))
    change('heptatorch.D5.sum-boundary.actual-cohort.v1', 'heptatorch.D7.sum-boundary.actual-cohort.v1')
    change('heptatorch.D5.sum-boundary.once-request.v1', 'heptatorch.D7.sum-boundary.once-request.v1')
    change('heptatorch.integratede5b9115d.native65-image-binding.v1', b['schema'])
    change("machine['imported_call_occurrences']==27456", "machine['imported_call_occurrences']=="+str(m['imported_call_occurrences']))
    inverse = text
    for e in reversed(edits):
        assert inverse.count(e['after']) == e['occurrences']
        inverse = inverse.replace(e['after'], e['before'])
    assert inverse == original
    before_functions = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(original).body if isinstance(n, ast.FunctionDef)}
    after_functions = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
    assert before_functions.keys() == after_functions.keys()
    assert [name for name in before_functions if before_functions[name] != after_functions[name]] == ['main']
    outer_old = Path(pre['original_outer']['path']).read_text()
    x, y = 'heptatorch.D5.sum-boundary.once-request.v1', 'heptatorch.D7.sum-boundary.once-request.v1'
    assert outer_old.count(x) == 1
    outer = outer_old.replace(x, y)
    assert outer.count(y) == 1 and outer.replace(y, x) == outer_old
    for name, value in [('CHECK_SUM_BOUNDARY.py', text), ('RUN_SUM_BOUNDARY_ONCE.py', outer)]:
        compile(value, name, 'exec', dont_inherit=True)
        put(D/name, value.encode())
    put(D/'PROC_EXIT_PIPE_SUPERVISOR.v3.py', Path(pre['supervisor']['path']).read_bytes())
    relation = dict(schema='heptatorch.D7.sum-boundary.complete-identity-only-control-relation.v1',
        worker=dict(before=dict(source=original, **pin(original.encode())), after=dict(source=text, **pin(text.encode())), edits=edits),
        outer=dict(before=dict(source=outer_old, **pin(outer_old.encode())), after=dict(source=outer, **pin(outer.encode())), edits=[dict(before=x, after=y, occurrences=1)]),
        all_complete_other_functions_AST_unchanged=True, original_run_case_snapshot_numeric_and_wire_comparison_unchanged=True,
        supervisor_v3_unchanged=True, all_original_limits_unchanged=True, references_rerun=False, native_executed=False)
    put(D/'COMPLETE_CONTROL_RELATION.json', enc(relation))
    spec = dict(schema='heptatorch.D7.sum-boundary.fixed-new-native-identity.v1',
        predeclared=row(D/'PREDECLARED.json'), image_binding=row(a.binding), machine=row(a.machine),
        expected_runtime=dict(bytes=SOURCE[0], sha256=SOURCE[1]), expected_image=dict(bytes=image[0], sha256=image[1]),
        imported_call_occurrences=m['imported_call_occurrences'], worker=row(D/'CHECK_SUM_BOUNDARY.py'),
        outer=row(D/'RUN_SUM_BOUNDARY_ONCE.py'), supervisor=row(D/'PROC_EXIT_PIPE_SUPERVISOR.v3.py'))
    put(D/'FIXED_NATIVE_IDENTITY.json', enc(spec))
    print(json.dumps(dict(status='PASS_IDENTITY_ONLY_CONTROLS_AND_ALL_ORIGINAL_COMPARATOR_FUNCTIONS',
                         worker=spec['worker']['content'], source=spec['expected_runtime'], image=spec['expected_image'],
                         whole_worker_and_outer_inverses=True, native_started=False, Torch_started=False)))

if __name__ == '__main__':
    main()
