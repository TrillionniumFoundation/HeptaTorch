#!/usr/bin/env python3
"""Execute complete gate derivation, input census and real refusal controls."""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def segment(raw, name):
    text = raw.decode()
    matches = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(matches) == 1
    return ast.get_source_segment(text, matches[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    args.output.parent.mkdir(parents=True, exist_ok=True)
    assert not args.output.exists()
    derive = load(HERE / 'derive.py', 'combined_selu_source_derivation_controls')
    original, proof = derive.verify_derived()
    expected, expected_proof = derive.render(original)
    assert proof == expected_proof
    unchanged = {}
    for name in ('compare', 'observe', 'check_result'):
        old = segment(original['qualify_main.py'], name)
        assert old == segment(expected['qualify_main.py'], name)
        unchanged[name] = hashlib.sha256(old.encode()).hexdigest()
    old_cases = load(derive.ORIGINAL / 'cases.py', 'combined_selu_original_complete_cases')
    new_cases = load(HERE / 'cases.py', 'combined_selu_derived_complete_cases')
    rows = new_cases.cases()
    assert rows == old_cases.cases() and len(rows) == 2680
    assert sum(row['requires_grad'] for row in rows) == 1344
    assert sum(row['direct_leaf'] for row in rows) == 1232
    old_controls = load(derive.ORIGINAL / 'controls.py', 'combined_selu_original_lifetimes')
    new_controls = load(HERE / 'controls.py', 'combined_selu_derived_lifetimes')
    lifetimes = new_controls.specifications()
    assert lifetimes == old_controls.specifications() and len(lifetimes) == 26
    mutations = [
        ('qualify_main.py', '(76 if spec["requires_grad"] else 0)', '(74 if spec["requires_grad"] else 0)', 'wrong-Mish-main-graph'),
        ('controls.py', 'actual_output["graph_operation"]==76', 'actual_output["graph_operation"]==74', 'wrong-Mish-lifetime-graph'),
        ('qualify_main.py', 'list(range(2680))', 'list(range(2679))', 'removed-matrix-row'),
        ('qualify_main.py', 'limit = 2e-7 + 2e-6 * abs(wanted)', 'limit = 1.0 + 1.0 * abs(wanted)', 'weakened-finite-tolerance'),
        ('qualify_main.py', 'if a_bits != b_bits:', 'if False:', 'removed-exact-zero-sign'),
        ('read_record.py', 'owners.observed == set(owners.rows)', 'True', 'removed-complete-Owner-census'),
        ('read_record.py', 'counters==report["numerical_checks"]', 'True', 'removed-whole-counter-replay'),
        ('cases.py', None, None, 'changed-frozen-case-source'),
        ('oracle-contract.json', None, None, 'changed-frozen-oracle-contract'),
    ]
    refusals = []
    for name, before, after, role in mutations:
        with tempfile.TemporaryDirectory(prefix='selu-source-refusal-', dir=args.output.parent) as temporary:
            directory = Path(temporary)
            for relative, raw in expected.items():
                (directory / relative).write_bytes(raw)
            (directory / 'source-derivation.json').write_bytes((HERE / 'source-derivation.json').read_bytes())
            raw = (directory / name).read_bytes()
            if before is None:
                mutated = raw + b'\n'
            else:
                assert raw.count(before.encode()) == 1
                mutated = raw.replace(before.encode(), after.encode())
            (directory / name).write_bytes(mutated)
            refused = False
            try:
                derive.verify_derived(directory)
            except AssertionError:
                refused = True
            assert refused, 'actual whole-source refusal missing: ' + role
            refusals.append(dict(role=role, file=name, rejected=True,
                changed_sha256=hashlib.sha256(mutated).hexdigest()))
    namespace = dict(math=math, struct=struct)
    exec(compile(segment(original['qualify_main.py'], 'compare'), 'frozen-compare.py', 'exec'), namespace)
    compare = namespace['compare']
    def counters():
        return dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                    max_absolute_error=0.0, max_relative_error=0.0)
    for actual, expected_value, label in ((2.0, 1.0, 'finite-error'), (float('nan'), 1.0, 'NaN-class'),
            (float('inf'), -float('inf'), 'infinity-sign'), (0.0, -0.0, 'zero-sign')):
        rejected = False
        try:
            compare(struct.pack('<f', actual), struct.pack('<f', expected_value), label, counters())
        except AssertionError:
            rejected = True
        assert rejected, 'frozen comparator failed to reject ' + label
        refusals.append(dict(role=label, executed_original_comparator=True, rejected=True))
    positive = counters()
    for value in (1.0, -2.5, float('nan'), float('inf'), -0.0):
        raw = struct.pack('<f', value)
        compare(raw, raw, 'exact-original-positive', positive)
    assert positive['words'] == 5
    derive.verify_derived()
    assert 'torch' not in sys.modules
    report = dict(status='PASS_COMPLETE_DERIVATION_AND_13_SOURCE_COMPARATOR_REFUSALS_ONLY',
        cases=2680, first_backwards=1344, direct_leaf_cases=1232, lifecycle_cases=26,
        cases_sha256=hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        lifetime_inputs_sha256=hashlib.sha256(json.dumps(lifetimes, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        whole_original_gate_files_restored=True, graph_protocol_corrections=2,
        unchanged_functions=unchanged, refusals=refusals, positive_comparator_checks=positive,
        source_only=True, native_executed=False, Torch_executed=False, numeric_qualification=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
