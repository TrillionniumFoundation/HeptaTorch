#!/usr/bin/env python3
"""Original5914 plus432 seed-layout GLU rows,55 refusals,35 lifetimes and both OOM paths."""
import argparse
import fcntl
import gc
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BATCH = 16
spec = importlib.util.spec_from_file_location('glu_qualification_common', HERE / 'common.py')
common = importlib.util.module_from_spec(spec)
exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)


def admit(args):
    common.runtime_guard()
    common.need(common.sha((HERE / 'qualify.py').read_bytes()) == args.expected_qualifier_sha256,
                'entire GLU producer externally pinned')
    common.need(common.sha((HERE / 'source-contract.json').read_bytes()) == args.expected_source_contract_sha256,
                'entire final candidate contract externally pinned')
    contract = json.loads((HERE / 'source-contract.json').read_bytes())
    frozen = common.input_contract()
    common.need(contract['local_inputs']['qualify.py'] == args.expected_qualifier_sha256,
                'producer belongs to the sealed final qualification')
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'
    common.need(not cache.exists(), 'fresh absent source-cache prefix')
    sys.pycache_prefix = str(cache)
    project = common.load(HERE / 'project.py', 'glu_final_source_bridge', contract['local_inputs']['project.py'])
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'glu_original_strict_reference_custody', common.STRICT)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'glu_original_capture_and_owners', common.HELPERS)
    ctx = q.helpers()
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'glu_original_wheel_custody', common.CUSTODY)
    cases = common.load(HERE / 'cases.py', 'glu_fixed5914_inputs', contract['local_inputs']['cases.py'])
    gate = common.load(HERE / 'gate.py', 'glu_native_and_reference_predicates', contract['local_inputs']['gate.py'])
    controls = common.load(HERE / 'controls.py', 'glu_frozen_lifetime_resource', contract['local_inputs']['controls.py'])
    rows = cases.cases()
    original_rows = rows
    extra = common.load(HERE / 'extra_gates.py', 'glu_additional_seed_and_backward_resource',
                        contract['local_inputs']['extra_gates.py'])
    supplement = json.loads((HERE / 'supplement-contract.json').read_bytes())
    rejects = cases.rejection_cases()
    project.need(cases.summary(rows) == frozen['matrix'] and cases.digest(rows) == frozen['cases_sha256']
                 and cases.digest(rejects) == frozen['rejections_sha256']
                 and cases.digest(controls.specifications()) == frozen['lifecycle_specifications_sha256'],
                 'all complete premeasurement inputs and every case denominator')
    additional = extra.seed_cases(cases)
    rows = original_rows + additional
    project.need(supplement['original_main_cases'] == 5914 and supplement['additional_seed_cases'] == len(additional) == 432
                 and cases.digest(additional) == supplement['additional_cases_sha256']
                 and cases.digest(rows) == supplement['combined_cases_sha256']
                 and cases.summary(rows) == supplement['combined_matrix'],
                 'unchanged original5914 and every additional432 frozen seed-layout case')
    bind, sources = common.source_capture(args.output)
    for path, raw in project.verify_inputs().items():
        project.need(bind(path, project.sha(raw)) == raw, 'complete final native and qualifier source closure')
    profile_module = common.load(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                                  'glu_actual_complete_cold_pair', common.PROFILE)
    profile, physical = profile_module.admit_pair(args.build, args.second_build, project.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=bind)
    project.need(profile['functions'] == contract['candidate_functions']
                 and profile['source_sha256'] == contract['candidate_source_sha256']
                 and physical['source_inverse']['whole_actual_to_original800_source_chain_verified'],
                 'one actual final native image, both cold builds and whole original800 inverse')
    oracle_contract = json.loads(bind(HERE / 'oracle-contract.json'))
    project.need(oracle_contract['comparison']['finite_relative_tolerance'] == 2e-6
                 and oracle_contract['comparison']['finite_absolute_tolerance'] == 2e-7
                 and all(oracle_contract['comparison'][key] is True for key in
                     ('nan_class_exact', 'infinity_sign_exact', 'zero_classification_both_directions_exact',
                      'zero_sign_exact', 'metadata_exact')),
                 'all frozen numeric and metadata predicates')
    for path, raw in q.witness.source_inventory([common, project, strict, q, custody, cases,
                gate, controls, extra, profile_module, *ctx['modules'], *list(sys.modules.values())]).items():
        project.need(bind(path, project.sha(raw)) == raw, 'every executed repository helper source')
    bind(HERE / 'qualify.py', args.expected_qualifier_sha256)
    bind(HERE / 'source-contract.json', args.expected_source_contract_sha256)
    bind(ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for name, value in (('profile.json', profile), ('two-cold-admission.json', physical),
                        ('source-input-manifest.json', sources), ('cases-input.json', rows),
                        ('rejection-input.json', rejects)):
        strict.dump(args.output / name, value)
    state = dict(project=project, strict=strict, q=q, ctx=ctx, custody=custody, cache=cache,
        sources=sources, profile=profile, physical=physical, cases=rows, rejections=rejects,
        controls=controls, gate=gate, check_result=gate.check_result, compare=gate.compare,
        contract=contract, input_contract=frozen, extra=extra, supplement=supplement)
    gc.collect()
    strict.progress(args.output, 'complete-source-and-two-cold-admission', cases=len(rows), functions=profile['functions'])
    return state


def run(args):
    state = native = None
    completed = []
    processes = []
    try:
        state = admit(args)
        strict, q, ctx, gate = (state[k] for k in ('strict', 'q', 'ctx', 'gate'))
        strict.progress(args.output, 'waiting-oracle-lock')
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx['wire'])
            counters = gate.counter()
            expected_dir = args.output / 'expected'
            expected_dir.mkdir()
            with (args.output / 'actual-cases.jsonl').open('x') as actual_file:
                for position, case in enumerate(state['cases']):
                    if position % BATCH == 0:
                        native = Capture(args.build / 'heptatorch', args.output / ('native-%03d' % (position // BATCH)), owners)
                        ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
                    strict.dump(args.output / 'current-case.json', case)
                    expected = gate.observe(torch, strict, case)
                    strict.dump(expected_dir / ('case-%04d.json' % position), expected)
                    actual = gate.execute(state, native, case, expected, counters)
                    actual_file.write(json.dumps(actual, sort_keys=True, allow_nan=False) + '\n')
                    actual_file.flush()
                    completed.append(position)
                    if (position + 1) % BATCH == 0 or position + 1 == len(state['cases']):
                        first = position - position % BATCH
                        strict.finish_session(native, ctx, args.output, processes, 'glu-main', first, position - first + 1)
                        native = None
                        gc.collect()
                        strict.progress(args.output, 'actual-matrix-progress', completed=len(completed), total=len(state['cases']))
            state['project'].need(completed == list(range(len(state['cases']))), 'all6346 frozen rows including the unchanged5914 prefix')
            controls = state['controls']
            controls.configure(state, counters)
            native = Capture(args.build / 'heptatorch', args.output / 'rejection-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            rejection_reference = gate.observe_rejections(torch, strict, state['rejections'])
            strict.dump(args.output / 'rejection-reference.json', rejection_reference)
            rejection_results = gate.execute_rejections(state, native, rejection_reference, state['rejections'])
            strict.dump(args.output / 'rejection.json', rejection_results)
            strict.finish_session(native, ctx, args.output, processes, 'glu-rejections', 0, len(rejection_results))
            native = None
            native = Capture(args.build / 'heptatorch', args.output / 'lifecycle-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            lifecycle_results = controls.lifecycle(torch, native, ctx, args.output)
            strict.finish_session(native, ctx, args.output, processes, 'glu-lifecycle', 0, len(lifecycle_results))
            native = None
            native = Capture(args.build / 'heptatorch', args.output / 'resource-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            resource_result = controls.forward_resource(torch, native, ctx, args.output)
            gate.audit(state, native, 'real allocation refusal, recovery and final release')
            strict.finish_session(native, ctx, args.output, processes, 'glu-resource', 0, 1)
            native = None
            native = Capture(args.build / 'heptatorch', args.output / 'backward-resource-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            backward_resource_result = state['extra'].backward_resource(state, torch, native, args.output, counters)
            strict.finish_session(native, ctx, args.output, processes, 'glu-backward-resource', 0, 1)
            native = None
            custody = strict.finish_oracle(state, args.output)
            count = state['supplement']['combined_matrix']
            state['project'].need(len(processes) == math.ceil(count['cases'] / BATCH) + 4,
                                 'every matrix/rejection/lifecycle/resource native process terminated')
            report = dict(schema='heptatorch.glu-f32.strict-qualification.v1',
                status='PASS_STRICT_MATRIX_REJECTIONS_LIFECYCLE_AND_RESOURCE',
                source_sha256=state['profile']['source_sha256'], native_sha256=state['profile']['native_sha256'],
                functions=state['profile']['functions'], source_contract_sha256=args.expected_source_contract_sha256,
                input_contract_sha256=common.sha((HERE / 'input-contract.json').read_bytes()),
                matrix=count, cases=count['cases'], first_backwards=count['first_backwards'],
                original_main_cases=5914, original_first_backwards=2957, additional_seed_cases=432,
                supplement_contract_sha256=common.sha((HERE / 'supplement-contract.json').read_bytes()),
                lifecycle_cases=len(lifecycle_results), rejection_cases=len(rejection_results),
                native_processes=len(processes), numerical_checks=counters,
                native_processes_sha256=common.sha((args.output / 'native-processes.json').read_bytes()),
                source_input_manifest_sha256=common.sha((args.output / 'source-input-manifest.json').read_bytes()),
                finite_relative_tolerance=2e-6, finite_absolute_tolerance=2e-7,
                NaN_payload_bitwise_identity_claimed=False, zero_classification_and_sign_exact=True,
                native_contribution_metadata_directly_observed=False,
                actual_first_leaf_and_retained_gradient_metadata_observed=True,
                two_cold_builds_checked=True, frozen_input_matrix_unchanged=True,
                all_inputs_unchanged=True, reference_custody=custody, owner_files=owners.records,
                native_executed=True, Torch_executed=True, whole_Owner_audits_at_all_matrix_phases=True,
                actual_forward_allocation_refusal=resource_result,
                actual_backward_allocation_refusal=backward_resource_result,
                independent_physical_readback_completed=False, qualification_of_other_candidates_transferred=False,
                full_pytorch_rewrite_complete=False)
            strict.dump(args.output / 'report.json', report)
            print(json.dumps({key: report[key] for key in
                ('status', 'source_sha256', 'native_sha256', 'cases', 'first_backwards', 'lifecycle_cases', 'rejection_cases')}, sort_keys=True), flush=True)
    except BaseException:
        original_traceback = traceback.format_exc()
        cleanup = {}
        if native is not None:
            try:
                native.finish()
                cleanup['native_finish'] = 'COMPLETE_NORMAL_EXIT_AND_EOF'
            except BaseException:
                cleanup['native_finish_error'] = traceback.format_exc()
        if state is not None and 'wheel' in state:
            try:
                cleanup['strict_reference_finalization'] = state['strict'].finish_oracle(state, args.output)
            except BaseException:
                cleanup['strict_reference_finalization_error'] = traceback.format_exc()
        if args.output.is_dir():
            common.dump(args.output / 'failure.json', dict(status='FAIL', traceback=original_traceback,
                        completed_cases=len(completed), cleanup=cleanup, partial_run_qualified=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'second-build', 'output', 'oracle-lock'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-first-build-sha256', 'expected-second-build-sha256',
                 'expected-qualifier-sha256', 'expected-source-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
