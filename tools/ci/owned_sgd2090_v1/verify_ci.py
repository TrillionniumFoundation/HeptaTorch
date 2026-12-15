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

PACKAGE = "tests/successor2090_owned_sgd_v1"
WORKFLOW = ".github/workflows/owned-sgd2090-original16-long5.yml"
SELF = "tools/ci/owned_sgd2090_v1/verify_ci.py"
TOOL = "tools/ci/owned_sgd2090_v1"
CONFIG_PIN = {'bytes': 40033, 'sha256': 'b94ef04b6e8b7bcf2f0df8d6f60287804728d583c207235ba37264d502360ed1', 'git_blob_sha1': 'ad8bb5444c41d9b036c957e2080131f061a2f02e'}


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


def initial_inputs(repository, own_sha256):
    config_raw, config_record = read(repository / TOOL / 'config.json', CONFIG_PIN)
    config = json.loads(config_raw)
    need(config['schema'] == 'heptatorch.owned-sgd2090-entry.preparation-config.v1'
         and len(config['repository_inputs']) == 119 and len(config['entry_tools']) == 5,
         'fixed whole119 ancestor/formal input union and five preparer source bodies')
    expected = dict(config['repository_inputs'])
    expected.update({TOOL + '/' + name: row for name, row in config['entry_tools'].items()})
    expected[TOOL + '/config.json'] = CONFIG_PIN
    expected[SELF] = {'sha256': own_sha256}
    need(len(expected) == 126 and WORKFLOW not in expected, 'full126 initial fixed inputs before workflow')
    workflow_raw, workflow_record = read(repository / WORKFLOW)
    expected[WORKFLOW] = pin(workflow_raw)
    records, parsed = {}, []
    for name, wanted in sorted(expected.items()):
        relative = Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts and relative.as_posix() == name,
             'exact initial source role')
        raw, record = read(repository / relative, wanted)
        records[name] = record
        if relative.suffix == '.py':
            ast.parse(raw, filename=name)
            compile(raw, name, 'exec', dont_inherit=True, optimize=0)
            parsed.append(name)
    need(len(records) == 127 and records[WORKFLOW] == workflow_record
         and records[TOOL + '/config.json'] == config_record, 'complete127 whole initial sources')
    return dict(schema='heptatorch.owned-sgd2090.initial-ci-inputs.v1', source_count=127,
        config=CONFIG_PIN, complete_records=records, Python_AST_and_compile_only=parsed,
        actual_native16=None, actual_long5=None, native_executed=False, Torch_executed=False)


def reproduce_complete_entry(repository):
    config_raw, _ = read(repository / TOOL / 'config.json', CONFIG_PIN)
    config = json.loads(config_raw)
    for name, wanted in config['entry_tools'].items():
        read(repository / TOOL / name, wanted)
    prepare = load(repository / TOOL / 'prepare.py', 'owned_sgd2090_final_complete_source_deriver')
    binding = load(repository / TOOL / 'binding.py', 'owned_sgd2090_final_complete_pair_binding')
    bridge = load(repository / TOOL / 'source_bridge.py', 'owned_sgd2090_final_complete_source_bridge')
    bound = json.loads(read(repository / PACKAGE / 'candidate-binding.json')[0])
    actual = binding.context(repository, bound['formal_source'], bound['first'], bound['second'],
        bound['pair_path'], bound['complete_receipts']['pair']['sha256'])
    need(binding.activation(actual) == bound, 'entire original same-run source/two cold activation')
    policy = json.loads(read(repository / TOOL / 'source-policy.json',config['entry_tools']['source-policy.json'])[0])
    proof, bodies = bridge.verify(read(repository / bridge.PARENT, bridge.PARENT_PIN)[0],
        read(repository / bridge.CANDIDATE, bridge.CANDIDATE_PIN)[0], policy)
    parent = {name: read(repository / prepare.OLD / name, wanted)[0]
              for name, wanted in config['parent_package'].items()}
    generated, derivation = prepare.derive(parent, config, CONFIG_PIN, bodies, bound)
    need(len(generated) == 45 and proof['original_whole_source_inverse']
         and proof['candidate_whole_source_forward'], 'whole original source/gate ancestry reproduced')
    for name, raw in generated.items():
        need(read(repository / PACKAGE / name)[0] == raw, 'entire fresh actual-bound generated source '+name)
    return generated, derivation


def source_inputs(repository, contract_sha256, own_sha256):
    initial = initial_inputs(repository, own_sha256)
    generated, derivation = reproduce_complete_entry(repository)
    table_raw, _ = read(repository / PACKAGE / 'source-contract.json', {'sha256': contract_sha256})
    table = json.loads(table_raw)
    need(table['schema'] == 'heptatorch.successor2090.owned-sgd-source.v1'
         and len(table['runtime_files']) == 43 and len(table['repository_inputs']) == 125,
         'complete actual generated runtime and all ancestor/formal/helper inputs')
    expected = dict(table['repository_inputs'])
    expected.update({PACKAGE + '/' + name: row for name, row in table['runtime_files'].items()})
    expected[PACKAGE + '/source-contract.json'] = pin(table_raw)
    expected[PACKAGE + '/README.md'] = pin(generated['README.md'])
    expected[SELF] = {'sha256': own_sha256}
    need(WORKFLOW not in expected and len(expected) == 171, 'whole171 inputs before actual workflow')
    workflow_raw, workflow_identity = read(repository / WORKFLOW)
    expected[WORKFLOW] = pin(workflow_raw)
    observed = set()
    for path in (repository / PACKAGE).rglob('*'):
        s = path.lstat(); need(not stat.S_ISLNK(s.st_mode), 'no generated source aliases')
        if stat.S_ISDIR(s.st_mode): continue
        need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary whole generated source')
        observed.add(path.relative_to(repository / PACKAGE).as_posix())
    need(observed == set(generated), 'exact45 generated physical members')
    records, parsed = {}, []
    for name, wanted in sorted(expected.items()):
        relative = Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts and relative.as_posix() == name,
             'exact current repository source role')
        raw, record = read(repository / relative, wanted); records[name] = record
        if relative.suffix == '.py':
            ast.parse(raw, filename=name); compile(raw, name, 'exec', dont_inherit=True, optimize=0)
            parsed.append(name)
    need(len(records) == 172 and records[WORKFLOW] == workflow_identity,
         'all172 complete original/generated sources and workflow identity')
    need(all(records[name] == row for name,row in initial['complete_records'].items()),
         'all127 frozen sources retained after actual preparation')
    sys.path.insert(0,str(repository / PACKAGE))
    admission = load(repository / PACKAGE / 'admission.py','owned_sgd2090_ci_frozen_admission')
    io = load(repository / PACKAGE / 'record_io.py','owned_sgd2090_ci_source_records')
    inputs = io.Inputs()
    need(admission.contract(contract_sha256,inputs) == table and inputs.recheck() == [],
         'full generated source admission, all fixed original predicates retained')
    return dict(schema='heptatorch.owned-sgd2090.complete-ci-source-inputs.v1',source_count=172,
        source_contract=pin(table_raw),complete_records=records,original_initial_inputs=initial,
        exact_generated_derivation=derivation,Python_AST_and_compile_only=parsed,
        actual_native16=None,actual_long5=None,actual_official_comparison=None,
        native_executed=False,Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--expected-contract-sha256')
    parser.add_argument('--expected-self-sha256', required=True)
    parser.add_argument('--phase', choices=('initial', 'before', 'after'), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         'original isolated unoptimized CPython3.12 source and physical reader')
    repository = args.repository.absolute()
    need(repository.resolve(strict=True) == repository, 'canonical actual repository')
    output = args.root.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.is_relative_to(repository),
         'independent canonical original evidence parent')
    current_initial = initial_inputs(repository,args.expected_self_sha256)
    if args.phase == 'initial':
        need(args.expected_contract_sha256 is None and not output.exists() and not output.is_symlink(),
             'fresh own2090 namespace before any SOURCE/cold or generated contract')
        need(not (repository / PACKAGE).exists() and not (repository / PACKAGE).is_symlink(),
             'unmaterialized separate actual2090 entry')
        output.mkdir(); save(output / 'initial-inputs.json',current_initial)
        print(json.dumps(dict(status='PASS127_INITIAL_SOURCE_AST_ONLY',source_count=127,
            native_executed=False,Torch_executed=False),sort_keys=True)); return 0
    need(args.expected_contract_sha256 is not None,'actual frozen generated contract required')
    need(json.loads(read(output / 'initial-inputs.json')[0]) == current_initial,
         'all initial127 inputs unchanged through real SOURCE/dual cold/preparation')
    inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if args.phase == 'before':
        need(output.resolve(strict=True) == output and output.is_dir(), 'actual existing own2090 namespace')
        for name in ('oracle','reference','native','pure','comparison','source-inputs-before.json','postcheck.json'):
            need(not os.path.lexists(output / name),'new qualification phase output absent '+name)
        prepared = json.loads(read(output / 'entry-preparation.json')[0])
        need(prepared['status'] == 'PASS_ACTUAL_SOURCE_AND_DUAL_COLD_ENTRY_PREPARATION_ONLY'
             and prepared['target'] == str(repository / PACKAGE)
             and prepared['derivation'] == inputs['exact_generated_derivation'], 'same complete original source preparation')
        save(output / 'source-inputs-before.json', inputs)
        print(json.dumps(dict(status='PASS172_SOURCE_INPUTS_AND_PYTHON_PARSE_ONLY', source_count=172,
            python_count=len(inputs['Python_AST_and_compile_only']), native_executed=False,
            Torch_executed=False), sort_keys=True))
        return 0
    before_raw, _ = read(output / 'source-inputs-before.json')
    before = json.loads(before_raw)
    errors = []
    result = dict(schema='heptatorch.successor2090.owned-sgd-ci-after.v1', status='RUNNING',
        source_inputs_unchanged=inputs == before, source_count=172, native_groups=['original16', 'schedule5'],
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
        directory = output / 'formal/first/native'
        build_raw = bound.bind(directory / 'build.json')
        built, bodies = admission.build(directory, hashlib.sha256(build_raw).hexdigest(), bound)
        need(len(bodies) == built['functions'] == 2090 and len(built['units']) == 38,
             'all current2090 bodies and actual fresh38 objects')
        result['cold'] = dict(source_sha256=built['source_sha256'], native_sha256=built['native_sha256'],
            build_sha256=hashlib.sha256(build_raw).hexdigest(), objects=38, tool_processes=39, dual_tool_processes=78,
            complete_artifacts=120, original_bound_inputs=66, original_generated_inputs=7)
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
        need(final['schema'] == 'heptatorch.successor2090.owned-sgd-independent-final-comparison.v1'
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
             'all120 artifacts and original complete source/dual-cold fields unchanged after complete readback')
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
