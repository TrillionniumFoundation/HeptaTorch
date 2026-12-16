#!/usr/bin/env python3
"""Qualify fresh whole clone720 evidence on exact common2662, without tensor execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path('/data/heptatorch-26f138-clone720-common2662-v1')
REFERENCE = Path('/data/heptatorch-26f138-native-clone-retained720-v1/actual-reference-v1')
REFERENCE_SOURCE = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source')
SOURCE = '7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
NATIVE = '631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
POPULATION = '4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0'
GATE = ROOT / 'source/tests/rankn_clone_retain_grad_common_v1'
BASIS_SHA = '85609e8bdaf2fd60c55c473595a7c7e941ca31a1b88fe9a07612ec913af0a31c'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or pin(raw)['sha256'] == expected, 'complete immutable helper source')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, 'helper source unchanged while loading')
    return module


def terminal(originals, directory, require_success=True):
    status = originals.document(directory / 'status.json')
    read = originals.document(directory / 'read.json')
    if require_success:
        need(status['state'] == 'succeeded' and status['exit_code'] == 0
             and status['output_complete'] and status['log_bytes']['stderr']['stored'] == 0,
             'fresh reader actual durable successful terminal and complete streams')
    else:
        need(status['state'] in ('succeeded', 'failed', 'finalizing'),
             'preserved original native outer state; no running population accepted')
    need(read['job_id'] == status['job_id'], 'terminal and complete stream belong to same durable process')
    for name in ('stdout', 'stderr'):
        raw = originals.read(directory / (name + '.bin'))
        stream = read[name]
        need(stream['offset'] == 0 and stream['eof'] and stream['next_offset'] == stream['size'] == len(raw),
             'every available original durable output byte; missing bytes are not reconstructed')
        if 'log_bytes' in status:
            need(status['log_bytes'][name]['stored'] == len(raw), 'exact stored output extent')
        if 'bytes_hex' in stream:
            need(bytes.fromhex(stream['bytes_hex']) == raw, 'exact binary durable output receipt')
        elif 'text' in stream:
            need(stream['text'].encode() == raw, 'exact complete UTF-8 durable output receipt')
        else:
            raise ValueError('complete stream receipt requires original bytes')
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized complete original qualification')
    basis = load(HERE / 'basis-collect.py', 'complete_clone720_original_binding_helpers', BASIS_SHA)
    need(basis.REFERENCE == REFERENCE and basis.POPULATION == POPULATION, 'same full reference and cases helper')
    originals = basis.Originals()
    originals.tree(HERE)
    originals.tree(HERE.parents[2] / 'source-history')
    case_source = REFERENCE_SOURCE / 'tests/rankn_clone_retain_grad_v1/cases.py'
    need(pin(originals.read(case_source))['sha256'] == '6750da85152f3fff89f18fa7eb6a32bd14e240c630a3f42ad1098069ac39b0b7',
         'entire frozen original720 recipes')
    cases = load(case_source, 'common2662_complete_fixed_clone720_cases')
    recipes = cases.cases()
    need(len(recipes) == 720 and cases.digest(recipes) == POPULATION, 'entire unchanged720 population')
    reference = originals.document(REFERENCE / 'report.json')
    need(reference['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE720_REFERENCE'
         and reference['population_sha256'] == POPULATION
         and reference['private_before'] == reference['private_after']
         and reference['private_before']['installation_files'] == 17482
         and reference['private_before']['wheel_members'] == 12567
         and reference['actual_reference']['counts'] == dict(backward_error=0, backward_success=2880, error=0, success=720),
         'whole actual Torch reference and private official custody')
    originals.tree(REFERENCE)
    for path, expected in reference['inputs'].items():
        need(pin(originals.read(path)) == expected, 'all whole actual-reference input bytes')
    root, pure_root = ROOT / 'native720-v1', ROOT / 'pure720-v1'
    native, pure = originals.document(root / 'report.json'), originals.document(pure_root / 'report.json')
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL'
         and native['image'] == pure['image'] == 'common2662'
         and native['population_sha256'] == POPULATION and native['complete_population_attempted']
         and native['runtime_numerical_qualified'] is True and native['failures'] == [],
         'fresh complete common2662 native capture')
    need(pure['status'] == 'PASS_COMPLETE_CLONE720_RAW_READBACK'
         and pure['counts'] == native['counts'] and pure['sources'] == native['sources']
         and pure['reference'] == native['reference']
         and pure['build'] == pure['post_execution_build'] == native['build'] == native['post_execution_build'],
         'fresh entire common-image native and raw readback binding')
    build = native['build']
    need(build['image'] == 'common2662' and build['source_sha256'] == SOURCE
         and build['native_sha256'] == NATIVE and build['route'] == dict(clone=60020, retained=60025),
         'exact current common source, ELF and retained route')
    counts = basis.full_cases(originals, root, native, recipes, cases)
    need(counts['cases_attempted'] == counts['cases_completed'] == counts['full_agreements'] == 720
         and counts['backward_calls'] == counts['backward_success'] == counts['retention_calls']
             == counts['retention_success'] == 2880
         and counts['actual_mismatches'] == counts['capture_failures'] == counts['backward_refusals']
             == counts['retention_refusals'] == 0, 'all fresh720 numeric cases and2880 backward/retain operations')
    need(pure['files']['report.json'] == pin(originals.read(root / 'report.json'))
         and pure['files']['cases.jsonl.gz'] == native['complete_cases']
         and pure['complete_files_read'] == len(pure['files'])
         and pure['complete_file_bytes'] == sum(row['bytes'] for row in pure['files'].values()),
         'whole original transport and Owner file census')
    need(pure['complete_owner_logical_bytes'] == sum(row['owner_storage']['cumulative_raw_bytes']
                                                  for row in native['sessions']), 'full observed Owner-byte denominator')
    for key in ('frames', 'owner_observations', 'rollback_frames'):
        need(pure[key] == native[key] == sum(row[key] for row in native['sessions']), 'all exact process counters')
    need(all(row['exit_code'] == 0 and row['stdout_EOF'] and row['stderr_EOF']
             for row in native['sessions']), 'all720 original native child terminal exit0 and double EOF')
    for path, expected in native['sources'].items():
        need(pin(originals.read(path)) == expected, 'entire original native/pure producer unchanged')
    for phase in ('build-before', 'build-after'):
        originals.tree(root / phase)
        originals.tree(pure_root / phase)
    for path, expected in build['complete_build_recheck']['reports'].items():
        need(pin(originals.read(path)) == expected, 'every entire common source and build report')
    derivation = originals.document(GATE / 'common-gate-derivation.json')
    configuration = originals.document(GATE / 'common-image-configuration.json')
    need(derivation['status'] == 'PASS_COMPLETE_COMMON_CLONE720_GATE_INVERSE'
         and derivation['all_fifteen_complete_original_files_inverse']
         and derivation['original_execution_and_observer_byte_identical']
         and derivation['original_shared_owner_and_finish_unchanged']
         and derivation['redundant_reader_counter_removed']
         and not derivation['previous_image_qualification_transferred']
         and derivation['retained_route'] == dict(original_source_provenance=60024, selected_common_image=60025)
         and derivation['clone_route'] == 60020
         and configuration['source_sha256'] == SOURCE and configuration['native_sha256'] == NATIVE,
         'whole common gate derivation; unchanged numeric and Owner predicates')
    for name, expected in derivation['derived_files'].items():
        need(pin(originals.read(GATE / name)) == expected, 'every entire derived common gate source')
    basis.process(originals, ROOT / 'pure720-supervisor-v1', 0)
    negative_source = Path('/data/heptatorch-26f138-clone720-integrity-v1/source/tests/rankn_clone_retain_grad_integrity_v1/negative.py')
    need(pin(originals.read(negative_source))['sha256'] == '92add43b8453921ffc236665da883055fca191c94bbac3851f48dbb436ad740f',
         'complete unchanged generic full-corpus negative producer')
    negatives = {}
    for kind, reason in [('changed-count', 'all original counters independently reconstructed from every complete frame'),
                         ('changed-owner', 'exact raw Owner block digest and extent')]:
        directory = ROOT / ('negative-' + kind + '-v1')
        value = originals.document(directory / 'report.json')
        need(value['status'] == 'PASS_CHANGED_CLONE720_EVIDENCE_REJECTED'
             and value['image'] == 'common2662' and value['kind'] == kind and value['build'] == build
             and value['reference'] == native['reference'] and value['original_sources'] == native['sources']
             and value['original_files'] == pure['files']
             and value['complete_original_files'] == pure['complete_files_read']
             and value['complete_original_bytes'] == pure['complete_file_bytes']
             and value['expected_original_rejection'] == reason and len(value['exact_changed_files']) == 1
             and value['unchanged_files'] == pure['complete_files_read'] - 1
             and value['original_corpus_unchanged'] and value['private_corpus_only']
             and not value['runtime_internal_corruption_coverage'], 'fresh whole-corpus common-image reader rejection')
        child = basis.process(originals, directory, 1)
        need(reason.encode() in originals.read(directory / 'stderr.bin')
             and not (directory / 'replay/report.json').exists(), 'intended original predicate rejects without success report')
        basis.process(originals, ROOT / ('negative-' + kind + '-supervisor-v1'), 0)
        originals.tree(directory / 'replay')
        negatives[kind] = dict(report=pin(originals.read(directory / 'report.json')),
            changed_file=value['changed_file'], semantic_delta=value['semantic_delta'],
            expected_rejection=reason, process=child, complete_files=value['complete_original_files'])
    terminals = {name: terminal(originals, ROOT / 'terminal-receipts-v1' / name, name != 'native720') for name in
                 ('native720', 'pure720', 'negative-changed-count', 'negative-changed-owner')}
    native_outer = terminals['native720']
    native_terminal_confirmed = bool(native_outer.get('terminal_publication_confirmed')
        and type(native_outer.get('exit_code')) is int)
    native_output_complete = bool(native_outer.get('output_complete'))
    originals.tree(ROOT / 'terminal-receipts-v1')
    for path, expected in list(originals.files.items()):
        need(pin(originals.read(path)) == expected, 'every entire qualification input remains exact')
    report = dict(schema='heptatorch.clone720.common-complete-qualification.v1',
        status='PASS_COMPLETE_COMMON2662_CLONE720_NATIVE_PURE_AND_READER_NEGATIVES',
        source_sha256=SOURCE, native_sha256=NATIVE, population_sha256=POPULATION,
        counts=counts, frames=native['frames'], owner_observations=native['owner_observations'],
        rollback_frames=native['rollback_frames'], complete_native_files=pure['complete_files_read'],
        complete_native_file_bytes=pure['complete_file_bytes'], complete_owner_logical_bytes=pure['complete_owner_logical_bytes'],
        reference=reference['complete_reference_readback'], complete_originals=originals.files,
        complete_original_file_count=len(originals.files),
        complete_original_bytes=sum(row['bytes'] for row in originals.files.values()),
        full_corpus_reader_negatives=negatives, original_durable_terminals=terminals,
        all_original_native_sessions_terminal_exit0=True,
        native_outer_terminal_confirmed=native_terminal_confirmed,
        native_outer_exit_code=native_outer.get('exit_code'),
        native_outer_durable_state=native_outer['state'],
        native_outer_output_complete=native_output_complete,
        native_outer_log_gap_preserved=not native_output_complete,
        fresh_pure_does_not_reconstruct_missing_outer_logs=True,
        archival_scope='Whole common-image primary reports, cases, producer sources, build reports and terminal streams. '
                       'Raw Owner CAS remains at original desktop paths; complete inventories and actual full readback are archived.',
        owner_cas_raw_bytes_archived=False, original_populations_unchanged=True, native_evidence_unchanged=True,
        runtime_numerical_qualified=True, qualification_exact_image_only=True,
        dtype_ids=[0], ranks=[5, 64], direct_contiguous_leaf_parent_only=True,
        retained_route=60025, clone_route=60020, create_graph=False,
        complete_shared_owner_predicates_unchanged=True, duplicate_reader_counter_removed=True,
        previous_image_qualification_transferred=False, host_tensor_arithmetic=False,
        native_executed_by_this_binding=False, runtime_internal_corruption_coverage=False,
        common_image_qualified=True, full_pytorch_rewrite_complete=False, graph_chaining_qualified=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'complete_native_files',
        'complete_owner_logical_bytes', 'complete_original_file_count', 'complete_original_bytes')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
