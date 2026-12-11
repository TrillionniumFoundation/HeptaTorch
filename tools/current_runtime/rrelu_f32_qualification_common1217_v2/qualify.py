#!/usr/bin/env python3
"""All1754 RReLU rows, repeat backwards,100 refusals,116 lifetimes and four actual OOM paths."""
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
spec = importlib.util.spec_from_file_location('rrelu_qualification_common', HERE / 'common.py')
common = importlib.util.module_from_spec(spec)
exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)


def admit(args):
    common.runtime_guard()
    common.need(common.sha((HERE / 'qualify.py').read_bytes()) == args.expected_qualifier_sha256,
                'entire RReLU producer externally pinned')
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
    project = common.load(HERE / 'project.py', 'rrelu_final_source_bridge', contract['local_inputs']['project.py'])
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'rrelu_original_strict_reference_custody', common.STRICT)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'rrelu_original_capture_and_owners', common.HELPERS)
    ctx = q.helpers()
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'rrelu_original_wheel_custody', common.CUSTODY)
    cases = common.load(HERE / 'cases.py', 'rrelu_fixed1754_inputs', contract['local_inputs']['cases.py'])
    gate = common.load(HERE / 'gate.py', 'rrelu_native_and_reference_predicates', contract['local_inputs']['gate.py'])
    controls = common.load(HERE / 'native_controls.py', 'rrelu_frozen_lifetime_resource', contract['local_inputs']['native_controls.py'])
    reference_gate = common.load(HERE / 'reference_gate.py', 'rrelu_frozen_reference_gate', contract['local_inputs']['reference_gate.py'])
    reference_controls = common.load(HERE / 'reference_controls.py', 'rrelu_frozen_reference_controls', contract['local_inputs']['reference_controls.py'])
    generator = common.load(HERE / 'generator.py', 'rrelu_owned_generator_adapter', contract['local_inputs']['generator.py'])
    study = common.load(HERE / 'reference_study.py', 'rrelu_original_reference_study', contract['local_inputs']['reference_study.py'])
    study_helper = common.load(HERE / 'tensor_reference_helpers.py', 'rrelu_original_tensor_helpers', contract['local_inputs']['tensor_reference_helpers.py'])
    rows = cases.cases()
    extra = common.load(HERE / 'native_resources.py', 'rrelu_frozen_backward_resource',
                        contract['local_inputs']['native_resources.py'])
    rejects = cases.rejection_cases()
    project.need(cases.summary() == frozen['matrix'] and cases.digest(rows) == frozen['cases_sha256']
                 and cases.digest(rejects) == frozen['rejections_sha256']
                 and cases.digest(reference_controls.specifications()) == frozen['lifecycle_specifications_sha256'],
                 'all complete premeasurement inputs and every case denominator')
    bind, sources = common.source_capture(args.output)
    for path, raw in project.verify_inputs().items():
        project.need(bind(path, project.sha(raw)) == raw, 'complete final native and qualifier source closure')
    profile_module = common.load(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                                  'rrelu_actual_complete_cold_pair', common.PROFILE)
    profile, physical = profile_module.admit_pair(args.build, args.second_build, project.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=bind)
    project.need(profile['functions'] == contract['candidate_functions']
                 and profile['source_sha256'] == contract['candidate_source_sha256']
                 and physical['source_inverse']['whole_actual_to_original800_source_chain_verified'],
                 'one actual final native image, both cold builds and whole original800 inverse')
    oracle_contract = json.loads(bind(HERE / 'oracle-contract.json'))
    project.need(oracle_contract['comparison'] == dict(raw_F32_words_exact=True,
                 NaN_sign_payload_quiet_bit_exact=True, infinity_sign_exact=True,
                 zero_sign_exact=True, metadata_exact=True, relative_tolerance=0,
                 absolute_tolerance=0), 'all raw words and metadata exact without tolerance')
    reference_module = common.load(HERE / 'frozen_reference.py', 'rrelu_immutable_reference_inputs',
                                   contract['local_inputs']['frozen_reference.py'])
    fixed_reference = reference_module.read(bind, args.reference_directory,
                                           args.complete_reference_directory, cases, reference_gate, frozen)
    for path, raw in q.witness.source_inventory([common, project, strict, q, custody, cases,
                gate, controls, extra, profile_module, reference_module, study, study_helper, reference_gate, reference_controls, generator, *ctx['modules'], *list(sys.modules.values())]).items():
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
        contract=contract, input_contract=frozen, extra=extra, study=study, study_helper=study_helper, reference_gate=reference_gate, reference_controls=reference_controls, generator=generator, fixed_reference=fixed_reference)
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
        reference_gate, reference_controls = state['reference_gate'], state['reference_controls']
        strict.progress(args.output, 'waiting-oracle-lock')
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            state['project'].need(torch.backends.mkldnn.enabled is False, 'unchanged strict ATen RReLU backend')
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
                    expected = reference_gate.observe(torch, strict, case, state['study'], state['study_helper'],
                                            state['fixed_reference']['original']['observations.json'][case['original_index']])
                    state['project'].need(expected == state['fixed_reference']['complete']['expected-main.jsonl'][position],
                                          'every full original and independently frozen reference field unchanged')
                    strict.dump(expected_dir / ('case-%04d.json' % position), expected)
                    actual = gate.execute(state, native, case, expected, counters)
                    actual_file.write(json.dumps(actual, sort_keys=True, allow_nan=False) + '\n')
                    actual_file.flush()
                    completed.append(position)
                    if (position + 1) % BATCH == 0 or position + 1 == len(state['cases']):
                        first = position - position % BATCH
                        strict.finish_session(native, ctx, args.output, processes, 'rrelu-main', first, position - first + 1)
                        native = None
                        gc.collect()
                        strict.progress(args.output, 'actual-matrix-progress', completed=len(completed), total=len(state['cases']))
            state['project'].need(completed == list(range(len(state['cases']))), 'all1754 complete frozen RReLU rows')
            controls = state['controls']
            controls.configure(state, counters)
            native = Capture(args.build / 'heptatorch', args.output / 'rejection-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            rejection_reference = reference_gate.observe_rejections(torch, strict, state['rejections'], state['study'], state['study_helper'],
                state['fixed_reference']['original']['observations.json'])
            state['project'].need(rejection_reference == state['fixed_reference']['complete']['rejection-reference.json'],
                                  'all original invalid modes and explicit dtype boundary observations unchanged')
            strict.dump(args.output / 'rejection-reference.json', rejection_reference)
            rejection_results = gate.execute_rejections(state, native, rejection_reference, state['rejections'])
            strict.dump(args.output / 'rejection.json', rejection_results)
            strict.finish_session(native, ctx, args.output, processes, 'rrelu-rejections', 0, len(rejection_results))
            native = None
            native = Capture(args.build / 'heptatorch', args.output / 'lifecycle-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            lifecycle_reference = reference_controls.observe_lifecycle(torch, strict, reference_gate)
            state['project'].need(lifecycle_reference == state['fixed_reference']['complete']['lifecycle-reference.json'],
                                  'all116 frozen lifecycle observations unchanged')
            strict.dump(args.output / 'lifecycle-reference.json', lifecycle_reference)
            lifecycle_results = controls.execute_lifecycle(state, native, lifecycle_reference, counters)
            strict.dump(args.output / 'lifecycle.json', lifecycle_results)
            strict.finish_session(native, ctx, args.output, processes, 'rrelu-lifecycle', 0, len(lifecycle_results))
            native = None
            resource_results, backward_resource_results = {}, {}
            for training in (False, True):
                mode = 'training' if training else 'inference'
                resource_directory = args.output / ('resource-' + mode)
                resource_directory.mkdir()
                expected_resource = state['fixed_reference']['complete']['resource-references.json'][mode]
                state['project'].need(reference_controls.resource_reference(torch, strict, reference_gate, training, 'forward') == expected_resource['forward']
                    and reference_controls.resource_reference(torch, strict, reference_gate, training, 'backward') == expected_resource['backward'],
                    'both complete frozen resource references unchanged before native pressure')
                native = Capture(args.build / 'heptatorch', args.output / ('resource-' + mode + '-native'), owners)
                ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
                resource_results[mode] = controls.forward_resource(state, torch, native, ctx, resource_directory, training)
                state['project'].need(json.loads((resource_directory / 'resource-reference.json').read_bytes()) == expected_resource['forward'],
                                      'actual forward resource uses full original frozen reference')
                gate.audit(state, native, 'real allocation refusal, recovery and final release')
                strict.finish_session(native, ctx, args.output, processes, 'rrelu-resource-' + mode, 0, 1)
                native = None
                native = Capture(args.build / 'heptatorch', args.output / ('backward-resource-' + mode + '-native'), owners)
                ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
                backward_resource_results[mode] = state['extra'].backward_resource(state, torch, native, resource_directory, counters, training)
                state['project'].need(json.loads((resource_directory / 'backward-resource-reference.json').read_bytes()) == expected_resource['backward'],
                                      'actual backward resource uses full original frozen reference')
                strict.finish_session(native, ctx, args.output, processes, 'rrelu-backward-resource-' + mode, 0, 1)
                native = None
            custody = strict.finish_oracle(state, args.output)
            count = state['input_contract']['matrix']
            state['project'].need(len(processes) == math.ceil(count['cases'] / BATCH) + 6,
                                 'every matrix/rejection/lifecycle/resource native process terminated')
            report = dict(schema='heptatorch.rrelu-f32.strict-qualification.v1',
                status='PASS_STRICT_MATRIX_REJECTIONS_LIFECYCLE_AND_RESOURCE',
                source_sha256=state['profile']['source_sha256'], native_sha256=state['profile']['native_sha256'],
                functions=state['profile']['functions'], source_contract_sha256=args.expected_source_contract_sha256,
                input_contract_sha256=common.sha((HERE / 'input-contract.json').read_bytes()),
                matrix=count, cases=count['cases'], first_backwards=count['first_backwards'],
                repeat_backwards=count['repeat_backwards'], actual_matrix_backward_transactions=3508,
                lifecycle_cases=len(lifecycle_results), rejection_cases=len(rejection_results),
                native_processes=len(processes), numerical_checks=counters, complete_rng_checks=state['rng_checks'],
                native_processes_sha256=common.sha((args.output / 'native-processes.json').read_bytes()),
                source_input_manifest_sha256=common.sha((args.output / 'source-input-manifest.json').read_bytes()),
                raw_F32_words_exact=True, complete_5056_byte_rng_states=True, exact_saved_training_noise_words=True, inference_uninitialized_noise_words_not_compared=True, finite_relative_tolerance=0, finite_absolute_tolerance=0,
                NaN_payload_bitwise_identity_claimed=True, NaN_sign_and_quiet_bit_exact=True,
                zero_classification_and_sign_exact=True,
                original_frozen_reference_cases=1826, original_full_reference_observations_unchanged=True,
                frozen_reference_directories=state['fixed_reference']['directories'], mkldnn_enabled=False,
                native_contribution_metadata_directly_observed=False,
                actual_first_leaf_and_retained_gradient_metadata_observed=True,
                two_cold_builds_checked=True, frozen_input_matrix_unchanged=True,
                all_inputs_unchanged=True, reference_custody=custody, owner_files=owners.records,
                native_executed=True, Torch_executed=True, whole_Owner_audits_at_all_matrix_phases=True,
                actual_forward_allocation_refusal=resource_results,
                actual_backward_allocation_refusal=backward_resource_results,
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
    for name in ('build', 'second-build', 'output', 'oracle-lock', 'reference-directory', 'complete-reference-directory'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-first-build-sha256', 'expected-second-build-sha256',
                 'expected-qualifier-sha256', 'expected-source-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
