#!/usr/bin/env python3
"""Bind unchanged original6660 qualification and the complete same-image strided216 gates."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GATE_DERIVE_SHA = 'f98b97061af337f50f5abb4f8cd842eb6336f79a35276835f6f15a8c3ea125f8'
GATE_NATIVE_SHA = '6ba60ce078d34a013007d1cea90423e968ae2da15aac4c48bcc70327aa3a8dfe'
POPULATION = 'bf45d63a6d34a23c38a039164742020b5d5ed6fe6fc02a033305933d7e6a480a'
spec = importlib.util.spec_from_file_location('complete_strided216_ci_stage_source', HERE / 'stage.py')
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)
need, read, identity = stage.need, stage.read, stage.identity


class Reader:
    def __init__(self):
        self.inputs = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(not path.is_symlink(), 'ordinary complete CI input')
        raw = read(path)
        value = identity(raw)
        if expected is not None:
            need(all(value[key] == expected[key] for key in value), 'whole expected CI input: ' + str(path))
        need(self.inputs.setdefault(str(path), value) == value, 'consistent whole CI input identity')
        return raw

    def record(self, path):
        return json.loads(self.bind(path))

    def finish(self):
        for path, expected in list(self.inputs.items()):
            self.bind(path, expected)


def contained(root, relative):
    relative = Path(relative)
    need(not relative.is_absolute() and '..' not in relative.parts, 'contained original evidence path')
    return Path(root) / relative


def load(path, name, expected, reader):
    raw = reader.bind(path)
    need(identity(raw)['sha256'] == expected, 'entire frozen component producer')
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(reader.bind(path) == raw, 'whole producer unchanged during import')
    return result


def component(repository, application, native_root, replay_root, reference_root,
              expected_build, expected_reference, reader):
    """Review real216 evidence; the full CI caller separately requires default reconstruction."""
    repository, application = Path(repository), Path(application)
    native_root, replay_root, reference_root = Path(native_root), Path(replay_root), Path(reference_root)
    native, replay = reader.record(native_root / 'report.json'), reader.record(replay_root / 'report.json')
    need(native['status'] == 'PASS_NATIVE_STRIDED_CONSTRUCTION216_AND_LIFETIME'
         and replay['status'] == 'PASS_COMPLETE_STRIDED_CONSTRUCTION216_RAW_READBACK', 'both complete original216 gates')
    need(native['schema'] == 'heptatorch.rankn-strided-view.native.v1'
         and replay['schema'] == 'heptatorch.rankn-strided-view.replay.v1', 'unchanged original schemas')
    need(native['build'] == native['post_execution_build'] == replay['build'] == expected_build
         and native['reference'] == replay['reference'] == expected_reference,
         'one complete common build and whole actual reference')
    top = reader.record(application / 'report.json')
    need(expected_build['functions'] == top['functions'] == 2350
         and expected_build['source_sha256'] == top['source']['sha256']
         and expected_build['native_sha256'] == top['native_sha256']
         and expected_build['paired_build_report'] == reader.inputs[str((application / 'report.json').absolute())],
         'whole original paired-build report and same2350 identity')
    need(top['parent_mode'] == expected_build['complete_build_proof']['parent_mode']
         and top['parent_mode'] in ('provided_exact_2330', 'reconstructed_and_cold_built_2330'),
         'explicit component parent route without promoting local proof to CI')
    for path, wanted in expected_build['complete_build_proof']['inputs'].items():
        reader.bind(path, wanted)
    package = repository / 'tests/triangle_write_with_views_strided_v1'
    derive = load(package / 'derive.py', 'complete_strided216_ci_gate_inverses', GATE_DERIVE_SHA, reader)
    proofs = {mode: derive.derive(mode)[1] for mode in ('native', 'replay')}
    need(native['source_derivation'] == replay['original_native_source_derivation'] == proofs['native']
         and replay['source_derivation'] == proofs['replay'], 'both whole original gate inverses independently regenerated')
    for proof in proofs.values():
        need(proof['status'] == 'PASS_COMPLETE_ORIGINAL_STRIDED216_GATE_SOURCE_INVERSE'
             and proof['complete_parent_inverse'] is True and proof['numerical_predicates_modified'] is False,
             'all original numerical and lifetime predicates unchanged')
        for relative, wanted in proof['inputs'].items():
            reader.bind(contained(repository, relative), wanted)
    gate = load(package / 'native.py', 'complete_strided216_ci_original_population', GATE_NATIVE_SHA, reader)
    gate.image_admission.configure(argparse.Namespace(source_sha256=top['source']['sha256'], native_sha256=top['native_sha256']))
    need(gate.bind(application / 'native-first/heptatorch', application / 'report.json') == expected_build,
         'complete source inverse and every cold input/product independently rechecked')
    all_rows, recipes = gate.population()
    need(len(recipes) == native['cases'] == replay['cases'] == 216
         and len(all_rows) == native['full_actual_reference_population'] == 6660
         and native['population_sha256'] == gate.cases.digest(recipes) == POPULATION,
         'all original selected recipes and complete actual denominator')
    for name, wanted in expected_reference['artifacts'].items():
        reader.bind(contained(reference_root, name), wanted)
    reader.bind(reference_root / 'cases.jsonl.gz', expected_reference['observations'])
    reader.bind(reference_root / 'report.json', expected_reference['reference_report'])
    for relative, wanted in expected_reference['sources'].items():
        reader.bind(contained(repository, relative), wanted)
    need(native['native_executed'] is True and native['actual_torch_construction_comparison'] is True
         and native['actual_torch_executed_this_run'] is False and native['triangular_write_executed'] is False
         and replay['actual_torch_construction_comparison'] is True
         and replay['native_executed_by_reader'] is False and replay['torch_executed_by_reader'] is False
         and replay['original_evidence_modified'] is False and replay['triangular_write_executed'] is False,
         'actual native construction comparison and unchanged raw-reader scope')
    controls = dict(header_handle_range_refusals=12, geometry_refusals=8,
        native_geometry_lifetime_cases=42, explicit_ad_refusals=12, native_out_of_memory_executed=False)
    need(native['controls'] == replay['controls'] == controls, 'every complete original control')
    counts = dict(cases=216, frames=2912, owner_observations=3269, rollback_frames=896)
    need(all(native[key] == replay[key] == value for key, value in counts.items())
         and replay['complete_owner_bytes_read'] == 2285109456, 'all original frame and Owner denominators')
    need([row['directory'] for row in native['sessions']] == [f'batch-{i:04d}' for i in range(9)] + ['controls']
         and all(row['exit_code'] == 0 and row['stdout_EOF'] is True and row['stderr_EOF'] is True
                 for row in native['sessions']), 'all ten actual native session terminations')
    inventory = replay['original_inventory']
    need(replay['complete_original_files'] == len(inventory)
         and replay['complete_original_bytes'] == sum(value['bytes'] for value in inventory.values())
         and replay['original_report'] == reader.inputs[str((native_root / 'report.json').absolute())],
         'entire dynamic original file inventory and report identity')
    paths = set()
    for path in native_root.rglob('*'):
        need(not path.is_symlink(), 'ordinary full native evidence tree')
        if path.is_file():
            paths.add(path.relative_to(native_root).as_posix())
    need(paths == set(inventory), 'exact whole original native evidence census')
    for relative, wanted in inventory.items():
        reader.bind(contained(native_root, relative), wanted)
    need(set(native['sources']) == {path.relative_to(repository).as_posix() for path in gate.producer_paths()},
         'complete actual producer census including every admitted historical source')
    for relative, wanted in native['sources'].items():
        raw = reader.bind(contained(repository, relative))
        need(identity(raw)['sha256'] == wanted and raw == reader.bind(contained(native_root / 'producer', relative)),
             'all complete consumed producers and actual source snapshots')
    outcomes = [json.loads(line) for line in reader.bind(native_root / 'cases.jsonl').splitlines()]
    need(len(outcomes) == len({row['id'] for row in outcomes}) == 216, 'all unique complete original outcome rows')
    true_fields = ('chain_root_flattened', 'root_survives_public_release', 'shared_version_mutation',
                   'all_owners_reclaimed', 'actual_torch_construction_compared')
    for recipe, row in zip(recipes, outcomes):
        need(row['id'] == recipe['id'] and row['recipe_sha256'] == gate.cases.digest(recipe)
             and row['status'] == 'PASS_ACTUAL_STRIDED_CONSTRUCTION_AND_NATIVE_LIFETIME'
             and row['actual_torch_construction_differences'] == [] and row['complete_prefix_rollbacks'] == 2
             and row['stale_refusals'] == 2 and all(row[key] is True for key in true_fields)
             and row['subsequent_lifetime_actual_torch_compared'] is False
             and row['triangular_write_executed'] is False, 'every original actual construction and scoped lifetime row')
    return dict(status='PASS_COMPLETE_ORIGINAL216_COMPONENT_BINDING_ONLY', counts=counts, controls=controls,
        population_sha256=POPULATION, complete_original_files=len(inventory),
        complete_original_bytes=replay['complete_original_bytes'], complete_owner_bytes_read=2285109456,
        native_report=reader.inputs[str((native_root / 'report.json').absolute())],
        replay_report=reader.inputs[str((replay_root / 'report.json').absolute())],
        source_inverses=proofs, all_216_original_rows_checked=True, ci_qualification_claimed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('application', 'evidence', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'unoptimized isolated Python without site')
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    reader = Reader()
    top = reader.record(application / 'report.json')
    need(top['status'] == 'PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY'
         and top['functions'] == 2350 and top['parent_mode'] == 'reconstructed_and_cold_built_2330',
         'full CI explicitly requires the complete default historical parent route')
    workflow_proof = stage.workflow.verify(ROOT / '.github/workflows/hia-triangle-write-overlap.yml', ROOT)
    for path, expected in workflow_proof['inputs'].items():
        reader.bind(path, expected)
    original_path = evidence / 'overlap-ci-qualification.json'
    original = reader.record(original_path)
    need(original['schema'] == 'heptatorch.triangle-write-with-views.complete-private-ci.v1'
         and original['status'] == 'PASS_COMPLETE_PRIVATE_ORIGINAL6660_OVERLAP_AND_TRUE_VIEWS_CI'
         and original['functions'] == 2350 and original['source_sha256'] == top['source']['sha256']
         and original['native_sha256'] == top['native_sha256']
         and original['full_default_parent_reconstruction'] is True
         and original['paired_cold_products_identical'] is True
         and original['actual_torch_reference_executed_this_ci'] is True
         and original['all_bound_original_bytes_unchanged'] is True
         and original['actual_private_negative_copies_fully_read'] is True
         and original['original_population_modified'] is False,
         'entire original6660 CI qualification remains on the same actual default image')
    original_counts = dict(cases=6660, bounded=5580, diagnostics=1080, native_success=6588,
        native_refused=72, write_prefix_rollbacks=6588, stale_refusals=6660,
        bounded_mismatches=0, diagnostic_mismatches=0)
    need(original['counts'] == original_counts and original['negative_controls'] == 2
         and original['public_protocol_cases'] == original['public_stale_errors'] == 48
         and original['complete_files_bound'] == len(original['inputs']), 'all original qualification denominators')
    for path, expected in original['inputs'].items():
        reader.bind(path, expected)
    for name in ('tests/rankn_triangle_write_overlap_v1/ci_report.py', '.github/workflows/hia-triangle-write-overlap.yml'):
        path = str((ROOT / name).absolute())
        need(original['inputs'][path] == reader.inputs[path], 'original CI report binds the exact unchanged producer and proposed workflow')
    original_native = reader.record(evidence / 'overlap-native/report.json')
    custody = reader.record(evidence / 'qualification.json')
    after = reader.record(evidence / 'overlap-build-after.json')
    need(after == original_native['build']['complete_build_proof']
         and after['parent_mode'] == 'reconstructed_and_cold_built_2330'
         and after['counts'] == dict(native_products=266, native_processes=86, coordinator_processes=5)
         and original_native['reference'] == custody['reference'], 'same complete final source/build proof and actual reference custody')
    checked = component(ROOT, application, evidence / 'strided-native', evidence / 'strided-replay',
        evidence / 'write-reference', original_native['build'], custody['reference'], reader)
    processes = {}
    for mode in ('native', 'replay'):
        directory = evidence / 'strided-stages' / mode
        actual = reader.record(directory / 'stage-result.json')
        need(actual['status'] == 'PASS_COMPLETE_STRIDED216_' + mode.upper() + '_PROCESS'
             and actual['mode'] == mode and actual['source_sha256'] == top['source']['sha256']
             and actual['native_sha256'] == top['native_sha256']
             and actual['paired_build_report'] == reader.inputs[str(application / 'report.json')]
             and actual['workflow_inverse'] == workflow_proof
             and actual['supervisor']['sha256'] == stage.SUPERVISOR_SHA,
             'same actual supervised command, exact source and original paired build')
        process = stage.check_process(directory, stage.command(mode, application, evidence), reader.bind)
        need(actual['process'] == process, 'actual stage EOFs and exit zero')
        for path in directory.rglob('*'):
            need(not path.is_symlink(), 'ordinary complete original stage files')
            if path.is_file():
                reader.bind(path)
        for name in stage.workflow.FILES:
            need(reader.bind(directory / 'producer' / name) == reader.bind(HERE / name),
                 'whole actual stage producer snapshot')
        need(reader.bind(directory / 'supervisor.py') == reader.bind(ROOT / 'tests/current_runtime_process.py'),
             'entire actual original process supervisor snapshot')
        processes[mode] = process
    for mode in ('native', 'replay'):
        proof_path = evidence / 'strided-source-inverses' / (mode + '.inverse.json')
        need(reader.record(proof_path) == checked['source_inverses'][mode], 'entire retained source-inverse receipt')
        reader.bind(evidence / 'strided-source-inverses' / (mode + '.py'), checked['source_inverses'][mode]['derived'])
    reader.finish()
    result = dict(schema='heptatorch.strided216-ci.combined-private-qualification.v1',
        status='PASS_COMPLETE_PRIVATE_ORIGINAL6660_AND_STRIDED216_SAME_IMAGE_CI',
        source_sha256=top['source']['sha256'], native_sha256=top['native_sha256'], functions=2350,
        original_ci_report=reader.inputs[str(original_path)], original_ci_status=original['status'],
        original_counts=original_counts, original_input_files_fully_read=len(original['inputs']),
        strided216=checked, native_and_replay_processes=processes, workflow_inverse=workflow_proof,
        complete_files_bound=len(reader.inputs), inputs=reader.inputs,
        full_default_parent_reconstruction=True, all_bound_original_bytes_unchanged=True,
        same_actual_reference_custody=True, original_ci_predicates_modified=False,
        original_population_modified=False, original_evidence_modified=False,
        combined_command_termination_receipt='written by parent stage after this command reaches both EOFs and exit zero',
        actual_torch_executed_by_binder=False, native_executed_by_binder=False,
        autograd_views_qualified=False, native_out_of_memory_qualified=False,
        full_original35_default_regression_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status=result['status'], original6660_cases=6660, strided216_cases=216,
        complete_files_bound=len(reader.inputs), source_sha256=result['source_sha256'],
        native_sha256=result['native_sha256']), sort_keys=True))


if __name__ == '__main__':
    main()
