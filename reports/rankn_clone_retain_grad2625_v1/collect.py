#!/usr/bin/env python3
"""Bind complete clone720 native, pure, negative and preserved failure originals."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys

PREFIX = '/data/heptatorch-26f138-'
READBACK = Path(PREFIX + 'clone720-readback-v2')
REFERENCE = Path(PREFIX + 'native-clone-retained720-v1/actual-reference-v1')
REFERENCE_SOURCE = Path(PREFIX + 'native-clone-retained720-v1/source')
POPULATION = '4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0'
SOURCE = '4a1e3106ad1b8d2af2850f69b21826a9158c1d4ac8bd5157c84613bb93fac30d'
NATIVE = '311d92482d0831b4443be781e590b2baf0ce18f3d1c83a6ae5a29b550c4335e0'
COUNT_FIELDS = ('clone_constructions', 'retention_calls', 'retention_success', 'retention_refusals',
    'backward_calls', 'backward_success', 'backward_refusals', 'mutation_calls', 'gradient_clear_calls',
    'complete_frame_rollback_attempts', 'stale_refusals')


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


class Originals:
    def __init__(self):
        self.files = {}

    def read(self, path):
        path = Path(path)
        need(path.is_file() and not path.is_symlink(), 'ordinary complete original file')
        path = path.resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        need(all(getattr(before, key) == getattr(after, key) for key in
             ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))
             and len(raw) == before.st_size, 'complete stable original read')
        need(self.files.setdefault(str(path), pin(raw)) == pin(raw), 'complete original remains unchanged')
        return raw

    def document(self, path):
        return json.loads(self.read(path))

    def tree(self, root):
        for path in sorted(Path(root).rglob('*')):
            need(not path.is_symlink(), 'ordinary original evidence tree')
            if path.is_file():
                self.read(path)


def process(originals, directory, exit_code):
    directory = Path(directory)
    value = originals.document(directory / 'process.json')
    need(value['exit_code'] == exit_code and value['stdout_EOF'] and value['stderr_EOF'],
         'actual child terminal status and both complete streams')
    for name in ('stdout', 'stderr'):
        need(pin(originals.read(directory / (name + '.bin'))) == value[name], 'whole original terminal stream')
    if exit_code == 0:
        need(value['stderr']['bytes'] == 0, 'successful child has no hidden stderr')
    return value


def full_cases(originals, root, report, recipes, cases):
    stream = Path(root) / 'cases.jsonl.gz'
    need(pin(originals.read(stream)) == report['complete_cases'], 'whole original compressed native stream')
    counts = dict(cases_attempted=0, cases_completed=0, full_agreements=0, actual_mismatches=0,
                  capture_failures=0, **{name: 0 for name in COUNT_FIELDS})
    with gzip.open(stream, 'rb') as native, gzip.open(REFERENCE / 'reference/cases.jsonl.gz', 'rb') as oracle:
        for index, (line, actual_line, recipe, session) in enumerate(itertools.zip_longest(
                native, oracle, recipes, report['sessions'])):
            need(index < 720 and all(value is not None for value in (line, actual_line, recipe, session)),
                 'every ordered original720 native and actual row')
            row, actual = json.loads(line), json.loads(actual_line)
            need(row['directory'] == session['directory'] == 'case-%04d' % index
                 and row['session'] == session and row['recipe_sha256'] == cases.digest(recipe)
                 and row['actual_reference_sha256'] == cases.digest(actual)
                 and actual['recipe'] == recipe and actual['actual_torch_executed'] is True,
                 'entire case, actual reference and session identity')
            counts['cases_attempted'] += 1
            if row.get('status') == 'FAIL_CLONE720_NATIVE_CAPTURE':
                counts['capture_failures'] += 1
                continue
            counts['cases_completed'] += 1
            counts['full_agreements'] += int(not row['actual_differences'])
            counts['actual_mismatches'] += len(row['actual_differences'])
            for name in COUNT_FIELDS:
                counts[name] += row[name]
            need(len(row['backward']) == 4 and row['all_owners_reclaimed'], 'all original steps and lifetime outcome')
    need(counts == report['counts'] and counts['cases_attempted'] == 720, 'all full original counters reconstructed')
    originals.read(stream)
    return counts


def positive(originals, name, root, pure_root, recipes, cases):
    native, pure = originals.document(root / 'report.json'), originals.document(pure_root / 'report.json')
    need(native['population_sha256'] == POPULATION and native['complete_population_attempted']
         and native['failures'] == [] and native['counts']['cases_completed'] == 720,
         'entire completed native population')
    need(pure['status'] == 'PASS_COMPLETE_CLONE720_RAW_READBACK'
         and pure['counts'] == native['counts'] and pure['sources'] == native['sources']
         and pure['reference'] == native['reference']
         and pure['build'] == pure['post_execution_build'] == native['build'] == native['post_execution_build'],
         'complete exact source, build, reference, producer and raw replay binding')
    counts = full_cases(originals, root, native, recipes, cases)
    need(pure['files']['report.json'] == pin(originals.read(root / 'report.json'))
         and pure['files']['cases.jsonl.gz'] == native['complete_cases']
         and pure['complete_files_read'] == len(pure['files'])
         and pure['complete_file_bytes'] == sum(row['bytes'] for row in pure['files'].values()),
         'complete evidence inventory and byte denominator')
    need(pure['complete_owner_logical_bytes'] == sum(row['owner_storage']['cumulative_raw_bytes']
                                                   for row in native['sessions']), 'all720 actual storage-byte counters')
    for key in ('frames', 'owner_observations', 'rollback_frames'):
        need(pure[key] == native[key] == sum(row[key] for row in native['sessions']), 'every process counter')
    for path, expected in native['sources'].items():
        need(pin(originals.read(path)) == expected, 'whole original producers remain exact')
    for phase in ('build-before', 'build-after'):
        originals.tree(root / phase)
        originals.tree(pure_root / phase)
    originals.read(pure_root / 'single-counter-reader-proof.json')
    originals.read(READBACK / (name + '-reader-derivation-v2.json'))
    process(originals, READBACK / (name + '-supervisor-v2'), 0)
    return native, pure, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized complete-original qualification binding')
    args.output.mkdir(parents=True, exist_ok=False)
    originals = Originals()
    originals.read(Path(__file__).resolve())
    case_source = REFERENCE_SOURCE / 'tests/rankn_clone_retain_grad_v1/cases.py'
    need(pin(originals.read(case_source))['sha256'] == '6750da85152f3fff89f18fa7eb6a32bd14e240c630a3f42ad1098069ac39b0b7',
         'entire frozen original720 recipes')
    spec = importlib.util.spec_from_file_location('qualification_original_clone720_cases', case_source)
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    recipes = cases.cases()
    need(len(recipes) == 720 and cases.digest(recipes) == POPULATION, 'unchanged complete population')
    reference = originals.document(REFERENCE / 'report.json')
    need(reference['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE720_REFERENCE'
         and reference['population_sha256'] == POPULATION
         and reference['private_before'] == reference['private_after']
         and reference['private_before']['installation_files'] == 17482
         and reference['private_before']['wheel_members'] == 12567
         and reference['actual_reference']['counts'] == dict(backward_error=0, backward_success=2880, error=0, success=720),
         'full actual Torch720 with complete private and official custody')
    originals.tree(REFERENCE)
    for path, expected in reference['inputs'].items():
        need(pin(originals.read(path)) == expected, 'all actual-reference producer and custody inputs')
    baseline_root = Path(PREFIX + 'clone720-gates-draft03/baseline2611-v1')
    candidate_root = Path(PREFIX + 'clone720-gates-draft04/native2625-v1')
    baseline, baseline_pure, baseline_counts = positive(originals, 'baseline2611', baseline_root,
        READBACK / 'baseline2611-pure-v2', recipes, cases)
    native, pure, counts = positive(originals, 'candidate2625', candidate_root,
        READBACK / 'candidate2625-pure-v2', recipes, cases)
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL'
         and native['runtime_numerical_qualified'] is True and counts['full_agreements'] == 720
         and counts['backward_success'] == counts['retention_success'] == 2880
         and counts['actual_mismatches'] == counts['capture_failures'] == counts['backward_refusals']
             == counts['retention_refusals'] == 0
         and native['build']['source_sha256'] == SOURCE and native['build']['native_sha256'] == NATIVE
         and native['build']['route'] == dict(clone=60020, retained=60024), 'exact independently qualified2625 scope')
    need(baseline['status'] == 'OPEN_COMPLETE_OLD2611_CLONE_RETAINED_DIFFERENTIAL'
         and baseline['runtime_numerical_qualified'] is False and baseline_counts['full_agreements'] == 0
         and baseline_counts['actual_mismatches'] == 21600 and baseline_counts['backward_refusals'] == 960
         and baseline_counts['retention_refusals'] == 1440, 'all original baseline differences preserved')
    negatives = {}
    for kind, reason in [('changed-count', 'all original counters independently reconstructed from every complete frame'),
                         ('changed-owner', 'exact raw Owner block digest and extent')]:
        directory = READBACK / ('negative-' + kind + '-v2')
        negative = originals.document(directory / 'report.json')
        need(negative['status'] == 'PASS_CHANGED_CLONE720_EVIDENCE_REJECTED'
             and negative['kind'] == kind and negative['build'] == native['build']
             and negative['original_files'] == pure['files']
             and negative['complete_original_files'] == pure['complete_files_read']
             and negative['expected_original_rejection'] == reason
             and len(negative['exact_changed_files']) == 1
             and negative['unchanged_files'] == pure['complete_files_read'] - 1
             and negative['original_corpus_unchanged'] and negative['private_corpus_only']
             and not negative['runtime_internal_corruption_coverage'], 'full corpus and one intended reader rejection')
        child = process(originals, directory, 1)
        need(reason.encode() in originals.read(directory / 'stderr.bin')
             and not (directory / 'replay/report.json').exists(), 'original predicate rejects without success report')
        process(originals, READBACK / ('negative-' + kind + '-supervisor-v2'), 0)
        originals.read(directory / 'complete-negative-source-inverse.json')
        originals.read(directory / 'single-counter-reader-derivation.json')
        originals.tree(directory / 'replay')
        negatives[kind] = dict(report=pin(originals.read(directory / 'report.json')),
            changed_file=negative['changed_file'], semantic_delta=negative['semantic_delta'],
            expected_rejection=reason, process=child, complete_files=negative['complete_original_files'])
    failures = {}
    for image in ('baseline2611-v1', 'native2622-v1'):
        root = Path(PREFIX + 'clone720-gates-draft02') / image
        report = originals.document(root / 'report.json')
        values = full_cases(originals, root, report, recipes, cases)
        need(values['cases_attempted'] == 720 and values['cases_completed'] == 600
             and values['capture_failures'] == 120 and values['backward_refusals'] == 720,
             'original fullattempt observer failure and genuine backward refusals remain distinct')
        for phase in ('build-before', 'build-after'):
            originals.tree(root / phase)
        failures['draft02-' + image] = dict(status=report['status'], counts=values,
            complete_attempts=720, report=pin(originals.read(root / 'report.json')))
    for image in ('baseline2611-v1', 'native2622-v1'):
        root = Path(PREFIX + 'clone720-gates-draft01') / image
        need(not (root / 'report.json').exists(), 'partial capture never becomes a complete report')
        originals.read(root / 'cases.jsonl.gz')
        originals.tree(root / 'build-before')
        failures['draft01-' + image] = dict(status='PARTIAL_CAPTURE_FAILURE_CANCELLED',
            complete_population_claimed=False, complete_report_exists=False,
            original_partial_case_stream=pin(originals.read(root / 'cases.jsonl.gz')))
    process(originals, Path(PREFIX + 'clone720-gates-draft03/baseline2611-pure-supervisor-v1'), 1)
    originals.tree(Path(PREFIX + 'clone720-gates-draft03/baseline2611-pure-v1'))
    failures['baseline-pure-v1'] = dict(status='ORIGINAL_COMPLETE_READER_COUNTER_FAILURE',
        original_error='exact original lossless storage population', native_and_oracle_modified=False)
    originals.tree(READBACK / 'original-terminal-receipts')
    originals.tree(READBACK / 'completion-terminal-receipts-v2')
    for name in ('baseline2611-pure-v2', 'candidate2625-pure-v2',
                 'negative-changed-count-v2', 'negative-changed-owner-v2'):
        terminal = originals.document(READBACK / 'completion-terminal-receipts-v2' / name / 'status.json')
        need(terminal['state'] == 'succeeded' and terminal['exit_code'] == 0
             and terminal['output_complete'] and terminal['log_bytes']['stderr']['stored'] == 0,
             'all four actual durable terminal completions')
    for draft in ('draft01', 'draft02', 'draft03'):
        for path in sorted(Path(PREFIX + 'clone720-gates-' + draft).glob('*.json')):
            originals.read(path)
    for path in READBACK.glob('*-preflight.json'):
        originals.read(path)
    originals.tree(READBACK / 'source')
    for report in (native, baseline):
        for path, expected in report['build']['complete_build_recheck']['reports'].items():
            need(pin(originals.read(path)) == expected, 'every complete original source and build report')
    for path, expected in list(originals.files.items()):
        need(pin(originals.read(path)) == expected, 'all entire preserved originals remain unchanged')
    report = dict(schema='heptatorch.clone720.complete-qualification.v1',
        status='PASS_COMPLETE_CLONE720_NATIVE_PURE_AND_READER_NEGATIVES',
        source_sha256=SOURCE, native_sha256=NATIVE, population_sha256=POPULATION,
        counts=counts, frames=native['frames'], owner_observations=native['owner_observations'],
        rollback_frames=native['rollback_frames'], complete_native_files=pure['complete_files_read'],
        complete_native_file_bytes=pure['complete_file_bytes'], complete_owner_logical_bytes=pure['complete_owner_logical_bytes'],
        original_baseline=dict(counts=baseline_counts, frames=baseline['frames'],
            owner_observations=baseline['owner_observations'], rollback_frames=baseline['rollback_frames'],
            complete_native_files=baseline_pure['complete_files_read'],
            complete_owner_logical_bytes=baseline_pure['complete_owner_logical_bytes']),
        reference=reference['complete_reference_readback'], complete_originals=originals.files,
        complete_original_file_count=len(originals.files),
        complete_original_bytes=sum(row['bytes'] for row in originals.files.values()),
        original_failures_preserved=failures, full_corpus_reader_negatives=negatives,
        archival_scope='Whole primary reports, case streams, producer sources, build reports and terminal streams. '
                       'Raw Owner CAS remains at original desktop paths; complete file inventories are included.',
        owner_cas_raw_bytes_archived=False, original_populations_unchanged=True, native_evidence_unchanged=True,
        runtime_numerical_qualified=True, qualification_exact_image_only=True,
        dtype_ids=[0], ranks=[5, 64], direct_contiguous_leaf_parent_only=True,
        retained_route=60024, clone_route=60020, create_graph=False,
        complete_shared_owner_predicates_unchanged=True, duplicate_reader_counter_removed=True,
        host_tensor_arithmetic=False, native_executed_by_this_binding=False,
        runtime_internal_corruption_coverage=False, common_image_qualified=False,
        full_pytorch_rewrite_complete=False, graph_chaining_qualified=False)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'complete_native_files',
        'complete_owner_logical_bytes', 'complete_original_file_count', 'complete_original_bytes')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
