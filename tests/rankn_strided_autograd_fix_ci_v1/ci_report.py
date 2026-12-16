#!/usr/bin/env python3
"""Join a default2398 build, three fresh actual populations and complete raw gates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = '99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d'
NATIVE = '28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95'
FIX = ROOT / 'tests/rankn_strided_autograd_fix_v1'
POPULATIONS = {
    'original2088': dict(cases=2088, prefix_rollbacks=12528,
        digest='0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a',
        custody='PASS_COMPLETE_PRIVATE_ACTUAL_STRIDED_AD2088_REFERENCE',
        frames=58635, owner_observations=85664, rollback_frames=22993, owner_bytes=59881191936),
    'layout112': dict(cases=112, prefix_rollbacks=672,
        digest='6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41',
        custody='PASS_COMPLETE_PRIVATE_ACTUAL_STRIDED_LAYOUT112_REFERENCE',
        frames=3248, owner_observations=4592, rollback_frames=1232, owner_bytes=3209918208),
    'version60': dict(cases=60, prefix_rollbacks=420,
        digest='7e67d89136d72cbc2bf41e80ccbade5ee49cc107c706d5009f8b7a9309e2c499',
        custody='PASS_COMPLETE_PRIVATE_ACTUAL_STRIDED_VERSION60_REFERENCE',
        frames=1980, owner_observations=3180, rollback_frames=720, owner_bytes=2222896320),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'ordinary complete file: ' + str(path))
    digest, count = hashlib.sha256(), 0
    with path.open('rb') as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            count += len(block)
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(count == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         'stable entire file: ' + str(path))
    return dict(bytes=count, sha256=digest.hexdigest())


def load(path, name):
    before = identity(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(identity(path) == before, 'whole imported producer unchanged')
    return module


def inventory(root):
    root = Path(root).resolve(strict=True)
    result = {}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(), 'no symlink in complete raw evidence')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
        else:
            need(path.is_dir(), 'only regular files and directories in evidence')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('application', 'evidence', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated assertion-enabled joint pure reader')
    application, evidence = (p.resolve(strict=True) for p in (args.application, args.evidence))
    inputs, raw_trees = {}, {}

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        value = identity(path)
        if expected is not None:
            need(all(value[k] == expected[k] for k in ('bytes', 'sha256')),
                 'whole bound original: ' + str(path))
        need(inputs.setdefault(str(path), value) == value, 'stable repeated complete input')
        return value

    def read(path):
        bind(path)
        return json.loads(Path(path).read_bytes())

    def raw_tree(path, expected):
        path = Path(path).resolve(strict=True)
        actual = inventory(path)
        need(actual == expected, 'every complete raw file and exact census: ' + str(path))
        raw_trees[str(path)] = actual
        return actual

    top_path = application / 'report.json'
    top = read(top_path)
    runtime = application / 'native-first/heptatorch'
    need(top['status'] == 'PASS_STRIDED_AUTOGRAD_FIX_PAIRED_COLD_BUILD_ONLY'
         and top['functions'] == 2398 and top['source']['sha256'] == SOURCE
         and top['native_sha256'] == NATIVE
         and top['parent_mode'] == 'reconstructed_and_cold_built_2394'
         and top['complete_products_identical'] is True
         and top['all_inputs_unchanged'] is True and top['complete_parent_inverse'] is True,
         'entire default ancestry and the exact paired2398 source and ELF')
    native = load(FIX / 'native.py', 'joint2398_original_native')
    targeted = load(FIX / 'targeted.py', 'joint2398_targeted_native')
    build = native.bind(runtime, top_path, SOURCE, NATIVE)
    need(targeted.native.bind(runtime, top_path, SOURCE, NATIVE) == build,
         'both original and targeted adapters admit the same complete build')
    final = read(evidence / 'build-after.json')
    need(final == build['complete_build_proof']
         and final['status'] == 'PASS_COMPLETE_STRIDED_AUTOGRAD_FIX_BUILD_RECORD_RECHECK'
         and final['parent_mode'] == 'reconstructed_and_cold_built_2394'
         and final['counts'] == dict(native_products=272, native_processes=88, coordinator_processes=5)
         and final['parent_result'] is not None,
         'same fresh whole default ancestry and all paired native products')
    need(final['complete_files_rechecked'] == len(final['inputs'])
         and final['complete_reports_rechecked'] == len(final['reports'])
         and set(final['reports']) <= set(final['inputs']),
         'dynamic whole build source and report census')
    for path, pin in final['inputs'].items():
        bind(path, pin)
    for path, pin in final['reports'].items():
        need(final['inputs'][path] == pin, 'every whole historical build report bound')
    for path, pin in build['admission_producers'].items():
        bind(path, pin)
    need(build['admission_derivation']['complete_original_inverse'] is True,
         'whole frozen native admission inverse')
    for label in ('native-first', 'native-second'):
        cold = read(application / label / 'build.json')
        need(cold['units_planned'] == len(cold['units']) == 43 and len(cold['processes']) == 44,
             'all43 independent native units and each actual linker process')
        need(bind(application / label / 'heptatorch')['sha256'] == NATIVE,
             'both complete cold ELF files are the admitted image')
        bind(application / label / 'runtime.hepta', top['source'])

    custody_module = load(HERE / 'reference_custody.py', 'joint2398_complete_reference_custody')
    references, populations, reference_checks = {}, {}, []
    shared_process = shared_private = None
    for name, fixed in POPULATIONS.items():
        if name == 'original2088':
            cases, reader, recipes = native.cases, native.reader, native.cases.cases()
            digest = cases.digest(recipes)
        else:
            cases, reader, recipes, digest = targeted.population(name)
        directory = evidence / (name + '-reference')
        rows, reference = reader.read(directory, recipes)
        n = fixed['cases']
        need(len(rows) == len(recipes) == n and digest == fixed['digest']
             and reference['population_sha256'] == digest
             and reference['counts'] == dict(success=n, error=0, backward_success=4*n, backward_error=0),
             'entire fixed actual population and every literal backward outcome: ' + name)
        need(read(evidence / (name + '-reference-read.json')) == reference,
             'whole actual reference reader exactly reproduced: ' + name)
        custody_path = evidence / (name + '-custody.json')
        custody = read(custody_path)
        proof = custody_module.derive(name)[1]
        need(custody['status'] == fixed['custody'] and custody['source_derivation'] == proof
             and custody['reference'] == reference and custody['population_sha256'] == digest
             and custody['cases'] == n and custody['counts'] == reference['counts']
             and custody['autograd'] == dict(backward_calls=4*n, gradient_clear_calls=n, direct_view_constructions=n)
             and custody['all_complete_inputs_unchanged'] is True
             and custody['native_strided_autograd_qualified'] is False
             and custody['complete_files_bound'] == len(custody['inputs']),
             'every original private custody predicate and literal observed event count: ' + name)
        for path, pin in custody['inputs'].items():
            bind(path, pin)
        process = {key: custody['process'][key] for key in ('executable', 'prefix', 'python')}
        if shared_process is None:
            shared_process, shared_private = process, custody['private_reference']
        need(process == shared_process and custody['private_reference'] == shared_private,
             'all three actual collectors use the same private executable, installation and dependency plan')
        references[name] = reference
        reference_checks.append((reader, directory, recipes, reference))
        populations[name] = dict(population_sha256=digest, reference=reference,
            custody=identity(custody_path), source_derivation=proof)
    need(read(evidence / 'private-environment-before.json') == read(evidence / 'private-environment-after.json')
         and read(evidence / 'private-dependencies-before.json') == read(evidence / 'private-dependencies-after.json'),
         'complete private installation and actual dependency imports unchanged across all three collectors')

    original_replay = load(FIX / 'replay.py', 'joint2398_unchanged_original_replay')
    targeted_replay = load(FIX / 'targeted_replay.py', 'joint2398_targeted_complete_replay')
    for name, fixed in POPULATIONS.items():
        n, digest = fixed['cases'], fixed['digest']
        record_root, pure_root, negative_root = (evidence / (name + suffix)
            for suffix in ('-native', '-replay', '-negative'))
        record, pure, negative = (read(path / 'report.json') for path in (record_root, pure_root, negative_root))
        expected_status = (
            ('PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088', 'PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK',
             'PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED') if name == 'original2088' else
            ('PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED', 'PASS_COMPLETE_STRIDED2398_TARGETED_RAW_READBACK',
             'PASS_STRIDED2398_TARGETED_CHANGED_CASE_AND_COUNT_REJECTED'))
        need(tuple(x['status'] for x in (record, pure, negative)) == expected_status,
             'all original functional, full raw and integrity gates completed: ' + name)
        need(record['build'] == record['post_execution_build'] == pure['build'] == negative['build'] == build
             and record['reference'] == pure['reference'] == negative['reference'] == references[name],
             'every gate binds the same complete native image and fresh actual population: ' + name)
        counts = dict(cases=n, forward_success=n, backward_success=4*n, gradient_clear=n,
            prefix_rollbacks=fixed['prefix_rollbacks'], stale_refusals=5*n, actual_mismatches=0)
        need(record['counts'] == pure['counts'] == counts
             and record['population_sha256'] == pure['population_sha256'] == digest,
             'all seven fixed native and pure counters agree: ' + name)
        for key in ('frames', 'owner_observations', 'rollback_frames'):
            need(record[key] == pure[key] == fixed[key], 'whole original ' + name + ' ' + key)
        need(pure['complete_owner_bytes_read'] == fixed['owner_bytes'],
             'every complete original Owner byte reconstructed: ' + name)
        need(record['native_executed'] is True and record['actual_torch_differential'] is True
             and record['actual_torch_executed_this_run'] is False
             and pure['native_executed_by_reader'] is False and pure['torch_executed_by_reader'] is False
             and pure['original_evidence_modified'] is False
             and negative['native_executed'] is False and negative['torch_executed'] is False
             and negative['original_evidence_unchanged'] is True and negative['comparator_source_changed'] is False,
             'literal native execution followed by separate pure readers and unchanged comparators')
        if name == 'original2088':
            need(record['dtype_ids'] == [0] and record['ranks'] == [5, 64]
                 and record['direct_contiguous_leaf_only'] is True and record['graph_backward'] is True
                 and all(record[key] is False for key in ('chained_view_backward', 'create_graph',
                    'retained_nonleaf_gradient', 'original_2350_regression_executed', 'parent_qualification_transferred')),
                 'original2088 finite graph scope and no inherited numerical qualification')
            required = {p.relative_to(ROOT).as_posix() for p in native.producer_paths()}
            need(pure['transport_derivation'] == original_replay.TRANSPORT_DERIVATION,
                 'whole original transport replay definitions unchanged')
            bind(ROOT / 'tests/differentiable_view_native_review/owner_client.py',
                 pure['pinned_transitive_owner_transport'])
            for kind, directory in (('replay', pure_root), ('negative', negative_root)):
                proof = read(directory / 'whole-source-inverse.json')
                frozen = ROOT / 'tests/rankn_strided_autograd_v1' / (kind + '.py')
                saved = directory / ('whole-original-' + kind + '.py')
                pin = bind(frozen)
                bind(saved, pin)
                need(proof['status'] == 'PASS_COMPLETE_ORIGINAL_SOURCE_UNCHANGED'
                     and proof['bytes'] == pin['bytes'] and proof['sha256'] == pin['sha256']
                     and Path(proof['original_path']).resolve() == frozen.resolve()
                     and proof['complete_original_inverse'] is True and proof['source_edits'] == 0
                     and proof['original_predicates_changed'] is False
                     and proof['native_admission_derivation'] == native.DERIVATION,
                     'whole unchanged original ' + kind + ' retained with full inverse proof')
        else:
            _, reader, _, _ = targeted.population(name)
            required = {p.relative_to(ROOT).as_posix() for p in targeted.producer_paths(reader)}
            need(record['population'] == pure['population'] == negative['population'] == name
                 and negative['population_sha256'] == digest and record['required_counts'] == counts
                 and record['complete_population_attempted'] is True and record['whole_population_qualified'] is True
                 and record['original_native_derivation'] == pure['original_native_derivation'] == native.DERIVATION
                 and record['original_numerical_and_owner_predicates_unchanged'] is True
                 and record['host_tensor_arithmetic'] is False
                 and pure['transport_derivation'] == targeted_replay.TRANSPORT_DERIVATION,
                 'complete targeted population and whole original native and transport inverses')
        originals = raw_tree(record_root, pure['original_inventory'])
        need(originals == negative['original_inventory'] and len(originals) == pure['complete_original_files']
             and sum(pin['bytes'] for pin in originals.values()) == pure['complete_original_bytes']
             and identity(record_root / 'report.json') == pure['original_report'] == negative['original_native_report'],
             'same full native originals, dynamic census and original report consumed by every pure gate')
        need(set(record['sources']) == required, 'entire native producer census for ' + name)
        for relative, pin in record['sources'].items():
            bind(ROOT / relative, pin)
            bind(record_root / 'producer' / relative, pin)
        for result in (pure, negative):
            for path, pin in result['reader_sources'].items():
                bind(path, pin)
        reasons = (
            ('every original full Owner graph, numerical and identity observation replays exactly',
             'complete fixed population and report counters before any raw replay') if name == 'original2088' else
            ('every complete original numerical and Owner observation replays exactly',
             'all fixed report counters before raw replay'))
        labels = ('changed-case-observation', 'changed-report-count')
        need([item['control'] for item in negative['controls']] == list(labels),
             'both whole independent integrity copies for ' + name)
        for item, label, reason in zip(negative['controls'], labels, reasons):
            directory = negative_root / label
            changed = {'report.json', 'cases.jsonl.gz'} if label == labels[0] else {'report.json'}
            copied = raw_tree(directory / 'private-native-copy', item['private_inventory'])
            need(set(copied) == set(originals)
                 and {p for p in originals if originals[p] != copied[p]} == changed
                 and set(item['changed_files']) == changed and item['unchanged_files'] == len(originals) - len(changed),
                 'every byte of each complete independent private copy, with only its declared changes')
            expected_control = 'PASS_CHANGED_EVIDENCE_REJECTED' if name == 'original2088' else 'PASS_CHANGED_TARGETED_EVIDENCE_REJECTED'
            need(item['status'] == expected_control and item['exit_code'] == 1
                 and item['stdout_EOF'] is True and item['stderr_EOF'] is True and item['expected_reason'] == reason,
                 'actual unsuccessful pure process at the precise original predicate')
            for channel in ('stdout', 'stderr'):
                bind(directory / (channel + '.bin'), item[channel])
            need(reason in (directory / 'stderr.bin').read_text()
                 and not (directory / 'rejected-reader-output/report.json').exists(),
                 'precise rejection and no successful output from the damaged private copy')
            argv = item['argv']
            def argument(flag):
                need(argv.count(flag) == 1, 'one literal recorded argument: ' + flag)
                return argv[argv.index(flag) + 1]
            expected_reader = FIX / ('replay.py' if name == 'original2088' else 'targeted_replay.py')
            need(argv[1:4] == ['-I', '-S', '-B'] and Path(argv[4]).resolve() == expected_reader.resolve()
                 and Path(argument('--native')).resolve() == (directory / 'private-native-copy').resolve()
                 and Path(argument('--runtime')).resolve() == runtime.resolve()
                 and Path(argument('--build-report')).resolve() == top_path
                 and Path(argument('--reference')).resolve() == evidence / (name + '-reference')
                 and argument('--source-sha256') == SOURCE and argument('--native-sha256') == NATIVE,
                 'the exact reader, original image, complete ancestry and fresh reference in each negative subprocess')
            if name != 'original2088':
                need(argument('--population') == name, 'literal targeted population in negative argv')
        populations[name].update(counts=counts, frames=fixed['frames'], owner_observations=fixed['owner_observations'],
            rollback_frames=fixed['rollback_frames'], complete_owner_bytes_read=fixed['owner_bytes'],
            complete_native_files=len(originals), integrity_controls=2)

    resource_summaries = {}
    resource_settings = (
        ('resources4', 4, 'original2088', dict(frames=164, owner_observations=152, rollback_frames=4), 106251648, 48),
        ('resources-clone', 5, 'layout112', dict(frames=79, owner_observations=71, rollback_frames=1), 49630704, 24),
    )
    for label, version, population, counters, owner_bytes, kernel_files in resource_settings:
        package = ROOT / ('tests/rankn_strided_autograd_resources_v' + str(version))
        execution = load(package / 'run.py', 'joint2398_resource_execution_v' + str(version))
        execution.admission.configure(argparse.Namespace(source_sha256=SOURCE, native_sha256=NATIVE))
        need(execution.admission.bind(runtime, top_path) == build,
             'exact same complete admission including every producer and whole source inverse')
        root, native_root = evidence / label, evidence / label / 'native'
        record, pure = read(native_root / 'report.json'), read(evidence / (label + '-read.json'))
        need(record['build'] == record['post_execution_build'] == pure['build'] == build
             and record['reference'] == pure['reference'] == references[population],
             'the same whole build and actual reference in each resource execution and reader')
        if version == 4:
            need(record['status'] == 'PASS_NATIVE_STRIDED_AD2398_FOUR_RESOURCE_RECOVERIES'
                 and pure['status'] == 'PASS_COMPLETE_NATIVE2398_FOUR_RESOURCE_AND_KERNEL_LIMIT_READBACK'
                 and record['resource_derivation'] == execution.DERIVATION
                 and record['previous_derivation'] == execution.PREVIOUS_DERIVATION
                 and record['allocation_contract'] == execution.error_contract.verify(top_path),
                 'all four original resources and whole source inverses')
            for key, value in dict(actual_oom_refusals=4, identical_request_recoveries=4,
                    native_version_refusals=0, version_reconstruction_recoveries=0, version_population_executed=False).items():
                need(record[key] == pure[key] == value, 'exact original resource count: ' + key)
            need(record['upstream_mutation_refusal_equivalence_claimed'] is False
                 and record['noncanonical_contiguous_leaf_qualified'] is False,
                 'canonical resource gate retains its original bounded claims')
            reader = load(package / 'read.py', 'joint2398_resource_reader_v4')
            need(pure['transport_derivation'] == reader.TRANSPORT, 'whole original resource transport classes')
            for path, pin in pure['reader_sources'].items():
                bind(path, pin)
        else:
            need(record['status'] == 'PASS_NATIVE2398_MATCHED_CLONE_RESOURCE_CONTRAST'
                 and pure['status'] == 'PASS_COMPLETE_NATIVE2398_MATCHED_CLONE_RESOURCE_READBACK'
                 and record['source_contract'] == pure['source_contract'] == execution.contract.verify(top_path)
                 and pure['transport_derivation'] == execution.old.TRANSPORT
                 and record['failures'] == [] and record['host_tensor_arithmetic'] is False
                 and record['same_geometry_and_values_except_first_singleton_stride'] is True,
                 'literal matched control and clone-sensitive allocation contrast')
            _, selected, rebound = execution.population(evidence / (population + '-reference'))
            need(rebound == references[population] and record['reference_cases'] == pure['reference_cases'] ==
                 [dict(id=row['id'], recipe_sha256=execution.layout.digest(row),
                       actual_sha256=execution.layout.digest(actual)) for row, actual in selected],
                 'both whole literal matched cases selected from the same complete fresh112 reference')
            for key in ('matched_canonical_successes', 'actual_clone_sensitive_oom_refusals', 'identical_request_recoveries'):
                need(pure[key] == 1, 'exact matched resource count: ' + key)
            need(record['original_resource_failure_and_recovery_function_unchanged'] is True
                 and pure['original_resource_case_and_complete_replay_classes_unchanged'] is True
                 and all(result[key] is False for result in (record, pure)
                     for key in ('exact_intermediate_allocation_site_instrumented', 'general_allocator_failure_coverage_claimed')),
                 'original full replay predicates and explicitly limited source-based allocation interpretation')
        for key, value in counters.items():
            need(record[key] == pure[key] == value, 'complete resource ' + label + ' ' + key)
        need(record['native_executed'] is True and record['fresh_Torch_executed'] is False
             and pure['complete_owner_bytes_read'] == owner_bytes and pure['complete_process_files'] == kernel_files
             and all(pure[key] is False for key in ('native_executed_by_reader', 'Torch_executed_by_reader',
                 'prlimit_executed_by_reader', 'original_evidence_modified')),
             'all original raw resource bytes and own-child kernel records read without execution')
        files = raw_tree(root, pure['original_inventory'])
        need(len(files) == pure['complete_original_files']
             and sum(pin['bytes'] for pin in files.values()) == pure['complete_original_bytes']
             and identity(native_root / 'report.json') == pure['original_report'],
             'entire resource supervisor, sources, native streams and dynamic original file census')
        required = {path.relative_to(ROOT).as_posix() for path in execution.producer_paths()}
        need(set(record['sources']) == required, 'entire resource producer census')
        for relative, pin in record['sources'].items():
            bind(ROOT / relative, pin)
            bind(native_root / 'producers' / relative, pin)
        supervisor, process = read(root / 'supervisor-report.json'), read(root / 'process/runner.json')
        need(supervisor['status'] == 'PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and supervisor['process'] == process
             and supervisor['initial_complete_build'] == build
             and supervisor['sources_before'] == supervisor['sources_after']
             and supervisor['native_result'] == identity(native_root / 'report.json')
             and process['exit_code'] == 0 and process['stdout_EOF'] is True and process['stderr_EOF'] is True
             and process['stderr_bytes'] == 0 and not process['forced_cleanup'] and not process['cleanup_errors']
             and not process['running_descendants_after_cleanup'],
             'actual portable supervisor admitted the complete image before execution and retained both terminal streams')
        for path, pin in supervisor['sources_before'].items():
            bind(path, pin)
            bind(root / 'supervisor-producers' / Path(path).relative_to(ROOT.parent), pin)
        portable = package / 'supervise.py'
        need(str(portable.resolve()) in supervisor['sources_before']
             and identity(portable)['sha256'] == '025fb206707695241abe10c8517d8485767fe3734ce2d32225280a5eae518603',
             'the corrected complete portable coordinator is actually bound')
        for channel in ('stdout', 'stderr'):
            bind(root / 'process' / ('runner.' + channel),
                 dict(bytes=process[channel + '_bytes'], sha256=process[channel + '_sha256']))
        resource_summaries[label] = dict(**counters, complete_owner_bytes_read=owner_bytes,
            complete_process_files=kernel_files, complete_original_files=len(files),
            native_report=identity(native_root / 'report.json'), pure_report=identity(evidence / (label + '-read.json')))

    for path in (Path(__file__).resolve(), HERE / 'reference_custody.py', HERE / 'custody-edits.json',
                 ROOT / '.github/workflows/hia-strided-autograd-fix.yml'):
        bind(path)
    need(native.bind(runtime, top_path, SOURCE, NATIVE) == build,
         'all complete default builds and source inverses unchanged after the full join')
    for reader, directory, recipes, reference in reference_checks:
        need(reader.read(directory, recipes)[1] == reference, 'every whole actual reference remains unchanged')
    for path, pin in inputs.items():
        need(identity(path) == pin, 'entire bound input unchanged: ' + path)
    for path, pin in raw_trees.items():
        need(inventory(path) == pin, 'every original and private raw byte remains unchanged')
    summary = {path: dict(files=len(value), bytes=sum(pin['bytes'] for pin in value.values()),
        inventory_sha256=hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest())
        for path, value in raw_trees.items()}
    result = dict(schema='heptatorch.strided2398.complete-independent-ci.v1',
        status='PASS_COMPLETE_DEFAULT2398_THREE_FRESH_ACTUAL_POPULATIONS_RAW_INTEGRITY_AND_RESOURCE_CI',
        build=build, populations=populations, resource_counts=resource_summaries,
        total_cases=2260, total_backward_calls=9040, total_functional_frames=63863,
        total_functional_owner_observations=93436, total_functional_rollback_frames=24945,
        complete_functional_owner_bytes_read=65314006464, complete_private_copy_controls=6,
        shared_actual_private_process=shared_process, shared_private_reference=shared_private,
        complete_raw_trees=summary, complete_files_bound=len(inputs), inputs=inputs,
        all_complete_inputs_and_raw_files_unchanged=True, complete_private_copy_controls_verified=True,
        native_executed_by_binder=False, actual_Torch_executed_by_binder=False,
        original_numerical_and_Owner_predicates_modified=False,
        default_complete_historical_build_executed=True, same_image_functional_and_resource_gates=True,
        earlier2394_failures_relabelled=False, original2350_numerical_regressions_executed=False,
        dtype_ids=[0], ranks=[5, 64], chained_view_backward=False, create_graph=False,
        retained_nonleaf_gradient=False, general_allocator_failure_coverage_claimed=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'total_cases', 'total_backward_calls',
        'complete_private_copy_controls', 'resource_counts', 'complete_files_bound')}))


if __name__ == '__main__':
    main()
