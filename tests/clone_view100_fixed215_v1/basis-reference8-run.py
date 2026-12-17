#!/usr/bin/env python3
"""Run the new eight-reference collector under the unchanged full fixed-Torch custody."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
raw_common = (FIXED / 'common.py').read_bytes()
if hashlib.sha256(raw_common).hexdigest() != COMMON_SHA:
    raise AssertionError('complete unchanged fixed common source')
spec = importlib.util.spec_from_file_location('half47_eight_supervisor_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
need = common.need

def equal(left, right):
    with left.open('rb') as a, right.open('rb') as b:
        while True:
            x, y = a.read(common.CHUNK), b.read(common.CHUNK)
            need(x == y, 'all complete before/after custody bytes')
            if not x:
                return True

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated unoptimized eight-reference supervisor')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.Half47.original-eight-new-CI-reference-supervisor.v3',
        status='RUNNING', native_executed=False, old_finite8_raw_or_PASS_transferred=False,
        original47_qualified=False, original239_sequential_qualified=False,
        mathematical_reference_population=8)
    try:
        source_inputs = common.source_manifest(HERE, args.source_manifest_sha256)
        source_inputs.update(common.source_manifest(FIXED, FIXED_MANIFEST))
        environment_path = args.environment.resolve(strict=True)
        environment_raw = common.read(environment_path)
        need(common.bytes_pin(environment_raw)['sha256'] == args.environment_sha256,
             'entire explicitly bound actual new environment')
        source_inputs[str(environment_path)] = common.identity(environment_path)
        environment = json.loads(environment_raw)
        need(environment['source_manifest_sha256'] == FIXED_MANIFEST,
             'exact complete original fixed reference producer version')
        prefix = Path(environment['private_prefix']).resolve(strict=True)
        repository = Path(environment['reference_repository']).resolve(strict=True)
        custody = common.module(FIXED / 'custody.py', 'half47_eight_complete_fixed_custody',
            dict(bytes=8581, sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'))
        process = common.module(FIXED / 'basis-process.py', 'half47_eight_unchanged_pidfd_process',
            dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        command = [str(prefix / 'bin/python3.12'), '-B', str(HERE / 'collect.py'),
                   '--environment', str(environment_path),
                   '--environment-sha256', args.environment_sha256,
                   '--output', str(output / 'reference')]
        intent = dict(argv=command, cwd=str(repository))
        process_directory = output / 'process'
        process_directory.mkdir()
        common.save(process_directory / 'request-intent.json', intent)
        lock_path = prefix / 'strict-oracle.lock'
        lock_before = common.identity(lock_path)
        receipt = None
        with lock_path.open('r+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = custody.verify(environment_path, args.environment_sha256)
            common.save(output / 'complete-private-before.json', before)
            del before
            try:
                receipt = process.execute(command, process_directory, 1200,
                                          cwd=repository, mirror_stderr=False)
            except BaseException as error:
                report['child_supervisor_error'] = dict(type=type(error).__name__,
                    message=str(error), traceback=traceback.format_exc())
            finally:
                after = custody.verify(environment_path, args.environment_sha256)
                common.save(output / 'complete-private-after.json', after)
                del after
            equal(output / 'complete-private-before.json', output / 'complete-private-after.json')
            need(common.identity(lock_path) == lock_before, 'complete original reference lock unchanged')
        need(receipt is not None and common.complete_receipt(receipt, command)
             and not report.get('child_supervisor_error'), 'complete actual collector terminal and both EOF')
        need(json.loads(common.read(process_directory / 'runner.json')) == receipt
             and json.loads(common.read(process_directory / 'request-intent.json')) == intent,
             'whole actual original supervisor receipt and exact command intent')
        for channel in ('stdout', 'stderr'):
            need(common.simple(common.identity(process_directory / ('runner.' + channel)))
                 == dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                 'both complete actual process streams')
        base_raw = common.read(output / 'reference/report.json')
        original = json.loads(base_raw)
        new_raw = common.read(output / 'reference/eight-report.json')
        actual = json.loads(new_raw)
        need(original['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and actual['status'] == 'OBSERVED_ALL_EIGHT_ORIGINAL_ALIAS_VIEW_INPUTS_AND_ACTUAL_LIFECYCLES'
             and actual['cases_observed'] == len(actual['cases']) == len(actual['rows']) == 8
             and actual['source_manifest_sha256'] == args.source_manifest_sha256,
             'whole original eleven-predicate report and eight actual records')
        need(actual['actual_process'] == original['actual_process']
             and actual['actual_process']['pid'] == receipt['pid']
             and actual['actual_process']['argv'] == command
             and actual['actual_process']['cwd'] == str(repository)
             and actual['actual_process']['flags'] == dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
             and actual['actual_process']['python'] == common.identity(prefix / 'bin/python3.12')
             and actual['original_provenance_report'] == common.bytes_pin(base_raw)
             and actual['environment'] == original['environment'] == common.bytes_pin(environment_raw),
             'both reports belong to this exact real child, Python, command, flags and environment')
        common.unchanged(actual['input_sources'])
        common.unchanged(actual['original_provenance_inputs'])
        common.unchanged(source_inputs)
        report.update(status='PASS_EIGHT_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY',
            environment_path=str(environment_path), environment=common.bytes_pin(environment_raw),
            source_manifest_sha256=args.source_manifest_sha256,
            process=receipt, request_intent=intent,
            original_provenance_report=common.bytes_pin(base_raw),
            actual_eight_report=common.bytes_pin(new_raw),
            complete_before=common.identity(output / 'complete-private-before.json'),
            complete_after=common.identity(output / 'complete-private-after.json'),
            entire_before_after_custody_equal=True, input_sources=source_inputs,
            all_complete_inputs_unchanged=True,
            pure_reference_semantic_reader_completed=False,
            lock_scope='complete reference custody before / actual eight-reference child / complete custody after',
            lock_held_during_later_native_or_pure_gates=False,
            Torch_reference_does_not_execute_native_FE_wire_transactions=True,
            mathematical_reference_population=8, original_controls_denominator=239,
            original_numerical_case_denominator=47)
    except BaseException as error:
        report.update(status='FAIL_EIGHT_REFERENCE_SUPERVISION',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    common.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'mathematical_reference_population', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_EIGHT_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY' else 1

if __name__ == '__main__':
    raise SystemExit(main())
