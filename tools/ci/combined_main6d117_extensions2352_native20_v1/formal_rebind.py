#!/usr/bin/env python3
"""Reproduce the complete same-run2352 SOURCE and dual42 pair without a new execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
BUILD = 'tools/ci/combined_main6d117_extensions2352_cold_v1/build.py'
BUILD_PIN = {'bytes': 77876,
 'git_blob_sha1': 'b62e2b23f00c8f46906e0c62cbc2013e580055a9',
 'sha256': '9d39579a3dfee3cf436a9c723ff5868d6e91e86af28a8911d7cd3d2ba43f8286'}
SOURCE = 'tools/ci/combined_main6d117_extensions2352_cold_v1/source.py'
SOURCE_PIN = {'bytes': 16324,
 'git_blob_sha1': '9bb68206754778ae4b8c3a2f6e3631e4c60db720',
 'sha256': 'e0c2d9f8bbf7d288b660cb12304451de0043d0ee16151d7cfbdd8721a9f2b477'}

CI_SUPPORT = {
  "tools/strict_private_reference_v1/capture.py": {
    "bytes": 3894,
    "sha256": "86b2246d7bdd2c80252f7530268485bd8a13473ddb1e5c00f74fc48c16dbb914",
    "git_blob_sha1": "68798fe9373591b55b13ee77861098f5b32eb59f"
  },
  "tests/check_stage_capture.py": {
    "bytes": 4658,
    "sha256": "db7358f99bd0eeedbac530b1e905125be73e20bc3aae87614f119cd2a73ee265",
    "git_blob_sha1": "d21f8cf5eef1da266d739b890b47e9edc1b5a7da"
  },
  "tools/archive_evidence.py": {
    "bytes": 10190,
    "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796",
    "git_blob_sha1": "4419019b27ec187040e0252e89b864539e2b5a37"
  }
}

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

def inspect(repository, formal_source, first, second, pair_path):
    args = types.SimpleNamespace(repository=Path(repository), formal_source=Path(formal_source),
                                 first=Path(first), second=Path(second), output=Path(pair_path))
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         'isolated CPython3.12, complete strict artifact check')
    repository = Path(os.path.abspath(args.repository))
    original_pair = repository / 'tools/ci/combined_main6d117_extensions2352_cold_v1/pair.py'
    need(repository.resolve(strict=True) == repository
         and original_pair.resolve(strict=True) == original_pair
         and original_pair.parent.parents[2] == repository,
         'complete canonical original source checkout')
    original_pair_raw, _ = read(original_pair, {'bytes': 23660, 'sha256': '96c07bc44ba724d8a14c887880f35f14fb7cca5ad430acce6d6c4d5bf0a22ebc', 'git_blob_sha1': 'ca625a361ed62b881a0a589aad2725b5b93c2739'})
    roots = [Path(os.path.abspath(path)) for path in (args.formal_source, args.first, args.second)]
    need(all(p.is_dir() and not p.is_symlink() and p.resolve(strict=True) == p for p in roots)
         and len(set(roots)) == 3 and all(not p.is_relative_to(repository) for p in roots)
         and all(not p.is_relative_to(q) and not q.is_relative_to(p)
                 and not os.path.samefile(p, q) for i, p in enumerate(roots) for q in roots[i+1:]),
         'three independent fresh SOURCE/cold output directory identities')
    output = Path(os.path.abspath(args.output))
    need(output.resolve(strict=True) == output and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository)
         and all(not output.is_relative_to(p) for p in roots), 'existing independent original pair output')
    recorded_pair_raw, recorded_pair_identity = read(output)
    recorded_pair = json.loads(recorded_pair_raw)
    tracked = {}

    def observe(path, expected=None):
        path = canonical_file(path)
        raw, row = read(path, expected)
        key = str(path)
        need(key not in tracked or row == tracked[key], ('same complete current physical identity', key))
        tracked[key] = row
        return raw, row

    def recheck():
        for name, before in tracked.items():
            _, after = read(Path(name))
            need(after == before, ('complete identity remains unchanged through pair check', name))

    def inventory(records, expected_paths, label):
        need(set(records) == {str(p) for p in expected_paths}, ('complete exact inventory population', label))
        for name, expected in records.items():
            _, row = observe(Path(name))
            need(row == expected, ('complete byte/mode/inode/nanosecond inventory identity', label, name))

    def invocation(path, directory):
        return [str(repository / path), '--repository', str(repository),
                '--source', str(repository / build.CANDIDATE),
                '--source-sha256', build.CANDIDATE_PIN['sha256'],
                '--source-bytes', str(build.CANDIDATE_PIN['bytes']), '--output', str(directory)]

    def partition_command(directory):
        return [sys.executable, '-I', '-S', '-B',
                str(repository / build.FIXED_BASE / 'partition_portable.py'),
                '--runtime', str(directory / 'source.hepta'),
                '--rng', str(repository / build.FIXED_BASE / 'rng03.hepta'),
                '--owners', str(repository / build.FIXED_BASE / 'owners.hepta'),
                '--name', build.MANIFEST_NAME, '--prefix', build.PROFILE,
                '--output', str(directory / 'partition')]

    def stage_record(stage, directory, label, command, timeout):
        need(stage['label'] == label and stage['command'] == command
             and stage['timeout_seconds'] == timeout
             and stage['original_receipt_path'] == str(directory / 'processes' / label / 'runner.json'),
             ('exact actual stage command and output', label))
        result = build.bind_process(directory / 'processes' / label,
                                    stage['actual']['original'], command, timeout)
        need(result == stage['actual'], ('complete original supervised stage', label))
        for row in [result['receipt'], *result['streams'].values()]:
            _, current = observe(Path(row['path']))
            need(current == row, ('whole original process file', label, row['path']))

    try:
        observe(repository / BUILD, BUILD_PIN)
        observe(repository / SOURCE, SOURCE_PIN)
        observe(original_pair)
        for relative, expected in CI_SUPPORT.items():
            observe(repository / relative, expected)
        build = load_pinned(repository / BUILD, BUILD_PIN, 'combined_main6d117_extensions2352_v1_pair_original_build')
        for relative, expected in build.FIXED.items():
            observe(repository / relative, expected)
        parent, _ = observe(repository / build.PARENT, build.PARENT_PIN)
        candidate, _ = observe(repository / build.CANDIDATE, build.CANDIDATE_PIN)
        build.assemble_archive(repository, lambda path, expected: observe(path, expected)[0])
        parser = load_pinned(repository / build.FIXED_BASE / 'build_portable.py',
            build.FIXED[build.FIXED_BASE + '/build_portable.py'], 'combined_main6d117_extensions2352_v1_pair_full_parser')
        summary, policy = build.verify_source(parser, parent, candidate)
        rng, _ = observe(repository / build.FIXED_BASE / 'rng03.hepta')
        support = parser.parse_source(rng, unit=True)
        need(sorted(support['exports']) == build.EXTERNALS, 'whole unchanged RNG support definitions')
        policy['external_definition_pins'] = {
            name: pin(support['definitions'][name]) for name in build.EXTERNALS}
        policy_raw = json_bytes(policy)
        prediction_raw, _ = observe(repository / build.PARTITION_PREDICTION,
                                    build.FIXED[build.PARTITION_PREDICTION])
        prediction = json.loads(prediction_raw, object_pairs_hook=parser.unique_object)
        unit_names = ['rng03'] + [build.PROFILE + '_' + format(i, '02d') for i in range(40)] + ['owners']
        need([row['name'] for row in prediction['units']] == unit_names, 'complete42 source-unit order')

        source_root = roots[0]
        source_raw, source_record = observe(source_root / 'report.json')
        source_report = json.loads(source_raw, object_pairs_hook=parser.unique_object)
        need(source_report['schema'] == 'heptatorch.combined-main6d117-extensions2352.formal-source.v1'
             and source_report['status'] == 'PASS_FORMAL_SOURCE_ONLY'
             and source_report['source'] == build.CANDIDATE_PIN
             and source_report['parent'] == build.PARENT_PIN
             and source_report['functions'] == 2352 and source_report['blocks'] == 25070
             and source_report['instructions'] == 101906 and source_report['units'] == 42
             and source_report['core_units'] == 40 and source_report['external_support_units'] == 2
             and source_report['unchanged_functions'] == 2309
             and source_report['changed_functions'] == policy['changed_functions']
             and source_report['added_functions'] == policy['added_functions']
             and source_report['formal_original_python_parser_executed'] is True
             and source_report['formal_original_python_partition_executed'] is True
             and source_report['predicted_units_fully_matched'] is True
             and source_report['all_inputs_and_generated_sources_rechecked'] is True
             and source_report['source_proof_does_not_authorize_native_execution'] is True
             and all(source_report[name] is False for name in
                     ('compiler_executed', 'linker_executed', 'result_executable_executed',
                      'Torch_executed', 'runtime_qualified', 'historical_qualification_transferred')),
             'complete successful formal SOURCE without any native or historical qualification')
        need(source_report['repository'] == str(repository) and source_report['output'] == str(source_root)
             and source_report['argv'] == invocation(SOURCE, source_root)
             and source_report['orig_argv'] == ['python3.12', '-I', '-S', '-B', *source_report['argv']]
             and source_report['interpreter'] == str(Path(sys.executable).resolve())
             and source_report['python'] == sys.version
             and source_report['limits'] == build.PROCESS_LIMITS
             and len(source_report['stages']) == 1,
             'same exact formal SOURCE process, interpreter flags and original limits')
        source_input_paths = {repository / name for name in build.FIXED} | {
            repository / BUILD, repository / SOURCE, repository / build.PARENT,
            repository / build.CANDIDATE}
        need(len(source_input_paths) == 48, 'all48 explicit formal SOURCE inputs')
        inventory(source_report['bound_input_inventory'], source_input_paths, 'SOURCE inputs')
        source_generated = {source_root / name for name in
            ('invocation.json', 'source-policy.json', 'source.hepta',
             'partition/manifest.json', 'partition/partition.json', 'partition/runtime.hepta')}
        source_generated |= {source_root / 'partition/units' / (name + '.hepta') for name in unit_names}
        need(len(source_generated) == 48, 'all48 generated SOURCE identity records')
        inventory(source_report['generated_input_inventory'], source_generated, 'SOURCE generated')
        actual_population = {path.relative_to(source_root).as_posix()
            for path in source_root.rglob('*') if not path.is_dir() or path.is_symlink()}
        need(actual_population == set(source_report['complete_output_inventory']) | {'report.json'},
             'entire current SOURCE output directory, including every original stream')
        need(len(source_report['complete_output_inventory']) == 51,
             'all51 pre-report SOURCE outputs are retained in full')
        for relative, expected in source_report['complete_output_inventory'].items():
            path = source_root / relative
            need(path.is_relative_to(source_root), 'only declared source-relative output path')
            _, row = observe(path)
            need(row == expected, ('complete physical SOURCE output', relative))
        need(observe(source_root / 'source-policy.json')[0] == policy_raw
             and observe(source_root / 'source.hepta')[0] == candidate
             and observe(source_root / 'partition/runtime.hepta')[0] == candidate,
             'whole actual SOURCE proof and both source copies match the full checked policy')
        stage_record(source_report['stages'][0], source_root, 'partition',
                     partition_command(source_root), 60)

        reader = load_pinned(repository / build.ARTIFACT_READER,
            build.FIXED[build.ARTIFACT_READER], 'combined_main6d117_extensions2352_v1_all132_reader')
        reports, report_records, native_records = [], [], []
        for directory in roots[1:]:
            raw, record = observe(directory / 'report.json')
            report = json.loads(raw, object_pairs_hook=parser.unique_object)
            need(report['schema'] == 'heptatorch.combined-main6d117-extensions2352.pinned-toolchain-cold.v1'
                 and report['status'] == 'PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY'
                 and report['source_sha256'] == build.CANDIDATE_PIN['sha256']
                 and report['source_bytes'] == build.CANDIDATE_PIN['bytes']
                 and report['functions'] == 2352 and report['blocks'] == 25070
                 and report['instructions'] == 101906 and report['units'] == 42
                 and report['compile_link_processes'] == 43 and report['supervised_python_stages'] == 2
                 and report['unchanged_functions'] == 2309
                 and report['changed_functions'] == policy['changed_functions']
                 and report['added_functions'] == policy['added_functions']
                 and report['limits'] == build.PROCESS_LIMITS
                 and report['all_original132_artifacts_bound'] is True
                 and report['all_complete_inputs_rechecked'] is True
                 and report['future_native_gates_require_new_exact_ELF_binding'] is True
                 and all(report[name] is False for name in
                         ('toolchain_bootstrapped', 'historical_runtime_executed',
                          'result_executable_executed', 'Tensor_executed', 'Torch_executed',
                          'runtime_qualified', 'historical_numeric_qualification_transferred',
                          'automatic_retry')),
                 'complete own42-object build and no transferred numerical qualification')
            need(report['repository'] == str(repository) and report['output'] == str(directory)
                 and report['argv'] == invocation(BUILD, directory)
                 and report['orig_argv'] == ['python3.12', '-I', '-S', '-B', *report['argv']]
                 and report['interpreter'] == str(Path(sys.executable).resolve())
                 and report['python'] == sys.version
                 and len(report['stages']) == 2, 'exact two fresh build invocations and two supervised stages')
            input_paths = {repository / name for name in build.FIXED} | {
                repository / BUILD, repository / build.PARENT, repository / build.CANDIDATE}
            input_paths |= {directory / 'partition' / name
                            for name in ('manifest.json', 'partition.json', 'runtime.hepta')}
            input_paths |= {directory / 'partition/units' / (name + '.hepta') for name in unit_names}
            need(len(input_paths) == 92, 'all92 independently enumerated build inputs')
            inventory(report['bound_input_inventory'], input_paths, 'cold inputs')
            generated = {directory / name for name in (
                'source-policy.json', 'source.hepta', 'tools/stack-module-compiler',
                'tools/generator-session-linker-image16', 'original-archive-member-manifest.json',
                'archive-census.json', 'toolchain-discovery.json')}
            inventory(report['generated_input_inventory'], generated, 'cold generated inputs')
            need(observe(directory / 'source-policy.json')[0] == policy_raw
                 and observe(directory / 'source.hepta')[0] == candidate,
                 'entire fresh build policy/source equals formal SOURCE')
            source_manifest, _ = observe(source_root / 'partition/manifest.json')
            cold_manifest, _ = observe(directory / 'partition/manifest.json')
            need(source_manifest == cold_manifest
                 and json.loads(cold_manifest, object_pairs_hook=parser.unique_object) == prediction['manifest'],
                 'actual source and both independent partitions are byte-identical')
            for name, expected in zip(unit_names, prediction['units']):
                actual, _ = observe(directory / 'partition/units' / (name + '.hepta'))
                initial, _ = observe(source_root / 'partition/units' / (name + '.hepta'))
                need(actual == initial and pin(actual) == {
                    k: expected[k] for k in ('bytes', 'sha256', 'git_blob_sha1')},
                    ('all complete independent formally generated unit bytes', name))
            stage_record(report['stages'][0], directory, 'partition', partition_command(directory), 60)
            cold_command = [sys.executable, '-I', '-S', '-B',
                str(repository / 'tools/current_runtime/linker_image16_v1/portable.py'),
                '--manifest', str(directory / 'partition/manifest.json'),
                '--source-root', str(directory / 'partition'),
                '--compiler', str(directory / 'tools/stack-module-compiler'),
                '--linker', str(directory / 'tools/generator-session-linker-image16'),
                '--output', str(directory / 'native')]
            stage_record(report['stages'][1], directory, 'cold', cold_command, 1800)
            rebound = build.validate_new_build(repository, directory, candidate, summary,
                                               report['tool_copies'], reader)
            need(rebound == report['full_native_binding']
                 and rebound['native'] == report['actual_native'],
                 'complete actual build inputs/stack/receipts/132 artifacts independently rebound')
            physical = {}
            for relative, expected in rebound['all132_artifacts']['artifacts'].items():
                _, current = observe(directory / 'native' / relative, expected)
                need(current['physical'][-1] == 1, ('fresh single-link native artifact', relative))
                physical[relative] = current
            need(len(physical) == 132, 'all132 complete individual physical artifacts')
            reports.append(report)
            report_records.append(record)
            native_records.append(physical)
        pair = reader.check(roots[1] / 'native', roots[2] / 'native', 2352, build.PROFILE, repository)
        left, right = [report['full_native_binding']['all132_artifacts'] for report in reports]
        need(pair['status'] == 'PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY'
             and pair['compared_files'] == 132 and pair['actual_artifacts_compared_byte_for_byte'] is True
             and pair['shared_artifact_inodes_rejected'] is True and pair['receipts_independently_bound'] is True
             and pair['compared_artifacts'] == left['artifacts'] == right['artifacts']
             and pair['native_sha256'] == left['native_sha256'] == right['native_sha256'],
             'all132 complete bytes from distinct physical files, with original receipt predicates')
        recheck()
        result = dict(schema='heptatorch.combined-main6d117-extensions2352.formal-source-and-cold-pair.v1',
            status='PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY',
            source=build.CANDIDATE_PIN, parent=build.PARENT_PIN,
            functions=2352, blocks=25070, instructions=101906,
            changed_functions=policy['changed_functions'], added_functions=policy['added_functions'],
            unchanged_functions=2309, units_per_build=42, compile_link_processes=86,
            equal_complete_artifacts=132, native=left['artifacts']['heptatorch'],
            formal_source_report=source_record, original_reports=report_records,
            original_complete_pair_result=pair, actual_native_artifact_records=native_records,
            original_reader_inverse=reader.proof(repository),
            complete_rechecked_records=tracked, complete_external_build_input_custody_rechecked=True,
            actual_elf_discovered_from_complete_bytes=True, candidate_executed=False,
            Torch_executed=False, runtime_qualified=False, toolchain_bootstrapped=False)
        need(result == recorded_pair, 'whole original formal SOURCE/dual-cold pair reproduced')
        need(read(output) == (recorded_pair_raw, recorded_pair_identity)
             and read(original_pair)[0] == original_pair_raw,
             'original complete pair and original pair source remain physically unchanged')
        return result
    except BaseException:
        raise
