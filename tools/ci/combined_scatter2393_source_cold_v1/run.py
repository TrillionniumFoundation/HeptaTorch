#!/usr/bin/env python3
"""Build combined2393 from new SOURCE records and the two fixed HIA tools."""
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

PACKAGE = 'tools/ci/combined_scatter2393_source_cold_v1'
CANDIDATE = 'tools/current_runtime/combined_scatter2393_v1'
RECOVERY = 'tools/ci/corrected2364_archive_recovery_v1'
RECOVERED = Path('/tmp/heptatorch_corrected2364_archive_recovery_ci_v1')
SOURCE_LOCK = '5480d6ab096ae6c2ef882a516b22ebc75a88d8d212246f4e95f036c83f5b1aae'
COLD_TEMPLATE_LOCK = 'a2add904dc1e378589e6d90487d41618553651f459b1719345d0b4d9fec2c2c5'
RECOVERY_LOCK = '766c4a2d745be24593a076e67e1ece6c17c21943fe639c758dfd158fca483953'
NATIVE = {'bytes': 9064448,
          'sha256': 'ca8949051685b9291c1ce5616ceaa5f890afb7c4ebfea286721dd41eaf3a19cb',
          'git_blob_sha1': 'd6f5ed66c2d840f36f0f345cca064ec5b7ec74b6'}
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


def validate_source_report(report, original_inputs, source_lock):
    need(report['schema'] == 'heptatorch.combined-scatter2393.actual-source.v1'
         and report['status'] == 'PASS_SOURCE_ONLY', 'new combined SOURCE success')
    partition = report['partition']
    typed = report['typed']
    need(partition['functions'] == partition['complete_core_bodies_matched'] == 2393
         and partition['blocks'] == 25343 and partition['instructions'] == 103322
         and partition['units_planned'] == 43, 'complete new combined SOURCE scope')
    need(typed['status'] == 'PASS_STATIC_TYPED_SOURCE_ONLY'
         and typed['full_candidate_functions'] == 2393 and typed['reviewed_bodies'] == 9
         and typed['maximum_block_parameters'] <= 16, 'all nine actual typed bodies')
    need(report['candidate'] == source_lock['candidate']
         and report['parents'] == source_lock['parents'] and report['whole_parent_inverses']
         and not report['parent_qualifications_transferred']
         and report['qualification'] == dict(cold=None, native=None, pure=None, official=None),
         'whole parent inverses and SOURCE-only boundary')
    need(all(report[k] is False for k in ('native_executed', 'Torch_executed', 'compiler_executed'))
         and partition['compiler_executed'] is False and partition['runtime_executed'] is False,
         'SOURCE execution boundary')
    need(set(report['inputs']) == set(original_inputs) and len(original_inputs) == 26,
         'all original25 source bodies plus their lock')
    need(len(report['outputs']) == 53, 'all53 fresh SOURCE outputs before its report')
    for name, record in report['inputs'].items():
        need({k: record[k] for k in ('bytes', 'sha256', 'git_blob_sha1')}
             == original_inputs[name]['pin'], 'SOURCE original input bytes')
        need(record['physical'] == original_inputs[name]['physical'],
             'SOURCE binds this new physical root')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--node', type=Path, required=True)
    parser.add_argument('--source-lock-sha256', required=True)
    parser.add_argument('--source-only', action='store_true',
                        help='Run identical materialization and new SOURCE gates without tool recovery or compilation.')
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
    report = dict(schema='heptatorch.combined-scatter2393.source-cold-ci.v1',
                  status='STARTED', source_only=args.source_only,
                  original_processes=[], runtime_qualified=False,
                  result_executable_executed=False, Torch_executed=False,
                  historical_SOURCE_report_reused=False,
                  historical_cold_lock_used_as_new_identity=False,
                  old_native_process_replayed=False,
                  argv=sys.argv, orig_argv=sys.orig_argv)
    checkout_before = {}
    materialized = {}
    generated = {}
    try:
        lock_raw, lock_record = read(here/'source-lock.json',
                                    {'sha256': args.source_lock_sha256})
        lock = json.loads(lock_raw)
        need(lock['schema'] == 'heptatorch.combined-scatter2393.source-cold-ci-lock.v1',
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
        cold_template_raw, _ = read(repo/CANDIDATE/'cold-v1/lock.json',
                                    {'sha256': COLD_TEMPLATE_LOCK})
        source_lock, cold_template = json.loads(source_raw), json.loads(cold_template_raw)
        need(source_lock['schema'] == 'heptatorch.combined-scatter2393.source-lock.v1'
             and len(source_lock['files']) == 25
             and cold_template['schema'] == 'heptatorch.combined-scatter2393.frozen-cold-source.v1'
             and len(cold_template['files']) == 17
             and cold_template['source'] == source_lock['candidate'],
             'unchanged SOURCE25 and cold17 template')
        dynamic = {'source-actual-v1/report.json', 'source-actual-v1/partition/manifest.json'}
        dynamic.update('tools/'+name for name in TOOLS)
        need(len(dynamic) == 4 and dynamic <= set(cold_template['files']),
             'exact two fresh SOURCE outputs and two recovered tools')
        selected = dict(source_lock['files'])
        selected['source-lock.json'] = pin(source_raw)
        for name, expected in cold_template['files'].items():
            if name in dynamic:
                continue
            need(name not in selected or selected[name] == expected, 'identical shared source')
            selected[name] = expected
        need(len(selected) == 33 and selected == lock['materialized_inputs'],
             'exact independent33 static inputs')
        need(all(not name.startswith(('source-actual-v1/', 'own-cold-v1/', 'tools/'))
                 for name in selected), 'no desktop SOURCE, cold products or tools materialized')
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
        need(len({(row['physical'][0], row['physical'][1]) for row in materialized.values()}) == 33,
             'all33 newly created independent files')
        save(out/'materialization.json', dict(
            schema='heptatorch.combined-scatter2393.ci-independent33.v1',
            source_checkout=checkout_before, new_inputs=materialized,
            files=33, bytes=sum(row['pin']['bytes'] for row in materialized.values()),
            historical_report_reused=False,
            desktop_cold_template=pin(cold_template_raw),
            dynamic_inputs_created_later=sorted(dynamic)))
        supervisor = load_module(repo/'tests/current_runtime_process.py',
                                 'combined_scatter2393_original_ci_supervisor')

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

        node = args.node.resolve(strict=True)
        _, node_record = read(node)
        need(os.access(node, os.X_OK), 'explicit executable Node interpreter')
        child('node-version', [str(node), '--version'], 30)
        report['node_interpreter'] = dict(path=str(node), **node_record)
        child('source', [sys.executable, '-I', '-S', '-B', str(task/'source_gate.py'),
                        '--root', str(task), '--output', str(task/'source-actual-v1'),
                        '--node', str(node), '--source-lock-sha256', SOURCE_LOCK], 180)
        source_report_raw, source_report_record = read(task/'source-actual-v1/report.json')
        source_report = json.loads(source_report_raw)
        original26 = {name: materialized[name] for name in set(source_lock['files'])|{'source-lock.json'}}
        validate_source_report(source_report, original26, source_lock)
        need(source_report['source_lock'] == pin(source_raw), 'new SOURCE fixed lock identity')
        report['new_SOURCE_report'] = source_report_record
        report['SOURCE'] = dict(functions=2393, blocks=25343, instructions=103322,
                                units=43, typed_bodies=9, parent_inverse=True)
        if args.source_only:
            report['status'] = 'PASS_COMBINED_SCATTER2393_CI_SOURCE_ONLY'
        else:
            resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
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
                generated['tools/'+name] = own
            fresh_files = {}
            for name, expected in cold_template['files'].items():
                raw, record = read(task/relative(name),
                                   None if name == 'source-actual-v1/report.json' else expected)
                fresh_files[name] = pin(raw)
            need(len(fresh_files) == 17
                 and fresh_files['source-actual-v1/report.json'] == source_report_record['pin'],
                 'fresh cold lock binds this SOURCE report and all17 actual inputs')
            fresh_cold_lock = dict(cold_template)
            fresh_cold_lock['files'] = fresh_files
            fresh_lock_pin = save(task/'cold-v1/lock.json', fresh_cold_lock)
            (task/'cold-v1/lock.json').chmod(0o400)
            generated['cold-v1/lock.json'] = read(task/'cold-v1/lock.json')[1]
            report['generated_cold_lock'] = dict(
                template=pin(cold_template_raw), actual=fresh_lock_pin,
                new_SOURCE=source_report_record['pin'], complete_inputs=fresh_files,
                old_physical_records_reused=False)
            for name, record in materialized.items():
                need(read(task/name)[1] == record, 'all source physical identities remain unchanged')
            child('own-cold', [sys.executable, '-I', '-S', '-B', str(task/'cold-v1/build.py'),
                  '--source-report-sha256', source_report_record['pin']['sha256'],
                  '--cold-source-lock-sha256', fresh_lock_pin['sha256']], 2400)
            cold_report_raw, cold_report_record = read(task/'own-cold-v1/report.json')
            cold = json.loads(cold_report_raw)
            need(cold['status'] == 'PASS_OWN_COMBINED_SCATTER2393_COLD_ONLY'
                 and cold['actual_SOURCE'] == source_report_record['pin']
                 and cold['source'] == source_lock['candidate']
                 and cold['source_functions'] == 2393 and cold['source_units'] == 43
                 and cold['tool_processes'] == 44 and cold['complete_artifacts'] == 135
                 and len(cold['actual_artifact_binding']['artifacts']) == 135
                 and len(cold['inputs']) == 90
                 and cold['compiler_executed'] and cold['linker_executed']
                 and cold['all_inputs_unchanged'], 'complete own new43 cold build')
            need(all(cold[k] is False for k in ('result_executable_executed', 'torch_executed',
                 'runtime_qualified', 'qualification_transferred')), 'cold qualification boundary')
            build_raw, _ = read(task/'own-cold-v1/native/build.json', cold['build_report'])
            build = json.loads(build_raw)
            need(build['status'] == 'PASS_NATIVE_BUILD_ONLY'
                 and build['functions'] == build['complete_core_bodies_matched'] == 2393
                 and build['blocks'] == 25343 and build['instructions'] == 103322
                 and build['units_planned'] == 43 and len(build['processes']) == 44
                 and not build['objects_reused'] and build['all_inputs_unchanged'],
                 'whole actual new2393 build')
            need(build['limits']['parameters'] == 16 and build['limits']['results'] == 3
                 and build['limits']['image_bytes'] == 16777216
                 and build['limits']['link_bytes'] == 33554432,
                 'unchanged16-parameter image16 and link32 gates')
            native_raw, native_record = read(task/'own-cold-v1/native/heptatorch', NATIVE)
            need(cold['native'] == native_record['pin'] == NATIVE,
                 'cross-host byte-identical observed combined native image')
            report.update(status='PASS_COMBINED_SCATTER2393_CI_SOURCE_AND_OWN_COLD',
                          own_cold_report=cold_report_record, native=native_record,
                          cold_units=43, tool_processes=44, complete_artifacts=135,
                          cross_host_native_bytes_identical=True)
        checkout_after = {name: read(repo/name)[1] for name in checkout_before}
        materialized_after = {name: read(task/name)[1] for name in materialized}
        generated_after = {name: read(task/name)[1] for name in generated}
        need(checkout_after == checkout_before and materialized_after == materialized
             and generated_after == generated, 'all source byte and physical identities unchanged')
        need(read(task/'source-actual-v1/report.json')[1] == source_report_record
             and read(node)[1] == node_record, 'new SOURCE report and Node unchanged')
        report['inputs_before'] = checkout_before
        report['inputs_after'] = checkout_after
        report['materialized_before'] = materialized
        report['materialized_after'] = materialized_after
        report['generated_before'] = generated
        report['generated_after'] = generated_after
        report['all_inputs_unchanged'] = True
        save(out/'report.json', report)
        print(json.dumps({k: report[k] for k in ('status', 'source_only', 'SOURCE',
              'runtime_qualified', 'result_executable_executed', 'all_inputs_unchanged')}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status='FAIL_COMBINED_SCATTER2393_CI', error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc(),
                      inputs_before=checkout_before, materialized_before=materialized,
                      generated_before=generated)
        save(out/'failure.json', report)
        print(json.dumps({'status': report['status'], 'error': str(error)}, sort_keys=True), file=sys.stderr)
        raise


if __name__ == '__main__':
    raise SystemExit(main())

