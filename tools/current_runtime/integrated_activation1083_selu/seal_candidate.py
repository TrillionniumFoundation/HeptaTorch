#!/usr/bin/env python3
"""Seal one final combined image's source admission; all native gates stay pending."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REQUIRED = ('derive.py', 'source-derivation.json', 'project.py', 'qualify_main.py',
            'controls.py', 'cases.py', 'oracle-contract.json', 'read_record.py',
            'pure_reader.py', 'source_controls.py', 'seal_candidate.py', 'run.py',
            'runner-stage-origin.json', 'README.md', 'source_protocol.py', 'source-protocol-derivation.json')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate-directory', 'source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-project-sha256', 'expected-contract-sha256', 'expected-source-sha256'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--expected-functions', type=int, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        assert not (HERE / 'source-contract.json').exists(), 'never overwrite any previous candidate seal'
        derive = load(HERE / 'derive.py', 'combined_selu_preseal_derivation')
        _, inverse = derive.verify_derived()
        directory = args.candidate_directory.resolve(strict=True)
        assert directory.is_relative_to(ROOT / 'tools/current_runtime')
        assert sha((directory / 'project.py').read_bytes()) == args.expected_project_sha256
        assert sha((directory / 'source-contract.json').read_bytes()) == args.expected_contract_sha256
        project = load(directory / 'project.py', 'combined_selu_final_source_sealing')
        source = args.source.read_bytes()
        assert sha(source) == args.expected_source_sha256
        assert len(re.findall(rb'(?m)^fn [A-Za-z_]', source)) == args.expected_functions > 1069
        captured = {}
        def bind(path, expected=None):
            path = Path(path).resolve(strict=True)
            raw = path.read_bytes()
            assert expected is None or sha(raw) == expected
            row = dict(bytes=len(raw), sha256=sha(raw), mode=path.stat().st_mode & 0o777)
            assert str(path) not in captured or captured[str(path)] == row
            captured[str(path)] = row
            return raw
        result = project.verify_source(source, bind=bind)
        protocol_path = HERE / 'source_protocol.py'
        assert sha(protocol_path.read_bytes()) == '439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c'
        protocol = load(protocol_path, 'selu_source_tuple_protocol')
        canonical, actual = protocol.validate(result, args.expected_source_sha256, args.expected_functions)
        protocol_controls = protocol.refusal_controls(result, args.expected_source_sha256, args.expected_functions)
        assert actual['whole_actual_to_original800_source_chain_verified']
        local = {}
        for name in REQUIRED:
            path = HERE / name
            assert path.is_file() and not path.is_symlink()
            local[name] = sha(path.read_bytes())
        contract = dict(schema='heptatorch.combined-selu.qualification-admission.v1',
            candidate_directory=str(directory.relative_to(ROOT)), candidate_project_sha256=args.expected_project_sha256,
            candidate_contract_sha256=args.expected_contract_sha256, candidate_source_sha256=args.expected_source_sha256,
            candidate_functions=args.expected_functions, local_inputs=local,
            original_selu_contract_sha256=derive.FROZEN['source-contract.json'],
            cases=2680, first_backwards=1344, direct_leaf_cases=1232, lifecycle_cases=26, native_processes=170,
            whole_original_gate_file_inverse=True, graph_protocol_corrections=2, expected_graph=76,
            native_qualification_transferred=False, native_executed=False, Torch_executed=False,
            unique_cold_pair_and_full_native_pure_replay_still_required=True, full_pytorch_rewrite_complete=False)
        dump(HERE / 'source-contract.json', contract)
        dump(args.output / 'actual-source-inverse.json', actual)
        dump(args.output / 'source-protocol-controls.json', protocol_controls)
        dump(args.output / 'recursive-source-inputs.json', captured)
        dump(args.output / 'original-gates-inverse.json', inverse)
        report = dict(status='PASS_COMBINED_SELU_SOURCE_BINDING_ONLY', source_sha256=args.expected_source_sha256,
            functions=args.expected_functions, source_contract_sha256=sha((HERE / 'source-contract.json').read_bytes()),
            native_executed=False, numerical_qualification=False, whole_actual_to_original800_inverse=True)
        dump(args.output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump(args.output / 'failure.json', dict(status='FAIL_SOURCE_BINDING', traceback=traceback.format_exc(),
             native_executed=False, numerical_qualification=False))
        raise


if __name__ == '__main__':
    main()
