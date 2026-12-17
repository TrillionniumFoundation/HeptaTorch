#!/usr/bin/env python3
"""Execute all original7 predicates, then join their complete hardware trace.

The finite result is separate from the full original35 qualification. Existing
source-only and conditional reports are read without changing their statuses.
The original case workers, 900-second budgets, wire client, protocol, reference
values, complete Owner readers and the independent original35 resource reader
remain intact. The hardware observer sees the same unmodified actual ELF.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat
import sys
import traceback

SOURCE = 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
NATIVE = 'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
MONITOR = '74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c'
CONSUMER = 'f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6'
WATCH_PROFILE = 'bde1b00c10c9158ea298a77442df413f636672e56d300935a1632298be029528'
PROCESS_IDENTITY = 'e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b'
PROCESS_JOIN = '4c05ab4e1dac06893772c3df2f8fec3b60e5c22b09096c8cc79969fdc1426a0e'
PREPARER = '182157257e16d06fa824f07bcb3586359396c19db3823fe1f851328c64c05b7e'
CASES = {
    'r4': ['entry_guards_and_relative_tokens', 'saved_scalar_and_temporary_lifetime',
           'result_allocation_oom_recovery'],
    'backward': ['backward_private_preserve_allocation_oom_recovery'],
    'r3': ['tail_release_reuse', 'preserve_capacity_oom_recovery', 'tail_then_saved_error_prefix'],
}


def require(value, message):
    if not value:
        raise AssertionError('complete original7 actual family join: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        require(path.resolve(strict=True) == path and not path.is_symlink(), 'canonical whole input')
        before = path.stat()
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary independent file')
        raw = path.read_bytes()
        after = path.stat()
        fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns')
        require(all(getattr(before, name) == getattr(after, name) for name in fields), 'stable complete read')
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                   physical={name:getattr(after, name) for name in fields})
        require(expected is None or row['sha256'] == expected, 'fixed complete bytes: ' + str(path))
        require(str(path) not in self.records or self.records[str(path)] == row, 'bound whole input unchanged')
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, row['sha256'])


def load(path, inputs, name, expected=None):
    raw = inputs.bind(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def complete_process(receipt, folder, inputs):
    require(receipt['started'] is True and receipt['exit_code'] == 0
            and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
            and receipt['stderr_bytes'] == 0 and not receipt.get('timed_out')
            and not receipt.get('forced_cleanup') and not receipt.get('execution_error')
            and not receipt.get('error') and not receipt.get('cleanup_errors')
            and not receipt.get('running_descendants_after_cleanup'),
            'successful whole original supervisor, both EOFs and no forced cleanup')
    for stream in ('stdout', 'stderr'):
        raw = inputs.bind(folder / ('runner.' + stream), receipt[stream + '_sha256'])
        require(len(raw) == receipt[stream + '_bytes'], 'complete supervisor stream')
    require(json.loads(inputs.bind(folder / 'runner.json')) == receipt, 'complete original process receipt')


def independent_case_processes(candidate, execution, numerical, inputs):
    identity_reader = load(candidate / 'tools/current_runtime/successor_image16_v1/resource_process_identity.py',
                           inputs, 'actual_original7_external_independent_birth', PROCESS_IDENTITY)
    join_reader = load(candidate / 'tools/current_runtime/successor_image16_v1/resource_process_sources.py',
                       inputs, 'actual_original7_external_exact_case_join', PROCESS_JOIN)
    require([row['suite'] for row in numerical['suites']] == list(CASES), 'all three original suite rows')
    expected, joins, used = [], {}, set()
    for row in numerical['suites']:
        suite = row['suite']
        folder = execution / suite
        actual = json.loads(inputs.bind(folder / 'actual/report.json', row['report_sha256']))
        require([case['name'] for case in actual['cases']] == CASES[suite], 'all original case names and order')
        proof = identity_reader.readback(folder / 'adaptation/actual-process-identities', inputs.bind)
        require(proof == row['actual_process_identities'], 'whole independently reread original client identity')
        joined = join_reader.join_original_cases(proof, actual, folder / 'actual', row['native_transports'], inputs.bind)
        require(joined == row['actual_case_process_join'], 'complete original case/process/ledger join')
        require(joined['original_cases'] == len(CASES[suite]), 'complete original suite denominator')
        for process in joined['expected_native_processes']:
            key = (process['pid'], process['start_ticks'])
            require(key not in used and process['image_sha256'] == NATIVE and process['exit_code'] == 0,
                    'one distinct own actual2831 process for every original case')
            require(process['minimum_entry_calls'] > 0 and process['wire_sha256_counts']
                    and sum(process['wire_sha256_counts'].values()) == process['minimum_entry_calls'],
                    'every original request body and multiplicity independently captured')
            used.add(key)
            expected.append(process)
        joins[suite] = joined
    require(len(expected) == 7 and sum(p['minimum_entry_calls'] for p in expected) == numerical['frames'],
            'all seven original children and the entire original request population')
    return expected, joins


def run(args):
    require(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12)
            and sys.implementation.name == 'cpython', 'original CPython3.12 -I -S -B assertion environment')
    out = args.output.absolute()
    require(out.resolve() == out and not out.exists(), 'new independent execution directory')
    ancestor = out.parent
    require(ancestor.is_dir() and shutil.disk_usage(ancestor).free >= 22 * (1 << 30),
            'retain the original 20 GiB floor plus a separate 2 GiB execution reserve')
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(Path(sys.executable).resolve(strict=True))
    preparation_path = args.preparation.resolve(strict=True)
    preparation = json.loads(inputs.bind(preparation_path, args.expected_preparation_sha256))
    require(preparation['schema'] == 'heptatorch.original7.actual-image16-execution-preparation.v1'
            and preparation['status'] == 'PREPARED_COMPLETE_ORIGINAL7_WITH_ALL206_INVERSES_ONLY'
            and preparation['all_inputs_unchanged'] is True
            and preparation['actual_numerical_execution_performed'] is False
            and preparation['original7_qualified'] is False and preparation['family_observation_pending'] is True,
            'complete fresh source preparation remains explicitly unqualified')
    require((preparation['source_sha256'], preparation['native_sha256'], preparation['functions'], preparation['units'],
             preparation['original_files'], preparation['explicit_derivations'], preparation['unchanged_files'],
             preparation['original_resource_source_files'], preparation['original_resource_cases'])
            == (SOURCE, NATIVE, 2831, 54, 206, 51, 155, 194, 7), 'complete original input and actual runtime population')
    backward_preflight = preparation['complete_original24_backward_source_preflight']
    require((backward_preflight['original_obligations'], backward_preflight['entire_original_bodies'],
             backward_preflight['explicit_complete_relations']) == (24,21,3)
            and backward_preflight['full_source_proof_executed'] is True
            and backward_preflight['all_original_recipe_source_checks_retained'] is True
            and backward_preflight['every_original_geometry_observation_required'] is True
            and backward_preflight['complete_runtime_graph_join_pending'] is True
            and backward_preflight['native_execution_performed'] is False
            and backward_preflight['numerical_qualification_transferred'] is False,
            'all original24 source obligations remain conditional until complete actual geometry replay')
    for path, row in preparation['inputs'].items():
        inputs.bind(Path(path), row['sha256'])
        require(inputs.records[path] == row, 'all original source preparation physical inputs unchanged')
    candidate = Path(preparation['candidate'])
    build = Path(preparation['actual_native_directory'])
    require(candidate.resolve(strict=True) == candidate and build.resolve(strict=True) == build,
            'real exact candidate and original cold paths')
    require(not out.is_relative_to(candidate) and not out.is_relative_to(build), 'separate output roots')
    inputs.bind(candidate / 'tools/current_runtime/successor_image16_v1/prepare_resource7.py', PREPARER)
    build_sha = preparation['actual_native_build_sha256']
    inputs.bind(build / 'build.json', build_sha)
    inputs.bind(build / 'heptatorch', NATIVE)
    inputs.bind(build / 'runtime.hepta', SOURCE)
    monitor = args.monitor.resolve(strict=True)
    consumer = args.consumer.resolve(strict=True)
    profile_path = args.profile.resolve(strict=True)
    monitor_raw = inputs.bind(monitor, MONITOR)
    consumer_raw = inputs.bind(consumer, CONSUMER)
    profile_raw = inputs.bind(profile_path, WATCH_PROFILE)
    profile = json.loads(profile_raw)
    require(profile['native_sha256'] == NATIVE and profile['native_bytes'] == 10674176
            and profile['production_hia_execution'] is True and profile['artificial_control_binary'] is False
            and profile['argument_convention']['state_pointer_packet_offset'] == 32
            and profile['argument_convention']['state_length_packet_offset'] == 40
            and profile['family_offset'] == 4088, 'frozen actual ELF and complete packed entry ABI profile')
    out.mkdir()
    report = dict(schema='heptatorch.original7.actual2831.complete-execution-family-join.v1', status='RUNNING',
        source_sha256=SOURCE, native_sha256=NATIVE, actual_build_sha256=build_sha,
        cases=7, worker_suites=3, source_preparation_path=str(preparation_path),
        source_preparation_sha256=args.expected_preparation_sha256,
        source_only_statuses_rewritten=False, full_original35_qualified=False,
        universal_family_noninterference_proved=False, full_pytorch_rewrite_complete=False,
        native_execution_performed=None, numerical_qualification_transferred=False)
    try:
        write(out / 'original-source-preparation.json', inputs.bind(preparation_path))
        write(out / 'observer/watchpoint.py', monitor_raw)
        write(out / 'observer/family_observation.py', consumer_raw)
        write(out / 'observer/profile.json', profile_raw)
        supervisor = load(candidate / 'tests/current_runtime_process.py', inputs, 'original7_original_outer_supervisor')
        original_argv = [sys.executable, '-I', '-S', '-B', str(candidate / 'tests/current_runtime_resources/qualify.py'),
                         '--repository', str(candidate), '--build-directory', str(build),
                         '--expected-build-sha256', build_sha, '--suite', 'all', '--output', str(out / 'original7')]
        trace = out / 'family-trace'
        command = [sys.executable, '-I', '-S', '-B', str(monitor), '--profile', str(profile_path),
                   '--output', str(trace), '--', *original_argv]
        intent = dict(original_argv=original_argv, original_root_cwd=None,
                      observer_argv=command, source_preparation_sha256=args.expected_preparation_sha256,
                      native_sha256=NATIVE, profile_sha256=WATCH_PROFILE,
                      observer_sha256=MONITOR, independent_consumer_sha256=CONSUMER)
        write(out / 'execution-intent.json', encoded(intent))
        process_dir = out / 'outer-process'
        process_dir.mkdir()
        receipt = supervisor.execute(command, process_dir, 7200, cwd=candidate)
        report['outer_process'] = receipt
        if (out / 'original7/report.json').is_file():
            observed = json.loads(inputs.bind(out / 'original7/report.json'))
            report['native_execution_performed'] = observed.get('native_executed')
        complete_process(receipt, process_dir, inputs)
        numerical = json.loads(inputs.bind(out / 'original7/report.json'))
        require(numerical['status'] == 'PASS_CURRENT_RESOURCE7' and numerical['cases'] == 7
                and numerical['selected_suites'] == list(CASES) and numerical['required_cases'] == CASES,
                'the whole original7 numerical, resource and complete Owner predicates succeeded')
        # Import the whole exactly derived original35 module. No function or
        # assertion is extracted, stubbed or substituted for the original reader.
        final_reader_path = candidate / 'tests/qualify_current_runtime.py'
        final_reader = load(final_reader_path, inputs, 'original7_whole_original35_independent_final_reader')
        reader_inputs = final_reader.Inputs()
        original_readback = final_reader.qualify_resource7(numerical, build_sha, out / 'original7', reader_inputs)
        require(original_readback['cases'] == 7 and original_readback['native_sessions'] == 7
                and original_readback['worker_sessions'] == 3 and original_readback['allocation_controls'] == 3,
                'every independent original resource reader and all three OOM recovery controls')
        require(reader_inputs.recheck() == [], 'all complete independent original readback inputs unchanged')
        for path, row in reader_inputs.records.items():
            raw = inputs.bind(Path(path), row['sha256'])
            require(len(raw) == row['bytes'] and inputs.records[path]['mode'] == row['mode'],
                    'complete original final-reader input census')
        expected, case_joins = independent_case_processes(candidate, out / 'original7', numerical, inputs)
        write(out / 'independent-original-native-processes.json', encoded(expected))
        write(out / 'complete-original-case-process-joins.json', encoded(case_joins))
        family_reader = load(consumer, inputs, 'original7_independent_complete_hardware_replay', CONSUMER)
        family = family_reader.verify_trace(trace, profile_path=profile_path, observer_source_path=monitor,
            expected_root_argv=original_argv, expected_root_cwd=None, expected_native_processes=expected)
        require(family['status'] == 'PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN'
                and family['family_preconditions_observed_for_all_expected_processes'] is True
                and family['complete_native_processes'] == 7
                and family['original_minimum_entry_calls'] == numerical['frames']
                and family['original_required_wire_occurrences'] == numerical['frames'],
                'all original child births and complete wire multiplicities match the full internal trace')
        for path, row in family['whole_file_reads'].items():
            raw = inputs.bind(Path(path), row['sha256'])
            require(len(raw) == row['bytes'], 'every complete independent trace input')
        inputs.recheck()
        write(out / 'original-independent-resource7-readback.json', encoded(original_readback))
        write(out / 'family-independent-readback.json', encoded(family))
        report.update(status='PASS_COMPLETE_ORIGINAL7_ACTUAL2831_WITH_OBSERVED_FAMILY',
            native_execution_performed=True, original_resource7_qualified=True,
            complete_original_resource_readback=original_readback,
            complete_case_process_joins=case_joins, expected_native_processes=expected,
            complete_family_readback=family, family_preconditions_observed_for_original7_only=True,
            complete_numerical_report_sha256=sha(encoded(numerical)),
            all_inputs_unchanged=True, inputs=inputs.records)
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_ORIGINAL7_JOIN', error=repr(error), traceback=traceback.format_exc(),
                      original_resource7_qualified=False, all_inputs_unchanged=False, inputs=inputs.records)
        write(out / 'report.json', encoded(report))
        raise
    write(out / 'report.json', encoded(report))
    print(json.dumps({name:report[name] for name in ('status', 'cases', 'worker_suites',
                      'native_execution_performed', 'full_original35_qualified')}, sort_keys=True))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--preparation', type=Path, required=True)
    parser.add_argument('--expected-preparation-sha256', required=True)
    parser.add_argument('--monitor', type=Path, required=True)
    parser.add_argument('--consumer', type=Path, required=True)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args())


if __name__ == '__main__':
    main()
