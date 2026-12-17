#!/usr/bin/env python3
"""Supervise the unchanged full fixed-Torch eight-reference producer and reader."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
EIGHT = HERE.parent / 'half47_reference8_ci_v3'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
EIGHT_MANIFEST = 'bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6'
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
PROCESS_PIN = dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
raw = (FIXED / 'common.py').read_bytes()
if hashlib.sha256(raw).hexdigest() != COMMON_SHA:
    raise AssertionError('entire original fixed common source')
spec = importlib.util.spec_from_file_location('half8_ci4_complete_common', FIXED / 'common.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

def sources(expected, repository, workflow):
    rows = C.source_manifest(HERE, expected)
    rows.update(C.source_manifest(FIXED, FIXED_MANIFEST))
    rows.update(C.source_manifest(EIGHT, EIGHT_MANIFEST))
    pins = C.load_pins(FIXED)
    for name, pin in pins['reference_sources'].items():
        path = repository / name
        C.read(path, C.simple(pin))
        rows[str(path)] = C.identity(path)
    rows[str(workflow)] = C.identity(workflow)
    for name in rows:
        if name.endswith('.py'):
            compile(C.read(name), name, 'exec', dont_inherit=True, optimize=0)
    plan = json.loads(C.read(workflow))
    C.need(set(plan['jobs']) == {'whole-original-eight-reference'}, 'one dedicated original-eight CI job')
    C.need(plan['permissions'] == {'contents':'read', 'actions':'read'}, 'read-only repository and original-artifact access')
    process = C.module(FIXED / 'basis-process.py', 'half8_ci4_unchanged_process', PROCESS_PIN)
    def bind(path, sha=None, size=None):
        value = C.identity(path)
        C.need(sha is None or value['sha256'] == sha and (size is None or value['bytes'] == size),
               'complete original case source')
        rows[str(Path(path).resolve())] = value
        return C.read(path, C.simple(value))
    cases = C.module(EIGHT / 'cases.py', 'half8_ci4_unchanged_population')
    population, proof = cases.population(bind)
    C.need(len(population) == 8 and proof['original_entry_requests'] == 239
           and proof['original_Half47_cases'] == 47, 'entire unchanged original recipe and exact eight inputs')
    C.unchanged(rows)
    return rows, process, plan, proof

def child(process, command, directory, cwd, timeout):
    directory.mkdir(parents=True, exist_ok=False)
    intent = dict(argv=[str(v) for v in command], cwd=str(cwd), timeout_seconds=timeout)
    C.save(directory / 'request-intent.json', intent)
    inspect.signature(process.execute).bind(command, directory, timeout, cwd=cwd, mirror_stderr=False)
    receipt = process.execute(command, directory, timeout, cwd=cwd, mirror_stderr=False)
    C.need(C.complete_receipt(receipt, command), 'actual unchanged command, authoritative zero, full streams and no cleanup')
    C.need(json.loads(C.read(directory / 'runner.json')) == receipt, 'complete original process receipt')
    for channel in ('stdout', 'stderr'):
        C.need(C.simple(C.identity(directory / ('runner.' + channel))) ==
               dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
               'every original process stream byte')
    return dict(receipt=receipt, intent=intent)

def prepare(args, rows, process, workflow, population):
    observation = args.output.absolute()
    observation.mkdir(parents=True, exist_ok=False)
    copies = {}
    for name, expected in sorted(rows.items()):
        source = Path(name)
        relative = source.relative_to(args.repository)
        target = observation / 'producers' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        data = C.read(source, C.simple(expected))
        with target.open('xb') as stream:
            stream.write(data)
        target.chmod(expected['mode'])
        copied = C.identity(target)
        C.need(C.simple(copied) == C.simple(expected) and copied['mode'] == expected['mode']
               and copied['nlink'] == 1 and copied['identity'][:2] != expected['identity'][:2],
               'ordinary full source copy with its original mode, not an input hardlink')
        copies[name] = dict(original=expected, copied=copied)
    processes = {}
    for name in ('run.py', 'read.py'):
        command = [sys.executable, '-I', '-S', '-B', str(EIGHT / name), '--help']
        processes[name] = child(process, command, observation / 'preflight-processes' / name,
                                args.repository, 120)
    for number, step in enumerate(workflow['jobs']['whole-original-eight-reference']['steps']):
        if 'run' not in step:
            continue
        script = observation / 'workflow-scripts' / ('step-%03d.sh' % number)
        script.parent.mkdir(parents=True, exist_ok=True)
        with script.open('xb') as stream:
            stream.write(step['run'].encode())
        processes['workflow-step-%03d' % number] = child(process,
            ['/usr/bin/bash', '-n', str(script)], observation / 'preflight-processes' / ('workflow-%03d' % number),
            args.repository, 120)
    C.unchanged(rows)
    report = dict(schema='heptatorch.Half47.reference8.CI4.source-stage.v1',
        status='PASS_WHOLE_SOURCE_AND_ACTUAL_ORIGINAL_RUN_READ_CLI', input_sources=rows,
        source_manifest_sha256=args.source_manifest_sha256, whole_source_copies=copies,
        complete_processes=processes, original_population=population,
        new_reference_environment_created=False, Torch_executed=False, native_executed=False,
        original47_qualified=False, original239_sequential_qualified=False)
    C.save(observation / 'source-preflight-report.json', report)
    return report

def execute_stage(args, rows, process):
    C.need(args.environment is not None and args.output.is_dir(), 'existing explicit workflow environment and observation root')
    environment = args.environment.resolve(strict=True)
    environment_raw = C.read(environment)
    env_sha = hashlib.sha256(environment_raw).hexdigest()
    C.need(json.loads(environment_raw)['source_manifest_sha256'] == FIXED_MANIFEST,
           'new physical environment restored by the exact original fixed producer')
    rows[str(environment)] = C.identity(environment)
    if args.phase == 'observe':
        command = [sys.executable, '-I', '-S', '-B', str(EIGHT / 'run.py'),
                   '--environment', str(environment), '--environment-sha256', env_sha,
                   '--source-manifest-sha256', EIGHT_MANIFEST,
                   '--output', str(args.output / 'actual8')]
        expected = 'PASS_EIGHT_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY'
        result_path = args.output / 'actual8/report.json'
    else:
        C.need(args.phase == 'replay', 'only explicit independent full pure phase')
        command = [sys.executable, '-I', '-S', '-B', str(EIGHT / 'read.py'),
                   '--actual', str(args.output / 'actual8'),
                   '--environment', str(environment), '--environment-sha256', env_sha,
                   '--source-manifest-sha256', EIGHT_MANIFEST,
                   '--output', str(args.output / 'pure8')]
        expected = 'PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS'
        result_path = args.output / 'pure8/report.json'
    terminal = child(process, command, args.output / 'outer-processes' / args.phase, args.repository, 2400)
    result_raw = C.read(result_path)
    result = json.loads(result_raw)
    C.need(result['status'] == expected and result['original47_qualified'] is False
           and result['original239_sequential_qualified'] is False
           and result['native_executed'] is False, 'whole original finite-reference scope and authoritative status')
    if args.phase == 'replay':
        C.need(result['cases'] == 8 and result['audit'] == dict(process_attempts=0,Torch_import_attempts=0),
               'all eight complete independent original pure checks with earliest zero-attempt audit')
    else:
        C.need(result['mathematical_reference_population'] == 8 and result['entire_before_after_custody_equal'] is True
               and result['lock_held_during_later_native_or_pure_gates'] is False,
               'all eight original reference cases, complete custody, and released reference lock')
    C.unchanged(rows)
    report = dict(schema='heptatorch.Half47.reference8.CI4.complete-stage.v1',
        status='PASS_UNCHANGED_ORIGINAL_EIGHT_' + args.phase.upper(), phase=args.phase,
        actual_command=terminal, complete_original_report=C.bytes_pin(result_raw),
        original_report_path=str(result_path), input_sources=rows,
        source_manifest_sha256=args.source_manifest_sha256, environment=C.bytes_pin(environment_raw),
        all_complete_inputs_unchanged=True, original47_denominator=47, original239_denominator=239,
        original47_qualified=False, original239_sequential_qualified=False,
        native_executed=False, desktop_reference_or_native_PASS_transferred=False)
    C.save(args.output / (args.phase + '-supervision-report.json'), report)
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--phase', choices=('prepare','observe','replay'), required=True)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--workflow', type=Path, required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--environment', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           'actual isolated unoptimized CI controller')
    args.repository = args.repository.resolve(strict=True)
    args.workflow = args.workflow.resolve(strict=True)
    args.output = args.output.absolute()
    C.need(HERE.is_relative_to(args.repository) and args.workflow.is_relative_to(args.repository)
           and not args.output.is_relative_to(args.repository), 'real source repository and separate fresh evidence')
    try:
        rows, process, workflow, population = sources(args.source_manifest_sha256, args.repository, args.workflow)
        result = prepare(args, rows, process, workflow, population) if args.phase == 'prepare' else execute_stage(args, rows, process)
    except BaseException as error:
        result = dict(status='FAIL_CI4_' + args.phase.upper(), phase=args.phase,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            original47_qualified=False, original239_sequential_qualified=False)
        if args.output.is_dir():
            C.save(args.output / (args.phase + '-failure-report.json'), result)
        print(json.dumps(result), flush=True)
        return 1
    print(json.dumps({key:result.get(key) for key in ('status','phase','original47_qualified','original239_sequential_qualified')}), flush=True)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
