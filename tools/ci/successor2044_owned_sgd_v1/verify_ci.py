#!/usr/bin/env python3
"""Bind the original cold, official, native16 and five long owned-SGD records.

This CI reader never starts a native or Torch process. Actual stages remain
separate; every full source, receipt, frame and Owner record remains bound.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PACKAGE = "tests/successor2044_owned_sgd_v1"
WORKFLOW = ".github/workflows/successor2044-owned-sgd-native.yml"
SELF = "tools/ci/successor2044_owned_sgd_v1/verify_ci.py"
README_PIN = {'bytes': 6302, 'sha256': '5017f1bad1b75d83e08e48b5b2e2b7ce19ae283a3ae890ef6e070303a78cccb9', 'git_blob_sha1': '1fd5b4677c3f73711a205faf7fb79752a70bd055'}


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)


def read(path, expected=None, *, single_link=True):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and (not single_link or before.st_nlink == 1),
         "canonical ordinary whole source or result with declared link policy: " + str(path))
    with path.open("rb") as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), "same source file descriptor")
        raw = stream.read()
        need(stream.read(1) == b"" and signature(os.fstat(stream.fileno())) == signature(before),
             "complete unchanged opened bytes")
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         "unchanged pathname after complete read")
    result = pin(raw)
    if expected is not None:
        need(all(result[key] == value for key, value in expected.items() if key in result),
             "exact independently frozen source: " + str(path))
    return raw, dict(**result, mode=stat.S_IMODE(before.st_mode), physical=list(signature(before)))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(raw)
    reread, receipt = read(path)
    need(reread == raw, "complete exclusive result readback")
    return receipt


def load(path, name):
    raw, _ = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def source_inputs(repository, contract_sha256, own_sha256):
    table_raw, contract_record = read(repository / PACKAGE / 'source-contract.json', {'sha256': contract_sha256})
    table = json.loads(table_raw)
    need(table['schema'] == 'heptatorch.successor2044.owned-sgd-source.v1'
         and len(table['runtime_files']) == 41 and len(table['repository_inputs']) == 54,
         'fixed complete owned-SGD runtime and independent full ancestors')
    expected = dict(table['repository_inputs'])
    expected.update({PACKAGE + '/' + name: row for name, row in table['runtime_files'].items()})
    expected[PACKAGE + '/source-contract.json'] = pin(table_raw)
    expected[PACKAGE + '/README.md'] = README_PIN
    expected[SELF] = {'sha256': own_sha256}
    need(WORKFLOW not in expected and len(expected) == 98, 'independent complete source population before workflow')
    workflow_raw, workflow_identity = read(repository / WORKFLOW)
    expected[WORKFLOW] = pin(workflow_raw)
    expected_local = set(table['runtime_files']) | {'source-contract.json', 'README.md'}
    actual_local = set()
    for path in (repository / PACKAGE).rglob('*'):
        state = path.lstat()
        need(not stat.S_ISLNK(state.st_mode), 'no package source alias')
        if stat.S_ISDIR(state.st_mode):
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, 'ordinary complete package source')
        actual_local.add(path.relative_to(repository / PACKAGE).as_posix())
    need(actual_local == expected_local, 'whole43 package including all derivations and README')
    records, parsed = {}, []
    for relative, wanted in sorted(expected.items()):
        path = Path(relative)
        need(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
             'exact repository-relative source role')
        raw, physical = read(repository / path, wanted)
        records[relative] = physical
        if path.suffix == '.py':
            ast.parse(raw, filename=str(repository / path))
            compile(raw, str(repository / path), 'exec', dont_inherit=True, optimize=0)
            parsed.append(relative)
    need(len(records) == 99 and records[WORKFLOW] == workflow_identity,
         'all99 whole sources and original workflow identity')
    sys.path.insert(0, str(repository / PACKAGE))
    admission = load(repository / PACKAGE / 'admission.py', 'owned_sgd_ci_frozen_source_admission')
    io = load(repository / PACKAGE / 'record_io.py', 'owned_sgd_ci_source_records')
    inputs = io.Inputs()
    need(admission.contract(contract_sha256, inputs) == table and inputs.recheck() == [],
         'all96 noncircular runtime/ancestor records under the actual whole source admission')
    return dict(schema='heptatorch.owned-sgd.complete-ci-source-inputs.v1', source_count=99,
        source_contract=pin(table_raw), complete_records=records,
        Python_AST_and_compile_only=parsed, actual_native16=None, actual_long5=None,
        actual_official_comparison=None, native_executed=False, Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--expected-contract-sha256', required=True)
    parser.add_argument('--expected-self-sha256', required=True)
    parser.add_argument('--phase', choices=('before', 'after'), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         'original isolated unoptimized CPython3.12 source and physical reader')
    repository = args.repository.absolute()
    need(repository.resolve(strict=True) == repository, 'canonical actual repository')
    output = args.root.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.is_relative_to(repository),
         'independent canonical original evidence parent')
    inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if args.phase == 'before':
        need(not output.exists() and not output.is_symlink(), 'fresh own-SGD complete CI namespace')
        output.mkdir()
        save(output / 'source-inputs-before.json', inputs)
        print(json.dumps(dict(status='PASS99_SOURCE_INPUTS_AND_PYTHON_PARSE_ONLY', source_count=99,
            python_count=len(inputs['Python_AST_and_compile_only']), native_executed=False,
            Torch_executed=False), sort_keys=True))
        return 0
    before_raw, _ = read(output / 'source-inputs-before.json')
    before = json.loads(before_raw)
    errors = []
    result = dict(schema='heptatorch.successor2044.owned-sgd-ci-after.v1', status='RUNNING',
        source_inputs_unchanged=inputs == before, source_count=99, native_groups=['original16', 'schedule5'],
        expected=dict(original_owned_sgd_cases=16, original_reference_cases=24, long_schedules=5,
                      long_steps=[64, 64, 64, 64, 32], total_long_steps=288, actual_native_children=21),
        original_explicit_state_283_gap='OPEN_UNCHANGED', Version_exceptions_allowed=0,
        default_runtime_changed=False, full_original35_acceptance=False,
        old_numeric_qualification_transferred=False, native_executed=False, Torch_executed=False)
    if inputs != before:
        errors.append(dict(stage='whole-source-inputs', error='complete source or physical identity changed'))
    sys.path.insert(0, str(repository / PACKAGE))
    try:
        admission = load(repository / PACKAGE / 'admission.py', 'owned_sgd_ci_complete_native_admission')
        io = load(repository / PACKAGE / 'record_io.py', 'owned_sgd_ci_final_records')
        native_reader = load(repository / PACKAGE / 'native_input.py', 'owned_sgd_ci_native_records')
        pure_reader = load(repository / PACKAGE / 'pure_input.py', 'owned_sgd_ci_pure_records')
        reference_reader = load(repository / PACKAGE / 'reference_input.py', 'owned_sgd_ci_original_reference')
        custody_reader = load(repository / PACKAGE / 'custody_reader.py', 'owned_sgd_ci_comparison_custody')
        bound = io.Inputs()
        table = admission.contract(args.expected_contract_sha256, bound)
        directory = output / 'cold/native'
        build_raw = bound.bind(directory / 'build.json')
        built, bodies = admission.build(directory, hashlib.sha256(build_raw).hexdigest(), bound)
        need(len(bodies) == built['functions'] == 2044 and len(built['units']) == 37,
             'all current bodies and actual fresh37 objects')
        result['cold'] = dict(source_sha256=built['source_sha256'], native_sha256=built['native_sha256'],
            build_sha256=hashlib.sha256(build_raw).hexdigest(), objects=37, tool_processes=38,
            complete_artifacts=117, original_bound_inputs=53, original_generated_inputs=7)
        native_path = output / 'native/report.json'
        native_sha = hashlib.sha256(bound.bind(native_path)).hexdigest()
        native, cases, native_proof = native_reader.read(output / 'native', native_sha, bound)
        need(native['build_directory'] == str(directory) and native['build_report_sha256'] == result['cold']['build_sha256']
             and native['source_contract_sha256'] == args.expected_contract_sha256
             and native['reference_directory'] == str(output / 'reference'), 'same actual native/cold/reference namespace')
        pure_path = output / 'pure/report.json'
        pure_sha = hashlib.sha256(bound.bind(pure_path)).hexdigest()
        pure, pure_proof = pure_reader.read(output / 'pure', pure_sha, native, native_proof, bound)
        original, schedules, reference_proof = reference_reader.read(output / 'reference',
            native['independent_reference_report_sha256'], bound)
        need(reference_proof == native['independent_reference'], 'same entire independent official inputs')
        final_path = output / 'comparison/report.json'
        final = bound.json(final_path)
        need(final['schema'] == 'heptatorch.successor2044.owned-sgd-independent-final-comparison.v1'
             and final['status'] == 'PASS_OWNED_SGD16_AND_ORIGINAL_LONG5_OFFICIAL_COMPARISON'
             and final['error'] is None and final['changed_inputs'] == []
             and final['source_contract_sha256'] == args.expected_contract_sha256
             and final['native_report_sha256'] == native_sha and final['pure_report_sha256'] == pure_sha
             and final['original16_cases'] == 16 and final['original_long_schedules'] == 5
             and final['original_long_steps'] == 288 and final['official_original24_retained'] is True
             and final['Version_exceptions_allowed'] == 0 and final['failed_numeric_queries'] == 0
             and final['native_executed'] is False and final['optimizer_algorithm_executed'] is False
             and final['reference_schedules_reexecuted'] is False and final['default_migration'] is False
             and final['full_original35_acceptance'] is False
             and final['original_explicit_state_283_gap'] == 'OPEN_UNCHANGED',
             'actual final independent owned-state result without the old public-state exceptions')
        child = output / 'comparison/comparison'
        execution = output / 'comparison/comparison-execution'
        command = [str(output / 'oracle/bin/python'), '-B', str(repository / PACKAGE / 'reference_runner.py'),
            '--phase', 'compare5', '--repository', str(repository),
            '--expected-contract-sha256', args.expected_contract_sha256, '--output', str(child),
            '--schedule-reference', str(output / 'reference/schedule5/observations.json'),
            '--native-directory', str(output / 'native'), '--pure-directory', str(output / 'pure'),
            '--expected-native-report-sha256', native_sha, '--expected-pure-report-sha256', pure_sha]
        need(final['actual_comparison_process']['command'] == command
             and final['actual_comparison_process']['timeout_seconds'] == 730,
             'complete actual official numeric-only process and original deadline')
        actual_process = custody_reader.process(execution, command, 730, bound,
            expected=final['actual_comparison_process']['runner'])
        physical = custody_reader.read_reference(child, execution, command, 730, table, bound,
            supervisor_path=repository / PACKAGE / 'run_comparison.py')
        compared = bound.json(child / 'comparison.json', physical['report'])
        need(compared['status'] == 'PASS_OWNED_SGD_ORIGINAL_FIVE_NUMERIC_WITH_EXACT_PURE_METADATA'
             and compared['cases'] == 5 and compared['steps'] == 288 and compared['failed_numeric_queries'] == 0
             and compared['changed_inputs'] == [] and compared['error'] is None
             and compared['compared_values_passed'] == compared['numeric_elements_requested']
             and compared['original_complete_native'] == native_proof
             and compared['original_complete_pure'] == pure_proof
             and compared['independent_reference'] == reference_proof
             and compared['preserved_original16_scope'] == pure['groups']['original16'],
             'all original numeric values, exactly replayed metadata and full independent official scope')
        need(final['complete_native'] == native_proof and final['complete_pure'] == pure_proof
             and final['independent_original_reference'] == reference_proof
             and final['complete_comparison'] == physical and final['original_native_counts'] == native['counts']
             and final['numeric_queries'] == compared['numeric_queries_attempted']
             and final['numeric_values'] == compared['numeric_elements_requested']
             and final['max_absolute_error'] == compared['max_absolute_error'],
             'full original physical proof and all numerical counts are unchanged')
        for path, row in final['inputs'].items():
            bound.bind(Path(path), row)
            need(bound.records[path] == row, 'all original final-comparison source/input metadata')
        manifest = bound.json(output / 'comparison/records.json')
        need(manifest['schema'] == 'heptatorch.owned-sgd.complete-final-comparison-files.v1'
             and manifest['status'] == final['status'] and manifest['self_excluded'] == 'records.json'
             and manifest['report'] == pin(bound.bind(final_path)) and manifest['native_executed'] is False,
             'exact original final physical manifest')
        population = io.census(output / 'comparison', bound, exclude=('records.json',))
        need(population == {key: manifest[key] for key in ('files', 'directories')},
             'every final physical file and directory; no ignored aliases or special files')
        need(admission.build(directory, result['cold']['build_sha256'], bound)[0] == built,
             'all117 artifacts and original complete source/cold fields unchanged after complete readback')
        need(admission.contract(args.expected_contract_sha256, bound) == table and bound.recheck() == [],
             'all full source, image, official/native/pure records and original custody unchanged')
        result.update(original_native_counts=native['counts'], original_reference_cases=24,
            original_long_steps=288, numeric_queries=compared['numeric_queries_attempted'],
            numeric_values=compared['numeric_elements_requested'], max_absolute_error=compared['max_absolute_error'],
            final_complete_comparison=physical, complete_native=native_proof, complete_pure=pure_proof,
            independent_reference=reference_proof, actual_comparison_process=actual_process,
            final_report=pin(bound.bind(final_path)), physical_inputs=bound.records)
    except BaseException as caught:
        traceback.print_exc(file=sys.stderr)
        errors.append(dict(stage='whole-cold-native-pure-and-official-comparison', type=type(caught).__name__,
                           error=str(caught), traceback=traceback.format_exc()))
    final_inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if final_inputs != inputs:
        errors.append(dict(stage='final-source-inputs', error='source changed during complete final readback'))
    result['errors'] = errors
    result['status'] = 'PASS_OWNED_SGD16_AND_LONG5_SAME_SUCCESSOR_ONLY' if not errors else 'FAIL_OWNED_SGD_POSTCHECK'
    save(output / 'postcheck.json', result)
    print(json.dumps({key: value for key, value in result.items() if key not in
                     ('physical_inputs', 'final_complete_comparison', 'actual_comparison_process')}, sort_keys=True))
    return 0 if not errors else 1


if __name__ == '__main__':
    raise SystemExit(main())
