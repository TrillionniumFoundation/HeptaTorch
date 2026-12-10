#!/usr/bin/env python3
"""Frozen input/source and real numeric-comparator refusal controls; no native claim."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    path = HERE / (name + '.py')
    spec = importlib.util.spec_from_file_location('prelu_source_' + name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def main(args):
    common = load('common')
    common.need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
                and sys.flags.dont_write_bytecode and not sys.flags.optimize, 'actual isolated unoptimized3.12')
    common.need(common.sha(Path(__file__).read_bytes()) == args.expected_source_sha256, 'entire source-control executable externally pinned')
    common.need(common.sha((HERE / 'input-contract.json').read_bytes()) == args.expected_contract_sha256, 'entire input contract externally pinned')
    contract = common.input_contract()
    cases, gate, controls, resources = (load(name) for name in ('cases', 'gate', 'controls', 'resources'))
    controls.configure(cases, gate)
    rows, rejected, life = common.verify_frozen_corpus(contract, cases, gate, controls, resources)
    common.need(cases.summary(rows) == contract['matrix'] and len(rows) == 11152
        and sum(row['requires_grad'] for row in rows) == 9767 and cases.digest(rows) == contract['cases_sha256']
        and len(rejected) == 57 and cases.digest(rejected) == contract['rejections_sha256']
        and len(life) == 103 and cases.digest(life) == contract['lifecycle_specifications_sha256'],
        'complete initial corpus, two learned inputs,57 refusals and103 fixed lifetimes')
    common.need(sum(row['family'] == 'scalar-three-word-complete-cross' for row in rows) == 4096
        and {tuple(row[r]['requires_grad'] for r in gate.ROLES) for row in rows} ==
            {(False, False), (True, False), (False, True), (True, True)}
        and {row['alias_mode'] for row in rows} == {'distinct', 'same-node', 'shared-storage'}
        and {len(row['input']['shape']) for row in rows} == {0, 1, 2, 3, 4},
        'all16^3 operands, every gradient mask, rank and alias role are represented')
    text = (HERE / 'gate.py').read_text()
    lines = text.splitlines(keepends=True)
    functions = {node.name: ''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.parse(text).body
                 if isinstance(node, ast.FunctionDef)}
    origins = json.loads((HERE / 'original-helper-functions.json').read_bytes())
    for name in ('compare', 'check_result'):
        common.need(common.sha(functions[name].encode()) == origins[name]['sha256'] and
            origins[name]['whole_function_byte_identical'], 'whole original numeric and metadata function: ' + name)
    controls_result = []
    for field, altered in (('cases_sha256', '0'*64), ('rejections_sha256', '0'*64),
                           ('lifecycle_specifications_sha256', '0'*64)):
        fake = dict(contract); fake[field] = altered
        refused_variant = False
        try:
            common.verify_frozen_corpus(fake, cases, gate, controls, resources)
        except AssertionError:
            refused_variant = True
        common.need(refused_variant, 'actual corpus admission refuses altered identity')
        controls_result.append(dict(name='immutable-input-'+field, rejected=True, scope='complete frozen identity'))
    for name in ('cases.py', 'gate.py', 'controls.py', 'resources.py', 'common.py'):
        original = (HERE / name).read_bytes()
        changed = original + b'\n# deliberate source-control tamper\n'
        files = {key: (HERE / key).read_bytes() for key in contract['local_inputs']}
        files[name] = changed
        refused_variant = False
        try:
            common.validate_input_bytes(contract, files)
        except AssertionError:
            refused_variant = True
        common.need(refused_variant, 'actual complete-byte source admission refuses ' + name)
        controls_result.append(dict(name='complete-source-'+name, rejected=True, scope='complete frozen identity'))
    # These execute the unchanged numeric comparator and require its actual AssertionError.
    for name, actual, wanted in (('signed-zero', 0, 0x80000000), ('NaN-finite', 0x7fc00001, 0x3f800000),
                                ('infinity-sign', 0x7f800000, 0xff800000), ('finite-tolerance', 0x3f800000, 0x40000000),
                                ('complete-word-length', None, 0)):
        a = b'' if actual is None else struct.pack('<I', actual)
        error = None
        try:
            gate.compare(a, struct.pack('<I', wanted), name, gate.counter())
        except AssertionError as exc:
            error = str(exc)
        common.need(error is not None, 'actual comparator must reject ' + name)
        controls_result.append(dict(name=name, rejected=True, error=error, scope='executed frozen comparator'))
    resource_specs = [resources.specification(cases, flag) for flag in (False, True)]
    common.need(cases.digest(resource_specs) == contract['resource_specifications_sha256'], 'both real OOM input corpora fixed')
    fixture_report = load('refusal_fixture_controls').verify(HERE)
    result = dict(status='PASS_SOURCE_CORPUS_AND_COMPARATOR_CONTROLS_ONLY', matrix=contract['matrix'],
        private_scalar_fixture_derivation=fixture_report,
        lifecycle_cases=103, resource_cases=2, controls=controls_result, input_contract_sha256=args.expected_contract_sha256,
        source_controls_sha256=args.expected_source_sha256, native_executed=False, Torch_executed=False,
        native_numeric_qualification=False, full_pytorch_rewrite_complete=False)
    common.need(len(controls_result) == 13, 'all thirteen actual source/comparator controls')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    common.need(not args.output.exists(), 'fresh source-control report')
    common.dump(args.output, result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-contract-sha256', required=True)
    parser.add_argument('--expected-source-sha256', required=True)
    main(parser.parse_args())
