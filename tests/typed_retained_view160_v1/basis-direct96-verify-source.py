#!/usr/bin/env python3
"""Verify whole original source inverses and unchanged numerical lifecycle loops."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
_spec = importlib.util.spec_from_file_location('directview96_source_inverse_common', FIXED / 'common.py')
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
        ('observe.py', 'basis-actual-probe.py', 'observer-inverse.json'),
        ('read_actual.py', 'basis-original-read-actual.py', 'reader-inverse.json'),
        ('collect.py', 'basis-retained48-collect.py', 'collector-inverse.json'),
        ('run.py', 'basis-retained48-run.py', 'run-inverse.json'),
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
    old = common.read(HERE / 'basis-actual-probe.py')
    new = common.read(HERE / 'observe.py')
    start = "    for index in recipe['retain_indices']:\n"
    end = "    final=state()\n"
    need(section(old, start, end) == section(new, start, end),
         'entire original repeat-retain, backward, gradient-hold and clear loop is byte-identical')
    old_reader = common.read(HERE / 'basis-original-read-actual.py')
    new_reader = common.read(HERE / 'read_actual.py')
    start = "        for index,event in enumerate(row['constructions']):\n"
    end = "        need(row['final']['leaf_gradient'] is None"
    need(section(old_reader, start, end) == section(new_reader, start, end),
         'every original construction, retention, backward, hold and clear predicate remains byte-identical')
    return dict(status='PASS_COMPLETE_DIRECTVIEW96_SOURCE_INVERSES_AND_ORIGINAL_NUMERICAL_LOOPS_ONLY',
        source_inverses=results, original_actual_numerical_lifecycle_loop_byte_identical=True,
        original_full_lifecycle_reader_predicates_byte_identical=True,
        only_additional_view_creation_and_view_release_are_new_observations=True,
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
