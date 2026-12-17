#!/usr/bin/env python3
"""Verify whole direct96 inverses and exact retained-view160 extensions without execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
_spec = importlib.util.spec_from_file_location('retainedview160_source_inverse_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

def complete_pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def section(raw, start, end):
    value = raw.decode()
    need(value.count(start) == value.count(end) == 1, 'one complete ordered source section')
    a = value.index(start)
    b = value.index(end, a)
    return value[a:b]

def check():
    results = {}
    pairs = [
        ('observe.py', 'basis-direct96-observe.py', 'observer-inverse.json'),
        ('read_actual.py', 'basis-direct96-read_actual.py', 'reader-inverse.json'),
        ('collect.py', 'basis-direct96-collect.py', 'collector-inverse.json'),
        ('run.py', 'basis-direct96-run.py', 'run-inverse.json'),
    ]
    for current, original, proof_name in pairs:
        raw = common.read(HERE / current)
        old = common.read(HERE / original)
        proof_raw = common.read(HERE / proof_name)
        proof = json.loads(proof_raw)
        need(complete_pin(raw) == proof['derived'] and complete_pin(old) == proof['original'],
             'each full original and derived Git source identity')
        forward = old.decode()
        for edit in proof['edits']:
            need(forward.count(edit['before']) == edit['count'] and edit['after'] not in forward,
                 'complete counted forward source edit')
            forward = forward.replace(edit['before'], edit['after'])
        need(forward.encode() == raw, 'all derived bytes follow exactly the declared edits')
        inverse = raw.decode()
        for edit in reversed(proof['edits']):
            need(inverse.count(edit['after']) == edit['count'], 'complete counted reverse source edit')
            inverse = inverse.replace(edit['after'], edit['before'])
        need(inverse.encode() == old, 'every byte of the complete predecessor is independently recovered')
        compile(raw, str(HERE / current), 'exec', dont_inherit=True, optimize=0)
        results[current] = dict(original=complete_pin(old), derived=complete_pin(raw),
            complete_proof=common.bytes_pin(proof_raw), counted_edits=len(proof['edits']),
            whole_forward_and_inverse_equal=True)
    old = common.read(HERE / 'basis-direct96-observe.py')
    new = common.read(HERE / 'observe.py')
    observer_proof=json.loads(common.read(HERE/'observer-inverse.json'))
    preserved=[]
    for row in observer_proof['unchanged_whole_segments']:
        segment=row['source']
        need(complete_pin(segment.encode())=={key:row[key] for key in ('bytes','sha256','blob')}
             and old.decode().count(segment)==new.decode().count(segment)==1,
             'entire independently indexed original tensor/state, clone/retain, held-release and final-release sections')
        preserved.append(dict(name=row['name'],bytes=row['bytes'],sha256=row['sha256']))
    need({row['name'] for row in preserved}=={
        'complete_tensor_and_state_observers','complete_clone_construction_loop',
        'complete_clone_retention_loop','complete_held_gradient_release_checks',
        'all_original_leaf_clone_seed_release_assertions'},
        'all five complete original observation and release sections preserved')
    old_reader = common.read(HERE / 'basis-direct96-read_actual.py')
    new_reader = common.read(HERE / 'read_actual.py')
    reader_sections=[
        ("    source = ORIGINAL_READER.read_bytes()\n",
         "    spec = importlib.util.spec_from_file_location('typed_complete_original_cases'"),
        ("    def visit(value):\n","    for recipe,row in zip(recipes,rows):\n"),
        ("        for index,event in enumerate(row['constructions']):\n",
         "        for index,event in enumerate(row['backward']):\n"),
        ("        need(row['final']['leaf_gradient'] is None",
         "        counts['cases']+=1;"),
    ]
    reader_preserved=[]
    for start,end in reader_sections:
        segment=section(old_reader,start,end)
        need(new_reader.decode().count(segment)==1,
             'entire original physical decoder, snapshot traversal, clone-retain and final wrapper release predicates')
        reader_preserved.append(common.bytes_pin(segment.encode()))
    new_text=new.decode()
    need(new_text.count("view_impl_weak=torch._C._WeakTensorRef(view)")==1
         and new_text.count("view.retain_grad()")==1
         and new_text.count("(clones[-1] if clones else view).backward(seeds[seed_index],retain_graph=True,create_graph=False)")==1
         and new_text.count("event['public_view_release']=view_release")==1
         and "target.grad=None" in new_text
         and "expected_gradient_arithmetic_computed=False" in new_text,
         'explicit normal view retain, original backward flags, old-grad holding, clear and weak lifetime observations')
    return dict(status='PASS_COMPLETE_RETAINED_VIEW160_SOURCE_INVERSES_ONLY',
        source_inverses=results,complete_original_observer_sections=preserved,
        complete_original_reader_sections=reader_preserved,
        retained_view_observation_and_predicates_are_explicit_new_extensions=True,
        whole_original_sources_recovered_without_omission=True,
        numerical_expectations_from_actual_reference_only=True,
        actual_Torch_executed=False, native_executed=False,
        source_admission_is_not_numerical_qualification=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inputs = common.source_manifest(HERE, args.source_manifest_sha256)
    result = check()
    common.unchanged(inputs)
    common.save(args.output, dict(result, source_inputs=inputs))
    print(json.dumps(dict(status=result['status'], complete_inverses=len(result['source_inverses']))), flush=True)

if __name__ == '__main__':
    main()
