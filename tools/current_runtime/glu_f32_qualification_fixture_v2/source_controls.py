#!/usr/bin/env python3
"""Frozen GLU source and actual tamper-refusal controls; no numeric credit."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUT_CONTRACT = '4616405d99bc55af31805066048676aa4c49e408801c978a00f0ec5fd9cde996'
CASES = '36e3685e1969dbd005e3dfc283f3637e7e00bd8fd14c77537506d89fb8d97575'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value


def verify_bundle(bundle, contract):
    need(set(bundle) == set(contract['local_inputs']), 'all and only complete fixed input sources')
    for name, expected in contract['local_inputs'].items():
        need(sha(bundle[name]) == expected, 'complete input source digest: ' + name)


def verify_rows(rows, rejected, lifecycle, cases, contract):
    need(cases.digest(rows) == CASES == contract['cases_sha256'], 'whole ordered main corpus')
    need(cases.summary(rows) == contract['matrix'], 'all original main denominators')
    need(cases.digest(rejected) == contract['rejections_sha256'] and len(rejected) == 55,
         'complete rejection corpus and denominator')
    need(cases.digest(lifecycle) == contract['lifecycle_specifications_sha256'] and len(lifecycle) == 35,
         'complete lifecycle corpus and denominator')
    for index, row in enumerate(rows):
        rank = len(row['shape'])
        need(row['index'] == index and 1 <= rank <= 4 and len(row['input_strides']) == rank,
             'contiguous index and complete rank/strides')
        need(row['dim_u64'] == (row['dim'] & cases.MASK) and -rank <= row['dim'] < rank
             and row['dim'] % rank == row['axis'], 'exact signed64 wire dimension')
        need(row['output_shape'] == cases.half_shape(row['shape'], row['axis']), 'exact half output and seed shape')
        need(len(bytes.fromhex(row['root_hex'])) == 4 * math.prod(row['root_shape']), 'complete physical source')
        if math.prod(row['shape']):
            need(len(bytes.fromhex(row['root_hex'])) // 4 >= cases.extent(row['shape'], row['input_strides'], row['input_offset']),
                 'all input coordinates fit actual Storage')
        if math.prod(row['output_shape']):
            need(len(bytes.fromhex(row['seed_root_hex'])) // 4 >= cases.extent(row['output_shape'], row['seed_strides'], row['seed_offset']),
                 'all seed coordinates fit actual Storage')
    for shape in cases.SHAPES:
        for axis, extent in enumerate(shape):
            if extent % 2 == 0:
                need({r['dim'] for r in rows if tuple(r['shape']) == shape and r['axis'] == axis}
                     >= {axis, axis - len(shape)}, 'every legal positive and negative axis')
    need({r['dtype'] for r in rejected if r['dtype']} == {1, 2, 3, 4, 5, 6}, 'six non-F32 boundaries')
    need({-(1 << 63), (1 << 63) - 1} <= {r['dim'] for r in rejected}, 'both signed64 extremes')


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated CPython3.12 source controls without Torch')
    raw = (HERE / 'input-contract.json').read_bytes()
    need(sha(raw) == INPUT_CONTRACT, 'entire premeasurement input contract')
    contract = json.loads(raw)
    bundle = {name: (HERE / name).read_bytes() for name in contract['local_inputs']}
    verify_bundle(bundle, contract)
    cases = load(HERE / 'cases.py', 'glu_source_fixed_inputs')
    controls = load(HERE / 'controls.py', 'glu_source_fixed_lifetimes')
    rows, rejected, lifecycle = cases.cases(), cases.rejection_cases(), controls.specifications()
    verify_rows(rows, rejected, lifecycle, cases, contract)
    proof = json.loads(bundle['original-helper-functions.json'])
    original = (ROOT / proof['original_path']).read_bytes()
    need(sha(original) == proof['original_sha256'], 'entire original strict comparator source')
    for name, expected in proof['functions'].items():
        texts = []
        for raw_source in (original, bundle['gate.py']):
            source = raw_source.decode()
            found = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
            need(len(found) == 1, 'one full original helper definition')
            texts.append((ast.get_source_segment(source, found[0]) + '\n').encode())
        need(texts[0] == texts[1] and sha(texts[0]) == expected, 'unchanged whole comparison/metadata functions')
    resource_proof = json.loads(bundle['resource-template-inverse.json'])
    recovered = resource_proof['full_derived_resource_tail']
    need(recovered in bundle['controls.py'].decode(), 'complete actual resource tail')
    for edit in reversed(resource_proof['edits']):
        need(recovered.count(edit['after']) == edit['count'], 'unambiguous whole resource inverse')
        recovered = recovered.replace(edit['after'], edit['before'])
    need(recovered == resource_proof['full_original_resource_tail']
         and sha(recovered.encode()) == resource_proof['original_tail_sha256'], 'all original resource predicates recovered')
    refusals = []
    for name in sorted(bundle):
        modified = dict(bundle); modified[name] += b'\n# unadmitted tamper\n'
        try:
            verify_bundle(modified, contract)
        except AssertionError as exc:
            refusals.append(dict(role='whole-file-tamper:' + name, error=str(exc)))
        else:
            raise AssertionError('modified complete source admitted')
    mutations = []
    changed = copy.deepcopy(rows); changed.pop(); mutations.append(('removed-main-case', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['requires_grad'] = 0; mutations.append(('disabled-backward', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['dim_u64'] ^= 1; mutations.append(('changed-wire-dim', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows)
    positive = next(i for i, row in enumerate(changed) if row['output_shape'] != row['shape'])
    changed[positive]['output_shape'] = changed[positive]['shape']
    mutations.append(('full-shape-seed', changed, rejected, lifecycle))
    changed = copy.deepcopy(rejected); changed[-1]['expected_status'] = 0; mutations.append(('accepted-rejection', rows, changed, lifecycle))
    changed = copy.deepcopy(lifecycle); changed.pop(); mutations.append(('removed-lifecycle', rows, rejected, changed))
    for role, matrix, rejection, life in mutations:
        try:
            verify_rows(matrix, rejection, life, cases, contract)
        except AssertionError as exc:
            refusals.append(dict(role=role, error=str(exc)))
        else:
            raise AssertionError('mutated frozen corpus admitted: ' + role)
    need(len(refusals) == len(bundle) + 6 == 13, 'all13 actual negative source controls')
    fixture_report = load(HERE / 'refusal_fixture_controls.py', 'glu_private_scalar_fixture_controls').verify(HERE)
    report = dict(schema='heptatorch.glu-f32.source-controls.v1',
        private_scalar_fixture_derivation=fixture_report,
        status='PASS_FROZEN_INPUT_AND_HELPER_SOURCE_CONTROLS_ONLY', input_contract_sha256=INPUT_CONTRACT,
        matrix=cases.summary(rows), lifecycle_cases=len(lifecycle), rejection_cases=len(rejected),
        complete_main_corpus_sha256=CASES, original_comparison_functions_byte_identical=True,
        complete_original_resource_inverse=True, actual_negative_controls=len(refusals), refusals=refusals,
        native_executed=False, Torch_executed=False, numeric_qualification=False,
        source_control_driver_sha256=sha(Path(__file__).read_bytes()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args())
