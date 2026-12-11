#!/usr/bin/env python3
"""Bind all fixed RReLU gates to one actual final combined source, without numeric credit."""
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
REQUIRED = {'cases.py', 'gate.py', 'native_controls.py', 'native_resources.py', 'common.py', 'project.py',
            'qualify.py', 'read_record.py', 'run.py', 'seal_candidate.py', 'source_controls.py',
            'framework_controls.py', 'framework-derivation.json', 'input-contract.json',
            'oracle-contract.json', 'original-helper-functions.json', 'canonical-input-sources.json',
            'reference_study.py', 'frozen_reference.py', 'README.md', 'source_protocol.py',
            'reference_cases.py', 'reference_gate.py', 'reference_controls.py', 'tensor_reference_helpers.py',
            'generator.py', 'generator-positive-control.json', 'source_rows.py', 'reference-input-contract.json', 'observe_complete_reference.py',
            'framework-original/common.py', 'framework-original/gate.py', 'native-matrix-derivation.json',
            'runtime-validation-derivation.json', 'runtime-validation-verify.py', 'runtime-validation-source-controls.json', 'runtime-validation-reference-readback.json', 'independent-scope-lifecycle-resource-review-v1.json', 'derive_framework.py', 'derive_native_matrix.py', 'prepare_qualification_bundle.py'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def load(path, name, expected):
    raw = path.read_bytes()
    need(sha(raw) == expected, 'whole externally pinned module: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated unoptimized CPython3.12 source sealer')
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        need(not (HERE / 'source-contract.json').exists(), 'never replace a sealed candidate')
        frozen_raw = (HERE / 'input-contract.json').read_bytes()
        need(sha(frozen_raw) == args.expected_input_contract_sha256, 'whole premeasurement input contract pin')
        frozen = json.loads(frozen_raw)
        local_inputs = {}
        for name in sorted(REQUIRED):
            path = HERE / name
            need(path.is_file() and not path.is_symlink(), 'every complete mandatory qualifier input')
            local_inputs[name] = sha(path.read_bytes())
        need(all(local_inputs[name] == digest for name, digest in frozen['local_inputs'].items()),
             'all complete premeasurement sources checked before expensive native-source admission')
        frame = load(HERE / 'framework_controls.py', 'rrelu_seal_framework', local_inputs['framework_controls.py'])
        previous, framework_report = frame.verify(HERE, ROOT, negative_controls=True)
        directory = args.candidate_directory.resolve(strict=True)
        need(directory.is_relative_to(ROOT / 'tools/current_runtime'), 'one repository-local final source candidate')
        need(sha((directory / 'source-contract.json').read_bytes()) == args.expected_contract_sha256,
             'whole externally pinned native source contract')
        project = load(directory / 'project.py', 'rrelu_actual_final_source', args.expected_project_sha256)
        source = args.source.read_bytes()
        need(sha(source) == args.expected_source_sha256
             and len(re.findall(rb'(?m)^fn [A-Za-z_]', source)) == args.expected_functions,
             'whole actual HIA source and actual function count')
        captured = {}
        def bind(path, expected=None):
            path = Path(path).resolve(strict=True)
            raw = path.read_bytes()
            need(expected is None or sha(raw) == expected, 'complete recursive source input')
            row = dict(bytes=len(raw), sha256=sha(raw), mode=path.stat().st_mode & 0o777)
            need(str(path) not in captured or captured[str(path)] == row, 'one stable actual source identity')
            captured[str(path)] = row
            return raw
        for path, raw in previous.items():
            need(bind(path, sha(raw)) == raw, 'all complete prior framework source bytes')
        result = project.verify_source(source, bind=bind)
        for relative, digest in json.loads((HERE / 'canonical-input-sources.json').read_bytes())['files'].items():
            bind(ROOT / relative, digest)
        protocol = load(HERE / 'source_protocol.py', 'rrelu_seal_source_protocol',
                        '439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c')
        canonical, proof = protocol.validate(result, args.expected_source_sha256, args.expected_functions)
        protocol_controls = protocol.refusal_controls(result, args.expected_source_sha256, args.expected_functions)
        need(proof['whole_actual_to_original800_source_chain_verified'], 'complete native-to-original800 inverse')
        basis = frozen['native_component_basis']
        for name, field in (('project.py', 'project_sha256'), ('source-contract.json', 'contract_sha256')):
            path = ROOT / basis['directory'] / name
            need(str(path) in captured and captured[str(path)]['sha256'] == basis[field],
                 'actual combined source includes the complete frozen RReLU component')
        contract = dict(schema='heptatorch.rrelu-f32.final-candidate-admission.v1',
            candidate_directory=str(directory.relative_to(ROOT)), candidate_project_sha256=args.expected_project_sha256,
            candidate_contract_sha256=args.expected_contract_sha256, candidate_source_sha256=args.expected_source_sha256,
            candidate_functions=args.expected_functions, local_inputs=local_inputs, native_component_basis=basis,
            input_contract_sha256=sha(frozen_raw), cases=1754, first_backwards=1754, repeat_backwards=1754,
            lifecycle_cases=116, rejection_cases=100, real_forward_resource_cases=2, real_backward_resource_cases=2,
            native_qualification_transferred=False, native_executed=False, Torch_executed=False,
            complete_cold_pair_still_required=True, every_native_numeric_and_replay_gate_still_required=True,
            whole_actual_source_inverse_verified=True, full_pytorch_rewrite_complete=False)
        with (HERE / 'source-contract.json').open('x') as stream:
            stream.write(json.dumps(contract, sort_keys=True, indent=2) + '\n')
        for name, value in (('recursive-source-inputs.json', captured), ('actual-source-inverse.json', proof),
                            ('source-protocol-controls.json', protocol_controls), ('framework-inverse.json', framework_report),
                            ('report.json', dict(status='PASS_FINAL_SOURCE_BINDING_ONLY',
                              source_contract_sha256=sha((HERE / 'source-contract.json').read_bytes()),
                              source_sha256=args.expected_source_sha256, functions=args.expected_functions,
                              native_executed=False, Torch_executed=False, qualification_transferred=False))):
            (args.output / name).write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')
        print((args.output / 'report.json').read_text(), flush=True)
    except BaseException:
        (args.output / 'failure.json').write_text(json.dumps(dict(status='FAIL_SOURCE_BINDING',
            traceback=traceback.format_exc(), native_executed=False, numerical_qualification=False), sort_keys=True, indent=2) + '\n')
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate-directory', 'source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-project-sha256', 'expected-contract-sha256', 'expected-source-sha256', 'expected-input-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--expected-functions', type=int, required=True)
    run(parser.parse_args())
