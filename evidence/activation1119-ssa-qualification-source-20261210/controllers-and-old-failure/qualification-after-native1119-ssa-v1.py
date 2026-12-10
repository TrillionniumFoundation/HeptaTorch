#!/usr/bin/env python3
"""One bounded dependency on the unique actual1119 cold job, then complete gates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
ATTEMPT = BASE / 'integrated-activation1119-ssa/cold-v1'
COLD_JOB = '1a2615b1f54-10ced-552c'
SOURCE = '10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71'
PROJECT = '94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53'
CONTRACT = '1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a'
POOL = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
TARGETS = {
    'prelu': dict(package='prelu_f32_qualification_final1119_ssa',
        input='a41b25d9fc974d1a6441509043e7f42dde783842426cac447fcde8d0391318d7',
        runner='e0062469e9282c1c0616d7bbb5769c2ddd2003f5abca055d3daefefc080cd4d5',
        cases=11152, backwards=9767, rejections=57, lifecycle=103,
        status='PASS_BOUNDED_PRELU_NATIVE_AND_PURE_REPLAY'),
    'nan_to_num': dict(package='nan_to_num_f32_qualification_final1119_ssa',
        input='9bfc654371141268f52fa2db788399882b0d35deb5f542cdced4ce1876718d04',
        runner='756a8e8b734d9fad8f06a94a41260de7dea8e526cce73c3f1cabdc329106d501',
        cases=9872, backwards=4936, rejections=204, lifecycle=43,
        status='PASS_BOUNDED_NAN_TO_NUM_NATIVE_AND_PURE_REPLAY'),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def terminal_state(path):
    value = json.loads(path.read_bytes())
    if 'content' in value:
        assert value.get('isError') is not True
        blocks = value['content']
        assert len(blocks) == 1 and blocks[0]['type'] == 'text'
        value = json.loads(blocks[0]['text'])
    assert value['job_id'] == COLD_JOB
    return value


def run(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    python = POOL / 'oracle/bin/python'
    assert Path(sys.executable).absolute() == python and Path.cwd() == ROOT
    assert sha(__file__) == args.expected_source_sha256
    target = TARGETS[args.operator]
    output = BASE / 'activation1119-ssa-qualification' / (args.operator + '-dependency-v1')
    execution = BASE / 'activation1119-ssa-qualification' / (args.operator + '-native-v1')
    bindings_path = BASE / 'activation1119-ssa-qualification' / (args.operator + '-source-binding-v1/report.json')
    output.mkdir(parents=True, exist_ok=False)
    assert not execution.exists()
    (output / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    processes = []
    try:
        assert sha(bindings_path) == args.expected_binding_report_sha256
        bindings = json.loads(bindings_path.read_bytes())
        assert bindings['status'] == 'PASS_FINAL1119_SOURCE_BINDING_AND_SOURCE_CONTROLS_ONLY'
        assert bindings['operator'] == args.operator and bindings['source_sha256'] == SOURCE
        assert bindings['functions'] == 1119 and bindings['project_sha256'] == PROJECT
        assert bindings['candidate_contract_sha256'] == CONTRACT
        assert bindings['source_contract_sha256'] == args.expected_qualification_contract_sha256
        assert bindings['input_contract_sha256'] == target['input']
        assert bindings['native_executed'] is False and bindings['native_qualification_transferred'] is False
        package = ROOT / 'tools/current_runtime' / target['package']
        runner = package / 'run.py'
        assert sha(package / 'source-contract.json') == args.expected_qualification_contract_sha256
        assert sha(runner) == target['runner']
        dump(output / 'dependency.json', dict(status='WAITING_FOR_UNIQUE_ACTUAL1119_AUTHORITATIVE_COLD_PASS',
            job_id=COLD_JOB, attempt=str(ATTEMPT), source_sha256=SOURCE,
            candidate_project_sha256=PROJECT, candidate_contract_sha256=CONTRACT,
            qualification_source_contract_sha256=args.expected_qualification_contract_sha256,
            binding_report_sha256=args.expected_binding_report_sha256, wait_budget_seconds=21600,
            native_execution_started=False, no_other_candidate_or_old_pair_allowed=True,
            oracle_pool=str(POOL), oracle_lock=str(POOL / 'strict-oracle.lock'),
            coordinator_holds_oracle_lock=False, automatic_retry=False))
        print(json.dumps(dict(stage='wait-one-authoritative1119-cold-pair', operator=args.operator, status='RUNNING')), flush=True)
        started = time.monotonic()
        terminal_path = ATTEMPT / 'authoritative-terminal.json'
        while True:
            assert not (ATTEMPT / 'failure.json').exists(), 'unique final1119 cold dependency failed'
            if terminal_path.exists():
                terminal = terminal_state(terminal_path)
                assert terminal['state'] == 'succeeded' and terminal['exit_code'] == 0
                assert terminal['output_complete'] and terminal['output_durable']
                assert terminal['terminal_publication_confirmed'] and not terminal['timed_out']
                assert not terminal['cancelled']
                assert (ATTEMPT / 'chain.json').is_file(), 'authoritative success without complete cold chain'
                break
            if time.monotonic() - started > 21600:
                raise TimeoutError('unique final1119 authoritative cold dependency exceeded 21600 seconds')
            time.sleep(5)
        chain_path = ATTEMPT / 'chain.json'
        chain = json.loads(chain_path.read_bytes())
        pair_root = ATTEMPT / 'two-cold'
        pair_path = pair_root / 'report.json'
        pair = json.loads(pair_path.read_bytes())
        native = ROOT / 'tools/current_runtime/integrated_activation1119_ssa'
        assert sha(native / 'project.py') == PROJECT and sha(native / 'source-contract.json') == CONTRACT
        assert chain['status'] == 'PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY'
        assert chain['source_sha256'] == SOURCE and chain['source_contract_sha256'] == CONTRACT
        assert chain['project_sha256'] == PROJECT and chain['functions'] == 1119
        assert chain['pair_report_sha256'] == sha(pair_path)
        assert chain['build_sha256'] == pair['build_sha256']
        assert pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY' and pair['source_sha256'] == SOURCE
        assert pair['functions'] == 1119 and pair['native_sha256'] == chain['native_sha256']
        first, second = [pair_root / ('native-%d' % index) for index in (1, 2)]
        assert [sha(path / 'build.json') for path in (first, second)] == pair['build_sha256']
        assert sha(first / 'heptatorch') == sha(second / 'heptatorch') == pair['native_sha256']
        dump(output / 'accepted-dependency.json', dict(chain=chain, authoritative_terminal=terminal,
            authoritative_terminal_sha256=sha(terminal_path), chain_sha256=sha(chain_path),
            pair_report_sha256=sha(pair_path), waiting_seconds=time.monotonic()-started,
            entire_source_and_physical_cold_admission_still_required=True))
        assert sha(runner) == target['runner']
        spec = importlib.util.spec_from_file_location('complete_final1119_' + args.operator + '_stage_controller', runner)
        helper = importlib.util.module_from_spec(spec)
        exec(compile(runner.read_bytes(), str(runner), 'exec', dont_inherit=True, optimize=0), helper.__dict__)
        argv = [python, '-I', '-S', '-B', runner, '--build', first, '--second-build', second,
            '--pair-report', pair_path, '--expected-pair-report-sha256', sha(pair_path),
            '--expected-native-sha256', pair['native_sha256'], '--oracle-python', python,
            '--oracle-lock', POOL / 'strict-oracle.lock',
            '--expected-source-contract-sha256', args.expected_qualification_contract_sha256,
            '--expected-runner-sha256', target['runner'], '--output', execution]
        helper.stage(output, 'complete-native-and-pure-qualification', argv, 39000, processes)
        result = json.loads((execution / 'report.json').read_bytes())
        assert result['status'] == target['status'] and result['source_sha256'] == SOURCE
        assert result['native_sha256'] == pair['native_sha256'] and result['functions'] == 1119
        assert result['cases'] == target['cases'] and result['first_backwards'] == target['backwards']
        assert result['rejection_cases'] == target['rejections'] and result['lifecycle_cases'] == target['lifecycle']
        assert result['actual_forward_and_backward_allocation_refusal_recovery'] is True
        assert sha(runner) == target['runner'] and sha(bindings_path) == args.expected_binding_report_sha256
        assert sha(package / 'source-contract.json') == args.expected_qualification_contract_sha256
        assert sha(__file__) == args.expected_source_sha256
        report = dict(status='PASS_FINAL1119_' + args.operator.upper() + '_NATIVE_AND_COMPLETE_PURE_REPLAY',
            source_sha256=SOURCE, native_sha256=pair['native_sha256'], functions=1119,
            qualification_report_sha256=sha(execution / 'report.json'), processes=processes,
            cases=target['cases'], first_backwards=target['backwards'], lifecycle_cases=target['lifecycle'],
            rejection_cases=target['rejections'], actual_forward_and_backward_allocation_refusal_recovery=True,
            native_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        dump(output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
            processes=processes, automatic_retry=False, partial_run_qualified=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator', choices=tuple(TARGETS), required=True)
    for name in ('expected-source-sha256', 'expected-binding-report-sha256', 'expected-qualification-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
