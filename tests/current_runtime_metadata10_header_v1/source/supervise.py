"""Run the original 1200-second metadata worker and independent full physical readback."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
BUILD = Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first')
EXPECTED_BUILD = '54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'


def need(value, message):
    if not value:
        raise ValueError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def save(path, value):
    with path.open('xb') as stream:
        stream.write((json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode())


def clean(receipt):
    need(receipt['started'] and receipt['exit_code'] == 0
         and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes'] == 0
         and not receipt.get('timed_out') and not receipt.get('forced_cleanup')
         and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),
         'bounded actual child exit and complete clean EOF observations')


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated original interpreter')
    source = module(HERE / 'source_check.py', 'metadata10_complete_header_source_check').main()
    process_path = REPOSITORY / 'tests/current_runtime_process.py'
    raw = process_path.read_bytes()
    need(len(raw) == 9586 and hashlib.sha256(raw).hexdigest()
         == '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
         'entire original process supervisor')
    process = module(process_path, 'metadata10_original_process_supervisor')
    execution = HERE.parent / 'execution'
    execution.mkdir()
    common = ['--repository', str(REPOSITORY), '--build-directory', str(BUILD),
              '--expected-build-sha256', EXPECTED_BUILD]
    commands = [
        ('native', [sys.executable, '-I', '-S', '-B', str(HERE / 'worker.py')]
         + common + ['--output', str(HERE.parent / 'actual')], 1200),
        ('readback', [sys.executable, '-I', '-S', '-B', str(HERE / 'qualify.py')]
         + common + ['--result-directory', str(HERE.parent / 'actual'),
                     '--execution-directory', str(execution / 'native'),
                     '--output', str(HERE.parent / 'readback.json')], 1200)]
    save(execution / 'request.json', dict(
        stages=[dict(name=name, argv=argv, timeout_seconds=budget) for name, argv, budget in commands],
        original_native_timeout_seconds=1200, independently_bounded_readback_seconds=1200))
    result = dict(status='FAIL', source_check=source, receipts={},
        original_native_timeout_seconds=1200, independently_bounded_readback_seconds=1200,
        original_failure_reference_reclassified=False, full_pytorch_rewrite_complete=False,
        full_project_status='HOLD')
    try:
        for name, command, budget in commands:
            stage = execution / name
            stage.mkdir()
            receipt = process.execute(command, stage, budget, cwd=REPOSITORY, mirror_stderr=False)
            result['receipts'][name] = receipt
            clean(receipt)
        native_raw = (HERE.parent / 'actual/report.json').read_bytes()
        replay_raw = (HERE.parent / 'readback.json').read_bytes()
        native, replay = json.loads(native_raw), json.loads(replay_raw)
        need(native['status'] == 'PASS_METADATA10_EXECUTED_PENDING_PURE_ADMISSION'
             and native['native_executed'] is True and native['all_inputs_unchanged'] is True
             and native['original_report']['status'] == 'MATCH_ALL_TEN_FIXED_REFERENCE_FIELDS',
             'all ten original native recipes and unmodified fixed metadata comparisons')
        need(replay['status'] == 'PASS_METADATA10_PHYSICAL_READBACK' and replay['all_inputs_unchanged'] is True
             and replay['counts']['cases'] == replay['counts']['native_sessions'] == 10
             and replay['counts']['native_EOF_observations'] == 20
             and replay['counts']['gradient_version_offsets_applied'] is False,
             'all ten independent physical owner, numerical and unshifted gradient-version checks')
        result.update(status='PASS_ACTUAL_METADATA10_WITH_FULL_HEADER_DOMAIN', readback=replay['counts'],
            actual_report=dict(bytes=len(native_raw), sha256=hashlib.sha256(native_raw).hexdigest()),
            readback_report=dict(bytes=len(replay_raw), sha256=hashlib.sha256(replay_raw).hexdigest()))
    except BaseException as error:
        result.update(error=repr(error), traceback=traceback.format_exc())
    save(HERE.parent / 'supervised.json', result)
    print(json.dumps({key: value for key, value in result.items()
                     if key not in ('source_check', 'receipts', 'traceback')}, sort_keys=True), flush=True)
    return 0 if result['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
