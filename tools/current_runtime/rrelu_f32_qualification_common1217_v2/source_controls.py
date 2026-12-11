#!/usr/bin/env python3
"""Frozen RReLU corpus, exact raw-word comparisons, wire modes and full-source controls."""
import argparse
import base64
import contextlib
import io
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
CASES = '931f2e6fd8624b145a6a822a94639778d8e3fe22b39099a8ed59084e02e20c87'
REJECTIONS = 'f230521787f2d8e22b29cab03e3728dd5677cbce9c0f143c24066b25188ab69d'
LIFECYCLE = '31155221aa2177b280da69d86cc19303c292451fcdc98afaa5d69af80c5c5167'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(name):
    path = HERE / (name + '.py')
    spec = importlib.util.spec_from_file_location('rrelu_control_' + name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify_bundle(bundle, contract):
    need(set(bundle) == set(contract['local_inputs']), 'all and only complete premeasurement inputs')
    for name, expected in contract['local_inputs'].items():
        need(sha(bundle[name]) == expected, 'entire premeasurement source: ' + name)


def verify_rows(rows,rejected,lifecycle,cases,contract):
    return load('source_rows').verify_rows(rows,rejected,lifecycle,cases,contract)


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
    cases, controls, gate = load('cases'), load('reference_controls'), load('gate')
    rows, rejected, lifecycle = cases.cases(), cases.rejection_cases(), controls.specifications()
    verify_rows(rows, rejected, lifecycle, cases, contract)
    for mode in (0, 1, 2, 3, 4, 5, 1 << 63, (1 << 64) - 1):
        spec=dict(lower_word=0x3fc0000000000000,upper_word=0x3fd5555555555555,training=False,wire_training=mode)
        actual=struct.pack('<8Q',*gate.command(0x0123456789abcdef,spec,0x1122334455667788))
        need(actual==struct.pack('<8Q',3,65560,0x0123456789abcdef,spec['lower_word'],spec['upper_word'],mode,0x1122334455667788,0),'all eight exact wire words and parameter/Generator offsets')
    proof = json.loads(bundle['original-helper-functions.json'])
    original = (HERE / 'framework-original/gate.py').read_bytes()
    need(sha(original) == 'a6aae10728a46b7a2eb97392ddb533166b8b7643b33dfe4fedd7e137b55cd9a3', 'whole original metadata, Owner and typed-factory source')
    for name, expected in proof.items():
        bodies = []
        for raw_source in (original, bundle['gate.py']):
            source = raw_source.decode()
            found = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == name]
            need(len(found) == 1, 'one original full helper definition')
            bodies.append(ast.get_source_segment(source, found[0]).encode())
        need(bodies[0] == bodies[1] and sha(bodies[0]) == expected, 'complete original helper body unchanged')
    matrix_proof=json.loads(bundle['native-matrix-derivation.json'])
    original_text=original.decode();current_text=bundle['gate.py'].decode()
    extract=lambda text:ast.get_source_segment(text,next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='execute'))
    need(extract(original_text)==matrix_proof['original_function']and extract(current_text)==matrix_proof['derived_function'],'complete actual matrix functions equal both derivation endpoints')
    restored=matrix_proof['derived_function']
    for edit in reversed(matrix_proof['edits']):
        need(restored.count(edit['after'])==edit['count'],'exact full native matrix inverse segment')
        restored=restored.replace(edit['after'],edit['before'])
    need(restored==matrix_proof['original_function'],'all original matrix numeric, layout and Owner predicates fully recovered')
    watched, inverse = load('framework_controls').verify(HERE, ROOT, negative_controls=True)
    lifetime_proof=json.loads(bundle['runtime-validation-derivation.json'])
    lifetime_checker=load('runtime-validation-verify')
    need(sha(bundle['runtime-validation-verify.py'])==lifetime_proof['verification_source_sha256'],'whole original lifecycle source checker pin')
    for entry in lifetime_proof['files']:
        actual_original=(ROOT/entry['original_repository_path']).read_bytes()
        need(actual_original==base64.b64decode(entry['original_base64'],validate=True)and sha(actual_original)==entry['original_sha256'],'complete physical original lifecycle template')
    captured=io.StringIO()
    with contextlib.redirect_stdout(captured):lifetime_checker.main()
    lifetime_report=json.loads(captured.getvalue())
    need(lifetime_report==json.loads(bundle['runtime-validation-source-controls.json'])and lifetime_report['refusal_count']==14,'all14 original lifecycle/resource source refusal predicates reproduced exactly')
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
            elif role == 'change-mode': matrix[0]['wire_training'] ^= 1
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
        expect_refusal(refusals, 'invalid-wire-type:' + repr(value), lambda: gate.command(1, dict(lower_word=0,upper_word=0,training=False,wire_training=value), 1))
    rng=load('generator');positive=json.loads(bundle['generator-positive-control.json']);state_bytes=rng.raw_state(positive)
    need(len(state_bytes)==5056,'complete actual owned Generator positive control')
    for index in range(5056):
        changed=dict(positive);raw_state=bytearray(state_bytes);raw_state[index]^=1
        changed['base64']=base64.b64encode(raw_state).decode()
        expect_refusal(refusals,'rng-state-byte:'+str(index),lambda:rng.raw_state(changed))
    for role,value in [('wrong-length',dict(positive,bytes=5055)),('wrong-digest',dict(positive,sha256='0'*64)),('short-state',dict(positive,base64=base64.b64encode(state_bytes[:-1]).decode())),('extra-state',dict(positive,base64=base64.b64encode(state_bytes+b'\0'*8).decode()))]:
        expect_refusal(refusals,role,lambda:rng.raw_state(value))
    for key in ('lower_word','upper_word','generator'):
        for value in (-1,1<<64,True,0.0,None):
            spec=dict(lower_word=0,upper_word=0,training=False,wire_training=0);handle=1
            if key=='generator':handle=value
            else:spec[key]=value
            expect_refusal(refusals,'raw-wire-field:'+key+':'+repr(value),lambda:gate.command(1,spec,handle))
    need(len(refusals)==len(bundle)+10+320+2+5+5056+4+15,'all explicit original and entire RNG negative controls executed')
    result = dict(status='PASS_PREMEASUREMENT_SOURCE_CONTROLS_ONLY', input_contract_sha256=sha(raw),
                  cases_sha256=CASES, matrix=cases.summary(), lifecycle_cases=116,
                  original_metadata_owner_factory_functions_byte_identical=True,
                  every_raw_F32_bit_difference_refused=True, every_complete_rng_state_byte_difference_refused=True, raw_integer_wire_mode_verified=True,
                  framework_inverse=inverse, lifecycle_resource_source_controls=lifetime_report, actual_negative_controls=len(refusals), refusals=refusals,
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
