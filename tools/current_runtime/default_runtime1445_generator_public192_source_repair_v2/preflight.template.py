#!/usr/bin/env python3
"""Execute original source-admission predicates on the actual isolated checkout."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not sys.flags.optimize and sys.flags.isolated
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(ROOT / 'tests'))
    runtime = load(HERE / 'runtime.py', 'canonical_current_preflight_admission')
    original_inputs = load(ROOT / 'tests/numeric_predicates/run.py', 'canonical_current_preflight_inputs')
    inputs = original_inputs.Inputs()
    inputs.bind(Path(__file__).resolve())
    profile = runtime.profile(inputs.bind)
    build, digest = Path(profile['build_directory']), profile['build_sha256']
    result = dict(schema='heptatorch.canonical-current-actual-source-preflight.v1',
        status='RUNNING', repository=str(ROOT), source_sha256=profile['source_sha256'],
        native_sha256=profile['native_sha256'], stages=[], failures=[],
        numerical_execution_performed=False, native_executable_executed=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / 'report.json', result)

    def stage(name, action):
        started = time.monotonic()
        row = dict(name=name, status='FAIL')
        try:
            value = action()
            row.update(status='PASS_SOURCE_ADMISSION_ONLY', result_type=type(value).__name__)
            try:
                raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
            except (TypeError, ValueError):
                row['return_value_serialized'] = False
            else:
                (output / (name + '.json')).write_bytes(raw)
                row.update(return_value_serialized=True, result_bytes=len(raw),
                           result_sha256=hashlib.sha256(raw).hexdigest())
        except BaseException:
            row['traceback'] = traceback.format_exc()
            result['failures'].append(name)
        row['seconds'] = time.monotonic() - started
        result['stages'].append(row)
        save(output / 'report.json', result)
        print(json.dumps({key: row[key] for key in ('name', 'status', 'seconds')}), flush=True)

    stage('actual-build-and-complete-source-inverse', lambda: runtime.bind_actual_build(build, inputs)[2])

    def actual_parameter_policy():
        path = ROOT / 'tools/current_runtime/successor_admission/source_policy.py'
        inputs.bind(path)
        policy = load(path, 'canonical972_actual_parameter_admission_policy')
        return policy.verify_policy(inputs.bind(build / 'runtime.hepta', profile['source_sha256']), ROOT, inputs.bind)

    stage('actual-successor-original125-127-parameter-policy', actual_parameter_policy)

    def all_observer_inverses():
        config, inventory = runtime.configuration(inputs.bind)
        proofs = json.loads(inputs.bind(HERE / 'derivations.json', config['derivations_sha256']))
        checked = {}
        registered = runtime.original_source_pins(config, inventory)
        assert len(inventory['original_files']) == 205 and len(registered) == 206
        for relative, expected in registered.items():
            actual = inputs.bind(ROOT / relative)
            if relative in proofs['files']:
                restored, proof = runtime.restore_observer(relative, actual, inputs.bind)
                assert hashlib.sha256(restored).hexdigest() == expected
                checked[relative] = proof
            else:
                assert hashlib.sha256(actual).hexdigest() == expected
        return dict(original_files=len(inventory['original_files']), additional_original_files=1,
                    total_original_files_verified=len(registered), derived_files=len(checked),
                    complete_inverse_proofs=checked)

    stage('all205-plus-constructor-original-observer-identities', all_observer_inverses)

    def original35_constructor():
        here = ROOT / 'tests/current_runtime_original35'
        saved_path = list(sys.path)
        try:
            sys.path.insert(0, str(here))
            binding = load(here / 'binding.py', 'binding')
            transition = load(here / 'constructor_transition.py', 'constructor_transition')
            observer = load(here / 'observer.py', 'canonical_preflight_actual_original35_observer')
            actual_build, actual_bodies = binding.bind_build(build, digest, inputs)
            owner, adaptation = observer.configure(actual_build, actual_bodies, build, inputs)
            proof = adaptation['owner800_constructor_transition']
            assert proof['actual_source_sha256'] == profile['source_sha256']
            assert proof['actual_native_sha256'] == profile['native_sha256']
            assert proof['actual_build_sha256'] == digest and proof['actual_functions'] == 1445
            assert proof['actual_units'] == 28 and proof['selected_whole_bodies'] == 27
            assert proof['source_admission_only'] is True
            assert proof['native_execution_performed'] is False
            assert proof['numerical_qualification_transferred'] is False
            assert proof['physical_observation_still_required'] == dict(
                journals=35, frames=6344, linear_commands=48, layernorm_commands=0,
                batchnorm_eval_commands=0, normalization_allocation_qualified=False)
            assert adaptation['reference_or_numeric_assertions_changed'] is False
            assert adaptation['general_snapshot_and_transition_predicates_unchanged'] is True
            assert adaptation['full_84_word_snapshots'] is True
            actual_observer = inputs.bind(here / 'observer.py')
            original_observer, original_inverse = runtime.restore_observer(
                'tests/current_runtime_original35/observer.py', actual_observer, inputs.bind)
            assert hashlib.sha256(original_observer).hexdigest() == 'b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509'
            return dict(actual_observer_configure_executed=True, adaptation=adaptation,
                        complete_original_observer_inverse=original_inverse,
                        numerical_execution_performed=False, native_executable_executed=False)
        finally:
            sys.path[:] = saved_path

    stage('actual-original35-constructor-observer-configure', original35_constructor)
    for group in ('asstrided16', 'resource7'):
        stage('actual-command-route-' + group,
              lambda group=group: runtime.original_command_route(inputs.bind, group))
    stage('actual-resource-domain', lambda: runtime.resource_original_domain(inputs.bind))

    def fe_owner_paths():
        contract = json.loads(inputs.bind(ROOT / 'tools/current_runtime/half_addsub_fe_owner_contract.json'))
        tombstone = json.loads(inputs.bind(ROOT / 'tools/current_runtime/half_addsub_fe_tombstone_contract.json'))
        names = [*contract['function_identities'], *tombstone['functions'], 'half_mul_cast',
                 *[name for group in contract['pure_subtrees_without_descriptor_constructors'].values()
                   for name in group]]
        return runtime.actual_fe_owner_paths(names, inputs.bind)

    stage('actual-FE-owner-paths-and-linked-rounding-unit', fe_owner_paths)

    def terminal_donor():
        path = ROOT / 'tools/current_runtime/canonical927_integration/semantic_half47_terminal.py'
        inputs.bind(path)
        terminal = load(path, 'canonical_current_preflight_terminal_donor')
        return terminal.verify(ROOT, inputs)

    stage('semantic-terminal-complete-original-donor', terminal_donor)

    def typed_unary_controls():
        implementation = load(HERE / 'recipes_typed_controls.py', 'canonical_preflight_typed_control_projection')
        relative = 'tests/typed_relu/run.py'
        actual = inputs.bind(ROOT / relative)
        sqrt_recipe_path = ROOT / 'tools/current_runtime/canonical972_admission/recipes_f64_sqrt_controls.py'
        inputs.bind(sqrt_recipe_path)
        sqrt_recipe = load(sqrt_recipe_path, 'canonical972_preflight_sqrt_successors_before_typed')
        typed_actual, sqrt_inverse = sqrt_recipe.restore(relative, actual)
        assert sqrt_recipe.apply(relative, typed_actual)[0] == actual and sqrt_inverse['whole_file_inverse_exact']
        predecessor, proof = implementation.restore(relative, typed_actual)
        derived, again = implementation.apply(relative, predecessor)
        assert derived == typed_actual and proof == again and proof['whole_file_inverse_exact']
        assert proof['original_numeric_cases'] == 776 and proof['original_protocol_control_positions'] == 90
        assert proof['explicit_successors'] == 10 and len(proof['unique_replacement_sites']) == 6
        original, whole_inverse = runtime.restore_observer(relative, actual, inputs.bind)
        contract_raw, contract = implementation.contract()
        for name, pin in contract['runtime_inputs'].items():
            raw = inputs.bind(ROOT / 'tests/typed_relu_controls' / name, pin['sha256'])
            assert len(raw) == pin['bytes']
        return dict(actual_observer_sha256=hashlib.sha256(actual).hexdigest(),
                    predecessor_sha256=hashlib.sha256(predecessor).hexdigest(),
                    complete_original_observer_inverse=whole_inverse,
                    explicit_successor_source_proof=proof,
                    native_execution_performed=False, strict_reference_still_required=True)

    stage('typed-unary-ten-explicit-control-source-successors', typed_unary_controls)

    def strict_f64_sqrt_source_controls():
        path = ROOT / 'tools/current_runtime/canonical972_admission/recipes_f64_sqrt_controls.py'
        inputs.bind(path)
        recipe = load(path, 'canonical972_preflight_two_sqrt_control_sources')
        proofs = {}
        for relative in recipe.TARGETS:
            actual = inputs.bind(ROOT / relative)
            previous, proof = recipe.restore(relative, actual)
            assert recipe.apply(relative, previous)[0] == actual and proof['whole_file_inverse_exact']
            assert len(proof['unique_replacement_sites']) == 7
            original, whole_inverse = runtime.restore_observer(relative, actual, inputs.bind)
            proofs[relative] = dict(successor_source_proof=proof, whole_original_inverse=whole_inverse)
        inputs.bind(ROOT / 'tests/public_f64_sqrt_controls/source-contract.json', recipe.CONTRACT)
        for name in recipe.COMPANION_FILES:
            inputs.bind(ROOT / 'tests/public_f64_sqrt_controls' / name)
        return dict(source_proofs=proofs, original_numeric_cases=dict(wide_neg=405, typed_relu=776),
                    original_control_positions=dict(wide_neg=46, typed_relu=90), strict_reference_rows_required=2,
                    native_execution_performed=False, strict_reference_still_required=True)

    stage('two-original-F64-sqrt-control-source-successors', strict_f64_sqrt_source_controls)
    coordinator = load(ROOT / 'tests/qualify_current_runtime.py', 'canonical_current_preflight_coordinator')
    stage('coordinator-actual-build', lambda: coordinator.build_binding(build, inputs))
    stage('coordinator-cat-source', lambda: coordinator.cat_source_binding(build, inputs))

    def outer_resource_paths():
        helper_path = ROOT / 'tools/current_runtime/fusion_resource_transition.py'
        inputs.bind(helper_path, coordinator.FUSION_RESOURCE_SHA)
        helper = load(helper_path, 'canonical_preflight_outer_resource_paths')
        canonical, inverse = runtime.canonical_source(inputs.bind)
        historical_paths = helper.prove(canonical, inputs.bind)
        actual_paths = runtime.resource_original_domain(inputs.bind)
        assert actual_paths['canonical800_source_paths'] == historical_paths
        assert inverse['source_sha256'] == profile['source_sha256']
        return dict(actual_paths=actual_paths, actual_current_source_inverse=inverse,
                    historical_source_proof_subject='recovered canonical800 source only',
                    original_seven_resource_cases_not_reexecuted=True)

    def public192_launch_pins():
        wrapper = coordinator.public_f64_logical192
        historical = runtime.historical_bind(inputs.bind)
        rows = {}
        for filename, expected in {**wrapper.READER_FILES, **wrapper.WRAPPER_FILES}.items():
            path = ROOT / 'tests/public_f64_logical' / filename
            actual = inputs.bind(path)
            original = historical(path, expected)
            rows[filename] = dict(actual_sha256=hashlib.sha256(actual).hexdigest(),
                                  historical_sha256=hashlib.sha256(original).hexdigest())
        return dict(complete_source_pins=rows, numeric_execution_performed=False)

    stage('coordinator-resource7-actual-and-historical-source-paths', outer_resource_paths)
    stage('coordinator-public192-complete-launch-source-pins', public192_launch_pins)
    for name in ('public_f64_arithmetic_observer_binding', 'same_f64_arithmetic_observer_binding',
                 'half_mul_observer_binding', 'typed_relu_observer_binding', 'half_addsub_observer_binding'):
        stage('coordinator-' + name, lambda name=name: getattr(coordinator, name)(inputs))
    for group in ('numeric_predicates', 'signbit', 'typed_index_select', 'indexed_f32',
                  'forward_nograd', 'join_forward', 'f64_view'):
        def predicate(group=group):
            observer = load(ROOT / 'tests' / group / 'run.py', 'preflight_profile_' + group)
            return observer.profile(ROOT, build, digest, inputs)
        stage('profile-' + group, predicate)
    built = json.loads(inputs.bind(build / 'build.json', digest))
    for group in ('public_f64_arithmetic', 'same_f64_arithmetic'):
        def inverse(group=group):
            observer = load(ROOT / 'tests' / group / 'run.py', 'preflight_inverse_' + group)
            return observer.source_inverse(built, inputs)
        stage('arithmetic-source-' + group, inverse)

    def metadata():
        observer = load(ROOT / 'tests/current_runtime_metadata10/common.py', 'preflight_metadata10')
        return observer.admit(ROOT, build, digest, inputs)

    def public192():
        observer_path = ROOT / 'tests/current_runtime_public_f64_logical192.py'
        observer_raw = inputs.bind(observer_path, '44f6c1ccfc159110c7b298e0654b70a2959191ee0717c541ecca7bd33aaca161')
        observer = load(observer_path, 'preflight_public192')
        names = ('cases', 'common', 'native', 'derive736', 'run736', '_current_public_f64_qualification')
        absent = object()
        old_modules = {name: sys.modules.get(name, absent) for name in names}
        old_path, old_bytecode = sys.path[:], sys.dont_write_bytecode
        with observer.frozen_reader(ROOT, inputs) as reader:
            reader_path = ROOT / 'tests/public_f64_logical/qualify736.py'
            if (reader is not sys.modules.get(names[-1])
                    or Path(reader.__file__).resolve(strict=True) != reader_path.resolve(strict=True)):
                raise ValueError('the complete original public192 context did not yield its physical reader')
            reader_raw = inputs.bind(reader_path)
            proof = dict(original_context_body_entered=True, original_source_derivation_executed=True,
                reader_module=reader.__name__, reader_sha256=hashlib.sha256(reader_raw).hexdigest(),
                observer_sha256=hashlib.sha256(observer_raw).hexdigest(), native_executed=False,
                numerical_execution_performed=False, Torch_executed=False)
        if (sys.path != old_path or sys.dont_write_bytecode != old_bytecode
                or any(sys.modules.get(name, absent) is not value for name, value in old_modules.items())):
            raise ValueError('the unchanged public192 finally did not restore all original module/path/bytecode state')
        proof['original_context_finally_restored'] = True
        return proof

    def generator():
        observer = load(ROOT / 'tests/current_runtime_generator_binding.py', 'preflight_generator_source')
        return observer.current_source(ROOT, inputs)

    stage('metadata10-source', metadata)
    stage('public192-complete-reader-source', public192)
    stage('generator-current-source', generator)
    def all_bound_inputs_unchanged():
        changes = inputs.recheck()
        assert changes is None, changes
        return dict(all_inputs_unchanged=True, bound_input_count=len(inputs.records))

    stage('all-bound-inputs-unchanged', all_bound_inputs_unchanged)
    result.update(status='FAIL_SOURCE_PREFLIGHT' if result['failures'] else 'PASS_SOURCE_ADMISSION_ONLY',
                  inputs=inputs.records, original_case_count=16365,
                  original_group_count=35, mandatory_f64_cases=1124, mandatory_f64_sessions=1175)
    save(output / 'report.json', result)
    print(json.dumps({key: result[key] for key in ('status', 'failures', 'source_sha256', 'native_sha256')}), flush=True)
    return bool(result['failures'])


if __name__ == '__main__':
    raise SystemExit(main())
