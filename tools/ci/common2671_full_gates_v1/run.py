#!/usr/bin/env python3
"""Cold-build common2671 and run the complete frozen 731/786/30 populations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GATES = ROOT / 'tests/unified_isfinite_logical_not_v1'
WORKFLOW = ROOT / '.github/workflows/hia-common2671-full-gates.yml'
SELF_FILES = ('run.py', 'reference_portable.py', 'logical_native.py', 'logical_replay.py', 'input-lock.json', 'README.md')
STATUS = 'PASS_COLD_COMMON2671_ALL731_ALL786_SINGLE30_AND_COMPLETE_PURE_REPLAYS'


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'complete ordinary input: ' + str(path))
    before = path.stat()
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    after = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after), 'whole input stable while read: ' + str(path))
    return dict(bytes=before.st_size, sha256=digest)


def save(path, value):
    path = Path(path)
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_bytes(raw)
    temporary.replace(path)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def fixed_inputs():
    lock = json.loads((HERE / 'input-lock.json').read_bytes())
    need(lock['schema'] == 'heptatorch.common2671.hosted-input-lock.v1'
         and lock['functions'] == 2671 and lock['native_units'] == 51
         and lock['native_processes'] == 52 and lock['portable_native_inputs'] == 59,
         'complete fixed common2671 CI scope')
    fixed = dict(lock['frozen_producers'])
    fixed.update(lock['frozen_adapters'])
    for prefix in ('parent', 'supplemental'):
        package = lock[prefix + '_capsule_package']
        fixed[package + '/capsule-manifest.json'] = lock[prefix + '_manifest']
        fixed[package + '/payload.tar.xz'] = lock[prefix + '_payload']
    fixed[lock['parent_capsule_package'] + '/restore.py'] = lock['parent_restore']
    for name, expected in fixed.items():
        need(identity(ROOT / name) == expected, 'whole frozen original input: ' + name)
    paths = {ROOT / name for name in fixed}
    paths.update(HERE / name for name in SELF_FILES)
    paths.add(WORKFLOW)
    paths.update(ROOT / lock['parent_capsule_package'] / name for name in ('restore.py',))
    paths.update(ROOT / lock['supplemental_capsule_package'] / name
                 for name in ('capture.py', 'restore.py', 'capture-readback.json', 'README.md'))
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return lock, before


def make_plan(output, lock, before):
    flags = [sys.executable, '-I', '-S', '-B']
    parent = output / 'parent2662'
    restored = output / 'gate-inputs'
    build = output / 'common2671-build'
    temporary = output / 'temporary'
    p = parent / 'runtime/aggregate.hepta'
    d = restored / 'donor2547/aggregate.hepta'
    common = ['--parent-source', str(p), '--donor-parent-source', str(d)]
    native = ['--binary', str(build / 'native/heptatorch'), '--build-report', str(build / 'native/build.json')]
    ref731 = restored / 'logical_not_reference'
    ref786 = restored / 'finite_reference'
    stages = [
        ('restore-parent2662', 300, [*flags, str(ROOT / lock['parent_capsule_package'] / 'restore.py'), '--output', str(parent)]),
        ('restore-gate-inputs', 180, [*flags, str(ROOT / lock['supplemental_capsule_package'] / 'restore.py'), '--output', str(restored)]),
        ('cold-common2671', 1200, [*flags, str(ROOT / 'tools/current_runtime/unified_isfinite_logical_not_v1/build.py'),
            '--parent', str(p), '--donor-parent', str(d), '--output', str(build),
            '--compiler', str(parent / 'native/toolchain/stack-module-compiler'),
            '--linker-image16', str(parent / 'native/toolchain/stack-linker-session')]),
        ('logical731-native', 1200, [*flags, str(HERE / 'logical_native.py'), *native, *common,
            '--reference', str(ref731), '--output', str(output / 'logical731-native'), '--temporary-root', str(temporary)]),
        ('logical731-pure', 1200, [*flags, str(HERE / 'logical_replay.py'), '--native', str(output / 'logical731-native'),
            '--build-report', str(build / 'native/build.json'), *common, '--reference', str(ref731),
            '--output', str(output / 'logical731-pure'), '--temporary-root', str(temporary)]),
        ('finite786-native', 1200, [*flags, str(GATES / 'finite_run.py'), *native, *common,
            '--reference', str(ref786), '--output', str(output / 'finite786-native'), '--temporary-root', str(temporary)]),
        ('gradient30-native', 1200, [*flags, str(GATES / 'finite_gradient.py'), '--common-build', str(build), *common,
            '--reference', str(ref786), '--output', str(output / 'gradient30-native'), '--temporary-root', str(temporary)]),
        ('finite786-gradient30-pure', 1200, [*flags, str(GATES / 'finite_replay.py'), '--execution', str(output / 'finite786-native'),
            '--gradient-execution', str(output / 'gradient30-native'), '--reference', str(ref786), '--common-build', str(build),
            *common, '--output', str(output / 'finite786-gradient30-pure.json'), '--temporary-root', str(temporary)]),
    ]
    return dict(schema='heptatorch.common2671.complete-hosted-plan.v1', output=str(output),
        stages=[dict(name=name, timeout_seconds=timeout, argv=argv) for name, timeout, argv in stages],
        source=lock['source'], native=lock['native'], functions=2671, native_units=51, native_processes=52,
        source_inputs=before, original731_cases=731, original_finite_inputs=262, original_finite_calls=786,
        original_gradient_inputs=10, original_gradient_refusals=30, historical20_stages_reexecuted=False,
        actual_Torch_reexecuted=False, unchanged_actual_reference_reused=True,
        historical_compiler_or_linker_bootstrap_reexecuted=False, native_executed_by_plan=False,
        automatic_wait_or_start=False, all_original35_groups_qualified=False, full_pytorch_rewrite_complete=False)


def complete_process(receipt, directory):
    need(receipt['started'] is True and receipt['exit_code'] == 0
         and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and receipt['stderr_bytes'] == 0 and receipt['forced_cleanup'] is False
         and not receipt.get('timed_out', False) and receipt['cleanup_errors'] == []
         and receipt['running_descendants_after_cleanup'] == [],
         'zero exit, complete EOF, empty stderr and no live owned process')
    need(json.loads((directory / 'runner.json').read_bytes()) == receipt
         == json.loads((directory / 'process.json').read_bytes()), 'two complete supervisor receipts agree')
    for channel in ('stdout', 'stderr'):
        need(identity(directory / ('runner.' + channel)) == dict(
            bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
            'whole supervisor stream: ' + channel)


def complete_sessions(rows):
    need(isinstance(rows, list) and rows, 'all actual native sessions present')
    for row in rows:
        need(row['exit_code'] == 0 and row['stdin_EOF'] is True and row['stdout_EOF'] is True
             and row['stderr_EOF'] is True and row['stderr_bytes'] == 0
             and row['extra_stdout_bytes'] == 0 and row['owner_session_finish_returned'] is True,
             'complete original native transport and Owner termination')
    return dict(sessions=len(rows), frames=sum(row['frames'] for row in rows),
                owners=sum(row['owner_observations'] for row in rows))


def bind_build(output, lock):
    build = output / 'common2671-build'
    for path, key in [(build / 'aggregate.hepta', 'source'), (build / 'native/heptatorch', 'native'),
                      (output / 'parent2662/runtime/aggregate.hepta', 'parent_source'),
                      (output / 'gate-inputs/donor2547/aggregate.hepta', 'donor_parent_source'),
                      (output / 'parent2662/native/toolchain/stack-module-compiler', 'compiler'),
                      (output / 'parent2662/native/toolchain/stack-linker-session', 'linker_image16')]:
        need(identity(path) == lock[key], 'exact physical source/native/toolchain identity: ' + key)
    binder = load(GATES / 'binding.py', 'hosted2671_entire_original_common_binding')
    result = binder.bind(build / 'native/build.json', build / 'native/heptatorch', lock['source']['sha256'],
                         output / 'parent2662/runtime/aggregate.hepta', output / 'gate-inputs/donor2547/aggregate.hepta')
    need(result['functions'] == 2671 and result['objects'] == 51
         and result['native_sha256'] == lock['native']['sha256'], 'complete actual cold common2671 build')
    return result


def read_result(output, name):
    path = output / name
    before = identity(path)
    value = json.loads(path.read_bytes())
    need(identity(path) == before, 'whole report unchanged during read: ' + name)
    return value, before


def check_results(output, lock, bound):
    documents = {}
    artifacts = {}
    for key, name in [('logical_native', 'logical731-native/report.json'),
                      ('logical_pure', 'logical731-pure/report.json'),
                      ('finite_native', 'finite786-native/report.json'),
                      ('gradient_native', 'gradient30-native/report.json'),
                      ('finite_pure', 'finite786-gradient30-pure.json')]:
        documents[key], artifacts[name] = read_result(output, name)
    logical = documents['logical_native']
    need(logical['schema'] == 'heptatorch.rankn-logical-not.native.v1'
         and logical['status'] == 'PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT'
         and logical['cases'] == logical['calls'] == logical['success_calls'] == 731
         and logical['error_calls'] == 0 and logical['build'] == bound,
         'complete original731 cases on the identical cold image')
    for key, expected in dict(frames=5091, owner_observations=7739, compared_elements=156332,
        gradient_input_cases=93, inline_gradient_leaves=36, output_first_unary_calls=3,
        retained_views=12, same_input_cases=641, converted_operands=0, allocation_refusals=7,
        smaller_recovery_calls=7, protocol_refusals=30, inherited_gradient_domain_refusals=30,
        request_local_successes=1, stale_input_rollbacks=738).items():
        need(logical[key] == expected, 'unchanged complete731 population: ' + key)
    need(logical['identical_request_recovery'] is False
         and logical['all_temporary_owners_reclaimed'] is True and logical['native_executed'] is True,
         'all original allocation, cleanup and actual execution semantics')
    logical_sessions = complete_sessions(logical['sessions'])
    need(logical_sessions == dict(sessions=48, frames=5091, owners=7739), 'all original731 native sessions')
    pure = documents['logical_pure']
    need(pure['schema'] == 'heptatorch.common2671.logical-not731.complete-independent-pure-review.v1'
         and pure['status'] == 'PASS_ALL731_COMPLETE_ORIGINAL_PREDICATES_AND_EVERY_RAW_OWNER'
         and pure['source_sha256'] == lock['source']['sha256'] and pure['native_sha256'] == lock['native']['sha256'],
         'complete unchanged731 independent physical replay')
    for key in ('cases', 'frames', 'owner_observations', 'compared_elements', 'gradient_input_cases',
                'inline_gradient_leaves', 'output_first_unary_calls'):
        need(pure[key] == logical[key], '731 native and pure population join: ' + key)
    need({key: pure['original_report'][key] for key in ('bytes', 'sha256')} == artifacts['logical731-native/report.json']
         and pure['original_reference_files'] == 32 and pure['actual_allocation_failures'] == 7
         and pure['unique_owners'] == 3208 and pure['unique_blocks'] == 3862
         and pure['full_logical_owner_bytes'] == 5409746736,
         'complete raw731 report, reference and physical Owner census')
    for key in ('complete_native_build_read_before_and_after', 'all_original_frames_and_owners_consumed',
                'all_source_and_raw_inputs_unchanged', 'every_original_case_and_control_predicate_reexecuted',
                'whole_actual_Torch_reference_admitted'):
        need(pure[key] is True, 'original full731 replay predicate: ' + key)
    need(pure['native_executed'] is False and pure['torch_executed'] is False,
         '731 independent replay executes no native or Torch producer')
    finite = documents['finite_native']
    need(finite['schema'] == 'heptatorch.common2671.isfinite.full-noAD-native.v1'
         and finite['status'] == 'PASS_COMPLETE_262_INPUT_786_CALL_NATIVE_POPULATION'
         and finite['cases'] == 262 and finite['numerical_calls'] == 786
         and finite['source_sha256'] == lock['source']['sha256']
         and finite['native_sha256'] == lock['native']['sha256'] and finite['binding']['native'] == bound,
         'complete original262 inputs and786 numerical calls on the same image')
    for key, expected in dict(compared_elements=435456, complete_readonly_owner_checks=262,
                             late_output_transaction_rollbacks=262, stale_rollbacks=262,
                             gradient_reference_inputs_retained=10).items():
        need(finite[key] == expected, 'complete frozen786 predicate population: ' + key)
    need(finite['all_actual_snapshots_compared'] is True and finite['all_raw_owners_and_streams_retained'] is True
         and finite['torch_executed_here'] is False and finite['qualification_transferred'] is False,
         'actual full786 outputs and unchanged captured reference')
    finite_sessions = complete_sessions(finite['sessions'])
    need(finite_sessions == dict(sessions=9, frames=2367, owners=3406), 'all original786 native sessions')
    gradient = documents['gradient_native']
    need(gradient['schema'] == 'heptatorch.common2671.isfinite.single-image-gradient-refusals.v1'
         and gradient['status'] == 'PASS_ALL_TEN_GRAPH_INPUTS_RETAIN_ORIGINAL_REFUSALS'
         and gradient['actual_cases_per_image'] == 10 and gradient['actual_refusals_per_image'] == 30
         and gradient['all_actual_refusals'] == 30 and set(gradient['results']) == {'common2671'}
         and gradient['historical_baseline_reexecuted'] is False
         and gradient['historical_paired60_results_transferred'] is False,
         'all original ten graph inputs and30 refusals executed on this one candidate')
    graph = gradient['results']['common2671']
    need(graph['status'] == 'PASS_UNCHANGED_EXISTING_GRADIENT_REFUSALS'
         and graph['binding'] == finite['binding'] and graph['binding']['native'] == bound
         and len(graph['cases']) == 10, 'entire finite binding and graph controls share the exact image')
    for case in graph['cases']:
        need(case['status'] == 'PASS' and case['classification_refusals'] == 3 and case['exact_status'] == 7
             and case['all_source_witnesses_unchanged'] is True and case['complete_graph_reclaimed'] is True,
             'unchanged individual graph refusal, full source witness and cleanup predicates')
    gradient_sessions = complete_sessions([graph['session']])
    finite_pure = documents['finite_pure']
    need(finite_pure['schema'] == 'heptatorch.common2671.isfinite.complete-native-and-gradient-replay.v1'
         and finite_pure['status'] == 'PASS_COMPLETE_LITERAL_PHYSICAL_REPLAY'
         and finite_pure['native_executed'] is False and finite_pure['torch_executed'] is False
         and finite_pure['qualification_transferred'] is False, 'original independent786+30 physical replay')
    numerical_read = finite_pure['numerical']
    graph_read = finite_pure['gradient']
    need(numerical_read['status'] == 'PASS_COMPLETE_786_CALL_PHYSICAL_REPLAY'
         and numerical_read['cases'] == 262 and numerical_read['numerical_calls'] == 786,
         'all786 physical requests, responses and Owners replayed')
    need(graph_read['status'] == 'PASS_COMPLETE_30_REFUSAL_PHYSICAL_REPLAY'
         and graph_read['actual_graph_cases_per_image'] == 10 and graph_read['total_refusals'] == 30,
         'all30 original graph refusal streams replayed')
    for report, actual in [(numerical_read, finite_sessions), (graph_read, gradient_sessions)]:
        need({k: report['counts'][k] for k in ('sessions', 'frames', 'owners')} == actual
             and report['all_original_requests_responses_and_owners_consumed'] is True,
             'complete native and pure frame/Owner populations agree')
    return dict(logical731=dict(cases=731, calls=731, **logical_sessions,
                    compared_elements=156332, unique_owners=3208, unique_blocks=3862,
                    logical_Owner_bytes=5409746736, allocation_refusals=7, protocol_refusals=30,
                    all_original_physical_and_numerical_predicates_reexecuted=True),
                finite786=dict(inputs=262, calls=786, **finite_sessions, compared_elements=435456),
                gradient30=dict(inputs=10, refusals=30, **gradient_sessions), reports=artifacts,
                full_unmodified_phase_reports_retained=True,
                finite_native_phase_pending_flag_not_rewritten=True,
                separate_full30_execution_and_replay_close_gradient_controls=True)


def execute(output, lock, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'plan.json', plan)
    captures = output / 'coordinator-producers'
    captures.mkdir()
    for relative, expected in before.items():
        original, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, target)
        need(identity(target) == expected and target.stat().st_mode == original.stat().st_mode,
             'whole actual coordinator/input copy and mode: ' + relative)
    save(output / 'producer-manifest.json', before)
    supervisor = load(ROOT / 'tests/current_runtime_process.py', 'hosted2671_original_full_process_supervisor')
    processes = []
    try:
        bound = None
        for stage in plan['stages']:
            if stage['name'] == 'logical731-native':
                bound = bind_build(output, lock)
                save(output / 'complete-build-before.json', bound)
            directory = output / 'processes' / stage['name']
            directory.mkdir(parents=True, exist_ok=False)
            save(directory / 'request.json', stage)
            receipt = supervisor.execute(stage['argv'], directory, stage['timeout_seconds'], cwd=ROOT)
            save(directory / 'process.json', receipt)
            processes.append(dict(name=stage['name'], receipt=receipt))
            save(output / 'completed-processes.json', processes)
            complete_process(receipt, directory)
        need(bound is not None, 'complete native binding before all numerical execution')
        result = check_results(output, lock, bound)
        after = bind_build(output, lock)
        save(output / 'complete-build-after.json', after)
        need(after == bound, 'entire source, build, every native unit and all original proofs unchanged')
        current_lock, current = fixed_inputs()
        need(current == before and current_lock == lock, 'every complete original and new producer unchanged')
        for relative, expected in before.items():
            need(identity(captures / relative) == expected, 'complete producer captures unchanged')
        report = dict(schema='heptatorch.common2671.complete-hosted-native-and-pure.v1', status=STATUS,
            source=lock['source'], native=lock['native'], functions=2671, native_units=51, native_processes=52,
            portable_native_inputs=59, populations=result, processes=processes,
            complete_build_before=identity(output / 'complete-build-before.json'),
            complete_build_after=identity(output / 'complete-build-after.json'),
            identical_complete_build_before_and_after=True, all_inputs_unchanged=True,
            reused_actual_Torch_reference=True, fresh_Torch_executed=False,
            all51_current_native_units_cold_compiled=True, historical20_source_stages_reexecuted=False,
            historical_compiler_or_linker_bootstrap_reexecuted=False,
            retained60025_protocol_qualified_by_this_suite=False,
            all_original35_groups_qualified=False, full_pytorch_rewrite_complete=False)
        save(output / 'report.json', report)
        print(json.dumps(dict(status=STATUS, cases731=731, calls786=786, refusals30=30,
                              native_units=51, source_sha256=lock['source']['sha256'], native_sha256=lock['native']['sha256'])))
    except BaseException:
        save(output / 'failure.json', dict(schema='heptatorch.common2671.complete-hosted-failure.v1',
             status='FAIL_RETAINED_COMPLETE_HOSTED_ATTEMPT', traceback=traceback.format_exc(),
             completed_processes=processes, outputs_deleted=False, input_before=before))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--plan', action='store_true')
    modes.add_argument('--execute', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and not output.is_relative_to(ROOT) and output != ROOT.parent and not output.exists(),
         'fresh output below checkout parent, outside repository and without symlink aliases')
    lock, before = fixed_inputs()
    plan = make_plan(output, lock, before)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        execute(output, lock, before, plan)


if __name__ == '__main__':
    main()
