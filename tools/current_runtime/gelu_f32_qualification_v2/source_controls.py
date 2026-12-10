#!/usr/bin/env python3
"""Frozen GELU corpus, exact raw-word comparisons, wire modes and full-source controls."""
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
CASES = '3ae3497f081028d42697e1e916fd88dcad86facea6d18bb5715a7dfbe307ed5b'
REJECTIONS = '76d79f2010b0ba0481fb7a2f27ca645270838090e396ff5309e82ce94b1d4ce3'
LIFECYCLE = '993b3d58b88a5be47eb516a2f6c298ee6018d274f8c50539d6cf84d7c859c1c6'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(name):
    path = HERE / (name + '.py')
    spec = importlib.util.spec_from_file_location('gelu_control_' + name, path)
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
         and cases.summary(rows) == contract['matrix'], 'whole original corpus and all backward denominators')
    need(cases.digest(rejected) == REJECTIONS == contract['rejections_sha256'] and len(rejected) == 34,
         'all original invalid-mode cases and explicit dtype boundaries')
    need(cases.digest(lifecycle) == LIFECYCLE == contract['lifecycle_specifications_sha256'] and len(lifecycle) == 86,
         'all original lifecycle roles for both approximation modes')
    original = cases.original_specifications()
    need(len(original) == 5442 and len(rows) == 5430, 'no original reference row dropped')
    for index, row in enumerate(rows):
        rank = len(row['shape'])
        need(row['index'] == row['original_index'] == index and row['original'] == original[index]
             and 0 <= rank <= 4 and len(row['input_strides']) == len(row['seed_strides']) == rank,
             'original complete shapes, strides and order')
        need(row['output_shape'] == row['shape'] and row['requires_grad'] is True
             and row['direct_leaf'] is True and row['leaf_mode'] == 'view', 'every case is a real strided gradient leaf')
        need(row['wire_mode'] == {'none': 0, 'tanh': 1}[row['approximate']], 'explicit original approximation mode')
        extent, physical = cases.storage(row['shape'], row['input_strides'], row['input_offset'], row['original']['input_words'])
        seed_extent, seed = cases.storage(row['shape'], row['seed_strides'], row['seed_offset'], row['original']['seed_words'])
        need(row['root_shape'] == [extent] and row['root_hex'] == physical
             and row['seed_extent'] == seed_extent and row['seed_root_hex'] == seed,
             'complete physical input and independent seed storages including gaps and offsets')
    invalid = [row for row in rejected if row['dtype'] == 0]
    need(len(invalid) == 12 and {row['original_index'] for row in invalid} == set(range(5430, 5442))
         and {row['approximate'] for row in invalid} == {'', 'NONE', 'TANH', 'bogus'}
         and all(row['expected_status'] == 1 for row in invalid), 'every original invalid enum including empty input')
    bounded = [row for row in rejected if row['dtype'] != 0]
    need(len(bounded) == 22 and {row['dtype'] for row in bounded} == set(range(1, 7))
         and all(row['expected_status'] == 7 and row['reference_parity_claimed'] is False for row in bounded),
         'explicit non-F32 boundary has no reference-parity credit')
    private = [row for row in bounded if row['dtype'] == 3]
    need(len(private) == 2 and all(row['shape'] == [] and len(bytes.fromhex(row['root_hex'])) == 8 for row in private),
         'private scalar64 uses actual rank-zero114/107 construction in both modes')
    need({row['approximate'] for row in lifecycle} == {'none', 'tanh'}
         and all({row['original_role'] for row in lifecycle if row['approximate'] == mode} == set(range(43))
                 for mode in ('none', 'tanh')), 'all43 prior lifecycle roles retained separately for both modes')


def expect_refusal(refusals, role, operation):
    try:
        operation()
    except AssertionError as error:
        refusals.append(dict(role=role, error=str(error)))
    else:
        raise AssertionError('invalid input admitted: ' + role)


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
    for mode in (0, 1, 2, 3, 4, 5, 1 << 63, (1 << 64) - 1):
        actual = struct.pack('<4Q', *gate.command(0x0123456789abcdef, dict(wire_mode=mode)))
        need(actual == struct.pack('<4Q', 3, 65559, 0x0123456789abcdef, mode),
             'exact operation, selector, handle and raw integer approximation offset')
    proof = json.loads(bundle['original-helper-functions.json'])
    original = (ROOT / proof['original_path']).read_bytes()
    need(sha(original) == proof['original_sha256'], 'whole original metadata, Owner and typed-factory source')
    for name, expected in proof['functions'].items():
        bodies = []
        for raw_source in (original, bundle['gate.py']):
            source = raw_source.decode()
            found = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == name]
            need(len(found) == 1, 'one original full helper definition')
            bodies.append((ast.get_source_segment(source, found[0]) + '\n').encode())
        need(bodies[0] == bodies[1] and sha(bodies[0]) == expected, 'complete original helper body unchanged')
    watched, inverse = load('framework_controls').verify(HERE, ROOT, negative_controls=True)
    refusals = []
    for name in sorted(bundle):
        changed = dict(bundle); changed[name] += b'\n# unadmitted change\n'
        expect_refusal(refusals, 'whole-file:' + name, lambda: verify_bundle(changed, contract))
    for role in ('remove-main', 'disable-backward', 'change-mode', 'change-input-word', 'change-seed-word',
                 'change-output-shape', 'remove-refusal', 'accept-invalid-mode', 'remove-lifecycle', 'remove-repeat'):
        matrix, rejection, life, altered_contract = rows, rejected, lifecycle, contract
        if role in ('remove-main', 'disable-backward', 'change-mode', 'change-input-word', 'change-seed-word', 'change-output-shape'):
            matrix = copy.deepcopy(rows)
            if role == 'remove-main': matrix.pop()
            elif role == 'disable-backward': matrix[0]['requires_grad'] = False
            elif role == 'change-mode': matrix[0]['wire_mode'] ^= 1
            elif role == 'change-input-word': matrix[0]['root_hex'] = '01000000'
            elif role == 'change-seed-word': matrix[0]['seed_root_hex'] = '01000000'
            else: matrix[0]['output_shape'] = [5]
        elif role in ('remove-refusal', 'accept-invalid-mode'):
            rejection = copy.deepcopy(rejected)
            if role == 'remove-refusal': rejection.pop()
            else: rejection[0]['expected_status'] = 0
        elif role == 'remove-lifecycle': life = lifecycle[:-1]
        else:
            altered_contract = copy.deepcopy(contract); altered_contract['matrix']['repeat_backwards'] = 0
        expect_refusal(refusals, role, lambda: verify_rows(matrix, rejection, life, cases, altered_contract))
    words = [0, 0x80000000, 0x3f800000, 0x00000001, 0x7f800000, 0xff800000,
             0x7fc00042, 0xffc12345, 0x7f800001, 0xff800001]
    exact = struct.pack('<%dI' % len(words), *words)
    counter = gate.counter(); gate.compare(exact, exact, 'exact-finite-zero-infinity-NaN-word-control', counter)
    need(counter == dict(words=10, finite=2, NaN_bits=4, infinity_bits=2, zero_bits=2),
         'positive control counts raw signaling/quiet NaN words without conversion')
    for index, word in enumerate(words):
        for bit in range(32):
            changed = list(words); changed[index] = word ^ (1 << bit)
            modified = struct.pack('<%dI' % len(changed), *changed)
            expect_refusal(refusals, 'raw-word:%d:bit:%d' % (index, bit),
                           lambda: gate.compare(modified, exact, 'changed-raw-word', gate.counter()))
    expect_refusal(refusals, 'missing-word', lambda: gate.compare(exact[:-4], exact, 'missing-word', gate.counter()))
    expect_refusal(refusals, 'partial-word', lambda: gate.compare(b'\0', b'\0', 'partial-word', gate.counter()))
    for value in (-1, 1 << 64, True, 0.0, None):
        expect_refusal(refusals, 'invalid-wire-type:' + repr(value), lambda: gate.command(1, dict(wire_mode=value)))
    need(len(refusals) == len(bundle) + 10 + 320 + 2 + 5, 'all explicit negative controls executed')
    result = dict(status='PASS_PREMEASUREMENT_SOURCE_CONTROLS_ONLY', input_contract_sha256=sha(raw),
                  cases_sha256=CASES, matrix=cases.summary(rows), lifecycle_cases=86,
                  original_metadata_owner_factory_functions_byte_identical=True,
                  every_raw_F32_bit_difference_refused=True, raw_integer_wire_mode_verified=True,
                  framework_inverse=inverse, actual_negative_controls=len(refusals), refusals=refusals,
                  native_executed=False, Torch_executed=False, numerical_qualification=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ('status', 'input_contract_sha256', 'actual_negative_controls')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-input-contract-sha256', required=True)
    run(parser.parse_args())
