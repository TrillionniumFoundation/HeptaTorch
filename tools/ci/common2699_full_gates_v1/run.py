#!/usr/bin/env python3
"""Cold-build2671,2678,2699 and execute every frozen common2699 population."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'tools/ci/common2671_full_gates_v1/run.py'
ORIGINAL_SHA = 'bf3730ed28787874c883be1ada28427106098e029a945868dbdc83a94afa0c29'
WORKFLOW = ROOT / '.github/workflows/hia-common2699-full-gates.yml'
GATES = ROOT / 'tests/unified_retained_leaf_layout_regression_v1'
STATUS = 'PASS_THREE_COLD_BUILDS_SAME2699_ALL731_786_30_2193_RETAINED8_LAYOUT240_AND_ALL_PURE'


def need(value, message):
    if not value: raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


raw_original = ORIGINAL.read_bytes()
need(hashlib.sha256(raw_original).hexdigest() == ORIGINAL_SHA, 'entire original actually successful hosted coordinator')
original = load(ORIGINAL, 'common2699_complete_original2671_hosted_coordinator')
identity, save, complete_process, complete_sessions, read_result = (
    getattr(original, name) for name in ('identity', 'save', 'complete_process', 'complete_sessions', 'read_result'))


def unary_result_reader():
    text = raw_original.decode()
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == 'check_results')
    body = ''.join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    count = body.count('common2671')
    need(count > 0 and 'common2699' not in body, 'complete original unary report reader label sites')
    derived = body.replace('common2671', 'common2699')
    need(derived.replace('common2699', 'common2671') == body, 'every original731/786/30 terminal predicate restores')
    scope = dict(original.__dict__)
    exec(compile(derived, str(HERE / 'derived-unary-result-reader.py'), 'exec'), scope)
    return scope['check_results'], dict(original_coordinator_sha256=ORIGINAL_SHA,
        original_function_sha256=hashlib.sha256(body.encode()).hexdigest(),
        derived_function_sha256=hashlib.sha256(derived.encode()).hexdigest(),
        edits=[dict(before='common2671', after='common2699', occurrences=count)],
        complete_original_source_inverse=True, all_original_numeric_owner_counts_and_report_joins_unchanged=True)


def fixed_inputs():
    lock = json.loads((HERE / 'input-lock.json').read_bytes())
    need(lock['schema'] == 'heptatorch.common2699.complete-hosted-input-lock.v1'
         and lock['functions'] == 2699 and lock['native_units'] == 52 and lock['native_processes'] == 53
         and lock['portable_native_inputs'] == 60, 'explicit same2699 complete hosted population')
    previous_lock, previous = original.fixed_inputs()
    need(identity(ROOT / 'tools/ci/common2671_full_gates_v1/input-lock.json') == lock['original2671_input_lock'],
         'all previous fixed capsule/toolchain/producer inputs retained')
    for name, expected in lock['frozen_producers'].items():
        need(identity(ROOT / name) == expected, 'every complete frozen native/pure/reference/builder producer: ' + name)
    portable = load(HERE / 'reference_portable.py', 'common2699_coordinator_complete_source_census')
    paths = {ROOT / name for name in previous} | {ROOT / name for name in lock['frozen_producers']}
    paths.update(portable.source_paths())
    paths.add(ROOT / lock['additional_capsule_package'] / 'payload.tar.xz')
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    need(before[str(ORIGINAL.relative_to(ROOT))]['sha256'] == ORIGINAL_SHA, 'whole old coordinator is also captured')
    return lock, before


def make_plan(output, lock, before):
    flags = [sys.executable, '-I', '-S', '-B']
    parent, old_inputs, inputs = output / 'parent2662', output / 'gate-inputs2671', output / 'gate-inputs2699'
    builds = {n: output / ('common' + n + '-build') for n in ('2671', '2678', '2699')}
    donor = output / 'donor2553'
    wheel = output / 'torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl'
    temporary = output / 'temporary'
    compiler = parent / 'native/toolchain/stack-module-compiler'
    linker = parent / 'native/toolchain/stack-linker-session'
    p = parent / 'runtime/aggregate.hepta'
    d = old_inputs / 'donor2547/aggregate.hepta'
    toolchain = ['--compiler', str(compiler), '--linker-image16', str(linker)]
    common = ['--parent-source', str(builds['2678'] / 'aggregate.hepta'),
              '--donor-parent-source', str(donor / 'aggregate.hepta'),
              '--base-build-report', str(builds['2678'] / 'native/build.json'),
              '--common-build-report', str(builds['2671'] / 'native/build.json'),
              '--temporary-root', str(temporary)]
    native = ['--binary', str(builds['2699'] / 'native/heptatorch'),
              '--build-report', str(builds['2699'] / 'native/build.json')]
    mapped = ['--official-wheel', str(wheel), '--reference-inputs', str(inputs)]
    stages = []
    def stage(name, argv, timeout=1200):
        stages.append(dict(name=name, timeout_seconds=timeout, argv=argv))
    stage('restore-parent2662', [*flags, str(ROOT / lock['parent_capsule_package'] / 'restore.py'), '--output', str(parent)], 300)
    stage('restore-inputs2671', [*flags, str(ROOT / lock['supplemental_capsule_package'] / 'restore.py'), '--output', str(old_inputs)], 300)
    stage('restore-inputs2699', [*flags, str(ROOT / lock['additional_capsule_package'] / 'restore.py'), '--output', str(inputs)], 300)
    stage('read-official-wheel-download', ['curl', '--fail', '--silent', '--show-error', '--location',
          '--retry', '2', '--output', str(wheel), lock['official_wheel_url']], 600)
    stage('read-official-wheel-completely', [*flags, str(HERE / 'wheel_readback.py'), '--wheel', str(wheel),
          '--reference-inputs', str(inputs), '--output', str(output / 'complete-wheel-readback.json')], 600)
    stage('source-donor2553', [*flags, str(HERE / 'donor.py'), '--parent', str(d), '--output', str(donor)], 300)
    stage('cold-common2671', [*flags, str(ROOT / 'tools/current_runtime/unified_isfinite_logical_not_v1/build.py'),
          '--parent', str(p), '--donor-parent', str(d), '--output', str(builds['2671']), *toolchain])
    stage('cold-common2678', [*flags, str(ROOT / 'tools/current_runtime/unified_typed_classify_v1/build.py'),
          '--parent', str(builds['2671'] / 'aggregate.hepta'), '--donor-parent', str(donor / 'aggregate.hepta'),
          '--output', str(builds['2678']), *toolchain])
    stage('cold-common2699', [*flags, str(ROOT / 'tools/current_runtime/rankn_retained_leaf_layout_v1/build.py'),
          '--parent', str(builds['2678'] / 'aggregate.hepta'), '--output', str(builds['2699']), *toolchain])
    stage('logical731-native', [*flags, str(HERE / 'logical_native.py'), *native, *common, *mapped,
          '--reference', str(old_inputs / 'logical_not_reference'), '--output', str(output / 'logical731-native')])
    stage('logical731-pure', [*flags, str(HERE / 'logical_replay.py'), *common, *mapped,
          '--native', str(output / 'logical731-native'), '--build-report', str(builds['2699'] / 'native/build.json'),
          '--reference', str(old_inputs / 'logical_not_reference'), '--output', str(output / 'logical731-pure')])
    stage('finite786-native', [*flags, str(GATES / 'finite_run.py'), *native, *common,
          '--reference', str(old_inputs / 'finite_reference'), '--output', str(output / 'finite786-native')])
    stage('gradient30-native', [*flags, str(GATES / 'finite_gradient.py'), *common,
          '--common-build', str(builds['2699']), '--reference', str(old_inputs / 'finite_reference'),
          '--output', str(output / 'gradient30-native')])
    stage('finite786-gradient30-pure', [*flags, str(GATES / 'finite_replay.py'), *common,
          '--common-build', str(builds['2699']), '--execution', str(output / 'finite786-native'),
          '--gradient-execution', str(output / 'gradient30-native'), '--reference', str(old_inputs / 'finite_reference'),
          '--output', str(output / 'finite786-gradient30-pure.json')])
    stage('typed2193-native', [*flags, str(HERE / 'typed_native.py'), *native, *common, *mapped,
          '--reference', str(inputs / 'typed_reference'), '--output', str(output / 'typed2193-native')])
    stage('typed2193-pure', [*flags, str(HERE / 'typed_replay.py'), *common, *mapped,
          '--native', str(output / 'typed2193-native'), '--build-report', str(builds['2699'] / 'native/build.json'),
          '--reference', str(inputs / 'typed_reference'), '--output', str(output / 'typed2193-pure')])
    stages[-1]['bind_actual_native_report_sha256_at_execution'] = 'typed2193-native/report.json'
    for name, prefix in [('retained8', 'retained'), ('layout240', 'layout')]:
        reference = inputs / ('retained_reference' if prefix == 'retained' else 'layout_reference')
        stage(name + '-native', [*flags, str(HERE / (prefix + '_native.py')), *native, *common, *mapped,
              '--reference', str(reference), '--output', str(output / (name + '-native'))])
        stage(name + '-pure', [*flags, str(HERE / (prefix + '_replay.py')), *native, *common, *mapped,
              '--native', str(output / (name + '-native')), '--reference', str(reference), '--output', str(output / (name + '-pure'))])
    need(len(stages) == 20, 'three restorations, full wheel download/read, donor, three cold builds and11 complete gates')
    return dict(schema='heptatorch.common2699.complete-hosted-plan.v1', output=str(output), stages=stages,
        source=lock['source'], native=lock['native'], source_inputs=before,
        functions=2699, native_units=52, native_processes=53, portable_native_inputs=60,
        cold_build_function_populations=[2671,2678,2699], native_populations=[731,786,30,2193,8,240],
        complete_pure_replays=5, actual_Torch_reexecuted=False, unchanged_actual_reference_reused=True,
        original_warning_and_strict_failure_retained=True, current_host_full_installation_measured=False,
        historical20_stages_reexecuted=False, historical_compiler_bootstrap_reexecuted=False,
        native_executed_by_plan=False, all_original35_groups_qualified=False, full_pytorch_rewrite_complete=False)


def bind_build(output, lock):
    for count in ('2671','2678','2699'):
        build = output / ('common' + count + '-build')
        expected = lock['builds'][count]
        need(identity(build / 'aggregate.hepta') == expected['source']
             and identity(build / 'native/heptatorch') == expected['native'], 'whole actual cold source/native identity')
        report = json.loads((build / 'native/build.json').read_bytes())
        need(report['status'] == 'PASS_NATIVE_BUILD_ONLY' and report['objects_reused'] is False
             and report['all_inputs_unchanged'] is True and report['functions'] == int(count)
             and len(report['units']) == report['units_planned'] == expected['units']
             and len(report['processes']) == expected['processes'], 'every genuinely fresh complete cold build')
    binder = load(ROOT / 'tests/unified_retained_leaf_layout_v1/binding.py', 'hosted2699_entire_unmodified_build_binding')
    build = output / 'common2699-build'
    result = binder.bind(build / 'native/build.json', build / 'native/heptatorch', lock['source']['sha256'],
        output / 'common2678-build/aggregate.hepta', output / 'donor2553/aggregate.hepta',
        output / 'common2678-build/native/build.json', output / 'common2671-build/native/build.json')
    need(result['functions'] == 2699 and result['objects'] == 52
         and result['common_build_custody']['native_processes'] == 53
         and len(result['common_build_custody']['complete_native_inputs']) == 60,
         'entire unchanged2699 and nested2678/2671 source/object/stream/input admissions')
    return result


def extended_binding(actual, base, kind):
    need(set(base) <= set(actual) and all(actual[k] == value for k, value in base.items()),
         'every complete base admission field remains identical across all current native populations')
    if kind == 'logical':
        binder = load(GATES / 'binding.py', 'hosted2699_full_original_unary_binding_metadata')
        need(set(actual) - set(base) == {'binding_derivation','parent_source_sha256'}
             and actual['binding_derivation'] == binder.DERIVATION
             and actual['parent_source_sha256'] == '828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7',
             'only the two complete original unary binding additions')
    else:
        binder = load(ROOT / 'tests/unified_typed_classify_successor_v1/binding.py', 'hosted2699_full_original_typed_binding_metadata')
        need(set(actual) - set(base) == {'binding_derivation','complete_original_classification_source_and_build_bindings_preserved','classification_numerical_qualification_transferred'}
             and actual['binding_derivation'] == binder.DERIVATION
             and actual['complete_original_classification_source_and_build_bindings_preserved'] is True
             and actual['classification_numerical_qualification_transferred'] is False,
             'only the three complete original typed binding additions')


def check_results(output, lock, bound):
    logical, unused = read_result(output, 'logical731-native/report.json')
    extended_binding(logical['build'], bound, 'logical')
    unary, inverse = unary_result_reader()
    result = unary(output, lock, logical['build'])
    result['entire_original_unary_terminal_reader_inverse'] = inverse
    typed, native_pin = read_result(output, 'typed2193-native/report.json')
    pure, pure_pin = read_result(output, 'typed2193-pure/report.json')
    extended_binding(typed['build'], bound, 'typed')
    need(typed['schema'] == 'heptatorch.rankn-typed-classify.native.v1'
         and typed['status'] == 'PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY'
         and typed['cases'] == 731 and typed['calls'] == typed['success_calls'] == 2193 and typed['error_calls'] == 0,
         'entire unchanged731-input2193-call typed population')
    for key, expected in dict(compared_elements=468996, frames=6599, owner_observations=9267,
        gradient_input_cases=93, inline_gradient_leaves=36, output_first_unary_calls=9,
        allocation_refusals=21, smaller_recovery_calls=21, protocol_refusals=36,
        inherited_gradient_domain_refusals=30, retained_views=12, same_input_cases=641,
        converted_operands=0, stale_input_rollbacks=738, request_local_successes=1).items():
        need(typed[key] == expected, 'every original typed population/control count: ' + key)
    need(typed['native_executed'] is True and typed['actual_torch_comparison'] is True
         and typed['all_temporary_owners_reclaimed'] is True and typed['identical_request_recovery'] is False
         and len(typed['resource_failures']) == 21
         and all(row['status'] == 3 and row['child_address_limit_bytes'] == 24*(1<<20) for row in typed['resource_failures']),
         'all21 actual bounded allocations and complete original cleanup semantics')
    typed_sessions = complete_sessions(typed['sessions'])
    need(typed_sessions == dict(sessions=48,frames=6599,owners=9267), 'all complete typed native sessions')
    need(pure['schema'] == 'heptatorch.common2699.classification2193.complete-independent-pure-review.v1'
         and pure['status'] == 'PASS_ALL2193_COMPLETE_ORIGINAL_PREDICATES_AND_EVERY_RAW_OWNER'
         and pure['source_sha256'] == lock['source']['sha256'] and pure['native_sha256'] == lock['native']['sha256']
         and {k:pure['original_report'][k] for k in ('bytes','sha256')} == native_pin,
         'entire typed pure replay binds the actual fresh native report')
    for key in ('cases','calls','compared_elements','frames','owner_observations','gradient_input_cases','inline_gradient_leaves','output_first_unary_calls'):
        need(pure[key] == typed[key], 'every complete typed native/pure count joins')
    need(pure['original_reference_files'] == 48 and pure['actual_allocation_failures'] == 21
         and pure['smaller_request_recoveries'] == 21 and pure['unique_owners'] == 4696
         and pure['unique_blocks'] == 7272 and pure['full_logical_owner_bytes'] == 6477855408,
         'all original typed reference files,21 recovery calls and entire physical CAS')
    for key in ('complete_native_build_read_before_and_after','all_original_frames_and_owners_consumed',
                'all_source_and_raw_inputs_unchanged','every_original_case_and_control_predicate_reexecuted','whole_actual_Torch_reference_admitted'):
        need(pure[key] is True, 'complete original typed pure predicate: ' + key)
    need(pure['native_executed'] is False and pure['torch_executed'] is False, 'typed physical replay starts no producer')
    result['typed2193'] = dict(cases=731,calls=2193,compared_elements=468996,**typed_sessions,
        complete_reference_files=48,allocation_failures=21,recovery_records=7,recovery_calls=21,
        unique_owners=4696,unique_blocks=7272,logical_Owner_bytes=6477855408)
    result['reports'].update({'typed2193-native/report.json':native_pin,'typed2193-pure/report.json':pure_pin})
    for label, cases, calls, frames, owners, byte_count, status, pure_status in (
        ('retained8',8,40,488,912,637509888,'PASS_COMMON2699_RETAINED_UNARY_COEXISTENCE','PASS_COMPLETE_COMMON2699_RETAINED_UNARY_PHYSICAL_REPLAY'),
        ('layout240',240,1200,14640,27360,19125296640,'PASS_COMMON2699_RETAINED_LAYOUT240','PASS_COMPLETE_COMMON2699_RETAINED_LAYOUT240_PHYSICAL_REPLAY')):
        native, native_pin = read_result(output, label+'-native/report.json')
        replay, replay_pin = read_result(output, label+'-pure/report.json')
        counts = dict(logical_calls=calls,retention_calls=cases*4,backward_calls=cases*2,gradient_getters=cases*4,
                      complete_prefix_rollbacks=cases*8,old_F32_AD_refusals=calls,
                      malformed_retained_refusals=cases,stale_capability_refusals=cases*8)
        need(native['status'] == status and native['cases'] == cases and native['counts'] == counts
             and native['binding'] == bound and native['frames'] == frames and native['owner_observations'] == owners,
             'all original retained/layout calls,gradient,lifetime,rollback populations on same exact2699')
        for key in ('all_raw_streams_and_whole_Owners_retained','all_actual_Torch_numeric_gradient_and_graph_states_compared',
                    'complete_retained_F32_and_Bool_decoders','all_owners_reclaimed'):
            need(native[key] is True, 'all complete retained/layout actual predicates')
        need(native['fields_projected'] is False and native['F64_autograd_qualified'] is False,
             'no projection and no unexecuted F64 autograd qualification')
        sessions = complete_sessions(native['sessions'])
        need(sessions == dict(sessions=cases,frames=frames,owners=owners), 'entire retained/layout native sessions')
        need(replay['status'] == pure_status and replay['binding'] == bound
             and replay['source_sha256'] == lock['source']['sha256'] and replay['native_sha256'] == lock['native']['sha256']
             and replay['native_report'] == native_pin and replay['reference'] == native['reference']
             and replay['counts']['cases'] == cases and replay['counts']['bytes'] == byte_count
             and {k:replay['counts'][k] for k in ('sessions','frames','owners')} == sessions,
             'complete original retained/layout pure replay joins every raw Owner and actual report')
        for key in ('all_original_requests_responses_Owner_objects_blocks_and_EOF_consumed','independent_wire_decoder',
                    'original_native_execute_function_reused_unchanged','complete_original_retained_Owner_population_unchanged'):
            need(replay[key] is True, 'unchanged full original retained/layout physical predicate')
        need(replay['fields_projected'] is False and replay['native_executed'] is False and replay['torch_executed'] is False,
             'complete field-preserving pure replay without execution')
        if label == 'layout240':
            warning = replay['reference']['complete_observed_warning']
            need(warning['complete_original_stderr_preserved'] is True
                 and warning['first_strict_collector_remains_failed'] is True
                 and warning['native_warning_emission_parity_qualified'] is False
                 and warning['stderr']['bytes'] == 554, 'all original warning and strict failure semantics retained')
        result[label] = dict(cases=cases,counts=counts,**sessions,logical_Owner_bytes=byte_count)
        result['reports'].update({label+'-native/report.json':native_pin,label+'-pure/report.json':replay_pin})
    return result


def execute(output, lock, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'plan.json', plan)
    captures = output / 'coordinator-producers'
    captures.mkdir()
    for relative, expected in before.items():
        source, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == expected and target.stat().st_mode == source.stat().st_mode, 'complete coordinator producer bytes and modes')
    save(output / 'producer-manifest.json', before)
    supervisor = load(ROOT / 'tests/current_runtime_process.py', 'common2699_original_full_process_supervisor')
    processes = []
    try:
        bound = None
        for planned in plan['stages']:
            stage = dict(planned, argv=list(planned['argv']))
            if stage['name'] == 'logical731-native':
                bound = bind_build(output, lock)
                save(output / 'complete-build-before.json', bound)
            if 'bind_actual_native_report_sha256_at_execution' in stage:
                pin = identity(output / stage['bind_actual_native_report_sha256_at_execution'])
                stage['actual_native_report'] = pin
                stage['argv'] += ['--native-report-sha256',pin['sha256']]
            directory = output / 'processes' / stage['name']
            directory.mkdir(parents=True, exist_ok=False)
            save(directory / 'request.json', stage)
            receipt = supervisor.execute(stage['argv'], directory, stage['timeout_seconds'], cwd=ROOT)
            save(directory / 'process.json', receipt)
            processes.append(dict(name=stage['name'],receipt=receipt))
            save(output / 'completed-processes.json', processes)
            complete_process(receipt,directory)
        need(bound is not None, 'all native groups were preceded by the complete actual build admission')
        populations = check_results(output,lock,bound)
        after = bind_build(output,lock)
        save(output / 'complete-build-after.json',after)
        need(after == bound, 'all source/object/stream/native/report and original nested proofs remain identical')
        after_lock,current = fixed_inputs()
        need(after_lock == lock and current == before, 'all original and new complete producers unchanged')
        for relative,expected in before.items(): need(identity(captures/relative) == expected, 'every complete original producer copy unchanged')
        report = dict(schema='heptatorch.common2699.complete-hosted-native-and-pure.v1',status=STATUS,
            source=lock['source'],native=lock['native'],functions=2699,native_units=52,native_processes=53,
            portable_native_inputs=60,three_complete_cold_builds=[2671,2678,2699],all_current_objects_cold_compiled=True,
            populations=populations,processes=processes,complete_build_before=identity(output/'complete-build-before.json'),
            complete_build_after=identity(output/'complete-build-after.json'),identical_complete_build_before_and_after=True,
            all_inputs_unchanged=True,reused_actual_Torch_reference=True,fresh_Torch_executed=False,
            original_warning_and_failed_strict_collector_preserved=True,current_host_full12567_installation_measured=False,
            all_original35_groups_qualified=False,full_pytorch_rewrite_complete=False)
        save(output/'report.json',report)
        print(json.dumps(dict(status=STATUS,functions=2699,populations=[731,786,30,2193,8,240],processes=len(processes))))
    except BaseException:
        save(output/'failure.json',dict(schema='heptatorch.common2699.complete-hosted-failure.v1',
            status='FAIL_COMPLETE_HOSTED_ATTEMPT_PRESERVED',traceback=traceback.format_exc(),
            completed_processes=processes,input_before=before,outputs_deleted=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--plan',action='store_true')
    modes.add_argument('--execute',action='store_true')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    output=args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent) and not output.is_relative_to(ROOT)
         and output != ROOT.parent and not output.exists(), 'fresh explicit evidence root outside all repository inputs')
    lock,before=fixed_inputs()
    plan=make_plan(output,lock,before)
    if args.plan: print(json.dumps(plan,indent=2,sort_keys=True))
    else: execute(output,lock,before,plan)


if __name__ == '__main__': main()
