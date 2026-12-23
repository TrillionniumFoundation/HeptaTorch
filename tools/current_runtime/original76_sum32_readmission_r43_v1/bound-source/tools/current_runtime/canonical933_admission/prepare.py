#!/usr/bin/env python3
"""Prepare isolated exact source derivations for original35; no numerical credit."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL_COMMIT = 'd7130c5ac6125795066b4fd254a46753043026fa'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def originals(repository):
    inventory_raw = (HERE / 'original-inputs.json').read_bytes()
    need(sha(inventory_raw) == 'a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78',
         'the complete original205 source inventory is fixed')
    inventory = json.loads(inventory_raw)
    need(len(inventory['original_files']) == 205 and inventory['original_group_count'] == 35
         and inventory['original_case_count'] == 16365, 'all original input and case denominators')
    result = {}
    for relative, digest in inventory['original_files'].items():
        path = repository / relative
        need(path.is_file() and not path.is_symlink(), 'regular complete original source: ' + relative)
        raw = path.read_bytes()
        need(sha(raw) == digest, 'the frozen original source differs: ' + relative)
        result[relative] = raw
    return result, inventory


def plan(original, inventory, actual_profile, structural=True):
    rewrite = module(HERE / 'rewrite.py', 'current_explicit_observer_rewrites')
    core = module(HERE / 'recipes_core.py', 'current_core_admission_recipes')
    profile = dict(actual_profile)
    derived = dict(original)
    records = {}

    def record(relative, before, after, proof):
        derived[relative] = after
        if before != after:
            entry = records.setdefault(relative, dict(original_sha256=sha(original[relative]), stages=[]))
            entry['stages'].append(proof)
            entry['derived_sha256'] = sha(after)

    def apply(relative, row):
        before = derived[relative]
        after, proof = rewrite.derive(before, row['replacements'], row['changed_definitions'])
        record(relative, before, after, proof)
        if row.get('injection', True):
            before = after
            after, proof = rewrite.derive(before, [rewrite.injection(before, relative)], [])
            record(relative, before, after, proof)

    qualification = 'tools/current_runtime/qualification.py'
    apply(qualification, core.qualification(original[qualification], profile))
    profile['derived_qualification_sha256'] = sha(derived[qualification])
    recipe_modules = [core, module(HERE / 'recipes_numeric.py', 'current_numeric_admission_recipes'),
                      module(HERE / 'recipes_dependencies.py', 'current_helper_dependency_recipes')]
    if structural:
        recipe_modules.append(module(HERE / 'recipes_structural.py', 'current_structural_admission_recipes'))
    touched = {qualification}
    for implementation in recipe_modules:
        for relative, row in implementation.recipes(original, profile).items():
            need(relative not in touched, 'metadata recipe ownership overlaps: ' + relative)
            touched.add(relative)
            apply(relative, row)
    for relative, raw in list(derived.items()):
        if not relative.startswith('tests/') or not relative.endswith('.py'):
            continue
        after, proof = rewrite.module_identity_derivation(raw, profile['source_sha256'], profile['native_sha256'],
            inventory['canonical_source_sha256'], inventory['canonical_native_sha256'])
        if raw != after:
            derived[relative] = after
            entry = records.setdefault(relative, dict(original_sha256=sha(original[relative]), stages=[]))
            entry['stages'].append(proof)
            entry['derived_sha256'] = sha(after)
    return derived, dict(schema='heptatorch.canonical-current-observer-derivations.v1', files=records,
                        original_files=205, original_groups=35, original_cases=16365,
                        additional_f64_cases=1124, additional_f64_sessions=1175,
                        numerical_qualification_transferred=False,
                        native_execution_performed=False), profile


def create_original_checkout(repository, destination):
    need(not destination.exists(), 'original checkout must be new')
    destination.mkdir(parents=True)
    with tempfile.TemporaryFile() as archive:
        subprocess.run(['git', 'archive', '--format=tar', ORIGINAL_COMMIT],
                       cwd=repository, stdout=archive, check=True)
        archive.seek(0)
        with tarfile.open(fileobj=archive, mode='r|') as source:
            for member in source:
                path = PurePosixPath(member.name)
                need(path.parts and not path.is_absolute() and '..' not in path.parts
                     and (member.isfile() or member.isdir()), 'ordinary canonical git archive member')
                source.extract(member, destination, filter='data')
    originals(destination)


def semantic_plan(derived, records, implementation, manifest):
    """Compose the separately frozen semantic controls after metadata only."""
    need(manifest['schema'] == 'heptatorch.canonical933.semantic-api.v1'
         and manifest['old_files'] == 18 and manifest['replacement_sites'] == 50,
         'the complete independently reviewed semantic source contract')
    files, replacements = 0, 0
    proofs = {}
    for relative, before in list(derived.items()):
        after, proof = implementation.apply(relative, before)
        restored, inverse = implementation.restore(relative, after)
        need(restored == before and inverse == proof and proof['whole_file_inverse_exact'],
             'complete composed semantic forward and inverse: ' + relative)
        if not proof['applied']:
            need(after == before, 'an unlisted semantic file changed')
            continue
        entry = records['files'].setdefault(relative,
            dict(original_sha256=sha(before), stages=[]))
        current = before
        for label, start, finish in (
            ('refusal_successor', proof['input_sha256'], proof['refusal_intermediate_sha256']),
            ('numerical_successor', proof['refusal_intermediate_sha256'], proof['derived_sha256']),
        ):
            stage = proof[label]
            need(sha(current) == start, 'complete semantic stage input')
            edits = []
            for index, site in enumerate(stage['unique_replacement_sites']):
                old, new = site['before'].encode(), site['after'].encode()
                need(site['expected_count'] == 1 and current.count(old) == 1
                     and new not in current, 'one independently declared semantic anchor')
                current = current.replace(old, new, 1)
                edits.append(dict(label=label + ':' + site['function'] + ':' + str(index),
                    before=site['before'], after=site['after'], count=1,
                    semantic_function=site['function'], reason=site['reason']))
            need(sha(current) == finish, 'complete semantic stage output')
            if edits:
                entry['stages'].append(dict(
                    schema='heptatorch.canonical-current-explicit-semantic-stage.v1',
                    original_sha256=start, derived_sha256=finish, replacements=edits,
                    whole_file_inverse_exact=True, original_semantic_proof=stage,
                    native_execution_performed=False))
                replacements += len(edits)
        need(current == after, 'both complete semantic stages equal the independent adapter')
        compile(after, relative, 'exec', dont_inherit=True, optimize=0)
        derived[relative] = after
        entry['derived_sha256'] = sha(after)
        proofs[relative] = proof
        files += 1
    need(files == 18 and replacements == 50, 'all eighteen files and fifty explicit semantic sites')
    records['semantic_files'] = files
    records['semantic_replacements'] = replacements
    records['semantic_source_proofs'] = proofs
    return derived, records


def f64_control_plan(derived, records, implementation):
    """Retain all nineteen packet positions with two explicit Half view successors."""
    targets = ('tests/f64_view/native.py', 'tests/f64_view/run.py')
    proofs, sites = {}, 0
    for relative in targets:
        before = derived[relative]
        after, proof = implementation.apply(relative, before)
        restored, inverse = implementation.restore(relative, after)
        need(restored == before and inverse == proof and proof['whole_file_inverse_exact']
             and proof['applied'] and proof['input_sha256'] == sha(before)
             and proof['derived_sha256'] == sha(after),
             'complete explicit F64 packet-control successor and inverse: ' + relative)
        current, edits = before, []
        for index, site in enumerate(proof['unique_replacement_sites']):
            old, new = site['before'].encode(), site['after'].encode()
            need(site['expected_count'] == 1 and current.count(old) == 1 and new not in current,
                 'one independently declared F64 control anchor')
            current = current.replace(old, new, 1)
            edits.append(dict(label='f64-half-control-successor:' + str(index),
                              before=site['before'], after=site['after'], count=1))
        need(edits and current == after, 'all explicit F64 control sites reproduce the full derived file')
        compile(after, relative, 'exec', dont_inherit=True, optimize=0)
        entry = records['files'].setdefault(relative,
            dict(original_sha256=sha(before), stages=[]))
        entry['stages'].append(dict(schema='heptatorch.canonical-current-f64-control-stage.v1',
            original_sha256=sha(before), derived_sha256=sha(after), replacements=edits,
            whole_file_inverse_exact=True, original_successor_proof=proof,
            native_execution_performed=False))
        entry['derived_sha256'] = sha(after)
        derived[relative], proofs[relative] = after, proof
        sites += len(edits)
    records.update(f64_control_files=2, f64_control_replacements=sites,
                   f64_control_source_proofs=proofs, strict_f64_Half_reference_rows_required=2,
                   original_f64_protocol_control_positions=19)
    return derived, records





def typed_control_plan(derived, records, implementation):
    """Retain original776 and all90 protocol positions with ten named successes."""
    relative = 'tests/typed_relu/run.py'
    before = derived[relative]
    after, proof = implementation.apply(relative, before)
    restored, inverse = implementation.restore(relative, after)
    need(restored == before and inverse == proof and proof['whole_file_inverse_exact']
         and proof['applied'] and proof['input_sha256'] == sha(before)
         and proof['derived_sha256'] == sha(after),
         'complete typed unary control observer and exact inverse')
    current, edits = before, []
    for index, site in enumerate(proof['unique_replacement_sites']):
        old, new = site['before'].encode(), site['after'].encode()
        need(site['expected_count'] == 1 and current.count(old) == 1 and new not in current,
             'one independently declared typed control anchor')
        current = current.replace(old, new, 1)
        edits.append(dict(label='typed-unary-control-successor:' + str(index),
                          before=site['before'], after=site['after'], count=1))
    need(len(edits) == 6 and current == after, 'all six exact typed observer derivation sites')
    compile(after, relative, 'exec', dont_inherit=True, optimize=0)
    entry = records['files'].setdefault(relative, dict(original_sha256=sha(before), stages=[]))
    entry['stages'].append(dict(schema='heptatorch.canonical-current-typed-control-stage.v1',
        original_sha256=sha(before), derived_sha256=sha(after), replacements=edits,
        whole_file_inverse_exact=True, original_successor_proof=proof,
        native_execution_performed=False))
    entry['derived_sha256'] = sha(after)
    derived[relative] = after
    records.update(typed_control_files=1, typed_control_replacements=6,
        typed_control_source_proofs={relative: proof}, strict_typed_unary_reference_rows_required=10,
        original_typed_protocol_control_positions=90, original_typed_numeric_cases=776)
    return derived, records

def constructor_originals(original, repository, implementation):
    """Register one additional physical original; the historical205 manifest is unchanged."""
    relative = implementation.TARGET
    need(len(original) == 205 and relative not in original,
         'one explicit constructor observer extends, rather than rewrites, the original205 domain')
    path = repository / relative
    need(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path,
         'ordinary additional original constructor observer')
    raw = path.read_bytes()
    need(sha(raw) == implementation.OBSERVER_SHA, 'the exact separately pinned original observer')
    derived, proof = implementation.apply(raw)
    need(implementation.restore(derived, proof) == raw, 'the additional original has a whole-file inverse')
    return {**original, relative: raw}

def constructor_plan(derived, records, implementation):
    """Add one exact constructor source-admission call, retaining the entire observer."""
    relative = implementation.TARGET
    need(records['original_files'] == 205 and len(derived) == 206 and relative in derived,
         'the explicit constructor original is additional to the unchanged205 inventory')
    before = derived[relative]
    after, proof = implementation.apply(before)
    need(implementation.restore(after, proof) == before
         and proof['input_sha256'] == proof['original_sha256'] == sha(before)
         and proof['derived_sha256'] == sha(after)
         and proof['whole_file_inverse_exact'] is True
         and proof['affected_functions'] == ['configure']
         and len(proof['unique_replacement_sites']) == 1,
         'the complete constructor observer has one explicit source-only call derivation')
    current, edits = before, []
    for site in proof['unique_replacement_sites']:
        old, new = site['before'].encode(), site['after'].encode()
        need(site['expected_count'] == site['count'] == 1 and current.count(old) == 1
             and new not in current, 'one declared original35 constructor admission anchor')
        current = current.replace(old, new, 1)
        edits.append(dict(label=site['label'], before=site['before'], after=site['after'], count=1))
    need(current == after, 'the complete constructor stage equals the independently verified projector')
    compile(after, relative, 'exec', dont_inherit=True, optimize=0)
    entry = records['files'].setdefault(relative, dict(original_sha256=sha(before), stages=[]))
    entry['stages'].append(dict(
        schema='heptatorch.canonical-current-constructor-source-admission-stage.v1',
        original_sha256=sha(before), derived_sha256=sha(after), replacements=edits,
        whole_file_inverse_exact=True, original_constructor_proof=proof,
        native_execution_performed=False, numerical_qualification_transferred=False))
    entry['derived_sha256'] = sha(after)
    derived[relative] = after
    records.update(additional_original_inputs={relative: sha(before)},
                   total_original_files_verified=206,
                   constructor_admission_files=1, constructor_admission_replacements=1,
                   constructor_admission_proof=proof,
                   original_constructor_domain_observation_still_required=True)
    return derived, records

def verify_derivations(original, derived, records):
    """Independently reverse every recorded stage to the physical original205."""
    additional = records.get('additional_original_inputs', {})
    need(not additional or additional == {
        'tests/current_runtime_original35/observer.py':
        'b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509'},
        'only the separately declared exact constructor original may extend the historical205 domain')
    need(set(original) == set(derived) and len(original) == 205 + len(additional),
         'the complete historical205 plus every explicitly registered additional original')
    need(all(sha(original[path]) == digest for path, digest in additional.items()),
         'the complete independently pinned additional original bytes')
    for relative, raw in derived.items():
        if relative not in records['files']:
            need(raw == original[relative], 'an unrecorded original input changed')
            continue
        entry = records['files'][relative]
        need(sha(raw) == entry['derived_sha256'], 'complete recorded final observer')
        restored = raw
        for stage in reversed(entry['stages']):
            need(sha(restored) == stage['derived_sha256'], 'complete recorded stage output')
            for edit in reversed(stage['replacements']):
                before, after = edit['before'].encode(), edit['after'].encode()
                need(edit['count'] == 1 and restored.count(after) == 1,
                     'one complete recorded inverse anchor')
                restored = restored.replace(after, before, 1)
            need(sha(restored) == stage['original_sha256'], 'complete recorded stage predecessor')
        need(restored == original[relative] and sha(restored) == entry['original_sha256'],
             'every original observer byte restored: ' + relative)
        if relative.endswith('.py'):
            compile(raw, relative, 'exec', dont_inherit=True, optimize=0)


def profile_from_build(build, expected_build_sha):
    raw = (build / 'build.json').read_bytes()
    need(sha(raw) == expected_build_sha, 'explicit actual cold build receipt')
    report = json.loads(raw)
    need(report['status'] == 'PASS_NATIVE_BUILD_ONLY' and len(report['units']) == 17
         and len(report['processes']) == 18 and report['objects_reused'] is False
         and report['all_inputs_unchanged'] is True, 'all actual17 compiler objects and linker are required')
    paths = [path for path, row in report['inputs'].items()
             if Path(path).name == 'manifest.json' and row['sha256'] == report['manifest_sha256']]
    need(len(paths) == 1, 'one explicitly bound actual source manifest')
    manifest = Path(paths[0])
    need(sha(manifest.read_bytes()) == report['manifest_sha256'], 'the actual source manifest is unchanged')
    return dict(schema='heptatorch.canonical-current.actual-cold-build-profile.v1',
        build_directory=str(build), build_sha256=expected_build_sha,
        source_manifest=str(manifest), manifest_sha256=report['manifest_sha256'],
        source_sha256=report['source_sha256'], native_sha256=report['native_sha256'],
        functions=report['functions'], units=17,
        object_order=[row['name'] for row in report['units']],
        object_sha256={row['name']: row['object_sha256'] for row in report['units']},
        numerical_qualification_granted=False)


def pin_dependencies(derived, original):
    """Expose remaining old file-SHA uses; never silently rewrite historical pins."""
    changed = {sha(raw): (relative, sha(derived[relative])) for relative, raw in original.items()
               if derived[relative] != raw}
    unresolved = []
    for relative, raw in derived.items():
        if not relative.endswith(('.py', '.json')):
            continue
        for number, line in enumerate(raw.decode().splitlines(), 1):
            for before, (target, after) in changed.items():
                if before in line:
                    unresolved.append(dict(file=relative, line=number, target=target,
                                           original_sha256=before, derived_sha256=after, text=line))
    return unresolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original-repository', type=Path, required=True)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--expected-profile-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--include-structural', action='store_true')
    args = parser.parse_args()
    need(not args.output.exists(), 'a source-plan output must be new')
    raw = args.profile.read_bytes()
    need(sha(raw) == args.expected_profile_sha256, 'the supplied source-only actual profile identity')
    old, inventory = originals(args.original_repository.resolve(strict=True))
    derived, proofs, profile = plan(old, inventory, json.loads(raw), structural=args.include_structural)
    args.output.mkdir(parents=True)
    for relative, value in derived.items():
        if value == old[relative]:
            continue
        path = args.output / 'derived' / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)
    (args.output / 'derivations.json').write_bytes(encoded(proofs))
    remaining = pin_dependencies(derived, old)
    report = dict(status='SOURCE_ADAPTER_DERIVATIONS_ONLY_INCOMPLETE',
        source_sha256=profile['source_sha256'], native_sha256=profile['native_sha256'],
        original_files=205, derived_files=len(proofs['files']),
        replacements=sum(len(stage['replacements']) for row in proofs['files'].values() for stage in row['stages']),
        whole_file_inverses_verified=True, all_derived_Python_compiled=True,
        semantic_successors_applied=False, actual_source_routes_qualified=False,
        dependency_pin_uses_requiring_explicit_classification=remaining,
        native_execution_performed=False, numerical_qualification_transferred=False,
        original35_case_count=16365, mandatory_f64_view_cases=1124, mandatory_f64_view_sessions=1175,
        full_project_status='HOLD', full_pytorch_rewrite_complete=False)
    (args.output / 'preparation.json').write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in ('status', 'derived_files', 'replacements', 'native_execution_performed')}))


if __name__ == '__main__':
    main()
