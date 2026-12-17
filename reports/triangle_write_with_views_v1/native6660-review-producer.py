#!/usr/bin/env python3
"""Read all frozen 2350 observations and recount them using the original comparator.

This never launches the native runtime or PyTorch. It summarizes a completed
native capture; independent raw Owner replay and negative controls have their
own producers and are deliberately outside this report's qualification.
"""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

BASE = Path('/workspace/scratch/26f138161a0c')
REPO = BASE / 'HeptaTorch'
NATIVE = BASE / 'triangle_write_with_views_work/native2350-v1'
REFERENCE = BASE / 'triangle_write_work/actual-reference-ci-49602555638/complete-reference/evidence/write-reference'
BUILD = BASE / 'triangle_write_with_views_work/paired2350-v2'
HERE = Path(__file__).resolve().parent
SOURCE_SHA = '2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a'
NATIVE_SHA = 'f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e'
POPULATION_SHA = '69f8200e767b15b031165c731d3c3d7d365a7017bf4d838d276e34305cd90994'
EXPECTED_COUNTS = dict(cases=6660, bounded=5580, diagnostics=1080,
    native_success=6588, native_refused=72, write_prefix_rollbacks=6588,
    stale_refusals=6660, bounded_mismatches=0, diagnostic_mismatches=0)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'ordinary complete input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in fields), 'stable complete input: ' + str(path))
    return raw


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and
         sys.flags.dont_write_bytecode, 'unoptimized Python -I -S -B')
    need(not (NATIVE / 'failure.json').exists(), 'no native terminal failure')
    report_raw = read(NATIVE / 'report.json')
    records_raw = read(NATIVE / 'cases.jsonl')
    need(records_raw.endswith(b'\n'), 'complete terminal observation record')
    report = json.loads(report_raw)
    need(report['status'] == 'PASS_NATIVE_TRIANGLE_WRITE_FULL_DIFFERENTIAL', 'native completed')
    need(report['actual_torch_comparison'] and report['native_executed'], 'real capture with actual reference')
    need(report['build'] == report['post_execution_build'], 'complete before and after build binding')
    need(report['build']['source_sha256'] == SOURCE_SHA and
         report['build']['native_sha256'] == NATIVE_SHA and
         report['build']['functions'] == 2350, 'exact repaired 2350 image')
    original = module('independent_complete_native2350_census',
        REPO / 'tests/rankn_triangle_write_overlap_v1/native.py')
    derivation = module('independent_complete_native2350_derivation',
        REPO / 'tests/rankn_triangle_write_overlap_v1/derive.py')
    need(derivation.derive('native')[1] == report['source_derivation'],
         'whole frozen native producer source inverse')
    recipes = original.cases.cases()
    need(len(recipes) == 6660 and original.cases.digest(recipes) == POPULATION_SHA,
         'whole original frozen 6660 population')
    actual, reference_proof = original.reader.read(REFERENCE, recipes)
    need(reference_proof == report['reference'], 'entire actual reference reader result')
    lines = records_raw.splitlines()
    need(len(lines) == len(recipes) == len(actual), 'all native and reference rows')
    totals = Counter()
    observed_categories = Counter()
    observed_dtypes = Counter()
    status_counts = Counter()
    session_counts = Counter()
    raw_bool_cases = 0
    unchanged_errors = 0
    version_increments = 0
    diagnostic_successes = 0
    for recipe, expected, line in zip(recipes, actual, lines):
        row = json.loads(line)
        need(row['id'] == recipe['id'] == expected['id'], 'complete original row order')
        need(row['recipe_sha256'] == original.cases.digest(recipe) and
             row['actual_reference_sha256'] == original.cases.digest(expected),
             'whole recipe and whole original actual row identity')
        need(row['bounded_contract'] is recipe['bounded_contract'], 'unchanged population classification')
        need(row['actual_torch_comparison'] and row['all_owners_reclaimed'] and
             row['no_added_public_reference'], 'actual comparison and retained owner invariants')
        difference = original.compare(recipe, row['before'], row['after'], expected,
            row['native_status'], row['construction'])
        need(difference == row['differences'] == [], 'original complete comparator: ' + row['id'])
        succeeded = row['native_status'] == 0
        need(succeeded is (expected['outcome']['status'] == 'success'), 'actual native status')
        need(row['returned_existing_destination'] is succeeded, 'existing destination result')
        single = dict(cases=1, bounded=int(recipe['bounded_contract']),
            diagnostics=int(not recipe['bounded_contract']), native_success=int(succeeded),
            native_refused=int(not succeeded), write_prefix_rollbacks=int(succeeded),
            stale_refusals=1, bounded_mismatches=0, diagnostic_mismatches=0)
        need(single == row['counts'], 'independently reconstructed complete per-case counts')
        totals.update(single)
        observed_categories[recipe['category']] += 1
        observed_dtypes[str(recipe['input']['dtype'])] += 1
        status_counts[str(row['native_status'])] += 1
        session_counts[row['session']] += 1
        raw_bool_cases += int(recipe['raw_bool'])
        if succeeded:
            need(row['after']['destination']['version'] == row['before']['destination']['version'] + 1,
                 'one actual successful write Version increment')
            version_increments += 1
            diagnostic_successes += int(not recipe['bounded_contract'])
        else:
            need(row['before'] == row['after'], 'actual refused write retains entire observed state')
            unchanged_errors += 1
    need(dict(totals) == EXPECTED_COUNTS == report['counts'], 'all exact native and independently recomputed counts')
    need(raw_bool_cases == 576 and unchanged_errors == 72 and diagnostic_successes == 1008,
         'full dirty Bool and previous diagnostic population retained')
    coverage = original.cases.coverage(recipes)
    need(coverage == report['coverage'], 'original full coverage')
    sessions = report['sessions']
    need(len(sessions) == 210 and {x['directory'] for x in sessions} == set(session_counts) | {'controls'},
         'all 209 case processes and one controls process')
    for value in sessions:
        need(value['exit_code'] == 0 and value['stdout_EOF'] and value['stderr_EOF'],
             'all complete process termination records')
    session_totals = {key: sum(x[key] for x in sessions) for key in
                      ('frames', 'owner_observations', 'rollback_frames')}
    need(session_totals == dict(frames=52942, owner_observations=46753, rollback_frames=13375)
         and all(report[key] == value for key, value in session_totals.items()), 'all native process totals')
    build_proof = report['build']['complete_build_proof']
    checked_build = {}
    for group in ('inputs', 'reports'):
        for name, expected in build_proof[group].items():
            observed = identity(read(Path(name)))
            need(observed == expected, 'whole currently unchanged bound build file: ' + name)
            need(name not in checked_build or checked_build[name] == observed, 'one complete build identity')
            checked_build[name] = observed
    need(len(checked_build) == build_proof['complete_files_rechecked'] == 355,
         'complete provided-parent build file census')
    need(len(build_proof['reports']) == build_proof['complete_reports_rechecked'] == 9,
         'all complete bound reports')
    current_sources = {}
    for name, expected in report['sources'].items():
        raw = read(REPO / name)
        need(hashlib.sha256(raw).hexdigest() == expected and
             raw == read(NATIVE / 'producer' / name), 'whole original producer snapshot: ' + name)
        current_sources[name] = identity(raw)
    need(read(NATIVE / 'report.json') == report_raw and read(NATIVE / 'cases.jsonl') == records_raw,
         'native report and all 6660 case records unchanged after full read')
    need(not (NATIVE / 'failure.json').exists(), 'no late native terminal failure')
    result = dict(
        schema='heptatorch.triangle-write-with-views2350.complete-native-census.v1',
        status='PASS_COMPLETE_NATIVE2350_ORIGINAL_COMPARATOR_AND_INDEPENDENT_CENSUS',
        summary_native_executed=False, summary_torch_executed=False,
        original_native_capture_executed=True, actual_torch_reference_compared=True,
        second_independent_numerical_oracle_claimed=False,
        native_gate_status=report['status'], source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA,
        functions=2350, population_sha256=POPULATION_SHA, counts=dict(totals),
        diagnostic_successes_previously_open=diagnostic_successes,
        dirty_bool_cases=raw_bool_cases, all_successful_destination_version_increments=version_increments,
        complete_unchanged_error_states=unchanged_errors,
        original_comparator_invocations=6660, changed_or_skipped_oracle_rows=0,
        changed_case_classifications=0, original_native_source_inverse=report['source_derivation']['status'],
        native_status_counts=dict(status_counts), categories=dict(observed_categories),
        dtype_counts=dict(observed_dtypes), coverage=coverage,
        process_summary=dict(processes=210, all_exit_zero=True, all_stdout_EOF=True,
                             all_stderr_EOF=True, **session_totals),
        controls=report['controls'],
        build=dict(parent_mode=build_proof['parent_mode'],
            complete_files_read=355, complete_reports_read=9,
            complete_producers_and_capture_snapshots_read=len(current_sources),
            before_after_identical=True, counts=build_proof['counts']),
        full_original_regression_executed=False, full_pytorch_rewrite_complete=False,
        autograd_qualified=False, resize_or_dtype_conversion_qualified=False,
        native_external_host_buffer_aliasing_qualified=False, native_oom_recovery_executed=False,
        version_overflow_executed=False, python_exception_type_message_parity_qualified=False,
        raw_owner_replay_qualification='separate producer and report; excluded from this summary',
        negative_controls_qualification='separate producer and report; excluded from this summary',
        evidence=dict(native_report=identity(report_raw), native_cases=identity(records_raw),
            actual_observations=reference_proof['observations'],
            actual_reference_report=reference_proof['reference_report'],
            paired_build_report=report['build']['paired_build_report'],
            source=identity(read(BUILD / 'native-first/runtime.hepta')),
            native_elf=identity(read(BUILD / 'native-first/heptatorch')),
            summary_producer=identity(read(Path(__file__)))),
        original_sources_modified=False)
    target = HERE / 'result.json'
    raw = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    with target.open('xb') as f:
        f.write(raw)
    need(read(target) == raw, 'complete summary written and reread')
    print(json.dumps(dict(status=result['status'], counts=result['counts'],
        original_comparator_invocations=6660, complete_build_files_read=355,
        report=identity(raw), path=str(target)), sort_keys=True))


if __name__ == '__main__':
    main()
