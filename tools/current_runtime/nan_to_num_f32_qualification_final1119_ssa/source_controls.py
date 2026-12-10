#!/usr/bin/env python3
"""Frozen NanToNum input, raw64 wire, helper and whole-framework source controls."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASES = '2244e44c81b3a72719d36b194e9d162a1a882b91f291e7a7394d231a5e0bcd7b'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(name):
    path = HERE / (name + '.py')
    spec = importlib.util.spec_from_file_location('nan_to_num_control_' + name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify_bundle(bundle, contract):
    need(set(bundle) == set(contract['local_inputs']), 'all and only complete premeasurement inputs')
    for name, expected in contract['local_inputs'].items():
        need(sha(bundle[name]) == expected, 'entire premeasurement source: ' + name)


def verify_rows(rows, rejected, lifecycle, cases, contract):
    need(cases.digest(rows) == CASES == contract['cases_sha256']
         and cases.summary(rows) == contract['matrix'], 'whole fixed main corpus and all denominators')
    need(cases.digest(rejected) == contract['rejections_sha256'] and len(rejected) == 204,
         'all complete explicit dtype and invalid-wire refusal cases')
    need(cases.digest(lifecycle) == contract['lifecycle_specifications_sha256'] and len(lifecycle) == 43,
         'all complete lifecycle cases')
    for index, row in enumerate(rows):
        rank = len(row['shape'])
        need(row['index'] == index and 0 <= rank <= 4
             and len(row['input_strides']) == len(row['seed_strides']) == rank,
             'complete rank, input stride and independent seed stride')
        need(row['output_shape'] == row['shape'] and 0 <= row['present'] <= 7 and row['reserved'] == 0,
             'exact unchanged shape and valid parameter mask')
        need(all(0 <= row[name] <= cases.MASK for name in ('nan_u64', 'posinf_u64', 'neginf_u64')),
             'every complete raw64 parameter word')
        need(len(bytes.fromhex(row['root_hex'])) == 4 * math.prod(row['root_shape']),
             'complete physical input Storage')
        if math.prod(row['shape']):
            need(len(bytes.fromhex(row['root_hex'])) // 4 >= cases.extent(
                 row['shape'], row['input_strides'], row['input_offset']), 'input view fits actual Storage')
            need(len(bytes.fromhex(row['seed_root_hex'])) // 4 >= cases.extent(
                 row['shape'], row['seed_strides'], row['seed_offset']), 'seed view fits actual Storage')
    need({row['present'] for row in rows} == set(range(8)), 'all eight argument presence combinations')
    for name in ('nan_u64', 'posinf_u64', 'neginf_u64'):
        for present in range(8):
            values = {row['replacement_word'] for row in rows
                      if row['family'] == 'all-F64-replacement-boundaries'
                      and row['replacement_parameter'] == name and row['present'] == present}
            need(values == set(cases.argument_words()), 'all34 raw64 boundaries for each parameter and presence mask')
    need({row['dtype'] for row in rejected if row['dtype']} == set(range(1, 7)), 'six explicit non-F32 scope boundaries')
    private = [row for row in rejected if row['dtype'] == 3]
    need(len(private) == 1 and private[0]['shape'] == [] and len(bytes.fromhex(private[0]['root_hex'])) == 8,
         'private scalar64 uses the actual rank-zero114/107 construction')
    need({row['present'] for row in rejected if row['family'] == 'every-illegal-presence-bit'}
         == {1 << bit for bit in range(3, 64)}, 'every illegal presence-word bit')
    need({row['reserved'] for row in rejected if row['family'] == 'every-reserved-word-bit'}
         == {1 << bit for bit in range(64)}, 'every reserved-word bit')


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated unoptimized CPython3.12 source controls')
    raw = (HERE / 'input-contract.json').read_bytes()
    need(sha(raw) == args.expected_input_contract_sha256, 'entire external premeasurement contract pin')
    contract = json.loads(raw)
    bundle = {name: (HERE / name).read_bytes() for name in contract['local_inputs']}
    verify_bundle(bundle, contract)
    cases, controls, gate = load('cases'), load('controls'), load('gate')
    rows, rejected, lifecycle = cases.cases(), cases.rejection_cases(), controls.specifications()
    verify_rows(rows, rejected, lifecycle, cases, contract)
    sample = dict(nan_u64=0x8000000000000000, posinf_u64=0x7ff0000000000000,
                  neginf_u64=0xfff8000000000042, present=7, reserved=0)
    actual = struct.pack('<8Q', *gate.command(0x0123456789abcdef, sample))
    need(actual == struct.pack('<8Q', 3, 65557, 0x0123456789abcdef, 0x8000000000000000,
                              0x7ff0000000000000, 0xfff8000000000042, 7, 0),
         'exact eight-word command and independent raw64 parameter field offsets')
    proof = json.loads(bundle['original-helper-functions.json'])
    original = (ROOT / proof['original_path']).read_bytes()
    need(sha(original) == proof['original_sha256'], 'whole original strict numeric comparator source')
    for name, expected in proof['functions'].items():
        bodies = []
        for raw_source in (original, bundle['gate.py']):
            source = raw_source.decode()
            found = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == name]
            need(len(found) == 1, 'one original full comparator definition')
            bodies.append((ast.get_source_segment(source, found[0]) + '\n').encode())
        need(bodies[0] == bodies[1] and sha(bodies[0]) == expected, 'complete original numeric and metadata predicates unchanged')
    watched, inverse = load('framework_controls').verify(HERE, ROOT, negative_controls=True)
    refusals = []
    for name in sorted(bundle):
        changed = dict(bundle); changed[name] += b'\n# unadmitted change\n'
        try:
            verify_bundle(changed, contract)
        except AssertionError as exc:
            refusals.append(dict(role='whole-file:' + name, error=str(exc)))
        else:
            raise AssertionError('changed frozen source admitted')
    mutations = []
    changed = copy.deepcopy(rows); changed.pop(); mutations.append(('removed-main', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['requires_grad'] = 0; mutations.append(('disabled-backward', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['nan_u64'] ^= 1; mutations.append(('changed-raw64-parameter', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['present'] ^= 1; mutations.append(('changed-presence', changed, rejected, lifecycle))
    changed = copy.deepcopy(rows); changed[1]['output_shape'] = [5]; mutations.append(('changed-output-shape', changed, rejected, lifecycle))
    changed = copy.deepcopy(rejected); changed[-1]['expected_status'] = 0; mutations.append(('accepted-wire-refusal', rows, changed, lifecycle))
    changed = copy.deepcopy(rejected); changed.pop(); mutations.append(('removed-refusal', rows, changed, lifecycle))
    changed = copy.deepcopy(lifecycle); changed.pop(); mutations.append(('removed-lifecycle', rows, rejected, changed))
    for role, matrix, rejection, life in mutations:
        try:
            verify_rows(matrix, rejection, life, cases, contract)
        except AssertionError as exc:
            refusals.append(dict(role=role, error=str(exc)))
        else:
            raise AssertionError('changed frozen corpus admitted: ' + role)
    need(len(refusals) == len(bundle) + 8, 'all complete source and corpus negative controls executed')
    report = dict(status='PASS_PREMEASUREMENT_SOURCE_CONTROLS_ONLY', input_contract_sha256=sha(raw),
                  cases_sha256=CASES, matrix=cases.summary(rows), lifecycle_cases=43,
                  original_numeric_and_metadata_functions_byte_identical=True,
                  raw64_wire_fields_verified=True, framework_inverse=inverse,
                  actual_negative_controls=len(refusals), refusals=refusals,
                  native_executed=False, Torch_executed=False, numerical_qualification=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-input-contract-sha256', required=True)
    run(parser.parse_args())
