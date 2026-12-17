#!/usr/bin/env python3
"""Cold-build the complete common2699 chain and run one entire original group."""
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
SHARED = ROOT / 'tools/ci/common2699_full_gates_v1/run.py'
SHARED_SHA = '6872156e91e4e0532e11cdb082ae1f13d0f9b4405399b8142c55a644d621b34e'
GROUPS = {
    'integral24': dict(package='tests/common2699_original35_v1', entry='run.py', cases=24,
        status='PASS_ORIGINAL_HISTORICAL_GROUP_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2699'),
    'f32': dict(package='tests/common2699_original_f32_v1', entry='run.py', cases=17,
        status='PASS_ORIGINAL_F32_17_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2699'),
    'original76': dict(package='tests/common2699_original76_v1', entry='run.py', cases=76,
        status='PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2699'),
    'sum32': dict(package='tests/common2699_original_sum32_v1', entry='suite.py', cases=32,
        status='PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_EXTENSIONS2699'),
}
SETUP_STAGES = ('restore-parent2662', 'restore-inputs2671', 'restore-inputs2699',
                'read-official-wheel-download', 'read-official-wheel-completely',
                'source-donor2553', 'cold-common2671', 'cold-common2678', 'cold-common2699')
OWN = ('run.py', 'resource.py', 'source_preflight.py', 'prepare_inputs.py', 'input-lock.json', 'README.md')
WORKFLOW = '.github/workflows/hia-common2699-original-groups.yml'


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


need(hashlib.sha256(SHARED.read_bytes()).hexdigest() == SHARED_SHA, 'entire unchanged shared cold-build coordinator')
shared = load(SHARED, 'original_groups_complete_frozen2699_cold_coordinator')
identity, save, complete_process = shared.identity, shared.save, shared.complete_process
resource = load(HERE / 'resource.py', 'original_groups_explicit_hosted_resource_profile')


def fixed_inputs():
    shared_lock, shared_inputs = shared.fixed_inputs()
    lock = json.loads((HERE / 'input-lock.json').read_bytes())
    need(lock['schema'] == 'heptatorch.common2699.original-groups.frozen-inputs.v1'
         and lock['shared_coordinator_sha256'] == SHARED_SHA, 'fixed whole current input population')
    paths = {ROOT / relative for relative in shared_inputs}
    for relative, expected in lock['frozen_original_inputs'].items():
        need(identity(ROOT / relative) == expected, 'complete original group/fixture input: ' + relative)
        paths.add(ROOT / relative)
    paths.update(HERE / name for name in OWN)
    paths.add(ROOT / WORKFLOW)
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return dict(shared=shared_lock, original_groups=lock), before


def make_plan(output, group, locks, before):
    original = shared.make_plan(output, locks['shared'], before)
    selected = original['stages'][:9]
    need(tuple(row['name'] for row in selected) == SETUP_STAGES, 'all unchanged nine complete setup stages')
    flags = [sys.executable, '-I', '-S', '-B']
    build = output / 'common2699-build'
    source = output / 'original-source'
    group_output = output / 'original-group'
    stages = list(selected)
    stages.append(dict(name='prepare-complete-original2699-profile', timeout_seconds=600,
        argv=[*flags, str(ROOT / 'tests/common2699_original35_v1/prepare.py'),
              '--build-report', str(build / 'build.json'),
              '--base-build-report', str(output / 'common2678-build/build.json'),
              '--common-build-report', str(output / 'common2671-build/build.json'),
              '--donor-parent-source', str(output / 'donor2553/aggregate.hepta'), '--output', str(source)]))
    contract = GROUPS[group]
    argv = [*flags, str(ROOT / contract['package'] / contract['entry']),
            '--repository', str(ROOT), '--original-repository', str(ROOT),
            '--build-report', str(build / 'build.json'),
            '--binding-config', str(source / 'binding-inputs.json'), '--output', str(group_output)]
    if group == 'integral24':
        argv += ['--suite', 'integral24']
    limits = resource.profile(group)
    stages.append(dict(name='complete-original-' + group, timeout_seconds=limits['timeout_seconds'], argv=argv,
                       resource_profile=limits, full_original_coordinator_unchanged=True))
    return dict(schema='heptatorch.common2699.original-groups.hosted-plan.v1', group=group,
                stages=stages, group_contract=contract, resource_profile=limits,
                complete_original_shared_plan=original,
                selected_complete_original_setup_stage_names=list(SETUP_STAGES),
                unselected_shared_numerical_gates_qualified=False,
                every_selected_original_gate_runs_its_complete_native_and_pure_population=True,
                actual_Torch_reexecuted=False, original_fixed_reference_reused=True,
                full_original35_qualified=False, full_PyTorch_rewrite_complete=False,
                source_inputs=before, output=str(output), native_executed_by_plan=False)


def check_group(output, group):
    directory = output / 'original-group'
    report = json.loads((directory / 'report.json').read_bytes())
    need(report['status'] == GROUPS[group]['status'], 'the entire original group coordinator passed')
    need(report['source_sha256'] == '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'
         and report['native_sha256'] == '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5',
         'same actually cold-built2699 source and ELF')
    stages = report['processes']
    expected = (['fresh-complete-build-recheck', 'original-native', 'complete-captured-owner-readback',
                 'fresh-complete-build-recheck-after'] if group == 'original76'
                else ['complete-build-before', 'native', 'pure', 'complete-build-after'])
    need([row['name'] for row in stages] == expected, 'all four original complete phases in original order')
    for stage in stages:
        receipt = stage['receipt']
        need(receipt['started'] is True and receipt['exit_code'] == 0
             and receipt['stdout_EOF'] is receipt['stderr_EOF'] is True
             and receipt['stderr_bytes'] == 0 and receipt['forced_cleanup'] is False
             and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'],
             'every unchanged original phase terminated and fully closed both streams')
    if group in ('integral24', 'original76', 'sum32'):
        need(report['actual_cases'] == GROUPS[group]['cases'], 'all original cases executed')
    if group == 'f32':
        need(report['complete_owner_counts']['frames'] == 8194
             and report['complete_owner_counts']['sessions'] == 33, 'all original F32 frames and sessions')
    if group == 'sum32':
        need(report['reference_events'] == 626 and report['both_complete_Owner_endpoints_per_frame'] is True,
             'all626 events and both original Sum32 Owner endpoints')
    return dict(report=identity(directory / 'report.json'), status=report['status'],
                original_cases=GROUPS[group]['cases'], complete_original_phases=expected,
                whole_original_native_pure_qualifier_executed=True, native_executed=True,
                full_original35_qualified=False, full_PyTorch_rewrite_complete=False)


def execute(output, group, locks, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'plan.json', plan)
    limits = plan['resource_profile']
    initial = resource.observation(output, output / 'original-group')
    report = dict(schema='heptatorch.common2699.original-group.hosted-execution.v1',
                  status='RUNNING', group=group, processes=[], initial_resources=initial,
                  full_original35_qualified=False, full_PyTorch_rewrite_complete=False)
    try:
        need(resource.violation(initial, limits, startup=True) is None, 'separate hosted startup resource budget')
        captures = output / 'coordinator-producers'
        for relative, expected in before.items():
            target = captures / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
            need(identity(target) == expected, 'complete retained coordinator and original input')
        save(output / 'producer-manifest.json', before)
        process = load(ROOT / 'tests/current_runtime_process.py', 'hosted_original_groups_unchanged_process')
        bound = None
        for stage in plan['stages']:
            directory = output / 'processes' / stage['name']
            if stage['name'].startswith('complete-original-'):
                bound = shared.bind_build(output, locks['shared'])
                save(output / 'complete-build-before.json', bound)
                receipt = resource.execute(stage['argv'], directory, stage['timeout_seconds'], output,
                                           output / 'original-group', limits)
            else:
                directory.mkdir(parents=True, exist_ok=False)
                receipt = process.execute(stage['argv'], directory, stage['timeout_seconds'], cwd=ROOT)
            save(directory / 'request.json', stage)
            save(directory / 'process.json', receipt)
            report['processes'].append(dict(name=stage['name'], receipt=receipt))
            save(output / 'report.json', report)
            complete_process(receipt, directory)
            need(not receipt.get('resource_violation'), 'no resource-stopped process accepted')
            need(resource.violation(resource.observation(output, output / 'original-group'), limits) is None,
                 'complete phase remains within the separate hosted budget')
        result = check_group(output, group)
        after = shared.bind_build(output, locks['shared'])
        save(output / 'complete-build-after.json', after)
        need(bound == after, 'all complete original sources, objects and builds remain identical')
        new_locks, current = fixed_inputs()
        need(new_locks == locks and current == before, 'entire declared input population unchanged')
        for relative, expected in before.items():
            need(identity(captures / relative) == expected, 'every complete captured source and fixture remains intact')
        report.update(status='PASS_THREE_COLD_BUILDS_AND_COMPLETE_ORIGINAL_' + group.upper(),
                      qualification=result, all_inputs_unchanged=True,
                      identical_complete_build_admission_before_after=True,
                      cold_build_function_counts=[2671,2678,2699], fresh_Torch_executed=False,
                      exact_original_fixed_references_reused=True,
                      final_resources=resource.observation(output, output / 'original-group'))
    except BaseException:
        report.update(status='FAIL_COMPLETE_ORIGINAL_GROUP_ATTEMPT_PRESERVED', traceback=traceback.format_exc(),
                      partial_cases_qualified=False, outputs_deleted=False)
        save(output / 'failure.json', report)
        raise
    finally:
        save(output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'group', 'qualification')}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--plan', action='store_true')
    modes.add_argument('--execute', action='store_true')
    parser.add_argument('--group', choices=tuple(GROUPS), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated Python with all assertions and no bytecode writes')
    output = args.output.resolve()
    need(not output.is_relative_to(ROOT) and output != ROOT.parent, 'fresh evidence outside the repository')
    locks, before = fixed_inputs()
    plan = make_plan(output, args.group, locks, before)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        need(not output.exists(), 'fresh execution directory')
        execute(output, args.group, locks, before, plan)


if __name__ == '__main__':
    main()
