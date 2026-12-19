#!/usr/bin/env python3
"""Supervise the actual original oracle with full custody before and after."""
import argparse
import fcntl
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_run_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

def equal_files(left, right):
    with left.open('rb') as a, right.open('rb') as b:
        while True:
            x, y = a.read(common.CHUNK), b.read(common.CHUNK)
            need(x == y, 'every byte of the complete before/after custody proofs')
            if not x:
                return True

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated unoptimized custody supervisor')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema='heptatorch.fixed215.full-custody-and-actual-original-oracle.v2',
                  status='RUNNING', old_native_or_reference_PASS_transferred=False,
                  mathematical_cases=0, HeptaTorch_native_executed=False)
    try:
        environment_path = args.environment.resolve(strict=True)
        environment_raw = common.read(environment_path)
        need(common.bytes_pin(environment_raw)['sha256'] == args.environment_sha256,
             'explicit complete restored environment configuration')
        environment = json.loads(environment_raw)
        inputs = common.source_manifest(HERE, environment['source_manifest_sha256'])
        inputs[str(environment_path)] = common.identity(environment_path)
        pins = common.load_pins(HERE)
        custody = common.module(HERE / 'custody.py', 'actual_fixed215_complete_custody')
        process = common.module(HERE / 'basis-process.py', 'unchanged_original_reference_supervisor',
            dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        prefix = Path(environment['private_prefix']).resolve(strict=True)
        repository = Path(environment['reference_repository']).resolve(strict=True)
        command = [str(prefix / pins['python']['path']), '-B', str(HERE / 'observe.py'),
                   '--environment', str(environment_path),
                   '--environment-sha256', args.environment_sha256,
                   '--output', str(output / 'actual-provenance')]
        process_directory = output / 'process'
        process_directory.mkdir()
        intent = dict(argv=command, cwd=str(repository))
        common.save(process_directory / 'request-intent.json', intent)
        lock_path = prefix / 'strict-oracle.lock'
        lock_before = common.identity(lock_path)
        need(lock_before['nlink'] == 1, 'the exact original real private reference lock exists once')
        receipt = None
        with lock_path.open('r+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = custody.verify(environment_path, args.environment_sha256)
            common.save(output / 'complete-private-before.json', before)
            del before
            try:
                receipt = process.execute(command, process_directory, 1200, cwd=repository, mirror_stderr=False)
            except BaseException as error:
                result['actual_process_error'] = dict(type=type(error).__name__, message=str(error),
                                                     traceback=traceback.format_exc())
            finally:
                after = custody.verify(environment_path, args.environment_sha256)
                common.save(output / 'complete-private-after.json', after)
                del after
            equal_files(output / 'complete-private-before.json', output / 'complete-private-after.json')
            need(common.identity(lock_path) == lock_before, 'reference locking did not alter the original complete file')
        # The exclusive lock ends here; later native gates do not hold it.
        need(receipt is not None and common.complete_receipt(receipt, command)
             and not result.get('actual_process_error'), 'complete original reference process terminal without cleanup or error')
        recorded = json.loads(common.read(process_directory / 'runner.json'))
        need(recorded == receipt and json.loads(common.read(process_directory / 'request-intent.json')) == intent,
             'entire original authoritative process receipt and request')
        for channel in ('stdout', 'stderr'):
            need(common.simple(common.identity(process_directory / ('runner.' + channel)))
                 == dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                 'both entire original reference streams')
        actual_raw = common.read(output / 'actual-provenance/report.json')
        actual = json.loads(actual_raw)
        need(actual['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and actual['actual_process']['pid'] == receipt['pid']
             and actual['actual_process']['argv'] == command
             and actual['actual_process']['cwd'] == str(repository)
             and actual['actual_process']['flags'] == dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
             and actual['actual_process']['python'] == common.identity(prefix / pins['python']['path'])
             and actual['environment'] == common.bytes_pin(environment_raw)
             and actual['audit'] == dict(process_attempts=0),
             'actual physical Python, true flags, full source and eleven original predicates agree')
        common.unchanged(actual['inputs'])
        common.unchanged(inputs)
        result.update(status='PASS_COMPLETE_CUSTODY_AND_ACTUAL_ORIGINAL_ELEVEN_PREDICATES',
            process=receipt, request_intent=intent,
            actual_reference_report=common.bytes_pin(actual_raw),
            before=common.identity(output / 'complete-private-before.json'),
            after=common.identity(output / 'complete-private-after.json'),
            entire_before_after_custody_equal=True, private_files=17467, official_members=12567,
            environment=common.bytes_pin(environment_raw), environment_path=str(environment_path),
            original_pip_report_reused_as_original_CI_evidence=True,
            new_pip_installation_executed=False, new_physical_environment=True,
            full_source_inputs=inputs, all_inputs_unchanged=True,
            lock_scope='complete reference custody before / actual oracle child / complete reference custody after',
            lock_held_during_later_native_gates=False,
            original47_or239_qualified=False, full_PyTorch_rewrite_claimed=False)
    except BaseException as error:
        result.update(status='FAIL_COMPLETE_REFERENCE_CI_ADMISSION',
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    common.save(output / 'report.json', result)
    print(json.dumps({key: result.get(key) for key in ('status', 'private_files', 'official_members', 'error')}), flush=True)
    return 0 if result['status'] == 'PASS_COMPLETE_CUSTODY_AND_ACTUAL_ORIGINAL_ELEVEN_PREDICATES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
