#!/usr/bin/env python3
"""Create a new physical original35 checkout bound to one actual cold933 build."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEMANTIC_API = '3e9b7d43b322669641e1a2d2de3882b270a1985771f236e5873771c8b758cc5d'
SEMANTIC_PREFLIGHT_FILES = {
    'canonical35_semantic_preflight.py': 'd1c0c784a914145a9deeacd880dd97610b008375f5f6fe2332b1d26ad7ae9988',
    'semantic-wire-plan.json': '2a50188a1665bdf20d37cd6d2fd7c7c59e3cd9686c95798eaeae3947ce4a82ed',
}
CONSTRUCTOR_API = '7e8cfccddc5f95b5ed2beba84a4ebf1a8e693dc3c8c517616c92e2f8b15cdd63'
CONSTRUCTOR_DIRECTORY = 'tools/current_runtime/canonical933_constructor_admission'
MATERIALS = ('pytorch-reference-wheel.whl', 'pytorch-reference-installed',
             'pytorch-install.json', 'pytorch-reference-support-install.json')
F64_CONTROL_HELPERS = ('__init__.py', 'cases.py', 'reference.py', 'reader.py', 'native.py',
                       'owner.py', 'owner-derivation.json', 'run.py', 'source-contract.json')

TYPED_CONTROL_HELPERS = ('__init__.py', 'cases.py', 'reference.py', 'reader.py', 'native.py', 'run.py', 'source-contract.json')
TYPED_CONTROL_CONTRACT = '67e6309cc472bdd60228d5c877f6e33a3622d0eecef60c0afec102e2b1b5c95d'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def ordinary(path):
    need(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path,
         'an ordinary physically addressed source input is required: ' + str(path))
    return path.read_bytes()


def copy_file(source, target, expected=None):
    before = ordinary(source)
    need(expected is None or sha(before) == expected, 'explicit unchanged transfer input: ' + str(source))
    need(not target.exists(), 'a transfer must not overwrite a prior artifact: ' + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    after = ordinary(target)
    need(before == after == ordinary(source)
         and stat.S_IMODE(source.stat().st_mode) == stat.S_IMODE(target.stat().st_mode),
         'complete independent bytes and real mode preserved during transfer')
    return dict(bytes=len(after), sha256=sha(after), mode=stat.S_IMODE(target.stat().st_mode))


def copy_reference_materials(source, target):
    """Copy actual existing evidence, without rewriting installation records."""
    rows = {}
    for name in MATERIALS:
        origin = source / name
        need(origin.exists() and not origin.is_symlink(), 'required actual reference material: ' + name)
        if origin.is_file():
            rows[name] = copy_file(origin, target / name)
            continue
        for directory, dirs, files in os.walk(origin, followlinks=False):
            directory = Path(directory)
            need(all(not (directory / child).is_symlink() for child in dirs),
                 'reference material directories must be ordinary')
            relative_dir = directory.relative_to(source)
            (target / relative_dir).mkdir(parents=True, exist_ok=True)
            for child in sorted(files):
                relative = relative_dir / child
                rows[relative.as_posix()] = copy_file(source / relative, target / relative)
    need(sum(name.startswith('pytorch-reference-installed/') for name in rows) == 12567,
         'the complete actually qualified installed Torch tree is required')
    return rows


def prepare(args):
    source = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(not sys.flags.optimize and not output.exists() and output.resolve() == output,
         'unoptimized execution and a new physical preparation directory')
    need(not output.is_relative_to(source), 'isolated output is outside the development checkout')
    output.mkdir(parents=True)
    prepare_module = module(HERE / 'prepare.py', 'canonical_current_complete_preparation')
    original, candidate = output / 'original', output / 'candidate'
    prepare_module.create_original_checkout(source, original)
    shutil.copytree(original, candidate, symlinks=False)
    old, inventory = prepare_module.originals(original)
    prepare_module.originals(candidate)

    helpers = {}
    for path in sorted(HERE.iterdir()):
        if path.suffix not in ('.py', '.json'):
            continue
        relative = path.relative_to(ROOT)
        row = copy_file(path, candidate / relative)
        helpers[relative.as_posix()] = row['sha256']
    need('tools/current_runtime/canonical933_admission/command_routes.py' in helpers,
         'actual entry and command-route admission is required before preparation')
    semantic_source = source / 'tools/current_runtime/canonical927_integration'
    semantic_raw = ordinary(semantic_source / 'semantic-api.json')
    need(sha(semantic_raw) == SEMANTIC_API, 'the frozen composed semantic source API')
    semantic_manifest = json.loads(semantic_raw)
    semantic_rows = [*semantic_manifest['source_files'],
                     dict(name='semantic-api.json', sha256=SEMANTIC_API, bytes=len(semantic_raw))]
    for row in semantic_rows:
        relative = Path('tools/current_runtime/canonical927_integration') / row['name']
        pin = copy_file(source / relative, candidate / relative, row['sha256'])
        need(pin['bytes'] == row['bytes'], 'complete frozen semantic helper size')
        helpers[relative.as_posix()] = pin['sha256']

    for name, expected in SEMANTIC_PREFLIGHT_FILES.items():
        relative = Path('tools/current_runtime/canonical927_integration') / name
        pin = copy_file(source / relative, candidate / relative, expected)
        helpers[relative.as_posix()] = pin['sha256']

    f64_source = source / 'tests/f64_half_controls'
    need({path.name for path in f64_source.iterdir() if path.suffix in ('.py', '.json')}
         == set(F64_CONTROL_HELPERS), 'the complete independently reviewed F64 Half control helper set')
    for name in F64_CONTROL_HELPERS:
        relative = Path('tests/f64_half_controls') / name
        pin = copy_file(source / relative, candidate / relative)
        helpers[relative.as_posix()] = pin['sha256']


    typed_source = source / 'tests/typed_relu_controls'
    need({path.name for path in typed_source.iterdir() if path.suffix in ('.py', '.json')}
         == set(TYPED_CONTROL_HELPERS), 'the complete independent typed-unary control helper set')
    typed_contract_raw = ordinary(typed_source / 'source-contract.json')
    need(sha(typed_contract_raw) == TYPED_CONTROL_CONTRACT, 'the frozen ten-successor control contract')
    typed_contract = json.loads(typed_contract_raw)
    need(set(typed_contract['runtime_inputs']) == set(TYPED_CONTROL_HELPERS) - {'source-contract.json'},
         'every executable companion source is independently pinned')
    for name in TYPED_CONTROL_HELPERS:
        relative = Path('tests/typed_relu_controls') / name
        expected = TYPED_CONTROL_CONTRACT if name == 'source-contract.json' else typed_contract['runtime_inputs'][name]['sha256']
        pin = copy_file(source / relative, candidate / relative, expected)
        if name != 'source-contract.json':
            need(pin['bytes'] == typed_contract['runtime_inputs'][name]['bytes'], 'complete typed helper size')
        helpers[relative.as_posix()] = pin['sha256']

    constructor_source = source / CONSTRUCTOR_DIRECTORY
    constructor_api_raw = ordinary(constructor_source / 'api.json')
    need(sha(constructor_api_raw) == CONSTRUCTOR_API, 'the frozen explicit933 constructor API')
    constructor_api = json.loads(constructor_api_raw)
    need(constructor_api['schema'] == 'heptatorch.canonical933-constructor-adapter-api.v1'
         and constructor_api['one_unique_site'] is True
         and constructor_api['affected_functions'] == ['configure']
         and set(constructor_api['files']) == {'project.py', 'source-contract.json', 'source_controls.py', 'README.md'},
         'the complete source-only constructor helper inventory')
    constructor_rows = dict(constructor_api['files'])
    constructor_rows['api.json'] = dict(bytes=len(constructor_api_raw), sha256=CONSTRUCTOR_API)
    for name, row in sorted(constructor_rows.items()):
        relative = Path(CONSTRUCTOR_DIRECTORY) / name
        pin = copy_file(source / relative, candidate / relative, row['sha256'])
        need(pin['bytes'] == row['bytes'], 'complete frozen constructor admission source size')
        helpers[relative.as_posix()] = pin['sha256']

    build = args.build_directory.resolve(strict=True)
    profile = prepare_module.profile_from_build(build, args.expected_build_sha256)
    need(profile['functions'] == 933, 'the complete composed933 native source')
    component = module(source / 'tools/current_runtime/parameterized_leaky_relu_integration/project.py',
                       'canonical_current_independent_native_components')
    component_inputs = component.input_inventory()
    parent_path = args.parent_source.resolve(strict=True)
    parent = ordinary(parent_path)
    component_inputs[str(parent_path)] = sha(parent)
    for spelling, expected in component_inputs.items():
        need(sha(ordinary(Path(spelling))) == expected, 'unchanged complete native component input')
    # The actual resource-domain proof reads this complete reviewed HIA body
    # from the isolated checkout, separately from its bound external projector.
    for relative in ('tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta',):
        origin = source / relative
        need(str(origin) in component_inputs, 'the copied HIA helper belongs to the complete component inventory')
        pin = copy_file(origin, candidate / relative, component_inputs[str(origin)])
        helpers[relative] = pin['sha256']
    actual = ordinary(build / 'runtime.hepta')
    component_admission = component.verify(parent, actual)
    need(component.project(parent) == actual, 'all reviewed native repairs compose to the actual cold source')
    transition = module(HERE / 'transition.py', 'canonical_current_complete_program_transition')
    contract, delta, source_inverse = transition.create(
        ordinary(original / 'tools/current_runtime/source/runtime.hepta'), actual, profile, component_admission)

    constructors = module(candidate / CONSTRUCTOR_DIRECTORY / 'project.py',
                          'canonical_current_explicit_constructor_source_admission')
    old = prepare_module.constructor_originals(old, original, constructors)
    derived, proofs, profile = prepare_module.plan(old, inventory, profile, structural=True)
    semantic = module(candidate / 'tools/current_runtime/canonical927_integration/semantic_adapter.py',
                      'canonical_current_frozen_semantic_controls')
    derived, proofs = prepare_module.semantic_plan(derived, proofs, semantic, semantic_manifest)
    f64_controls = module(HERE / 'recipes_f64_controls.py', 'canonical_current_explicit_f64_controls')
    derived, proofs = prepare_module.f64_control_plan(derived, proofs, f64_controls)
    typed_controls = module(HERE / 'recipes_typed_controls.py', 'canonical_current_explicit_typed_controls')
    derived, proofs = prepare_module.typed_control_plan(derived, proofs, typed_controls)
    derived, proofs = prepare_module.constructor_plan(derived, proofs, constructors)
    prepare_module.verify_derivations(old, derived, proofs)
    for relative, raw in derived.items():
        if raw != old[relative]:
            target = candidate / relative
            need(ordinary(target) == old[relative], 'only verified original source may be derived')
            target.write_bytes(raw)
    policy = module(candidate / 'tools/current_runtime/canonical927_integration/native_policy.py',
                    'canonical_current_actual_semantic_policy')
    native_policy = policy.verify_policy(actual)

    actual_here = candidate / HERE.relative_to(ROOT)
    generated = {'actual-profile.json': encoded(profile), 'derivations.json': encoded(proofs),
                 'source-transition.json': encoded(contract), 'delta.hepta': delta,
                 'source-inverse.json': encoded(source_inverse),
                 'semantic-native-policy.json': encoded(native_policy)}
    for name, raw in generated.items():
        need(not (actual_here / name).exists(), 'new complete generated admission artifact')
        (actual_here / name).write_bytes(raw)
    config = dict(schema='heptatorch.canonical-current-isolated-admission.v1',
        original_repository=str(original), original_commit=prepare_module.ORIGINAL_COMMIT,
        actual_profile_sha256=sha(generated['actual-profile.json']),
        derivations_sha256=sha(generated['derivations.json']),
        source_transition_sha256=sha(generated['source-transition.json']), delta_sha256=sha(delta),
        runtime_implementation_sha256=sha(ordinary(actual_here / 'runtime.py')),
        transition_implementation_sha256=sha(ordinary(actual_here / 'transition.py')),
        derived_qualification_sha256=profile['derived_qualification_sha256'],
        helper_inputs=helpers, component_admission_inputs=component_inputs,
        additional_original_inputs=proofs['additional_original_inputs'],
        native_execution_performed_by_preparation=False, whole_pytorch_rewrite_complete=False)
    (actual_here / 'run-config.json').write_bytes(encoded(config))
    materials = copy_reference_materials(args.reference_materials.resolve(strict=True), candidate / 'build')
    (output / 'reference-material-transfer.json').write_bytes(encoded(materials))
    for spelling, expected in component_inputs.items():
        need(sha(ordinary(Path(spelling))) == expected, 'a native component changed during isolated preparation')
    for relative, expected in helpers.items():
        need(sha(ordinary(candidate / relative)) == expected, 'a copied admission helper changed')
    prepare_module.originals(original)
    prepare_module.verify_derivations(old, {p: ordinary(candidate / p) for p in old}, proofs)
    result = dict(schema='heptatorch.canonical-current-isolated-preparation.v1',
        status='PREPARED_EXACT_SOURCES_NATIVE_NOT_RUN', original_repository=str(original),
        candidate_repository=str(candidate), build_directory=str(build),
        source_sha256=profile['source_sha256'], native_sha256=profile['native_sha256'],
        original_files=205, additional_original_files=len(proofs['additional_original_inputs']),
        total_original_files_verified=proofs['total_original_files_verified'],
        derived_files=len(proofs['files']), original_groups=35,
        original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        semantic_files=18, semantic_sites=50, strict_semantic_reference_rows_required=16,
        f64_control_files=2, f64_control_sites=proofs['f64_control_replacements'],
        typed_control_files=proofs['typed_control_files'], typed_control_sites=proofs['typed_control_replacements'],
        strict_typed_unary_reference_rows_required=10, original_typed_protocol_control_positions=90,
        constructor_admission_files=proofs['constructor_admission_files'],
        constructor_admission_sites=proofs['constructor_admission_replacements'],
        original_constructor_physical_domain_still_required=True,
        strict_f64_Half_reference_rows_required=2, original_f64_protocol_control_positions=19,
        complete_original_source_inverses_verified=True, actual_native_component_chain_verified=True,
        reference_materials_copied_without_modifying_records=True, reference_installed_files=12567,
        actual_source_route_preflight_performed=False, native_execution_performed=False,
        numerical_qualification_transferred=False, full_project_status='HOLD',
        full_pytorch_rewrite_complete=False,
        run_config_sha256=sha(encoded(config)),
        reference_material_transfer_sha256=sha(encoded(materials)))
    (output / 'preparation.json').write_bytes(encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=ROOT)
    parser.add_argument('--build-directory', type=Path, required=True)
    parser.add_argument('--expected-build-sha256', required=True)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--reference-materials', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    result = prepare(parser.parse_args())
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
