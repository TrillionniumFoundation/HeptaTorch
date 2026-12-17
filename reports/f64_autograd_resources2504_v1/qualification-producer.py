#!/usr/bin/env python3
"""Fully read and join the frozen nine-case 2504 allocation qualification."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

ROOT = Path('/data/heptatorch-26f138-f64ad2504-resources-v2')
CANDIDATE = Path('/data/heptatorch-26f138-f64-autograd-retained2504-candidate01')
SOURCE = 'f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
IMAGE = 'f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'
READER = Path('/data/heptatorch-26f138-f64ad597-retained2504-v1/source/tests/f64_autograd_retained_numerical_v1/admission.py')
READER_SHA = '997761e6a0c76ddddadb1db96c7132ea1a1b8c2454ece0689f9706eb1792aacf'
ENGINE_SHA = '390ca85b3bbe77d7a57d560b222681a17f1ea5e774e704232163694741ef8d3b'
COUNTS = dict(cases=9, actual_allocation_refusals=9, complete_backwards=27, frames=1369,
              owner_reads=3822, resource_rollbacks=9, complete_owner_bytes=2665378512)


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with Path(path).open('xb') as stream:
        stream.write((json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


class WholeFiles:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        first = path.lstat()
        need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), 'ordinary complete file: ' + str(path))
        raw = path.read_bytes()
        last = path.lstat()
        physical = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
        need(physical(first) == physical(last), 'stable entire file read: ' + str(path))
        pin = dict(**identity(raw), mode=stat.S_IMODE(last.st_mode))
        if expected is not None:
            need(set(expected) <= set(pin) and all(pin[key] == value for key, value in expected.items()),
                 'complete bound original identity: ' + str(path))
        need(str(path) not in self.records or self.records[str(path)] == pin, 'original file unchanged: ' + str(path))
        self.records[str(path)] = pin
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for path, pin in list(self.records.items()):
            self.read(path, pin)


def terminal(row, expected_status, expected_exit, expected_stderr):
    status, streams = row['status'], row['streams']
    need(status['state'] == expected_status and status['exit_code'] == expected_exit
         and status['output_complete'] is True and status['output_durable'] is True
         and status['terminal_publication_confirmed'] is True and status['cancelled'] is False
         and status['timed_out'] is False and status['automatic_retry'] is False,
         'authoritative original process terminal state and durable complete logs')
    need(streams['job_id'] == status['job_id'], 'same actual process for both full streams')
    decoded = {}
    for channel in ('stdout', 'stderr'):
        stream = streams[channel]
        raw = bytes.fromhex(stream['bytes_hex'])
        need(stream['offset'] == 0 and stream['eof'] is True
             and stream['next_offset'] == stream['size'] == len(raw)
             and stream['text'].encode() == raw
             and status['log_bytes'][channel] == dict(seen=len(raw), stored=len(raw))
             and status['log_synced'][channel] is True and status['log_truncated'][channel] is False
             and status['log_errors'][channel] is None, 'complete original process stream to EOF')
        decoded[channel] = raw
    need(len(decoded['stderr']) == expected_stderr, 'entire expected original stderr length')
    return decoded


def census(root, files):
    root = Path(root).resolve(strict=True)
    paths = sorted(root.rglob('*'))
    need(all(not path.is_symlink() for path in paths), 'no hidden symlink in original census')
    rows = {}
    for path in paths:
        need(path.is_dir() or path.is_file(), 'only original directories and ordinary files')
        if path.is_file():
            files.read(path)
            rows[path.relative_to(root).as_posix()] = files.records[str(path)]
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--processes', type=Path, default=ROOT / 'actual-processes.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'qualification-v3')
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized whole qualification reader')
    args.output.mkdir(parents=True, exist_ok=False)
    files = WholeFiles()
    files.read(Path(__file__).resolve())
    native_root, pure_root = args.root / 'native-v1', args.root / 'pure-v1'
    n = files.json(native_root / 'report.json')
    p = files.json(pure_root / 'report.json')
    need(n['status'] == 'PASS_NATIVE_F64_AD2504_NINE_RESOURCE_RECOVERIES'
         and p['status'] == 'PASS_COMPLETE_F64_AD2504_RESOURCE_RAW_READBACK'
         and p['original_native_status'] == n['status'], 'actual native and independent full pure gates passed')
    need(n['mode'] == 'native' and n['native_executed'] is True
         and p['mode'] == 'replay' and p['native_executed'] is False
         and p['prlimit_executed_by_reader'] is False, 'actual execution separated from raw-only replay')
    for report in (n, p):
        need(report['failures'] == report['numerical_failures'] == []
             and report['counts'] == COUNTS and report['Torch_executed'] is False
             and report['host_expected_values_computed'] is False
             and report['complete_original_numerical_predicates_unchanged'] is True
             and report['complete_source_and_products_unchanged'] is True
             and report['original_evidence_modified'] is False
             and report['internal_specific_allocation_instruction_qualified'] is False
             and report['failed_PyTorch_backward_atomicity_qualified'] is False,
             'all original resource and numerical predicates, explicit bounded scope')
        for path, pin in report['inputs'].items():
            files.read(path, pin)
    for key in ('plan', 'source_proof', 'reference_report', 'complete_reference_inventory',
                'results', 'sessions', 'numerical_summary', 'build_before', 'build_after'):
        need(n[key] == p[key], 'whole original native/pure equality: ' + key)
    need(n['build_before'] == n['build_after'], 'all cold products and inverses unchanged')
    for root in (native_root, pure_root):
        need(files.json(root / 'build-before.json') == files.json(root / 'build-after.json') == n['build_before'],
             'complete before/after build record identities')
        need(files.json(root / 'source-proof.json') == n['source_proof'], 'whole recorded source inverse and helpers')
    plan = files.json(args.root / 'source/tests/f64_autograd_resources2504_v1/plan.json',
                      dict(bytes=5026, sha256='5d22648120e0ad9de245a3f80e9cdba6853ad9667bd5a29a525217970365112d'))
    need(plan == n['plan'] and [row['index'] for row in plan['selected']] == [25, 150, 236, 348]
         and all(row['shape'] == [] for row in plan['selected'])
         and plan['selected_before_native_resource_execution'] is True,
         'unchanged exact four original scalar fixtures and fixed nine-case population')
    need(n['source_proof']['unchanged_original_engine_sha256'] == ENGINE_SHA,
         'complete original numerical engine, lifecycle and old-gradient predicates unchanged')
    source_dir = args.root / 'source/tests/f64_autograd_resources2504_v1'
    source_pins = census(source_dir, files)
    correction = files.json(source_dir / 'source-correction.json')
    old_dir = Path(correction['original_failed_source_directory'])
    old = files.read(old_dir / 'run.py', correction['original'])
    new = files.read(source_dir / 'run.py', correction['derived'])
    before, after = correction['edit']['before'].encode(), correction['edit']['after'].encode()
    need(correction['edit']['count'] == old.count(before) == new.count(after) == 1
         and old.replace(before, after) == new and new.replace(after, before) == old,
         'complete one-edit import-path correction and exact original source inverse')
    for name in source_pins:
        if name not in ('source-correction.json', 'run.py'):
            need(files.read(old_dir / name) == files.read(source_dir / name), 'every other original source byte preserved')

    actual_inventory = census(native_root, files)
    need(actual_inventory == p['original_inventory'] and len(actual_inventory) == p['complete_original_files'] == 762
         and sum(row['bytes'] for row in actual_inventory.values()) == p['complete_original_physical_bytes'] == 9981160,
         'every original native file, exact physical bytes and mode fully read')
    need(len(n['results']) == len(n['sessions']) == 9, 'exact nine complete children')
    cases, kernel_files = [], 0
    for index, (row, session, definition) in enumerate(zip(n['results'], n['sessions'], plan['cases'])):
        need(row['index'] == index and row['status'] == 'PASS'
             and row['result']['accepted'] is True and row['result']['backward_calls'] == 3
             and row['result']['complete_lifecycle_and_generator'] is True
             and row['result']['complete_old_nonleaf_gradients_preserved'] is True
             and row['result']['freed_backward_status'] == 5
             and row['all_graph_and_held_gradients_reclaimed'] is True
             and row['all_eight_tables_before'] == row['all_eight_tables_after'],
             'all original numerical, retained-gradient, graph lifetime and eight-table reclamation predicates')
        case_dir = native_root / ('case-%02d' % index)
        need(files.json(case_dir / 'observation.json') == row and len(row['resources']) == 1,
             'entire individual original observation')
        resource_row = row['resources'][0]
        need(all(resource_row[key] == value for key, value in definition.items() if key != 'free_storage')
             and resource_row['pressured_storage_free'] == definition['free_storage']
             and resource_row['actual_error'] == 3
             and resource_row['complete_owner_before'] == resource_row['complete_owner_after']
             and resource_row['whole_owner_and_pointer_rollback'] is True
             and resource_row['whole_mapping_rollback'] is True
             and resource_row['identical_request_recovery_executed_by_unchanged_engine'] is True
             and resource_row['internal_specific_allocation_instruction_qualified'] is False
             and resource_row['bounded_metadata_request_succeeded'] is (index != 0),
             'actual allocation status, complete state and mapping rollback, same request recovery')
        bindings = resource_row['existing_gradient_bindings']
        need(len(bindings) == 2 and all(value['gradient_present'] == int(index >= 5) for value in bindings),
             'actual leaf and retained-nonleaf gradient bindings before the allocation boundary')
        need(session['resource_rollbacks'] == 1 and len(session['mapping_points']) == 2
             and len(session['address_space_events']) == 2, 'all native limit application, refusal, restoration and mappings')
        proc = list((case_dir / 'process-limits').iterdir())
        need(len(proc) == 20 and all(path.is_file() and not path.is_symlink() for path in proc),
             'all twenty complete kernel process records per actual child')
        kernel_files += len(proc)
        cases.append(dict(index=index, case=row['case'], actual_error=3,
            existing_gradients=int(index >= 5), complete_owner_rollback=True,
            complete_mapping_rollback=True, same_request_recovered=True,
            complete_original_numerical_predicates_passed=True, all_eight_tables_reclaimed=True,
            observation=dict(path=str(case_dir / 'observation.json'), **files.records[str(case_dir / 'observation.json')]),
            frames=session['finish']['frames'], owner_reads=session['finish']['owner_reads']))
    need(kernel_files == 180, 'complete retained Linux kernel-record census')
    need(sum(row['finish']['frames'] for row in n['sessions']) == COUNTS['frames']
         and sum(row['finish']['owner_reads'] for row in n['sessions']) == COUNTS['owner_reads']
         and sum(row['complete_owner_bytes'] for row in n['sessions']) == COUNTS['complete_owner_bytes'],
         'all complete native session counts independently summed')

    processes = files.json(args.processes)
    need(set(processes) == {'native', 'pure', 'initial_import_failure', 'schema'}
         and processes['schema'] == 'heptatorch.f64-ad2504.resources.original-processes.v1',
         'all three original attempt receipts and exact declared schema retained')
    for label, report in (('native', n), ('pure', p)):
        streams = terminal(processes[label], 'succeeded', 0, 0)
        lines = [json.loads(line) for line in streams['stdout'].splitlines()]
        need(len(lines) == 10 and lines[-1] == dict(status=report['status'], counts=COUNTS,
            failures=[], numerical_failures=[]), 'entire terminal stdout joins the exact final original report')
        for index, row in enumerate(lines[:-1]):
            need(row == dict(index=index, case=n['results'][index]['case'], status='PASS', error=None),
                 'every original child terminal record')
    failed = terminal(processes['initial_import_failure'], 'failed', 1, 233)
    need(not failed['stdout'] and b"ModuleNotFoundError: No module named 'resources'" in failed['stderr']
         and processes['initial_import_failure']['status']['job_id'] == correction['original_failed_job'],
         'original pre-HIA import failure is preserved and not counted as a native defect')

    reader_raw = files.read(READER, dict(sha256=READER_SHA))
    spec = importlib.util.spec_from_file_location('f64_resource2504_final_complete_reader', READER)
    reader = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = reader
    exec(compile(reader_raw, str(READER), 'exec'), reader.__dict__)
    proof = reader.recheck(CANDIDATE / 'paired-v1/report.json', CANDIDATE / 'source/tools/current_runtime/f64_autograd_retained_v1')
    need(proof == n['build_before'] and proof['status'] == 'PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK'
         and proof['source_sha256'] == SOURCE and proof['native_sha256'] == IMAGE
         and proof['parent_mode'] == 'provided_exact_2479'
         and proof['counts'] == dict(native_products=290, native_processes=94, coordinator_processes=4)
         and len(proof['inputs']) == proof['complete_files_rechecked'] == 378
         and len(proof['reports']) == proof['complete_reports_rechecked'] == 9,
         'fresh complete source inverse, all inputs, both cold builds and all actual compiler/linker process records')
    save(args.output / 'final-build-recheck.json', proof)
    files.read(args.output / 'final-build-recheck.json')
    files.recheck()
    need(census(native_root, files) == actual_inventory, 'every original byte and exact file census unchanged at final handoff')
    result = dict(schema='heptatorch.f64-autograd2504.resource-nine-qualification.v1',
        status='PASS_COMPLETE_F64_AD2504_NINE_RESOURCE_AND_NUMERICAL_RECOVERIES',
        scope=dict(image_functions=2504, dtype='F64', leaf_rank=0, operations=[12, 13, 14, 15],
            actual_reference_indices=[25, 150, 236, 348], first_backward=4, held_gradient_replacement=4,
            transaction_entry=1, all_597_numerical_cases_qualified=False, rank_1_to_4_resources_qualified=False,
            other_images_qualified=False, internal_specific_allocation_instruction_qualified=False,
            failed_PyTorch_backward_atomicity_qualified=False),
        source_sha256=SOURCE, native_sha256=IMAGE, counts=COUNTS,
        complete_original_native_files=len(actual_inventory),
        complete_original_native_physical_bytes=sum(row['bytes'] for row in actual_inventory.values()),
        complete_kernel_process_files=kernel_files, complete_mapping_observations=18,
        ordinary_bounded_metadata_successes=8, original_freed_graph_refusals=9,
        numerical_summary=n['numerical_summary'], original_numerical_predicates_unchanged=True,
        original_engine_sha256=ENGINE_SHA, reference_report=n['reference_report'],
        reference_population_sha256=plan['actual_reference_population_sha256'],
        plan=dict(path=str(source_dir / 'plan.json'), **files.records[str(source_dir / 'plan.json')]),
        native_report=dict(path=str(native_root / 'report.json'), **files.records[str(native_root / 'report.json')]),
        pure_report=dict(path=str(pure_root / 'report.json'), **files.records[str(pure_root / 'report.json')]),
        build_final=dict(path=str(args.output / 'final-build-recheck.json'), **files.records[str(args.output / 'final-build-recheck.json')]),
        build_counts=proof['counts'], complete_build_inputs=378, complete_build_reports=9,
        processes=dict(path=str(args.processes), **files.records[str(args.processes)]),
        initial_failure_preserved=dict(source_directory=str(old_dir), process=correction['original_failed_job'],
            cause=correction['cause'], complete_original_inverse=True, native_started=False),
        cases=cases, source_files=source_pins, complete_checked_files=len(files.records),
        complete_checked_physical_bytes=sum(row['bytes'] for row in files.records.values()),
        inputs=files.records, original_evidence_modified=False, new_HIA_functions_introduced=False,
        Torch_executed_by_qualification=False, native_executed_by_qualification=False,
        full_pytorch_rewrite_complete=False)
    save(args.output / 'qualification.json', result)
    print(json.dumps({key: result[key] for key in ('status', 'counts', 'complete_original_native_files',
        'complete_kernel_process_files', 'complete_checked_files')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
