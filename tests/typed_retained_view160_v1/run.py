#!/usr/bin/env python3
"""Bind retained-view160 sources and supervise real fixed Torch with complete pure readback."""
import argparse
import ast
import fcntl
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import platform
import sys
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
INDEX = dict(bytes=1575659, sha256='54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416')
COMMON = dict(bytes=4977, sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
PROCESS = dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BASES = {
    'basis-cases.py': dict(bytes=2812, sha256='cd297617fe70019f52748a89d1497d0c1c021418fb0214b43362473be0fc11e7'),
    'read_actual.py': dict(bytes=17043, sha256='dc56576f574acb70bd4f0207d286585943de5ee29be9a224e732d575a6179dc8'),
    'basis-snapshot-reader.py': dict(bytes=14821, sha256='ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df'),
    'entry-template.py': dict(bytes=860, sha256='7a9e65f855c98f5aff9c152556b267fca3a42bf78afece44cce36af23a83e885'),
    'pure-entry-template.py': dict(bytes=1629, sha256='b9bb0790a2cd6cf87b8cd13340da4565bf1ee904ebcff6943dfaf2124dee9413'),
    'collect.py': dict(bytes=14710, sha256='b2bddf6d5e2a80cc73d3d942dbcff8f3b377011d6884678084572a0d2e34d9ef'),
}
ORIGINAL_CASES_PATH = '/data/heptatorch-26f138-typed-clone4-reference-v1/source/tests/typed_clone_lifecycle_v1/cases.py'
ORIGINAL_READER_PATH = '/data/heptatorch-26f138-native-clone-retained720-v1/source/tests/rankn_triangle_autograd_v1/reference_rows.py'
ANCHOR_PATH = '/data/heptatorch-26f138-native-clone-retained720-v1/source/compatibility/pytorch-official-wheel-members.json'

def need(value, message):
    if not value:
        raise AssertionError(message)

def common_module():
    path = FIXED / 'common.py'
    raw = path.read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == COMMON,
         'whole fixed-CI byte identity module')
    spec = importlib.util.spec_from_file_location('retainedview160_reference_run_common', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

common = common_module()

def derive(original, edits):
    value = original.decode()
    log = []
    for old, new in edits:
        count = value.count(old)
        need(count > 0 and old != new and new not in value, ('full counted unique reversible source edit', old))
        value = value.replace(old, new)
        log.append(dict(before=old, after=new, count=count))
    inverse = value
    for row in reversed(log):
        need(inverse.count(row['after']) == row['count'], 'every complete reverse edit has its original cardinality')
        inverse = inverse.replace(row['after'], row['before'])
    need(inverse.encode() == original, 'entire original source recovered byte for byte')
    compile(value, '<explicit-declared-source-derivation>', 'exec')
    return value.encode(), dict(original=common.bytes_pin(original),
        derived=common.bytes_pin(value.encode()), edits=log, whole_original_inverse=True)

def functions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}

def equal_files(left, right):
    with left.open('rb') as a, right.open('rb') as b:
        while True:
            x, y = a.read(common.CHUNK), b.read(common.CHUNK)
            need(x == y, 'all complete physical custody bytes agree')
            if not x:
                return

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('repository', 'basis-restored', 'environment', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual pure supervisor uses -I -S -B without optimization')
    need(sys.version_info[:2] == (3, 12) and platform.machine() == 'x86_64'
         and sys.platform == 'linux', 'actual Linux x86_64 CPython3.12 supervisor')
    repository = args.repository.resolve(strict=True)
    restored = args.basis_restored.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists(), 'fresh separate actual160 producer output')
    output.mkdir(parents=True, exist_ok=False)
    source = output / 'source'
    source.mkdir()
    result = dict(schema='heptatorch.typed-retainedview160.complete-new-CI-reference.v1',
        status='RUNNING', processes={}, native_executed=False,
        new_physical_environment=True, old_actual_or_native_PASS_transferred=False,
        full_pytorch_rewrite_complete=False, expected_gradient_arithmetic_computed=False)
    try:
        inputs = common.source_manifest(HERE, args.source_manifest_sha256)
        verification = common.module(HERE / 'verify-source.py', 'retainedview160_complete_source_inverse')
        common.save(output / 'complete-source-inverses.json', verification.check())
        inputs.update(common.source_manifest(FIXED, FIXED_MANIFEST))
        environment_path = args.environment.resolve(strict=True)
        environment_raw = common.read(environment_path)
        need(common.bytes_pin(environment_raw)['sha256'] == args.environment_sha256,
             'caller-pinned complete new physical reference environment')
        environment = json.loads(environment_raw)
        need(environment['source_manifest_sha256'] == FIXED_MANIFEST,
             'fixed complete environment restoration producer')
        inputs[str(environment_path)] = common.identity(environment_path)
        index_path = repository / 'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'
        index_raw = common.read(index_path, INDEX)
        index = json.loads(index_raw)
        inputs[str(index_path)] = common.identity(index_path)
        restored_report_path = restored / 'report.json'
        restoration = json.loads(common.read(restored_report_path))
        need(restoration['status'] == 'PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE'
             and restoration['complete_original_files'] == 2293
             and restoration['complete_original_bytes'] == 505889723,
             'full original source archive restoration has its distinct completed outcome')
        inputs[str(restored_report_path)] = common.identity(restored_report_path)
        tree = restored / 'tree'
        selected = {}
        for original in (ORIGINAL_CASES_PATH, ANCHOR_PATH):
            logical = index['frozen_root'] + original
            need(logical in index['files'], 'selected complete original source exists in the immutable index')
            expected = index['files'][logical]
            path = (tree / logical.lstrip('/')).resolve(strict=True)
            row = common.identity(path)
            need(common.simple(row) == {key: expected[key] for key in ('bytes', 'sha256')}
                 and row['mode'] == expected['mode'], 'every selected whole original source and mode')
            selected[original] = path
            inputs[str(path)] = row
        bases = {name: common.read(HERE / name, expected) for name, expected in BASES.items()}
        for path in (source, HERE, selected[ORIGINAL_CASES_PATH]):
            need("'" not in str(path) and '\\' not in str(path) and '\n' not in str(path),
                 'explicit literal-safe real file path')
        cases_raw, cases_proof = derive(bases['basis-cases.py'], [
            (ORIGINAL_CASES_PATH, str(selected[ORIGINAL_CASES_PATH]))])
        reader_raw, reader_proof = derive(bases['read_actual.py'], [
            (ORIGINAL_READER_PATH, str(HERE / 'basis-snapshot-reader.py')),
            ('__DIRECT_CASES__', str(HERE / 'cases.py'))])
        need(functions(cases_raw) == functions(bases['basis-cases.py'])
             and functions(reader_raw) == functions(bases['read_actual.py']),
             'all original population and complete reader function/class bodies byte-identical')
        cases_path = source / 'cases.py'
        reader_path = source / 'read_actual.py'
        with cases_path.open('xb') as stream:
            stream.write(cases_raw)
        with reader_path.open('xb') as stream:
            stream.write(reader_raw)
        derivation = dict(cases=cases_proof, reader=reader_proof,
            all_population_and_reader_function_bodies_byte_identical=True,
            original_observe_whole_source_inverse=True,
            numerical_assertions_removed_or_relaxed=False)
        common.save(source / 'original-source-inverses.json', derivation)
        inputs[str(cases_path)] = common.identity(cases_path)
        inputs[str(reader_path)] = common.identity(reader_path)
        inputs[str(source / 'original-source-inverses.json')] = common.identity(source / 'original-source-inverses.json')
        cases = common.module(cases_path, 'retainedview160_supervisor_original_population', common.bytes_pin(cases_raw))
        direct = common.module(HERE / 'cases.py', 'retainedview160_complete_new_population',
            dict(bytes=3742, sha256='6b8bd8f25aa366e5d7e1b65f3f2cbdfb4355d5ce49f258cc67f1d73eb31dbdc1'))
        recipes = direct.cases(cases)
        need(len(recipes) == 160 and direct.coverage(recipes)['backward_calls'] == 640
             and direct.coverage(recipes)['view_retain_calls'] == 320,
             'all160 logical retained-view and normal retained-clone cases')
        entry_path = source / 'entry.py'
        profile = dict(schema='heptatorch.typed-retainedview160.new-CI-profile.v1',
            fixed_manifest_sha256=FIXED_MANIFEST,
            producer_manifest_sha256=args.source_manifest_sha256,
            entry_path=str(entry_path), cases_path=str(cases_path),
            original_cases_path=str(selected[ORIGINAL_CASES_PATH]),
            anchor_path=str(selected[ANCHOR_PATH]), inputs=inputs)
        profile_path = source / 'profile.json'
        common.save(profile_path, profile)
        profile_sha = common.identity(profile_path)['sha256']
        entry_raw, entry_proof = derive(bases['entry-template.py'], [
            ('__PROFILE_PATH__', str(profile_path)),
            ('__PROFILE_SHA__', profile_sha),
            ('__COLLECTOR_PATH__', str(HERE / 'collect.py')),
            ('__COLLECTOR_SHA__', BASES['collect.py']['sha256'])])
        with entry_path.open('xb') as stream:
            stream.write(entry_raw)
        common.save(source / 'actual-entry-inverse.json', entry_proof)
        pure_raw, pure_proof = derive(bases['pure-entry-template.py'], [
            ('__READER_PATH__', str(reader_path)),
            ('__READER_SHA__', common.bytes_pin(reader_raw)['sha256'])])
        pure_path = source / 'pure-entry.py'
        with pure_path.open('xb') as stream:
            stream.write(pure_raw)
        common.save(source / 'pure-entry-inverse.json', pure_proof)
        for path in source.iterdir():
            need(path.is_file() and not path.is_symlink(), 'all generated source files are explicit ordinary files')
            inputs[str(path)] = common.identity(path)
        prefix = Path(environment['private_prefix']).resolve(strict=True)
        reference_repository = Path(environment['reference_repository']).resolve(strict=True)
        pins = common.load_pins(FIXED)
        custody = common.module(FIXED / 'custody.py', 'retainedview160_actual_complete_private_custody',
            dict(bytes=8581, sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'))
        process = common.module(FIXED / 'basis-process.py', 'retainedview160_unchanged_original_process', PROCESS)
        def run(label, command, cwd):
            directory = output / label
            directory.mkdir()
            intent = dict(argv=command, cwd=str(cwd), timeout_seconds=1200)
            common.save(directory / 'request-intent.json', intent)
            inspect.signature(process.execute).bind(command, directory, 1200, cwd=cwd, mirror_stderr=False)
            receipt = process.execute(command, directory, 1200, cwd=cwd, mirror_stderr=False)
            result['processes'][label] = receipt
            need(json.loads(common.read(directory / 'runner.json')) == receipt
                 and json.loads(common.read(directory / 'request-intent.json')) == intent,
                 'complete original actual request and authoritative child terminal')
            for channel in ('stdout', 'stderr'):
                need(common.simple(common.identity(directory / ('runner.' + channel))) ==
                     dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                     'each whole actual stream through EOF')
            need(common.complete_receipt(receipt, command),
                 'actual complete child exit0, both EOF, empty stderr and no cleanup: ' + label)
            return receipt
        actual_command = [str(prefix / pins['python']['path']), '-B', str(entry_path),
            '--environment', str(environment_path), '--environment-sha256', args.environment_sha256,
            '--output', str(output / 'actual')]
        actual_receipt = None
        lock_path = prefix / 'strict-oracle.lock'
        lock_before = common.identity(lock_path)
        need(lock_before['nlink'] == 1, 'original unique physical reference lock')
        with lock_path.open('r+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = custody.verify(environment_path, args.environment_sha256)
            common.save(output / 'complete-private-before.json', before)
            del before
            try:
                actual_receipt = run('actual-process', actual_command, reference_repository)
            finally:
                after = custody.verify(environment_path, args.environment_sha256)
                common.save(output / 'complete-private-after.json', after)
                del after
                equal_files(output / 'complete-private-before.json', output / 'complete-private-after.json')
                need(common.identity(lock_path) == lock_before, 'exclusive locking changed no original file bytes or identity')
        # No lock is retained while pure or native readers execute.
        need(actual_receipt is not None, 'actual reference process has an authoritative terminal')
        actual_report_path = output / 'actual/retainedview160/report.json'
        actual = json.loads(common.read(actual_report_path))
        combined_path = output / 'actual/retainedview160-report.json'
        combined = json.loads(common.read(combined_path))
        provenance_path = output / 'actual/report.json'
        provenance = json.loads(common.read(provenance_path))
        need(combined['status'] == 'PASS_NEW_RETAINED_VIEW160_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN'
             and provenance['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and provenance['actual_process']['pid'] == actual_receipt['pid']
             and provenance['actual_process']['argv'] == actual_command
             and provenance['actual_process']['cwd'] == str(reference_repository)
             and provenance['actual_process']['flags'] ==
                 dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
             and provenance['actual_process']['python'] == common.identity(prefix / pins['python']['path'])
             and combined['original_eleven_report'] == common.simple(common.identity(provenance_path))
             and combined['actual_process'] == provenance['actual_process']
             and actual['process']['pid'] == actual_receipt['pid']
             and actual['process']['argv'] == actual_command
             and combined['audit'] == combined['actual_original_eleven_audit'] ==
                 provenance['audit'] == dict(process_attempts=0),
             'full actual160 numerical process and untouched original eleven report describe one real child')
        pure_command = [sys.executable, '-I', '-S', '-B', str(pure_path),
            '--actual', str(output / 'actual/retainedview160'), '--output', str(output / 'reference-readback.json')]
        run('pure-process', pure_command, output)
        pure = json.loads(common.read(output / 'reference-readback.json'))
        need(actual['status'] == 'PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_VIEW160'
             and pure['status'] == 'PASS_COMPLETE_ACTUAL_TYPED_RETAINED_VIEW160_READBACK'
             and actual['counts'] == pure['counts'] == combined['counts']
             and actual['population_sha256'] == pure['population_sha256'] ==
                 combined['population_sha256'] == cases.digest(recipes)
             and actual['actual_torch_executed'] is True and actual['native_executed'] is False
             and pure['actual_torch_executed'] is False and pure['native_executed'] is False,
             'all160 complete actual values and every original pure-reader predicate')
        common.unchanged(combined['source_inputs'])
        common.unchanged(provenance['inputs'])
        common.unchanged(inputs)
        result.update(status='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160',
            population_sha256=cases.digest(recipes), coverage=direct.coverage(recipes),
            actual_reference=actual, complete_reference_readback=pure,
            actual_reference_report=common.simple(common.identity(actual_report_path)),
            actual_collector_report=common.simple(common.identity(combined_path)),
            original_eleven_report=common.simple(common.identity(provenance_path)),
            complete_private_before=common.identity(output / 'complete-private-before.json'),
            complete_private_after=common.identity(output / 'complete-private-after.json'),
            entire_before_after_custody_equal=True, installation_files=17467, wheel_members=12567,
            actual_torch_executed=True, all_actual_outcomes_preserved=True,
            source_inputs=inputs, complete_source_inputs_unchanged=True,
            environment=common.bytes_pin(environment_raw), environment_path=str(environment_path),
            original_source_inverses=derivation,
            lock_scope='whole private before / original11 and new160 actual child / whole private after',
            lock_held_during_pure_or_native=False,
            new_native_numerical_qualification=False)
    except BaseException as error:
        result.update(status='FAIL_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    common.save(output / 'report.json', result)
    print(json.dumps({key: result.get(key) for key in ('status', 'coverage', 'installation_files',
          'wheel_members', 'error')}, sort_keys=True), flush=True)
    return 0 if result['status'] == 'PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160' else 1

if __name__ == '__main__':
    raise SystemExit(main())
