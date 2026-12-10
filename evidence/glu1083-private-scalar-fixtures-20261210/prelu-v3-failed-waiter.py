#!/usr/bin/env python3
"""Wait for the one final1102 cold pair, then run one complete independent gate."""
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
ATTEMPT = BASE / 'integrated-activation1102/cold-v1'
BINDINGS = BASE / 'activation1102-qualification/prelu-fixture-source-binding-v3/report.json'
BINDINGS_SHA = 'cf546e725a455b83776522e2b53a6a0f06088fbd3023d357efc952a94d1b81e7'
SOURCE = 'f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777'
PROJECT = '02c6cd9849bf0f7c610c120b01e5522045ec0f6f818b4c25b3711720b0fb24a6'
CONTRACT = '6e218368a22a3d58958f3b8597fd5b361d3b1c5e4ee91a5ae659e3f5590a602d'
HELPER_SHA = 'b2bebc7cf9f342d2c7d45d4cd696a9134a807c77977fb5988bb13a91df3cbfb3'
TARGETS = {
    'prelu': dict(package='prelu_f32_qualification_fixture_v3', contract='8694567e1c6289ce353bcb38e370be08f47cd5b7e7afa5fca5879662471d245d',
        runner='e0062469e9282c1c0616d7bbb5769c2ddd2003f5abca055d3daefefc080cd4d5', cases=11152, backwards=9767,
        pool=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1'),
        status='PASS_BOUNDED_PRELU_NATIVE_AND_PURE_REPLAY'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator', choices=tuple(TARGETS), required=True)
    args = parser.parse_args()
    target = TARGETS[args.operator]
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    python = target['pool'] / 'oracle/bin/python'
    assert Path(sys.executable).absolute() == python
    output = BASE / 'activation1102-qualification' / (args.operator + '-dependency-v3')
    execution = BASE / 'activation1102-qualification' / (args.operator + '-native-v3')
    output.mkdir(parents=True, exist_ok=False)
    assert not execution.exists()
    (output / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    processes = []
    try:
        cancelled_path = BASE / 'activation1102-qualification/prelu-dependency-v1/cancellation.json'
        assert sha(cancelled_path) == 'b2af47a491d42bddee1c50018dac0074a7ba41a0fcc67075209d5e508f7cea49'
        cancelled = json.loads(cancelled_path.read_bytes())['authoritative_terminal']
        assert cancelled['state'] == 'cancelled' and cancelled['exit_code'] == -15
        assert cancelled['job_id'] == '1a260710159-10ced-472f' and cancelled['output_complete']
        assert not (BASE / 'activation1102-qualification/prelu-native-v1').exists()
        assert sha(BINDINGS) == BINDINGS_SHA
        bindings = json.loads(BINDINGS.read_bytes())
        assert bindings['status'] == 'PASS_CORRECTED_PRIVATE3_SOURCE_BINDING_AND_ALL_SOURCE_CONTROLS_ONLY'
        assert bindings['source_sha256'] == SOURCE and bindings['functions'] == 1102
        assert bindings['source_contract_sha256'] == target['contract']
        package = ROOT / 'tools/current_runtime' / target['package']
        runner = package / 'run.py'
        assert sha(package / 'source-contract.json') == target['contract'] and sha(runner) == target['runner']
        dump(output / 'dependency.json', dict(status='WAITING_FOR_ONE_ACTUAL1102_COLD_PAIR',
            job_id='1a260691c5d-10ced-4687', attempt=str(ATTEMPT), source_sha256=SOURCE,
            source_contract_sha256=target['contract'], wait_budget_seconds=21600,
            native_execution_started=False, no_other_candidate_or_old_pair_allowed=True,
            oracle_pool=str(target['pool']), oracle_lock=str(target['pool'] / 'strict-oracle.lock'),
            coordinator_holds_oracle_lock=False, automatic_retry=False))
        print(json.dumps(dict(stage='wait-one-final1102-cold-pair', operator=args.operator, status='RUNNING')), flush=True)
        started = time.monotonic()
        while True:
            assert not (ATTEMPT / 'failure.json').exists(), 'unique final1102 cold dependency failed'
            if (ATTEMPT / 'chain.json').exists():
                break
            if time.monotonic() - started > 21600:
                raise TimeoutError('unique final1102 cold dependency exceeded21600 seconds')
            time.sleep(5)
        chain = json.loads((ATTEMPT / 'chain.json').read_bytes())
        pair_root = ATTEMPT / 'two-cold'
        pair_path = pair_root / 'report.json'
        pair = json.loads(pair_path.read_bytes())
        native = ROOT / 'tools/current_runtime/integrated_activation1102'
        assert sha(native / 'project.py') == PROJECT and sha(native / 'source-contract.json') == CONTRACT
        assert chain['status'] == 'PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY'
        assert chain['source_sha256'] == SOURCE and chain['source_contract_sha256'] == CONTRACT
        assert chain['pair_report_sha256'] == sha(pair_path)
        assert chain['functions'] == 1102 and chain['project_sha256'] == PROJECT
        assert chain['build_sha256'] == pair['build_sha256']
        assert pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY' and pair['source_sha256'] == SOURCE
        assert pair['functions'] == 1102 and pair['native_sha256'] == chain['native_sha256']
        first, second = [pair_root / ('native-%d' % index) for index in (1, 2)]
        assert [sha(path / 'build.json') for path in (first, second)] == pair['build_sha256']
        assert sha(first / 'heptatorch') == sha(second / 'heptatorch') == pair['native_sha256']
        dump(output / 'accepted-dependency.json', dict(chain=chain, pair_report_sha256=sha(pair_path),
            chain_sha256=sha(ATTEMPT / 'chain.json'), waiting_seconds=time.monotonic()-started,
            entire_source_and_physical_cold_admission_still_required=True))
        helper_path = ROOT / 'tools/current_runtime/glu_f32_qualification/run.py'
        assert sha(helper_path) == HELPER_SHA
        spec = importlib.util.spec_from_file_location('complete_qualification_stage_controller', helper_path)
        helper = importlib.util.module_from_spec(spec)
        exec(compile(helper_path.read_bytes(), str(helper_path), 'exec'), helper.__dict__)
        argv = [python, '-I', '-S', '-B', runner, '--build', first, '--second-build', second,
            '--pair-report', pair_path, '--expected-pair-report-sha256', sha(pair_path),
            '--expected-native-sha256', pair['native_sha256'], '--oracle-python', python,
            '--oracle-lock', target['pool'] / 'strict-oracle.lock',
            '--expected-source-contract-sha256', target['contract'],
            '--expected-runner-sha256', target['runner'], '--output', execution]
        helper.stage(output, 'complete-native-and-pure-qualification', argv, 39000, processes)
        result = json.loads((execution / 'report.json').read_bytes())
        assert result['status'] == target['status'] and result['source_sha256'] == SOURCE
        assert result['native_sha256'] == pair['native_sha256'] and result['functions'] == 1102
        assert result['cases'] == target['cases'] and result['first_backwards'] == target['backwards']
        assert sha(runner) == target['runner'] and sha(package / 'source-contract.json') == target['contract']
        report = dict(status='PASS_FINAL1102_' + args.operator.upper() + '_NATIVE_AND_FULL_PURE_REPLAY',
            source_sha256=SOURCE, native_sha256=pair['native_sha256'], functions=1102,
            qualification_report_sha256=sha(execution / 'report.json'), processes=processes,
            native_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        dump(output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
            processes=processes, automatic_retry=False, partial_run_qualified=False))
        raise


if __name__ == '__main__':
    main()
