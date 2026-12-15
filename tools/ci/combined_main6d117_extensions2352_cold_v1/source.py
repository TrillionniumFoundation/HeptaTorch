#!/usr/bin/env python3
"""Formal frozen-parser SOURCE stage for the complete combined-main2352 candidate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
BUILD = 'tools/ci/combined_main6d117_extensions2352_cold_v1/build.py'
BUILD_PIN = {'bytes': 77876,
 'git_blob_sha1': 'b62e2b23f00c8f46906e0c62cbc2013e580055a9',
 'sha256': '9d39579a3dfee3cf436a9c723ff5868d6e91e86af28a8911d7cd3d2ba43f8286'}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mode,
            s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
         ('ordinary entire file', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same pathname and opened file', str(path)))
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same full-read file descriptor', str(path)))
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         ('whole stable file', str(path)))
    value = pin(raw)
    if expected is not None:
        need(all(value[key] == expected[key] for key in ('bytes', 'sha256')),
             ('complete frozen length and SHA', str(path)))
        if 'git_blob_sha1' in expected:
            need(value['git_blob_sha1'] == expected['git_blob_sha1'],
                 ('complete frozen Git identity', str(path)))
    return raw, dict(path=str(path), **value, mode=stat.S_IMODE(before.st_mode),
                     physical=list(signature(before)))

def canonical_file(path):
    path = Path(os.path.abspath(path))
    need(path.resolve(strict=True) == path and not path.is_symlink(),
         ('canonical existing input path', str(path)))
    return path

def write_new(path, raw, mode=0o600):
    path = Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw)
        stream.flush()
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and stat.S_IMODE(before.st_mode) == mode, 'fresh single-link output mode')
    actual, record = read(path)
    need(actual == raw and signature(path.lstat()) == signature(before),
         ('whole exclusive output readback', str(path)))
    return record

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def dump_new(path, value):
    return write_new(path, json_bytes(value))

def load_pinned(path, expected, name):
    raw, _ = read(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repository', type=Path, required=True)
    ap.add_argument('--source', type=Path, required=True)
    ap.add_argument('--source-sha256', required=True)
    ap.add_argument('--source-bytes', type=int, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         'isolated CPython3.12 with assertions and no site or bytecode')
    repository = Path(os.path.abspath(args.repository))
    need(repository.resolve(strict=True) == repository and repository == HERE.parents[2],
         'canonical complete source checkout')
    source = canonical_file(args.source)
    output = Path(os.path.abspath(args.output))
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository), 'fresh independent SOURCE output')
    output.mkdir(exist_ok=False)
    report = dict(schema='heptatorch.combined-main6d117-extensions2352.formal-source.v1', status='RUNNING',
        phase='admission', repository=str(repository), output=str(output),
        argv=list(sys.argv), orig_argv=list(sys.orig_argv), python=sys.version,
        interpreter=str(Path(sys.executable).resolve()), stages=[],
        compiler_executed=False, linker_executed=False, result_executable_executed=False,
        Torch_executed=False, runtime_qualified=False, historical_qualification_transferred=False)
    inputs, records, generated = {}, {}, {}

    def admit(path, expected=None):
        path = canonical_file(path)
        raw, current = read(path, expected)
        name = str(path)
        need(name not in inputs or (raw == inputs[name] and current == records[name]),
             ('same complete SOURCE input', name))
        inputs[name], records[name] = raw, current
        return raw

    def recheck():
        for name, before in records.items():
            raw, after = read(Path(name))
            need(raw == inputs[name] and after == before, ('whole SOURCE input unchanged', name))
        for name, before in generated.items():
            _, after = read(Path(name))
            need(after == before, ('whole generated SOURCE file unchanged', name))

    try:
        admit(repository / BUILD, BUILD_PIN)
        admit(Path(__file__).resolve())
        build = load_pinned(repository / BUILD, BUILD_PIN, 'combined_main6d117_extensions2352_v1_frozen_cold_policy')
        need(source == repository / build.CANDIDATE
             and args.source_sha256 == build.CANDIDATE_PIN['sha256']
             and args.source_bytes == build.CANDIDATE_PIN['bytes'],
             'fixed complete2352 candidate path and identity')
        for key, value in build.PROCESS_LIMITS.items():
            need(type(value) is int and value > 0, ('original resource limit', key))
        resource.setrlimit(resource.RLIMIT_AS, (build.PROCESS_LIMITS['address_space_bytes'],) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (build.PROCESS_LIMITS['cpu_seconds_per_process'],) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (build.PROCESS_LIMITS['individual_file_bytes'],) * 2)
        fs = os.statvfs(output)
        available = fs.f_bavail * fs.f_frsize
        need(available >= build.PROCESS_LIMITS['minimum_available_bytes'],
             'original minimum available disk boundary')
        report['limits'] = dict(build.PROCESS_LIMITS)
        report['initial_available_bytes'] = available
        invocation = dump_new(output / 'invocation.json', {key: report[key] for key in
            ('argv', 'orig_argv', 'python', 'interpreter', 'repository', 'output',
             'limits', 'initial_available_bytes')})
        generated[invocation['path']] = invocation
        for relative, expected in build.FIXED.items():
            admit(repository / relative, expected)
        parent = admit(repository / build.PARENT, build.PARENT_PIN)
        candidate = admit(source, build.CANDIDATE_PIN)
        parser = load_pinned(repository / build.FIXED_BASE / 'build_portable.py',
            build.FIXED[build.FIXED_BASE + '/build_portable.py'],
            'combined_main6d117_extensions2352_v1_formal_original_parser')
        parsed, policy = build.verify_source(parser, parent, candidate)
        support = parser.parse_source(inputs[str(repository / build.FIXED_BASE / 'rng03.hepta')], unit=True)
        need(sorted(support['exports']) == build.EXTERNALS
             and all(name in support['definitions'] for name in build.EXTERNALS),
             'all unchanged complete external definitions')
        policy['external_definition_pins'] = {
            name: pin(support['definitions'][name]) for name in build.EXTERNALS}
        policy_record = dump_new(output / 'source-policy.json', policy)
        generated[policy_record['path']] = policy_record
        source_record = write_new(output / 'source.hepta', candidate)
        generated[source_record['path']] = source_record
        report['source_policy'] = policy_record
        report['candidate_source'] = source_record
        prediction = json.loads(inputs[str(repository / build.PARTITION_PREDICTION)],
                                object_pairs_hook=parser.unique_object)
        need(prediction['schema'] == 'heptatorch.combined-main6d117-extensions2352.frozen-source-partition.v1'
             and prediction['source'] == build.CANDIDATE_PIN and len(prediction['units']) == 42,
             'fixed full42 source-unit prediction is an input, not prior execution credit')
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            build.FIXED['tests/current_runtime_process.py'],
            'combined_main6d117_extensions2352_v1_formal_source_original_supervisor')
        destination = output / 'processes' / 'partition'
        destination.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, '-I', '-S', '-B',
            str(repository / build.FIXED_BASE / 'partition_portable.py'),
            '--runtime', str(output / 'source.hepta'),
            '--rng', str(repository / build.FIXED_BASE / 'rng03.hepta'),
            '--owners', str(repository / build.FIXED_BASE / 'owners.hepta'),
            '--name', build.MANIFEST_NAME, '--prefix', build.PROFILE, '--output', str(output / 'partition')]
        stage = dict(label='partition', command=command, timeout_seconds=60,
                     original_receipt_path=str(destination / 'runner.json'))
        report['stages'].append(stage)
        report['phase'] = 'formal-original-python-partition'
        try:
            result = process.execute(command, destination, 60, cwd=repository)
        except BaseException as error:
            stage['call_error'] = dict(type=type(error).__name__, message=str(error),
                                      traceback=traceback.format_exc())
            receipt = destination / 'runner.json'
            if receipt.is_file() and not receipt.is_symlink():
                raw, row = read(receipt)
                stage['original_partial_receipt'] = dict(pin=row, text=raw.decode('utf-8'))
            raise
        stage['actual'] = build.bind_process(destination, result, command, 60)
        recheck()
        report['phase'] = 'complete-generated-source-readback'
        manifest_raw, manifest_record = read(output / 'partition/manifest.json')
        partition_raw, partition_record = read(output / 'partition/partition.json')
        runtime_raw, runtime_record = read(output / 'partition/runtime.hepta')
        manifest = json.loads(manifest_raw, object_pairs_hook=parser.unique_object)
        partition = json.loads(partition_raw, object_pairs_hook=parser.unique_object)
        need(manifest == prediction['manifest'] and runtime_raw == candidate,
             'actual complete original Python partition equals all frozen new2352 source')
        expected_inputs = {
            str(repository / build.FIXED_BASE / 'partition_portable.py'):
                build.FIXED[build.FIXED_BASE + '/partition_portable.py']['sha256'],
            str(repository / build.FIXED_BASE / 'build_portable.py'):
                build.FIXED[build.FIXED_BASE + '/build_portable.py']['sha256'],
            str(output / 'source.hepta'): build.CANDIDATE_PIN['sha256'],
            str(repository / build.FIXED_BASE / 'rng03.hepta'):
                build.FIXED[build.FIXED_BASE + '/rng03.hepta']['sha256'],
            str(repository / build.FIXED_BASE / 'owners.hepta'):
                build.FIXED[build.FIXED_BASE + '/owners.hepta']['sha256'],
        }
        need(partition['schema'] == 'heptatorch.complete-runtime-partition.v1'
             and partition['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
             and partition['compiler_executed'] is False and partition['runtime_executed'] is False
             and partition['original_unit_pins_reproduced'] is False
             and partition['inputs'] == expected_inputs
             and partition['functions'] == partition['complete_core_bodies_matched'] == 2352
             and partition['blocks'] == parsed['blocks'] == 25070
             and partition['instructions'] == parsed['instructions'] == 101906
             and partition['units_planned'] == 42
             and partition['source_sha256'] == build.CANDIDATE_PIN['sha256']
             and partition['manifest_sha256'] == pin(manifest_raw)['sha256'],
             'complete actual parser counts, five original inputs and42 planned source units')
        output_records = {row['path']: row for row in
                          (manifest_record, partition_record, runtime_record)}
        actual_unit_pins = []
        for declared, expected in zip(manifest['units'], prediction['units']):
            path = output / 'partition' / declared['path']
            body, row = read(path)
            need(declared['name'] == expected['name']
                 and pin(body) == {key: expected[key] for key in ('bytes', 'sha256', 'git_blob_sha1')}
                 and row['sha256'] == declared['sha256'],
                 ('actual whole generated source unit', declared['name']))
            output_records[str(path)] = row
            actual_unit_pins.append(dict(name=declared['name'], **pin(body)))
        need(len(output_records) == 45 and len(actual_unit_pins) == 42,
             'complete runtime, manifest, partition receipt and42 bodies')
        for name, row in output_records.items():
            generated[name] = row
        recheck()
        population = {}
        for path in sorted(output.rglob('*')):
            if path.is_dir() and not path.is_symlink():
                continue
            _, row = read(canonical_file(path))
            population[path.relative_to(output).as_posix()] = row
        recheck()
        report.update(status='PASS_FORMAL_SOURCE_ONLY', phase='complete',
            source=build.CANDIDATE_PIN, parent=build.PARENT_PIN,
            functions=2352, blocks=25070, instructions=101906,
            changed_functions=policy['changed_functions'], added_functions=policy['added_functions'],
            unchanged_functions=2309, units=42, core_units=40, external_support_units=2,
            formal_original_python_parser_executed=True,
            formal_original_python_partition_executed=True,
            predicted_units_fully_matched=True, actual_unit_pins=actual_unit_pins,
            original_partition_report=partition_record, manifest=manifest_record,
            bound_input_inventory=records, generated_input_inventory=generated,
            complete_output_inventory=population, all_inputs_and_generated_sources_rechecked=True,
            source_proof_does_not_authorize_native_execution=True)
        dump_new(output / 'report.json', report)
        print(json.dumps({key: report[key] for key in
            ('status', 'source', 'functions', 'blocks', 'instructions', 'units',
             'core_units', 'formal_original_python_parser_executed',
             'formal_original_python_partition_executed', 'predicted_units_fully_matched',
             'compiler_executed', 'runtime_qualified')}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status='FAIL_FORMAL_SOURCE', error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(),
            bound_input_inventory=records, generated_input_inventory=generated,
            all_partial_outputs_preserved=True, output_removed=False)
        dump_new(output / 'failure.json', report)
        print(json.dumps(dict(status=report['status'], phase=report['phase'],
            error_type=type(error).__name__, error=str(error)), sort_keys=True), file=sys.stderr)
        raise


if __name__ == '__main__':
    raise SystemExit(main())
