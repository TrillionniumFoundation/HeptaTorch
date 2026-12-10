#!/usr/bin/env python3
"""Wait for the one final1083 cold pair, then run one complete independent gate."""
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
ATTEMPT = BASE / 'integrated-activation1083/attempt-v1'
BINDINGS = BASE / 'activation1083-qualification-source-bindings-v2/report.json'
BINDINGS_SHA = 'a3479f1bce0f7c7a8e736c74ff43f6bb59f524477e7fbf4ea1e0ad0a6d73c6b7'
SOURCE = 'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214'
PROJECT = '427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d'
CONTRACT = '611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b'
HELPER_SHA = 'b2bebc7cf9f342d2c7d45d4cd696a9134a807c77977fb5988bb13a91df3cbfb3'
TARGETS = {
    'glu': dict(package='glu_f32_qualification', contract='2b5558e4984e9acc66263c4cc2f7a636c27586f8549179b4382ef32034874b03',
        runner=HELPER_SHA, cases=6346, backwards=3389,
        pool=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1'),
        status='PASS_BOUNDED_GLU_NATIVE_AND_PURE_REPLAY'),
    'selu': dict(package='integrated_activation1083_selu', contract='1f5b95d6769b485d0533f686fd98886e7c797e3e6515f3b73f1146f95a93be7b',
        runner='cce395a5a4348842caf22191fb02faf2246cb3c169e7dd011a3edd7261700b8b',
        cases=2680, backwards=1344, pool=BASE / 'native-activation-oracle-v1',
        status='PASS_COMBINED_SELU_NATIVE_AND_COMPLETE_PURE_REPLAY'),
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
    output = BASE / 'activation1083-qualification' / (args.operator + '-dependency-v1')
    execution = BASE / 'activation1083-qualification' / (args.operator + '-native-v1')
    output.mkdir(parents=True, exist_ok=False)
    assert not execution.exists()
    (output / 'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    processes = []
    try:
        assert sha(BINDINGS) == BINDINGS_SHA
        bindings = json.loads(BINDINGS.read_bytes())
        assert bindings['status'] == 'PASS_TWO_INDEPENDENT_SOURCE_BINDINGS_ONLY'
        assert bindings['source_sha256'] == SOURCE and bindings['functions'] == 1083
        selected = [row for row in bindings['rows'] if row['name'] == args.operator]
        assert len(selected) == 1 and selected[0]['source_contract_sha256'] == target['contract']
        package = ROOT / 'tools/current_runtime' / target['package']
        runner = package / 'run.py'
        assert sha(package / 'source-contract.json') == target['contract'] and sha(runner) == target['runner']
        dump(output / 'dependency.json', dict(status='WAITING_FOR_ONE_ACTUAL1083_COLD_PAIR',
            job_id='1a26033b627-10ced-4146', attempt=str(ATTEMPT), source_sha256=SOURCE,
            source_contract_sha256=target['contract'], wait_budget_seconds=21600,
            native_execution_started=False, no_other_candidate_or_old_pair_allowed=True,
            oracle_pool=str(target['pool']), oracle_lock=str(target['pool'] / 'strict-oracle.lock'),
            coordinator_holds_oracle_lock=False, automatic_retry=False))
        print(json.dumps(dict(stage='wait-one-final1083-cold-pair', operator=args.operator, status='RUNNING')), flush=True)
        started = time.monotonic()
        while True:
            assert not (ATTEMPT / 'failure.json').exists(), 'unique final1083 cold dependency failed'
            if (ATTEMPT / 'chain.json').exists():
                break
            if time.monotonic() - started > 21600:
                raise TimeoutError('unique final1083 cold dependency exceeded21600 seconds')
            time.sleep(5)
        chain = json.loads((ATTEMPT / 'chain.json').read_bytes())
        pair_root = ATTEMPT / 'two-cold'
        pair_path = pair_root / 'report.json'
        pair = json.loads(pair_path.read_bytes())
        native = ROOT / 'tools/current_runtime/integrated_activation1083'
        assert sha(native / 'project.py') == PROJECT and sha(native / 'source-contract.json') == CONTRACT
        assert chain['status'] == 'PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY'
        assert chain['source_sha256'] == SOURCE and chain['source_contract_sha256'] == CONTRACT
        assert chain['pair_report_sha256'] == sha(pair_path)
        assert pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY' and pair['source_sha256'] == SOURCE
        assert pair['functions'] == 1083 and pair['native_sha256'] == chain['native_sha256']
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
        helper.stage(output, 'complete-native-and-pure-qualification', argv, 24000, processes)
        result = json.loads((execution / 'report.json').read_bytes())
        assert result['status'] == target['status'] and result['source_sha256'] == SOURCE
        assert result['native_sha256'] == pair['native_sha256'] and result['functions'] == 1083
        assert result['cases'] == target['cases'] and result['first_backwards'] == target['backwards']
        assert sha(runner) == target['runner'] and sha(package / 'source-contract.json') == target['contract']
        report = dict(status='PASS_FINAL1083_' + args.operator.upper() + '_NATIVE_AND_FULL_PURE_REPLAY',
            source_sha256=SOURCE, native_sha256=pair['native_sha256'], functions=1083,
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
