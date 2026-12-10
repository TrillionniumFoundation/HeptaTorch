#!/usr/bin/env python3
"""All86 independent CELU lifetimes and four real allocation refusals on one final ELF."""
import argparse
import fcntl
import gc
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location('celu_qualification_common', HERE / 'common.py')
common = importlib.util.module_from_spec(spec)
exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)


def admit(args):
    common.runtime_guard()
    common.need(common.sha((HERE / 'qualify.py').read_bytes()) == args.expected_qualifier_sha256,
                'entire CELU supplemental producer externally pinned')
    common.need(common.sha((HERE / 'source-contract.json').read_bytes()) == args.expected_source_contract_sha256,
                'entire final candidate contract externally pinned')
    common.need(len(args.expected_native_sha256) == 64 and all(x in '0123456789abcdef' for x in args.expected_native_sha256),
                'exact externally pinned actual final native SHA required')
    contract = json.loads((HERE / 'source-contract.json').read_bytes())
    frozen = common.input_contract()
    common.need(Path(sys.executable).absolute() == Path(frozen['oracle_python'])
                and args.oracle_lock == Path(frozen['oracle_lock']), 'one explicitly paired existing oracle and lock')
    common.need(contract['local_inputs']['qualify.py'] == args.expected_qualifier_sha256,
                'producer belongs to the sealed final qualification')
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'
    common.need(not cache.exists(), 'fresh absent source-cache prefix')
    sys.pycache_prefix = str(cache)
    project = common.load(HERE / 'project.py', 'celu_final_source_bridge', contract['local_inputs']['project.py'])
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'celu_original_strict_reference_custody', common.STRICT)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'celu_original_capture_and_owners', common.HELPERS)
    ctx = q.helpers()
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'celu_original_wheel_custody', common.CUSTODY)
    gate = common.load(HERE / 'gate.py', 'celu_native_and_reference_predicates', contract['local_inputs']['gate.py'])
    controls = common.load(HERE / 'controls.py', 'celu_frozen_lifetime_resource', contract['local_inputs']['controls.py'])
    extra = common.load(HERE / 'resources.py', 'celu_frozen_backward_resource',
                        contract['local_inputs']['resources.py'])
    rows = common.validate_specifications(controls, frozen)
    bind, sources = common.source_capture(args.output)
    for path, raw in project.verify_inputs().items():
        project.need(bind(path, project.sha(raw)) == raw, 'complete final native and qualifier source closure')
    profile_module = common.load(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                                  'celu_actual_complete_cold_pair', common.PROFILE)
    profile, physical = profile_module.admit_pair(args.build, args.second_build, project.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=bind)
    project.need(profile['functions'] == contract['candidate_functions']
                 and profile['source_sha256'] == contract['candidate_source_sha256']
                 and profile['native_sha256'] == args.expected_native_sha256
                 and physical['source_inverse']['whole_actual_to_original800_source_chain_verified'],
                 'one actual final native image, both cold builds and whole original800 inverse')
    oracle_contract = json.loads(bind(HERE / 'oracle-contract.json'))
    project.need(oracle_contract['comparison'] == dict(raw_F32_words_exact=True,
                 NaN_sign_payload_quiet_bit_exact=True, infinity_sign_exact=True,
                 zero_sign_exact=True, metadata_exact=True, relative_tolerance=0,
                 absolute_tolerance=0), 'all raw words and metadata exact without tolerance')
    reference_module = common.load(HERE / 'frozen_reference.py', 'celu_immutable_reference_inputs',
                                   contract['local_inputs']['frozen_reference.py'])
    fixed_reference = reference_module.read(bind, args.reference_directory, controls, frozen)
    for path, raw in q.witness.source_inventory([common, project, strict, q, custody,
                gate, controls, extra, profile_module, reference_module, *ctx['modules'], *list(sys.modules.values())]).items():
        project.need(bind(path, project.sha(raw)) == raw, 'every executed repository helper source')
    bind(HERE / 'qualify.py', args.expected_qualifier_sha256)
    bind(HERE / 'source-contract.json', args.expected_source_contract_sha256)
    bind(ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for name, value in (('profile.json', profile), ('two-cold-admission.json', physical),
                        ('source-input-manifest.json', sources), ('lifecycle-input.json', rows)):
        strict.dump(args.output / name, value)
    state = dict(project=project, strict=strict, q=q, ctx=ctx, custody=custody, cache=cache,
        sources=sources, profile=profile, physical=physical, life_specifications=rows,
        controls=controls, gate=gate, check_result=gate.check_result, compare=gate.compare,
        contract=contract, input_contract=frozen, extra=extra, fixed_reference=fixed_reference)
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
            state['project'].need(torch.backends.mkldnn.enabled is False, 'unchanged strict ATen CELU supplemental backend')
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx['wire'])
            counters = gate.counter()
            controls = state['controls']
            controls.configure(state, counters)
            native = Capture(args.build / 'heptatorch', args.output / 'lifecycle-native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            lifecycle_reference = controls.observe_lifecycle(torch, strict)
            state['project'].need(lifecycle_reference == state['fixed_reference']['lifecycle-reference.json'],
                                  'all86 frozen lifecycle observations unchanged')
            strict.dump(args.output / 'lifecycle-reference.json', lifecycle_reference)
            lifecycle_results = controls.execute_lifecycle(state, native, lifecycle_reference, counters)
            strict.dump(args.output / 'lifecycle.json', lifecycle_results)
            completed = [row['index'] for row in lifecycle_results]
            state['project'].need(completed == list(range(86)), 'entire86 lifecycle sequence completed')
            strict.finish_session(native, ctx, args.output, processes, 'celu-lifecycle', 0, len(lifecycle_results))
            native = None
            resource_results, backward_resource_results = {}, {}
            for label, alpha_word in common.ALPHAS:
                resource_directory = args.output / ('resource-' + label)
                resource_directory.mkdir()
                expected_resource = state['fixed_reference']['resource-references.json'][label]
                state['project'].need(controls.resource_reference(torch, strict, alpha_word) == expected_resource['forward']
                    and state['extra'].backward_resource_reference(torch, strict, alpha_word) == expected_resource['backward'],
                    'both complete frozen resource references unchanged before native pressure')
                native = Capture(args.build / 'heptatorch', args.output / ('resource-' + label + '-native'), owners)
                ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
                resource_results[label] = controls.forward_resource(torch, native, ctx, resource_directory, alpha_word)
                state['project'].need(json.loads((resource_directory / 'resource-reference.json').read_bytes()) == expected_resource['forward'],
                                      'actual forward resource uses full original frozen reference')
                gate.audit(state, native, 'real allocation refusal, recovery and final release')
                strict.finish_session(native, ctx, args.output, processes, 'celu-resource-' + label, 0, 1)
                native = None
                native = Capture(args.build / 'heptatorch', args.output / ('backward-resource-' + label + '-native'), owners)
                ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
                backward_resource_results[label] = state['extra'].backward_resource(state, torch, native, resource_directory, counters, alpha_word)
                state['project'].need(json.loads((resource_directory / 'backward-resource-reference.json').read_bytes()) == expected_resource['backward'],
                                      'actual backward resource uses full original frozen reference')
                strict.finish_session(native, ctx, args.output, processes, 'celu-backward-resource-' + label, 0, 1)
                native = None
            custody = strict.finish_oracle(state, args.output)
            state['project'].need(len(processes) == 5 and sum(len(row['rounds']) for row in lifecycle_results) == 92,
                                 'all86 lifecycle roles and four real resource processes terminated')
            report = dict(schema='heptatorch.celu-lifecycle-resources.strict-qualification.v1',
                status='PASS_STRICT_86_LIFETIMES_AND_FOUR_REAL_RESOURCE_RECOVERIES',
                source_sha256=state['profile']['source_sha256'], native_sha256=state['profile']['native_sha256'],
                functions=state['profile']['functions'], source_contract_sha256=args.expected_source_contract_sha256,
                input_contract_sha256=common.sha((HERE / 'input-contract.json').read_bytes()),
                lifecycle_cases=86, successful_lifecycle_backwards=92, resource_cases=4,
                alpha_words=[word for _,word in common.ALPHAS],
                native_processes=len(processes), numerical_checks=counters,
                native_processes_sha256=common.sha((args.output / 'native-processes.json').read_bytes()),
                source_input_manifest_sha256=common.sha((args.output / 'source-input-manifest.json').read_bytes()),
                raw_F32_words_exact=True, finite_relative_tolerance=0, finite_absolute_tolerance=0,
                NaN_payload_bitwise_identity_claimed=True, NaN_sign_and_quiet_bit_exact=True,
                zero_classification_and_sign_exact=True,
                original_celu_1612_unchanged=True, old_1612_reexecuted=False,
                frozen_reference_directory=state['fixed_reference']['directory'], mkldnn_enabled=False,
                native_contribution_metadata_directly_observed=False,
                actual_first_leaf_and_retained_gradient_metadata_observed=True,
                two_cold_builds_checked=True, frozen_input_matrix_unchanged=True,
                all_inputs_unchanged=True, reference_custody=custody, owner_files=owners.records,
                native_executed=True, Torch_executed=True, whole_Owner_audits_at_all_lifecycle_phases=True,
                actual_forward_allocation_refusal=resource_results,
                actual_backward_allocation_refusal=backward_resource_results,
                independent_physical_readback_completed=False, qualification_of_other_candidates_transferred=False,
                full_pytorch_rewrite_complete=False)
            strict.dump(args.output / 'report.json', report)
            print(json.dumps({key: report[key] for key in
                ('status', 'source_sha256', 'native_sha256', 'lifecycle_cases', 'successful_lifecycle_backwards', 'resource_cases')}, sort_keys=True), flush=True)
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
    for name in ('build', 'second-build', 'output', 'oracle-lock', 'reference-directory'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-first-build-sha256', 'expected-second-build-sha256',
                 'expected-qualifier-sha256', 'expected-source-contract-sha256', 'expected-native-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
