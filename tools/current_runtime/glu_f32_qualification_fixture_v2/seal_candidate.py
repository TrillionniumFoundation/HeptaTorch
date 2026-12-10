#!/usr/bin/env python3
"""Bind the frozen complete GLU gates to one final source; never transfer qualification."""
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


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated unoptimized CPython3.12 source sealer')
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        directory = args.candidate_directory.resolve(strict=True)
        need(directory.is_relative_to(ROOT / 'tools/current_runtime'), 'repository-local final source candidate')
        need(not (HERE / 'source-contract.json').exists(), 'never overwrite a sealed candidate or old qualification')
        raw = (directory / 'project.py').read_bytes()
        need(sha(raw) == args.expected_project_sha256, 'whole externally pinned final source project')
        need(sha((directory / 'source-contract.json').read_bytes()) == args.expected_contract_sha256,
             'whole externally pinned final source contract')
        spec = importlib.util.spec_from_file_location('glu_final_candidate_sealing_project', directory / 'project.py')
        project = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = project
        exec(compile(raw, str(directory / 'project.py'), 'exec', dont_inherit=True, optimize=0), project.__dict__)
        source = args.source.read_bytes()
        need(sha(source) == args.expected_source_sha256, 'whole actual final HIA source')
        need(len(re.findall(rb'(?m)^fn [A-Za-z_]', source)) == args.expected_functions,
             'actual full aggregate function count')
        captured = {}
        def bind(path, expected=None):
            path = Path(path).resolve(strict=True)
            value = path.read_bytes()
            need(expected is None or sha(value) == expected, 'complete recursive source input')
            record = dict(bytes=len(value), sha256=sha(value), mode=path.stat().st_mode & 0o777)
            need(str(path) not in captured or captured[str(path)] == record, 'one stable source identity')
            captured[str(path)] = record
            return value
        result = project.verify_source(source, bind=bind)
        protocol_path = HERE / 'source_protocol.py'
        protocol_raw = protocol_path.read_bytes()
        need(sha(protocol_raw) == '439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c',
             'whole frozen source tuple protocol')
        protocol_spec = importlib.util.spec_from_file_location('glu_source_tuple_protocol', protocol_path)
        protocol = importlib.util.module_from_spec(protocol_spec)
        exec(compile(protocol_raw, str(protocol_path), 'exec', dont_inherit=True, optimize=0), protocol.__dict__)
        canonical, proof = protocol.validate(result, args.expected_source_sha256, args.expected_functions)
        protocol_controls = protocol.refusal_controls(result, args.expected_source_sha256, args.expected_functions)
        need(proof['whole_actual_to_original800_source_chain_verified'], 'full actual candidate to original800 inverse')
        required = {'cases.py', 'gate.py', 'controls.py', 'extra_gates.py', 'common.py', 'project.py',
                    'qualify.py', 'read_record.py', 'run.py', 'seal_candidate.py', 'source_controls.py',
                    'source_controls_extra.py', 'input-contract.json', 'supplement-contract.json',
                    'oracle-contract.json', 'original-helper-functions.json', 'resource-template-inverse.json',
                    'supplement-driver-inverse.json', 'reference_only.py', 'reference_extra_only.py', 'README.md',
                    'source_protocol.py', 'source-protocol-derivation.json'}
        required = set(required) | {'refusal-fixture-derivation.json', 'refusal_fixture_controls.py',
                    'canonical-f64-view.py', 'canonical-numeric-predicates.py'}
        need(all((HERE / name).is_file() and not (HERE / name).is_symlink() for name in required),
             'every complete mandatory qualifier, reader, fixture and source control exists')
        local_inputs = {name: sha((HERE / name).read_bytes()) for name in sorted(required)}
        frozen = json.loads((HERE / 'input-contract.json').read_bytes())
        supplement = json.loads((HERE / 'supplement-contract.json').read_bytes())
        need(all(local_inputs[name] == digest for name, digest in frozen['local_inputs'].items())
             and all(local_inputs[name] == digest for name, digest in supplement['local_inputs'].items()),
             'all original and supplemental premeasurement sources remain unchanged')
        fixture_path = HERE / 'refusal_fixture_controls.py'
        fixture_spec = importlib.util.spec_from_file_location('sealed_private_scalar_fixture_controls', fixture_path)
        fixture = importlib.util.module_from_spec(fixture_spec)
        exec(compile(fixture_path.read_bytes(), str(fixture_path), 'exec', dont_inherit=True, optimize=0), fixture.__dict__)
        fixture_report = fixture.verify(HERE)
        contract = dict(schema='heptatorch.glu-f32.final-candidate-admission.v1',
            private_scalar_fixture_version=2, original_rejection_fixture_bytes_unchanged=False,
            all_positive_matrix_case_bytes_unchanged=True,
            corrected_private_scalar_refusal_inputs=1,
            original_source_contract_sha256='2b5558e4984e9acc66263c4cc2f7a636c27586f8549179b4382ef32034874b03',
            refusal_fixture_derivation_sha256=local_inputs['refusal-fixture-derivation.json'],
            candidate_directory=str(directory.relative_to(ROOT)), candidate_project_sha256=args.expected_project_sha256,
            candidate_contract_sha256=args.expected_contract_sha256, candidate_source_sha256=args.expected_source_sha256,
            candidate_functions=args.expected_functions, local_inputs=local_inputs,
            input_contract_sha256=local_inputs['input-contract.json'],
            supplement_contract_sha256=local_inputs['supplement-contract.json'],
            original_main_cases=5914, additional_seed_cases=432, cases=6346, first_backwards=3389,
            lifecycle_cases=35, rejection_cases=55, real_forward_resource_cases=1, real_backward_resource_cases=1,
            native_qualification_transferred=False, native_executed=False, Torch_executed=False,
            complete_cold_pair_still_required=True, every_native_numeric_and_replay_gate_still_required=True,
            whole_actual_source_inverse_verified=True, full_pytorch_rewrite_complete=False)
        with (HERE / 'source-contract.json').open('x') as stream:
            stream.write(json.dumps(contract, sort_keys=True, indent=2) + '\n')
        for name, value in (('recursive-source-inputs.json', captured), ('actual-source-inverse.json', proof),
                            ('source-protocol-controls.json', protocol_controls),
                            ('report.json', dict(status='PASS_FINAL_SOURCE_BINDING_ONLY',
                              source_contract_sha256=sha((HERE / 'source-contract.json').read_bytes()),
                              source_sha256=args.expected_source_sha256, functions=args.expected_functions,
                              native_executed=False, Torch_executed=False, qualification_transferred=False))):
            (args.output / name).write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')
        print((args.output / 'report.json').read_text(), flush=True)
    except BaseException:
        (args.output / 'failure.json').write_text(json.dumps(dict(status='FAIL_SOURCE_BINDING',
            traceback=traceback.format_exc(), native_executed=False, numeric_qualification=False), sort_keys=True, indent=2) + '\n')
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate-directory', 'source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-project-sha256', 'expected-contract-sha256', 'expected-source-sha256'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--expected-functions', type=int, required=True)
    run(parser.parse_args())
