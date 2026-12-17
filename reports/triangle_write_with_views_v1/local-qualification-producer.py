#!/usr/bin/env python3
"""Join completed local2350 originals without executing a model or native image."""
import argparse
import hashlib
import json
from pathlib import Path
import stat


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'complete ordinary input')
    h, size = hashlib.sha256(), 0
    with path.open('rb') as stream:
        while block := stream.read(1 << 20):
            h.update(block)
            size += len(block)
    after = path.lstat()
    keys = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(size == before.st_size and all(getattr(before, k) == getattr(after, k) for k in keys),
         'whole input stable across read')
    return dict(bytes=size, sha256=h.hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workspace', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root = args.workspace.resolve(strict=True)
    work = root / 'triangle_write_with_views_work'
    evidence = {}

    def read(relative):
        path = work / relative
        before = identity(path)
        data = json.loads(path.read_bytes())
        need(identity(path) == before, 'complete original report unchanged')
        evidence[str(path.relative_to(root))] = before
        return data

    build = read('paired2350-v2/report.json')
    native = read('native2350-v1/report.json')
    replay = read('replay2350-v1/report.json')
    negative = read('negative2350-v1/report.json')
    public = read('public2350-v1/report.json')
    final = read('complete-build-after2350-v1.json')
    retained = read('failed2350-v1-inputs/retention.json')
    archive = read('archive2350/HeptaTorch_Triangle_Write2350_Complete_Local_20261215.verification.json')
    contents = read('archive2350/HeptaTorch_Triangle_Write2350_Complete_Local_20261215.readback-verification.json')
    library = read('archive2350/library-byte-readback.json')
    ci = read('ci2350-observed-before-local-publication.json')
    source = '2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a'
    elf = 'f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e'
    need(build['status'] == 'PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY'
         and build['parent_mode'] == final['parent_mode'] == 'provided_exact_2330'
         and build['functions'] == 2350 and build['source']['sha256'] == source
         and build['native_sha256'] == elf and build['paired_artifacts'] == 133
         and build['complete_products_identical'] is True
         and build['complete_parent_inverse'] is True, 'complete two actual2350 cold builds')
    need(final['status'] == 'PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK'
         and final['source_sha256'] == source and final['native_sha256'] == elf
         and final['source_inverse_regenerated'] is True
         and final['original_reports_modified'] is False
         and final['complete_files_rechecked'] == len(final['inputs']) == 355
         and final['complete_reports_rechecked'] == len(final['reports']) == 9
         and final['counts'] == dict(coordinator_processes=4, native_processes=86, native_products=266),
         'all provided-parent sources, products and complete process records')
    need(native['build'] == native['post_execution_build'] == replay['build']
         and native['build']['complete_build_proof'] == final,
         'same whole build proof before and after all numerical execution')
    expected_counts = dict(cases=6660, bounded=5580, diagnostics=1080, native_success=6588,
        native_refused=72, write_prefix_rollbacks=6588, stale_refusals=6660,
        bounded_mismatches=0, diagnostic_mismatches=0)
    need(native['status'] == 'PASS_NATIVE_TRIANGLE_WRITE_FULL_DIFFERENTIAL'
         and native['counts'] == replay['counts'] == expected_counts
         and native['cases'] == replay['cases'] == 6660
         and native['native_executed'] is True
         and native['complete_write_population_parity_closed'] is True,
         'complete unchanged actual6660 population passed')
    need(len(native['sessions']) == 210 and all(x['exit_code'] == 0 and
         x['stdout_EOF'] is True and x['stderr_EOF'] is True for x in native['sessions']),
         'every native case and control process completed')
    for key, expected in [('frames', 52942), ('owner_observations', 46753), ('rollback_frames', 13375)]:
        need(native[key] == replay[key] == expected, 'all native and raw-reader counts agree: ' + key)
    need(replay['status'] == 'PASS_COMPLETE_TRIANGLE_WRITE_RAW_READBACK'
         and replay['complete_original_files'] == 69069
         and replay['complete_owner_bytes_read'] == 32681469072
         and replay['original_evidence_modified'] is False
         and replay['native_executed_by_reader'] is False
         and replay['torch_executed_by_reader'] is False, 'complete original Owner replay')
    need(negative['status'] == 'PASS_CHANGED_WRITE_PHYSICAL_BYTES_AND_COUNT_REJECTED'
         and negative['complete_original_files'] == 69069
         and negative['original_evidence_unchanged'] is True
         and len(negative['controls']) == 2
         and {x['kind'] for x in negative['controls']} == {'physical', 'counter'}
         and all(x['reader_exit_code'] == 1 and x['unchanged_private_files'] == 69068
                 for x in negative['controls']), 'both complete private-copy corruption refusals')
    need(public['status'] == 'PASS_ACTUAL_NATIVE_PUBLIC_WRITE_PROTOCOL48'
         and public['cases_count'] == public['successful_public_calls'] == 48
         and public['stale_public_errors'] == public['complete_owner_rollbacks'] == 48
         and public['frames'] == 241 and public['owner_snapshots'] == 240
         and public['source_sha256'] == source and public['native_sha256'] == elf
         and public['build_read'] == identity(work / 'complete-build-after2350-v1.json'),
         'all original public48 protocol cases on this exact image')
    processes = {}
    for phase in ('native', 'replay', 'negative', 'public', 'recheck'):
        directory = 'process-records/' + phase + '2350-v1'
        process = read(directory + '/process.json')
        need(process['exit_code'] == 0 and not process['timed_out']
             and process['stdout_EOF'] is True and process['stderr_EOF'] is True
             and process['source_sha256'] == source and process['native_sha256'] == elf,
             'actual completed phase: ' + phase)
        for channel in ('stdout', 'stderr'):
            path = work / directory / (channel + '.bin')
            observed = identity(path)
            need(observed == process[channel], 'complete actual stream: ' + phase + '/' + channel)
            evidence[str(path.relative_to(root))] = observed
        need(process['stderr']['bytes'] == 0, 'empty original phase stderr')
        processes[phase] = {k: v for k, v in process.items() if k != 'argv'}
    need(retained['status'] == 'PASS_ALL_FAILED_BUILD_INPUT_BYTES_RETAINED'
         and len(retained['inputs']) == 27
         and retained['native_qualification_claimed'] is False,
         'original failed compile is preserved separately')
    need(archive['status'] == 'PASS_ALL_MEMBERS_AND_ORIGINAL_PATHS'
         and archive['all_selected_bound_inputs_match'] is True
         and archive['all_original_path_hashes_sizes_modes_rechecked'] is True
         and archive['all_frozen_directory_censuses_unchanged'] is True
         and contents['status'] == 'PASS_ALL_CONTENT_OBJECTS_PATHS_AND_COMPLETE_GZIP_EOF'
         and contents['gzip_EOF_and_CRC_checked'] is True
         and contents['complete_path_mappings'] == archive['path_count'] == 208441
         and contents['complete_members'] == archive['complete_archive_members_read_back'] == 60542,
         'complete original evidence archived and fully read')
    need(library['status'] == 'PASS_ALL_PINNED_LIBRARY_BYTES_AND_IDENTITIES_RECHECKED'
         and library['all_bytes_compared'] is True
         and library['all_saved_and_materialized_xattrs_verified'] is True
         and library['files_verified'] == len(library['files']) == 5,
         'all five saved Library files retrieved byte for byte')
    saved = {x['file_name']: x for x in library['files']}
    for key in ('archive', 'manifest'):
        original = archive[key]
        actual = identity(Path(original['path']))
        need(all(actual[k] == original[k] == contents[key][k] for k in ('bytes', 'sha256')),
             'same whole preserved archive input')
        row = saved[Path(original['path']).name]
        need(all(actual[k] == row[k] for k in ('bytes', 'sha256')),
             'whole Library saved file matches verified archive')
    result = dict(schema='heptatorch.triangle-write-with-views2350.complete-local-qualification.v1',
        status='PASS_COMPLETE_LOCAL_TRIANGLE_WRITE2350_QUALIFICATION',
        image=dict(functions=2350, source_sha256=source, native_sha256=elf,
                   source_bytes=build['source']['bytes'], parent_mode=final['parent_mode']),
        build=dict(cold_builds=2, identical_products_per_build=133,
                   complete_files=355, complete_reports=9, **final['counts']),
        native=dict(status=native['status'], counts=expected_counts, complete_native_processes=210,
                    frames=native['frames'], owner_observations=native['owner_observations'],
                    rollback_frames=native['rollback_frames'], controls=native['controls'],
                    population_sha256=native['population_sha256']),
        replay={k: replay[k] for k in ('status', 'complete_original_files', 'complete_original_bytes',
            'complete_owner_bytes_read', 'native_executed_by_reader', 'torch_executed_by_reader',
            'original_evidence_modified')},
        negative=dict(status=negative['status'], complete_original_files=69069,
            original_evidence_unchanged=True, controls=[{k: v for k, v in x.items() if k != 'reader_argv'}
                                                      for x in negative['controls']]),
        public={k: public[k] for k in ('status', 'cases_count', 'successful_public_calls', 'frames',
            'owner_snapshots', 'stale_public_errors', 'complete_owner_rollbacks',
            'numerical_differential_qualified')},
        reference=dict(torch_version=native['reference']['torch_version'],
                       torch_git=native['reference']['torch_git'],
                       original_ci_run=49602555638, actual_torch_executed_this_local_run=False),
        processes=processes, independent_ci_observation=ci,
        archive=dict(**{k: contents[k] for k in ('archive', 'manifest', 'complete_members',
            'complete_content_objects', 'complete_path_mappings', 'complete_object_bytes',
            'complete_gzip_expanded_bytes', 'gzip_EOF_and_CRC_checked')},
            all_original_paths_rechecked=True, all_saved_bytes_and_xattrs_rechecked=True,
            library_files=[{k: v for k, v in row.items() if k != 'source_path'} for row in library['files']]),
        original_failed_compile=dict(retained=True, complete_bound_inputs=27,
            complete_bound_bytes=sum(x['bytes'] for x in retained['inputs']),
            original_status=retained['original_status'], original_report=retained['original_report']),
        additional_same_image_strided_gate='strided216-local-qualification.json',
        qualifications=dict(complete_frozen_write_population_parity=True,
            original_comparator_and_numeric_tolerances_unchanged=True,
            full_default_history_reconstructed_this_local_run=False,
            full_original35_executed=False, full_pytorch_rewrite_complete=False,
            write_autograd_qualified=False, native_oom_recovery_executed=False,
            version_overflow_executed=False, independent_ci_completed=False),
        complete_report_and_process_inputs=evidence,
        summary_native_executed=False, summary_torch_executed=False)
    for name, expected in evidence.items():
        need(identity(root / name) == expected, 'all full report and process inputs unchanged')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status=result['status'], output=identity(args.output)), sort_keys=True))


if __name__ == '__main__':
    main()
