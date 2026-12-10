#!/usr/bin/env python3
"""Bind complete frozen qualification inputs to the actual final1119 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
CANDIDATE = ROOT / 'tools/current_runtime/integrated_activation1119_ssa'
AGGREGATE = BASE / 'integrated-activation1119-ssa/source-only-v1/sealed/aggregate.hepta'
SOURCE = '10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71'
PROJECT = '94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53'
CONTRACT = '1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a'
PYTHON = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python')
TARGETS = {
    'prelu': dict(package='prelu_f32_qualification_final1119_ssa',
        input='a41b25d9fc974d1a6441509043e7f42dde783842426cac447fcde8d0391318d7',
        runner='e0062469e9282c1c0616d7bbb5769c2ddd2003f5abca055d3daefefc080cd4d5',
        sealer='52c4375e797416285ebd5fbc70345ec356f30a19c587bbbf8b830b0903143f89',
        cases=11152, backwards=9767, rejections=57, lifecycle=103),
    'nan_to_num': dict(package='nan_to_num_f32_qualification_final1119_ssa',
        input='9bfc654371141268f52fa2db788399882b0d35deb5f542cdced4ce1876718d04',
        runner='756a8e8b734d9fad8f06a94a41260de7dea8e526cce73c3f1cabdc329106d501',
        sealer='f8efaa05e3d7f73022d07feb70126149c03f11a6b6b8198463d09b0e1000e5c1',
        cases=9872, backwards=4936, rejections=204, lifecycle=43),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def run(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    assert Path(sys.executable).absolute() == PYTHON and Path.cwd() == ROOT
    assert sha(__file__) == args.expected_source_sha256
    target = TARGETS[args.operator]
    output = BASE / 'activation1119-ssa-qualification' / (args.operator + '-source-binding-v1')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    processes = []
    try:
        package = ROOT / 'tools/current_runtime' / target['package']
        assert sha(CANDIDATE / 'project.py') == PROJECT
        assert sha(CANDIDATE / 'source-contract.json') == CONTRACT and sha(AGGREGATE) == SOURCE
        assert sha(package / 'input-contract.json') == target['input']
        assert sha(package / 'run.py') == target['runner']
        assert sha(package / 'seal_candidate.py') == target['sealer']
        frozen = json.loads((package / 'input-contract.json').read_bytes())
        for name, digest in frozen['local_inputs'].items():
            assert sha(package / name) == digest
        assert not (package / 'source-contract.json').exists()
        spec = importlib.util.spec_from_file_location('final1119_' + args.operator + '_stage_helper', package / 'run.py')
        helper = importlib.util.module_from_spec(spec)
        exec(compile((package / 'run.py').read_bytes(), str(package / 'run.py'), 'exec', dont_inherit=True, optimize=0), helper.__dict__)
        core = [PYTHON, '-I', '-S', '-B']
        command = core + [package / 'seal_candidate.py', '--candidate-directory', CANDIDATE,
            '--source', AGGREGATE, '--expected-project-sha256', PROJECT,
            '--expected-contract-sha256', CONTRACT, '--expected-source-sha256', SOURCE,
            '--expected-functions', '1119', '--output', output / 'source-binding']
        if args.operator == 'nan_to_num':
            command += ['--expected-input-contract-sha256', target['input']]
        helper.stage(output, 'complete-native-source-binding', command, 7200, processes)
        contract_path = package / 'source-contract.json'
        pinned = sha(contract_path)
        admitted = json.loads(contract_path.read_bytes())
        assert admitted['candidate_source_sha256'] == SOURCE and admitted['candidate_functions'] == 1119
        assert admitted['candidate_project_sha256'] == PROJECT and admitted['candidate_contract_sha256'] == CONTRACT
        assert admitted['native_executed'] is False and admitted['native_qualification_transferred'] is False
        assert admitted['cases'] == target['cases'] and admitted['first_backwards'] == target['backwards']
        assert admitted['rejection_cases'] == target['rejections'] and admitted['lifecycle_cases'] == target['lifecycle']
        if args.operator == 'prelu':
            helper.stage(output, 'complete-corpus-and-fixture-controls', core + [package / 'source_controls.py',
                '--output', output / 'source-controls.json', '--expected-contract-sha256', target['input'],
                '--expected-source-sha256', admitted['local_inputs']['source_controls.py']], 600, processes)
            helper.stage(output, 'complete-driver-controls', core + [package / 'source_controls_driver.py',
                '--output', output / 'driver-controls.json', '--expected-source-contract-sha256', pinned], 600, processes)
        else:
            helper.stage(output, 'complete-corpus-and-framework-controls', core + [package / 'source_controls.py',
                '--output', output / 'source-controls.json', '--expected-input-contract-sha256', target['input']], 600, processes)
        assert sha(contract_path) == pinned and sha(CANDIDATE / 'project.py') == PROJECT
        assert sha(CANDIDATE / 'source-contract.json') == CONTRACT and sha(AGGREGATE) == SOURCE
        for name, digest in admitted['local_inputs'].items():
            assert sha(package / name) == digest
        report = dict(status='PASS_FINAL1119_SOURCE_BINDING_AND_SOURCE_CONTROLS_ONLY', operator=args.operator,
            source_sha256=SOURCE, project_sha256=PROJECT, candidate_contract_sha256=CONTRACT,
            functions=1119, qualification_directory=str(package.relative_to(ROOT)), source_contract_sha256=pinned,
            input_contract_sha256=target['input'], runner_sha256=target['runner'],
            cases=target['cases'], first_backwards=target['backwards'], rejections=target['rejections'],
            lifecycle_cases=target['lifecycle'], real_resource_cases=2, processes=processes,
            native_executed=False, Torch_executed=False, native_qualification_transferred=False,
            unique_final1119_cold_and_all_native_numeric_gates_still_required=True)
        dump(output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL_SOURCE_BINDING', traceback=traceback.format_exc(),
            processes=processes, native_executed=False, automatic_retry=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator', choices=tuple(TARGETS), required=True)
    parser.add_argument('--expected-source-sha256', required=True)
    run(parser.parse_args())
