#!/usr/bin/env python3
"""Retain full streams and terminal process receipts for each added CI command."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPERVISOR_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
GATE_DERIVE_SHA = 'f98b97061af337f50f5abb4f8cd842eb6336f79a35276835f6f15a8c3ea125f8'
spec = importlib.util.spec_from_file_location('strided216_additive_workflow_proof', HERE / 'workflow_inverse.py')
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)
need, read, identity = workflow.need, workflow.read, workflow.identity


def command(mode, application, evidence, repository=ROOT):
    application, evidence, repository = Path(application), Path(evidence), Path(repository)
    if mode == 'ci':
        return [sys.executable, '-I', '-S', '-B', str(repository / 'tests/triangle_write_with_views_strided_ci_v1/ci_report.py'),
            '--application', str(application), '--evidence', str(evidence),
            '--output', str(evidence / 'overlap-strided-ci-qualification.json')]
    need(mode in ('native', 'replay'), 'one exact strided216 command')
    top = json.loads(read(application / 'report.json'))
    argv = [sys.executable, '-I', '-S', '-B', str(repository / 'tests/triangle_write_with_views_strided_v1' / (mode + '.py')),
        '--runtime', str(application / 'native-first/heptatorch'), '--build-report', str(application / 'report.json'),
        '--reference', str(evidence / 'write-reference'), '--source-sha256', top['source']['sha256'],
        '--native-sha256', top['native_sha256'], '--output', str(evidence / ('strided-' + mode))]
    if mode == 'replay':
        argv += ['--native', str(evidence / 'strided-native')]
    return argv


def check_process(directory, expected, bind=None):
    directory = Path(directory)
    def checked(path, wanted=None):
        raw = read(path) if bind is None else bind(path, wanted)
        if wanted is not None:
            need(identity(raw) == wanted, 'entire actual captured process stream')
        return raw
    receipt_raw = checked(directory / 'runner.json')
    receipt = json.loads(receipt_raw)
    need(receipt['argv'] == expected and receipt['started'] is True and receipt['exit_code'] == 0,
         'same complete command actually started and exited zero')
    need(receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and not receipt.get('timed_out') and not receipt.get('execution_error')
         and receipt['forced_cleanup'] is False and not receipt['cleanup_errors']
         and not receipt['running_descendants_after_cleanup'], 'both actual EOFs and complete process cleanup')
    need(receipt['termination_method'] == 'exact-PID-starttime-and-pidfd-signals', 'unchanged native supervisor')
    for name in ('stdout', 'stderr'):
        checked(directory / ('runner.' + name),
                dict(bytes=receipt[name + '_bytes'], sha256=receipt[name + '_sha256']))
    need(receipt['stderr_bytes'] == 0, 'complete empty original process stderr')
    return dict(receipt=identity(receipt_raw), argv=expected, exit_code=0,
        stdout_EOF=True, stderr_EOF=True, forced_cleanup=False, running_descendants_after_cleanup=[],
        stdout=dict(bytes=receipt['stdout_bytes'], sha256=receipt['stdout_sha256']),
        stderr=dict(bytes=receipt['stderr_bytes'], sha256=receipt['stderr_sha256']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('native', 'replay', 'ci'), required=True)
    parser.add_argument('--application', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'unoptimized isolated Python without site')
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    top = json.loads(read(application / 'report.json'))
    need(top['status'] == 'PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY'
         and top['functions'] == 2350 and top['parent_mode'] == 'reconstructed_and_cold_built_2330',
         'full CI requires the actual complete default parent route')
    source_proof = workflow.verify(ROOT / '.github/workflows/hia-triangle-write-overlap.yml', ROOT)
    for path in [*(HERE.glob('*.py')), *((ROOT / 'tests/triangle_write_with_views_strided_v1').glob('*.py'))]:
        compile(ast.parse(read(path), filename=str(path)), str(path), 'exec', dont_inherit=True, optimize=0)
    directory = evidence / 'strided-stages' / args.mode
    directory.mkdir(parents=True, exist_ok=False)
    producer = directory / 'producer'
    producer.mkdir()
    for name in workflow.FILES:
        (producer / name).write_bytes(read(HERE / name))
    supervisor_path = ROOT / 'tests/current_runtime_process.py'
    implementation = read(supervisor_path)
    need(identity(implementation)['sha256'] == SUPERVISOR_SHA, 'complete original process supervisor')
    (directory / 'supervisor.py').write_bytes(implementation)
    (directory / 'workflow-inverse.json').write_text(json.dumps(source_proof, sort_keys=True, indent=2) + '\n')
    if args.mode == 'native':
        path = ROOT / 'tests/triangle_write_with_views_strided_v1/derive.py'
        need(identity(read(path))['sha256'] == GATE_DERIVE_SHA, 'whole frozen216 gate inverse producer')
        spec = importlib.util.spec_from_file_location('stage_original216_source_inverses', path)
        derivation = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(derivation)
        output = evidence / 'strided-source-inverses'
        output.mkdir(exist_ok=False)
        for mode in ('native', 'replay'):
            source, proof = derivation.derive(mode)
            (output / (mode + '.py')).write_bytes(source)
            (output / (mode + '.inverse.json')).write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    supervisor = types.ModuleType('strided216_original_native_process_supervisor')
    supervisor.__file__ = str(supervisor_path)
    exec(compile(implementation, str(supervisor_path), 'exec'), supervisor.__dict__)
    argv = command(args.mode, application, evidence)
    receipt = supervisor.execute(argv, directory, 3600, cwd=ROOT)
    checked = check_process(directory, argv)
    need(read(supervisor_path) == implementation and workflow.verify(
         ROOT / '.github/workflows/hia-triangle-write-overlap.yml', ROOT) == source_proof,
         'all complete process and workflow sources remain unchanged')
    for name in workflow.FILES:
        need(read(producer / name) == read(HERE / name), 'entire new stage producer snapshot')
    result = dict(schema='heptatorch.strided216-ci.complete-stage-process.v1',
        status='PASS_COMPLETE_STRIDED216_' + args.mode.upper() + '_PROCESS', mode=args.mode,
        process=checked, source_sha256=top['source']['sha256'], native_sha256=top['native_sha256'],
        paired_build_report=identity(read(application / 'report.json')), workflow_inverse=source_proof,
        supervisor=identity(implementation), original_source_modified=False)
    (directory / 'stage-result.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    if args.mode == 'ci':
        child_raw = read(evidence / 'overlap-strided-ci-qualification.json')
        child = json.loads(child_raw)
        need(child['status'] == 'PASS_COMPLETE_PRIVATE_ORIGINAL6660_AND_STRIDED216_SAME_IMAGE_CI'
             and child['source_sha256'] == top['source']['sha256'] and child['native_sha256'] == top['native_sha256'],
             'complete combined child qualification on this exact image')
        stages = {}
        for mode in ('native', 'replay', 'ci'):
            stage_root = evidence / 'strided-stages' / mode
            stage_raw = read(stage_root / 'stage-result.json')
            stage = json.loads(stage_raw)
            need(stage['mode'] == mode and stage['status'] == 'PASS_COMPLETE_STRIDED216_' + mode.upper() + '_PROCESS'
                 and stage['workflow_inverse'] == source_proof
                 and stage['paired_build_report'] == result['paired_build_report']
                 and stage['source_sha256'] == result['source_sha256'] and stage['native_sha256'] == result['native_sha256'],
                 'all three complete stages share one source and build')
            need(stage['process'] == check_process(stage_root, command(mode, application, evidence)),
                 'all three actual command processes have complete terminal receipts')
            stages[mode] = dict(stage_result=identity(stage_raw), process=stage['process'])
        final = dict(schema='heptatorch.strided216-ci.three-stage-completion.v1',
            status='PASS_COMPLETE_PRIVATE_6660_AND216_WITH_THREE_COMMAND_EOFS',
            qualification_report=identity(child_raw), source_sha256=result['source_sha256'],
            native_sha256=result['native_sha256'], paired_build_report=result['paired_build_report'],
            workflow_inverse=source_proof, stages=stages, all_exit_zero=True, all_stdout_EOF=True,
            all_stderr_EOF=True, complete_default_parent_route=True,
            full_pytorch_rewrite_complete=False)
        with (evidence / 'overlap-strided-ci-execution.json').open('x') as output:
            json.dump(final, output, sort_keys=True, indent=2)
            output.write('\n')
    print(json.dumps(dict(status=result['status'], mode=args.mode, process=checked), sort_keys=True))


if __name__ == '__main__':
    main()
