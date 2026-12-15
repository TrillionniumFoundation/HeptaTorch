#!/usr/bin/env python3
"""Bind complete existing gate records to one frozen native image; start no process."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

NATIVE = '58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521'
SOURCE = '9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572'
TORCH_GIT = 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
WHEEL = '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'

def need(condition, message):
    if not condition:
        raise RuntimeError(message)

def identity(path):
    h = hashlib.sha256(); size = 0
    with Path(path).open('rb') as f:
        while block := f.read(1048576):
            h.update(block); size += len(block)
    return dict(bytes=size, sha256=h.hexdigest())

def bind(path, expected, message):
    actual = identity(path)
    need(all(actual[key] == expected[key] for key in ('bytes', 'sha256')), message)
    return actual

def fields(report, expected, context):
    for key, value in expected.items():
        need(report.get(key) == value, context + ': ' + key)

class Reader:
    def __init__(self, repository, application, evidence):
        self.repository, self.application, self.evidence = repository, application, evidence
        self.inputs = {}
        self.reference_processes = []

    def read(self, path):
        path = Path(path).resolve(strict=True)
        self.inputs[str(path)] = identity(path)
        return json.loads(path.read_text())

    def source_lock(self, filename):
        path = self.repository / 'tests/triangle_captured_training_v1' / filename
        lock = self.read(path)
        for relative, expected in lock['sources'].items():
            local = self.repository / relative
            need(local.resolve(strict=True).is_relative_to(self.repository), 'source remains inside repository')
            self.inputs[str(local.resolve())] = bind(local, expected, 'complete original source: ' + relative)
        return lock

    def reference(self, directory, status, cases, population, observations):
        report = self.read(directory / 'report.json')
        fields(report, dict(status=status, cases=cases, actual_torch_executed=True,
                            native_executed=False, immutable_installed_members=12567,
                            population_sha256=population), 'complete actual reference')
        process = report.get('process', {})
        self.reference_processes.append(dict(report=str(directory / 'report.json'),
                                             executable=process['executable'], prefix=process['prefix']))
        need(report.get('torch_version', process.get('torch_version')) == '2.15.0+cpu', 'fixed Torch version')
        need(report.get('torch_git', process.get('torch_git')) == TORCH_GIT, 'fixed Torch source')
        wheels = [report['wheel']] if 'wheel' in report else [report['wheel_before'], report['wheel_after']]
        need(all(w['sha256'] == WHEEL and w['bytes'] == 209530490 for w in wheels), 'complete fixed wheel')
        self.inputs[str((directory / observations).resolve())] = bind(
            directory / observations, report['observations'], 'actual reference observations')
        return report

    def common_build(self, report):
        fields(report, dict(functions=2305, native_sha256=NATIVE, source_sha256=SOURCE,
                            units_planned=42), 'one common complete native build')

    def training(self, label, lock_name, reference_status, native_status, count, expected):
        lock = self.source_lock(lock_name)
        need(lock['native_source_sha256'] == SOURCE, label + ' frozen common source admission')
        reference_dir = self.evidence / (label + '-reference')
        native_dir = self.evidence / (label + '-native')
        self.reference(reference_dir, reference_status, count, lock['population_sha256'], 'observations.jsonl.gz')
        report = self.read(native_dir / 'report.json')
        fields(report, dict(status=native_status, cases_executed=count,
                            actual_reference_compared=True, all_inputs_unchanged=True,
                            all_selected_cases_reclaimed=True, unexecuted_case_ids=[]), label)
        need(report.get('complete' + str(count)) is True, label + ' complete population')
        need(len(report['cases']) == len(report['selected_case_ids']) == count
             and len(set(report['selected_case_ids'])) == count, label + ' complete unique case census')
        fields(report, expected['native'], label + ' native counts')
        bind(self.application / 'native-first/heptatorch', report['binary'], label + ' exact common ELF')
        need(report['binary']['sha256'] == NATIVE, label + ' frozen common image')
        actual = report['actual_reference']
        need(actual['population_sha256'] == lock['population_sha256'], label + ' original full population')
        bind(reference_dir / 'report.json', actual['report'], label + ' actual reference report bytes')
        bind(reference_dir / 'observations.jsonl.gz', actual['observations'], label + ' actual reference data bytes')
        replay = self.read(self.evidence / (label + '-owner-replay.json'))
        fields(replay, dict(status='PASS_COMPLETE_RECORDED_OWNER_READBACK', cases=count,
                            actual_native_executed=False, actual_torch_executed=False,
                            all_selected_case_snapshots_read=True, exact_manifest_and_block_census=True),
               label + ' complete original Owner reader')
        fields(replay, expected['replay'], label + ' complete Owner counts')
        bind(native_dir / 'report.json', replay['native_report'], label + ' original native report')
        bind(self.repository / expected['replay_source'], replay['producer'], label + ' unchanged Owner reader')
        bind(self.repository / 'tests/rankn_views/owner_cas.py', replay['cas_reader'], label + ' complete CAS reader')
        for key, value in expected['replay'].items():
            storage_key = 'actual_observations' if key == 'owner_observations' else key
            need(report['owner_storage'][storage_key] == value, label + ' complete retained Owner bytes')
        if label == 'captured96':
            fields(replay['negative_control'], dict(original_untouched=True, corruption_refused=True),
                   'captured96 private corruption refusal')
        return dict(cases=count, population_sha256=lock['population_sha256'],
                    native_status=report['status'], replay_status=replay['status'],
                    native_counts=expected['native'], complete_owner_counts=expected['replay'])

    def private_environment(self):
        before = self.read(self.evidence / 'private-environment-before.json')
        after = self.read(self.evidence / 'private-environment-after.json')
        need(before == after, 'entire original private-environment report is unchanged')
        fields(after, dict(status='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION',
                           all_private_inodes_unique=True, all_regular_files=True, all_single_link=True,
                           complete_wheel_member_bytes_and_modes_verified=True,
                           original_immutable_member_and_installed_mode_predicates_used=True,
                           public_installation_not_reused=True, wheel_members=12567),
               'complete independent private Python custody')
        manifest_path = self.evidence / 'private-copy-manifest.json'
        self.inputs[str(manifest_path.resolve())] = identity(manifest_path)
        need(self.inputs[str(manifest_path.resolve())]['sha256'] == after['copied_manifest_sha256'],
             'complete original private-copy manifest')
        first = self.read(self.evidence / 'private-dependencies-before.json')
        last = self.read(self.evidence / 'private-dependencies-after.json')
        need(first == last, 'all original dependency and actual import identities unchanged')
        fields(last, dict(status='PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT',
                          reference_import_executed=True, torch_git_commit=TORCH_GIT,
                          torch_version='2.15.0+cpu', torch_numpy_interoperability=True),
               'complete actual private dependency import')
        plan_path = self.evidence / 'complete-reference-dependencies.json'
        self.inputs[str(plan_path.resolve())] = identity(plan_path)
        need(self.inputs[str(plan_path.resolve())]['sha256'] == last['plan_sha256'],
             'entire original dependency plan')
        need(len(self.reference_processes) == 3 and all(
            item['executable'] == after['python'] and item['prefix'] == after['prefix']
            for item in self.reference_processes), 'every actual reference used this same complete private environment')
        return dict(installation_files=after['installation_files'], wheel_members=after['wheel_members'],
                    dependency_wheels=last['wheels'], copied_manifest_sha256=after['copied_manifest_sha256'],
                    reference_processes=self.reference_processes)

    def triangle(self):
        population = 'a7d8fd4dc4251343feb7a4890d30cbb37a8e8211b59877722db4f7fb80b45acc'
        ref = self.evidence / 'triangle-reference'
        native = self.evidence / 'triangle-native'
        replay = self.evidence / 'triangle-replay'
        self.reference(ref, 'PASS_ACTUAL_PINNED_TORCH_TRIANGLE_REFERENCE', 4944, population, 'cases.jsonl.gz')
        actual = self.read(native / 'report.json')
        read = self.read(replay / 'report.json')
        counts = dict(cases=4944, frames=36145, owner_observations=34367, rollback_frames=4978,
                      population_sha256=population)
        fields(actual, dict(status='PASS_NATIVE_TRIANGLE_ACTUAL_DIFFERENTIAL', native_executed=True,
                            actual_torch_comparison=True, successes=4836, argument_refusals=108, **counts),
               'complete triangular native execution')
        fields(read, dict(status='PASS_COMPLETE_TRIANGLE_RAW_REPLAY',
                          actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False,
                          complete_owner_bytes_read=24023357808, **counts), 'complete triangular replay')
        self.common_build(actual['build']); self.common_build(read['build'])
        bind(ref / 'report.json', actual['reference']['reference_report'], 'triangular actual reference report')
        bind(ref / 'cases.jsonl.gz', actual['reference']['observations'], 'triangular actual reference bytes')
        need(identity(native / 'report.json')['sha256'] == read['original_report_sha256'],
             'triangle pure reader bound to original complete native report')
        inventory = self.read(replay / 'input-inventory.json')
        need(identity(replay / 'input-inventory.json')['sha256'] == read['input_inventory_sha256']
             and len(inventory) == read['complete_files_read'], 'triangle complete original input census')
        return dict(**counts, successes=4836, argument_refusals=108,
                    complete_owner_bytes_read=read['complete_owner_bytes_read'],
                    complete_files_read=read['complete_files_read'])

    def resources(self):
        native = self.evidence / 'resource-native'
        replay = self.evidence / 'resource-replay'
        actual = self.read(native / 'report.json'); read = self.read(replay / 'report.json')
        counts = dict(actual_allocation_failures=36, successful_prefix_rollbacks=12,
                      mutating_prefix_rollbacks=12, same_process_recoveries=12, stale_handle_refusals=12)
        common = dict(cases=12, frames=96, owner_observations=132, rollback_frames=48, counts=counts)
        fields(actual, dict(status='PASS_NATIVE_TRIANGLE_ALLOCATION_RECOVERY', native_executed=True,
                            torch_executed=False, **common), 'all original resource cases')
        fields(read, dict(status='PASS_COMPLETE_TRIANGLE_RESOURCE_REPLAY', native_executed=False,
                          torch_executed=False, complete_owner_bytes_read=92271168, **common),
               'all original resource cases completely replayed')
        self.common_build(actual['build']); self.common_build(read['build'])
        need(identity(native / 'report.json')['sha256'] == read['original_report_sha256'],
             'resource original report is the replayed report')
        inventory = self.read(replay / 'input-inventory.json')
        need(identity(replay / 'input-inventory.json')['sha256'] == read['input_inventory_sha256']
             and len(inventory) == read['complete_files_read'], 'resource complete original input census')
        control = self.read(self.evidence / 'resource-counts-control/report.json')
        fields(control, dict(status='PASS_CHANGED_COUNT_REJECTED', original_value=36, changed_value=35,
                             original_evidence_unchanged=True, native_executed=False, torch_executed=False),
               'changed-summary-count negative control')
        need(control['exit_code'] != 0, 'changed resource count was refused')
        bind(native / 'report.json', control['original_report'], 'unchanged original resource report')
        bind(self.repository / 'tests/rankn_triangle_resources_v1/verify.py', control['verifier'],
             'unchanged strict resource reader')
        bind(self.repository / 'tests/rankn_triangle_resources_v1/counts_control.py', control['controller'],
             'unchanged count controller')
        return dict(**common, complete_owner_bytes_read=read['complete_owner_bytes_read'],
                    complete_files_read=read['complete_files_read'], changed_count_refused=True)

    def build(self):
        path = self.application / 'report.json'
        report = self.read(path)
        fields(report, dict(status='PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY', functions=2305,
                            paired_artifacts=133, complete_parent_inverse=True,
                            complete_products_identical=True, all_inputs_unchanged=True,
                            native_sha256=NATIVE), 'complete paired common-image build')
        need(report['source']['sha256'] == SOURCE, 'frozen complete 2305 source')
        for label in ('native-first', 'native-second'):
            build = self.read(self.application / label / 'build.json')
            self.common_build(build)
            fields(build, dict(status='PASS_NATIVE_BUILD_ONLY', all_inputs_unchanged=True,
                               objects_reused=False, complete_core_bodies_matched=2305),
                   label + ' all source bodies cold compiled')
            binary = self.application / label / 'heptatorch'
            source = self.application / label / 'runtime.hepta'
            self.inputs[str(binary.resolve())] = bind(binary, dict(bytes=build['native_bytes'], sha256=NATIVE),
                                                      label + ' complete ELF')
            self.inputs[str(source.resolve())] = bind(source, report['source'], label + ' complete source')
        after = self.read(self.evidence / 'build-after.json')
        fields(after, dict(status='PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK',
                           native_sha256=NATIVE, source_sha256=SOURCE,
                           complete_parent_and_triangle_inverses_regenerated=True,
                           triangle_transitive_dependencies_byte_identical=202,
                           all_original_bound_inputs_streams_products_rechecked=True,
                           original_reports_modified=False, native_executed=False, torch_executed=False),
               'complete post-execution source and product recheck')
        bind(path, after['reports'][str(path.resolve())], 'after-reader bound to this paired build report')
        return {key: after[key] for key in ('complete_reports_rechecked', 'complete_files_rechecked', 'counts',
                'parent_stage_records_without_explicit_EOF_fields',
                'historical_fetch_streams_without_original_recorded_hashes', 'scope')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'application', 'evidence', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'run the pure reader with Python -I -S -B and assertions enabled')
    reader = Reader(args.repository.resolve(strict=True), args.application.resolve(strict=True),
                    args.evidence.resolve(strict=True))
    results = dict(build_recheck=reader.build(), triangle=reader.triangle(), resources=reader.resources())
    results['functional_sgd120'] = reader.training(
        'sgd120', 'functional-sgd120-inputs.json', 'PASS_ACTUAL_TORCH_PLAIN_SGD_REFERENCE',
        'PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_FUNCTIONAL_SGD', 120,
        dict(native=dict(parameter_updates=480, none_gradient_steps=240, exact_owner_refusals=1440,
                         exact_mutation_footprints=480, frames=7680),
             replay=dict(owner_observations=9720, cumulative_raw_bytes=6794513280),
             replay_source='tests/typed_sgd_v1/owner_replay.py'))
    results['captured_exception96'] = reader.training(
        'captured96', 'captured-exception96-inputs.json', 'PASS_ACTUAL_TORCH_CAPTURED_SGD_REFERENCE96',
        'PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD', 96,
        dict(native=dict(actual_step_effects_compared=384, actual_torch_events_compared=960,
                         caught_exceptions=72, exact_owner_refusals=1512, frames=13206,
                         none_gradient_steps=296, parameter_updates=76, reference_mismatches=0),
             replay=dict(owner_observations=23596, cumulative_raw_bytes=16494170304),
             replay_source='tests/typed_owned_sgd_captured_v1/owner_replay.py'))
    results['private_environment'] = reader.private_environment()
    for path, before in reader.inputs.items():
        need(identity(path) == before, 'all original bound inputs remain unchanged: ' + path)
    result = dict(schema='heptatorch.triangle-captured-training.joint-ci-report-binding.v1',
                  status='PASS_COMMON_IMAGE_COMPLETE_TRIANGLE_RESOURCE_SGD120_CAPTURED96_BINDINGS',
                  native_sha256=NATIVE, source_sha256=SOURCE, functions=2305, gates=results,
                  complete_input_reports_and_sources=reader.inputs, producer=identity(Path(__file__)),
                  all_bound_inputs_unchanged=True, subprocesses_started=0,
                  native_executed_by_this_reader=False, torch_executed_by_this_reader=False,
                  all_ancestor_training_gates_qualified=False, full_pytorch_rewrite_complete=False)
    with args.output.open('x') as out:
        out.write(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ('gates', 'complete_input_reports_and_sources')}, sort_keys=True))


if __name__ == '__main__':
    main()
