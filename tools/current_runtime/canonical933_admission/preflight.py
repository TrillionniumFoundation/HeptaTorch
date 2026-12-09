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

    def all_observer_inverses():
        config, inventory = runtime.configuration(inputs.bind)
        proofs = json.loads(inputs.bind(HERE / 'derivations.json', config['derivations_sha256']))
        checked = {}
        for relative, expected in inventory['original_files'].items():
            actual = inputs.bind(ROOT / relative)
            if relative in proofs['files']:
                restored, proof = runtime.restore_observer(relative, actual, inputs.bind)
                assert hashlib.sha256(restored).hexdigest() == expected
                checked[relative] = proof
            else:
                assert hashlib.sha256(actual).hexdigest() == expected
        return dict(original_files=len(inventory['original_files']), derived_files=len(checked),
                    complete_inverse_proofs=checked)

    stage('all205-original-observer-identities', all_observer_inverses)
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
    coordinator = load(ROOT / 'tests/qualify_current_runtime.py', 'canonical_current_preflight_coordinator')
    stage('coordinator-actual-build', lambda: coordinator.build_binding(build, inputs))
    stage('coordinator-cat-source', lambda: coordinator.cat_source_binding(build, inputs))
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
        observer = load(ROOT / 'tests/current_runtime_public_f64_logical192.py', 'preflight_public192')
        return observer.frozen_reader(ROOT, inputs)

    def generator():
        observer = load(ROOT / 'tests/current_runtime_generator_binding.py', 'preflight_generator_source')
        return observer.current_source(ROOT, inputs)

    stage('metadata10-source', metadata)
    stage('public192-complete-reader-source', public192)
    stage('generator-current-source', generator)
    stage('all-bound-inputs-unchanged', inputs.recheck)
    result.update(status='FAIL_SOURCE_PREFLIGHT' if result['failures'] else 'PASS_SOURCE_ADMISSION_ONLY',
                  inputs=inputs.records, original_case_count=16365,
                  original_group_count=35, mandatory_f64_cases=1124, mandatory_f64_sessions=1175)
    save(output / 'report.json', result)
    print(json.dumps({key: result[key] for key in ('status', 'failures', 'source_sha256', 'native_sha256')}), flush=True)
    return bool(result['failures'])


if __name__ == '__main__':
    raise SystemExit(main())
