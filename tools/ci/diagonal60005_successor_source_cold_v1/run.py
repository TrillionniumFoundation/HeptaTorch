#!/usr/bin/env python3
"""Build diagonal60005 from new SOURCE records and the two fixed HIA tools."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import stat
import sys
import traceback

PACKAGE = 'tools/ci/diagonal60005_successor_source_cold_v1'
CANDIDATE = 'tools/current_runtime/rankn_diagonal_backward60005_successor_v2'
RECOVERY = 'tools/ci/corrected2364_archive_recovery_v1'
RECOVERED = Path('/tmp/heptatorch_corrected2364_archive_recovery_ci_v1')
SOURCE_LOCK = '5ea8870759f3669c11cdca09b50df4bb0feed084181f01b0037fbc8b3ab837fa'
COLD_LOCK = 'f1bf614e7259e717860283291dd0bd7f237af318d84252f62570359540cd6f25'
RECOVERY_LOCK = '766c4a2d745be24593a076e67e1ece6c17c21943fe639c758dfd158fca483953'
NATIVE = {'bytes': 9023488,
          'sha256': '5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81',
          'git_blob_sha1': 'fecc80b92a4bb0de7692f5a4d581def3084397b9'}
TOOLS = {
    'stack-module-compiler': {
        'archive_path': 'stages/cold/own-cold-v1/native/toolchain/stack-module-compiler',
        'bytes': 729088,
        'sha256': 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'},
    'generator-session-linker-image16': {
        'archive_path': 'stages/cold/own-cold-v1/native/toolchain/stack-linker-session',
        'bytes': 450560,
        'sha256': '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'},
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


def signature(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'ordinary canonical single-link file: '+str(path))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), 'opened exact input')
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before), 'stable open input')
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         'stable complete input')
    actual = pin(raw)
    if expected is not None:
        need(all(actual[k] == value for k, value in expected.items()), 'input pin: '+str(path))
    return raw, dict(pin=actual, physical=signature(before))


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and str(p) == name and '..' not in p.parts
         and '\0' not in name, 'normalized relative path')
    return Path(name)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path)[0] == raw, 'complete report readback')
    return pin(raw)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_source_report(report, original_inputs):
    need(report['schema'] == 'heptatorch.diagonal60005.successor-SOURCE.v2'
         and report['status'] == 'PASS_NEW_SOURCE_ONLY', 'new SOURCE success')
    need(report['functions'] == 2379 and report['blocks'] == 25247
         and report['instructions'] == 102837 and report['units'] == 43
         and report['finite_recipes'] == 132 and report['complete_parent_inverse']
         and report['unchanged_noncommand_parent_bodies'] == 2363
         and report['all_inputs_unchanged'], 'complete new SOURCE scope')
    need(all(report[k] is False for k in ('prior_local2379_source_inherited',
         'native_executed', 'Torch_executed', 'compiler_executed')), 'SOURCE execution boundary')
    need(set(report['inputs']) == set(original_inputs), 'all original49 inputs')
    for name, record in report['inputs'].items():
        need({k: record[k] for k in ('bytes', 'sha256', 'git_blob_sha1')}
             == original_inputs[name]['pin'], 'SOURCE original input bytes')
        need(record['physical'] == original_inputs[name]['physical'],
             'SOURCE binds this new physical root')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-lock-sha256', required=True)
    parser.add_argument('--source-only', action='store_true',
                        help='Run the same input/materialization/SOURCE gates without recovery or compilation.')
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated Python assertions')
    need(re.fullmatch('[0-9a-f]{64}', args.source_lock_sha256), 'explicit complete CI lock')
    repo = args.repository.resolve(strict=True)
    here = Path(__file__).resolve().parent
    need(here == repo/PACKAGE, 'exact invoked checkout controller')
    out = args.output.absolute()
    out.parent.mkdir(parents=True, exist_ok=True)
    need(out.parent.resolve(strict=True) == out.parent, 'canonical new output parent')
    out.mkdir()
    report = dict(schema='heptatorch.diagonal60005.successor-source-cold-ci.v1',
                  status='STARTED', source_only=args.source_only,
                  original_processes=[], runtime_qualified=False,
                  result_executable_executed=False, Torch_executed=False,
                  historical_SOURCE_report_reused=False,
                  old_native_process_replayed=False,
                  argv=sys.argv, orig_argv=sys.orig_argv)
    checkout_before = {}
    materialized = {}
    try:
        lock_raw, lock_record = read(here/'source-lock.json',
                                    {'sha256': args.source_lock_sha256})
        lock = json.loads(lock_raw)
        need(lock['schema'] == 'heptatorch.diagonal60005.source-cold-ci-lock.v1',
             'exact CI lock schema')
        need(set(p.name for p in here.iterdir()) == {'run.py', 'README.md', 'source-lock.json'},
             'complete CI package inventory')
        checkout_before[PACKAGE+'/source-lock.json'] = lock_record
        for name, expected in lock['inputs'].items():
            raw, record = read(repo/relative(name), expected)
            checkout_before[name] = record
            if name.endswith('.py'):
                ast.parse(raw, filename=name)
            elif name.endswith('.json'):
                json.loads(raw)
        need(read(Path(__file__))[1] == checkout_before[PACKAGE+'/run.py'],
             'exact locked invocation source')
        source_raw, _ = read(repo/CANDIDATE/'source-lock.json', {'sha256': SOURCE_LOCK})
        cold_raw, _ = read(repo/CANDIDATE/'cold-source-v2/lock.json', {'sha256': COLD_LOCK})
        source_lock, cold_lock = json.loads(source_raw), json.loads(cold_raw)
        need(len(source_lock['files']) == 49 and len(cold_lock['files']) == 24,
             'unchanged SOURCE49 and cold24')
        selected = dict(source_lock['files'])
        selected['source-lock.json'] = pin(source_raw)
        for name, expected in cold_lock['files'].items():
            need(name not in selected or selected[name] == expected, 'identical shared source')
            selected[name] = expected
        selected['cold-source-v2/lock.json'] = pin(cold_raw)
        need(len(selected) == 69 and selected == lock['materialized_inputs'],
             'exact independent69 inputs')
        task = out/'task'
        task.mkdir()
        for name, expected in selected.items():
            source = repo/CANDIDATE/relative(name)
            raw, record = read(source, expected)
            need(checkout_before[CANDIDATE+'/'+name] == record, 'whole checked-out source unchanged')
            target = task/relative(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(raw)
            target.chmod(0o400)
            copied, copied_record = read(target, expected)
            need(copied == raw, 'complete new source copy')
            materialized[name] = copied_record
        need(len({(row['physical'][0], row['physical'][1]) for row in materialized.values()}) == 69,
             'all69 newly created independent files')
        save(out/'materialization.json', dict(
            schema='heptatorch.diagonal60005.ci-independent69.v1',
            source_checkout=checkout_before, new_inputs=materialized,
            files=69, bytes=sum(row['pin']['bytes'] for row in materialized.values()),
            historical_report_reused=False))
        supervisor = load_module(repo/'tests/current_runtime_process.py',
                                 'diagonal60005_original_ci_supervisor')
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))

        def child(name, command, timeout):
            folder = out/'processes'/name
            folder.mkdir(parents=True)
            receipt = supervisor.execute(command, folder, timeout, cwd=repo)
            report['original_processes'].append(dict(name=name, directory=str(folder), receipt=receipt))
            need(receipt.get('exit_code') == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and receipt['stderr_bytes'] == 0
                 and not any(receipt.get(k) for k in ('forced_cleanup', 'execution_error',
                         'cleanup_errors', 'running_descendants_after_cleanup')),
                 'complete original child: '+name)
            return receipt

        child('source', [sys.executable, '-I', '-S', '-B', str(task/'source_gate.py'),
                        '--root', str(task), '--output', str(task/'source-execution-v2'),
                        '--source-lock-sha256', SOURCE_LOCK], 180)
        source_report_raw, source_report_record = read(task/'source-execution-v2/report.json')
        source_report = json.loads(source_report_raw)
        original49 = {name: materialized[name] for name in source_lock['files']}
        validate_source_report(source_report, original49)
        report['new_SOURCE_report'] = source_report_record
        report['SOURCE'] = dict(functions=2379, units=43, recipes=132, parent_inverse=True)
        if args.source_only:
            report['status'] = 'PASS_DIAGONAL_CI_SOURCE_ONLY'
        else:
            need(not RECOVERED.exists(), 'fresh recovery root for this independent CI job')
            child('recover-fixed-tools', [sys.executable, '-I', '-S', '-B',
                  str(repo/RECOVERY/'run.py'), '--repository', str(repo),
                  '--output', str(out/'tool-recovery'),
                  '--source-lock-sha256', RECOVERY_LOCK], 900)
            recovery_raw, recovery_record = read(RECOVERED/'recovery-report.json')
            recovery = json.loads(recovery_raw)
            need(recovery['status'] == 'PASS_FIVE_ARCHIVES_ALL6186_MEMBERS'
                 and recovery['files'] == 6186 and recovery['bytes'] == 190896871
                 and len(recovery['stages']) == 5, 'complete exact original tool recovery')
            report['tool_recovery_report'] = recovery_record
            tools = task/'tools'
            tools.mkdir()
            report['tools'] = {}
            for name, expected in TOOLS.items():
                source = RECOVERED/expected['archive_path']
                raw, original = read(source, {k: expected[k] for k in ('bytes', 'sha256')})
                target = tools/name
                with target.open('xb') as stream:
                    stream.write(raw)
                target.chmod(0o500)
                copied, own = read(target, original['pin'])
                need(copied == raw, 'whole fixed tool copy')
                report['tools'][name] = dict(original=original, own=own)
            for name, record in materialized.items():
                need(read(task/name)[1] == record, 'all source physical identities remain unchanged')
            child('own-cold', [sys.executable, '-I', '-S', '-B', str(task/'cold-source-v2/build.py'),
                  '--source-report-sha256', source_report_record['pin']['sha256'],
                  '--cold-source-lock-sha256', COLD_LOCK], 2400)
            cold_report_raw, cold_report_record = read(task/'own-cold-v2/report.json')
            cold = json.loads(cold_report_raw)
            need(cold['status'] == 'PASS_OWN_DIAGONAL60005_COLD_ONLY'
                 and cold['actual_SOURCE'] == source_report_record['pin']
                 and cold['source_functions'] == 2379 and cold['source_units'] == 43
                 and cold['tool_processes'] == 44 and cold['complete_artifacts'] == 135
                 and len(cold['actual_artifact_binding']['artifacts']) == 135
                 and cold['compiler_executed'] and cold['linker_executed']
                 and cold['all_inputs_unchanged'], 'complete own new43 cold build')
            need(all(cold[k] is False for k in ('result_executable_executed', 'torch_executed',
                 'runtime_qualified', 'qualification_transferred')), 'cold qualification boundary')
            native_raw, native_record = read(task/'own-cold-v2/native/heptatorch', NATIVE)
            need(cold['native'] == native_record['pin'] == NATIVE,
                 'cross-host byte-identical observed diagonal native image')
            report.update(status='PASS_DIAGONAL_CI_SOURCE_AND_OWN_COLD',
                          own_cold_report=cold_report_record, native=native_record,
                          cold_units=43, tool_processes=44, complete_artifacts=135,
                          cross_host_native_bytes_identical=True)
        checkout_after = {name: read(repo/name)[1] for name in checkout_before}
        materialized_after = {name: read(task/name)[1] for name in materialized}
        need(checkout_after == checkout_before and materialized_after == materialized,
             'all source byte and physical identities unchanged after completion')
        report['inputs_before'] = checkout_before
        report['inputs_after'] = checkout_after
        report['materialized_before'] = materialized
        report['materialized_after'] = materialized_after
        report['all_inputs_unchanged'] = True
        save(out/'report.json', report)
        print(json.dumps({k: report[k] for k in ('status', 'source_only', 'SOURCE',
              'runtime_qualified', 'result_executable_executed', 'all_inputs_unchanged')}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status='FAIL_DIAGONAL_CI', error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc(),
                      inputs_before=checkout_before, materialized_before=materialized)
        save(out/'failure.json', report)
        print(json.dumps({'status': report['status'], 'error': str(error)}, sort_keys=True), file=sys.stderr)
        raise


if __name__ == '__main__':
    raise SystemExit(main())

