#!/usr/bin/env python3
"""Execute every RReLU gate and pure replay on exactly one final two-cold image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENVIRONMENT = dict(PATH='/bin:/usr/bin', LANG='C.UTF-8', LC_ALL='C.UTF-8',
                   ATEN_CPU_CAPABILITY='avx2', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def stage(output, name, argv, budget, processes):
    directory = output / name
    directory.mkdir()
    environment = os.environ.copy()
    environment.update(ENVIRONMENT)
    dump(directory / 'intent.json', dict(argv=list(map(str, argv)), cwd=str(ROOT),
         timeout_seconds=budget, environment=ENVIRONMENT))
    started = time.monotonic()
    timed_out = False
    print(json.dumps(dict(stage=name, status='RUNNING')), flush=True)
    with (directory / 'stdout').open('xb') as stdout, (directory / 'stderr').open('xb') as stderr:
        child = subprocess.Popen(list(map(str, argv)), cwd=ROOT, env=environment, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        try:
            captured_stdout, captured_stderr = child.communicate(timeout=budget)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                captured_stdout, captured_stderr = child.communicate(timeout=15)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                captured_stdout, captured_stderr = child.communicate()
        code = child.returncode
        stdout.write(captured_stdout)
        stderr.write(captured_stderr)
    row = dict(name=name, argv=list(map(str, argv)), exit_code=code, timed_out=timed_out,
               seconds=time.monotonic()-started, timeout_seconds=budget, pid=child.pid,
               stdout_EOF=True, stderr_EOF=True,
               streams={channel: dict(bytes=(directory/channel).stat().st_size,
                                      sha256=sha(directory/channel)) for channel in ('stdout', 'stderr')})
    dump(directory / 'process.json', row)
    processes.append(row)
    print(json.dumps(row, sort_keys=True), flush=True)
    need(code == 0 and not timed_out, 'actual required RReLU stage failed: ' + name)
    return row


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated CPython3.12 coordinator; Torch is confined to the strict worker')
    need(sha(Path(__file__)) == args.expected_runner_sha256, 'whole coordinator externally pinned')
    args.output.mkdir(parents=True, exist_ok=False)
    processes = []
    try:
        need(sha(HERE / 'source-contract.json') == args.expected_source_contract_sha256,
             'whole final qualification source contract externally pinned')
        contract = json.loads((HERE / 'source-contract.json').read_bytes())
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE / relative) == digest, 'entire frozen qualification input: ' + relative)
        need(sha(args.pair_report) == args.expected_pair_report_sha256, 'whole unique actual cold-pair report')
        pair = json.loads(args.pair_report.read_bytes())
        need(pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY'
             and pair['source_sha256'] == contract['candidate_source_sha256']
             and pair['functions'] == contract['candidate_functions']
             and pair['native_sha256'] == args.expected_native_sha256,
             'exact final source and single actual native image')
        build_shas = [sha(args.build/'build.json'), sha(args.second_build/'build.json')]
        need(build_shas == pair['build_sha256'], 'both unique complete actual build receipt hashes')
        need(sha(args.build/'heptatorch') == sha(args.second_build/'heptatorch') == args.expected_native_sha256,
             'byte-identical actual executables from the unique final cold pair')
        logical_python = args.oracle_python.absolute()
        need(logical_python.name == 'python' and logical_python.parent.name == 'bin'
             and args.oracle_lock.absolute() == logical_python.parent.parent.parent/'strict-oracle.lock',
             'actual reference venv and its own shared oracle lock remain paired')
        dump(args.output/'admitted-inputs.json', dict(contract_sha256=args.expected_source_contract_sha256,
            pair_report_sha256=args.expected_pair_report_sha256, build_sha256=build_shas,
            native_sha256=args.expected_native_sha256, source_sha256=contract['candidate_source_sha256'],
            full_cold_and_source_admission_still_required_in_producer=True))
        core = [logical_python, '-I', '-S', '-B']
        worker = [logical_python, '-I', '-B']
        stage(args.output, 'source-controls', core+[HERE/'source_controls.py', '--output', args.output/'source-controls.json',
            '--expected-input-contract-sha256', contract['local_inputs']['input-contract.json']], 180, processes)
        native = args.output/'native'
        stage(args.output, 'all-native-gates', worker+[HERE/'qualify.py', '--build', args.build,
            '--second-build', args.second_build, '--output', native, '--oracle-lock', args.oracle_lock,
            '--expected-first-build-sha256', build_shas[0], '--expected-second-build-sha256', build_shas[1],
            '--expected-qualifier-sha256', contract['local_inputs']['qualify.py'],
            '--expected-source-contract-sha256', args.expected_source_contract_sha256,
            '--reference-directory', args.reference_directory,
            '--complete-reference-directory', args.complete_reference_directory], 10800, processes)
        native_report = json.loads((native/'report.json').read_bytes())
        need(native_report['status'] == 'PASS_STRICT_MATRIX_REJECTIONS_LIFECYCLE_AND_RESOURCE'
             and native_report['source_sha256'] == contract['candidate_source_sha256']
             and native_report['native_sha256'] == args.expected_native_sha256
             and native_report['cases'] == 1754 and native_report['first_backwards'] == 1754
             and native_report['repeat_backwards'] == 1754 and native_report['raw_F32_words_exact'] is True
             and native_report['complete_5056_byte_rng_states'] is True and native_report['complete_rng_checks']['states'] > 0,
             'all actual required RReLU rows completed on the exact final image')
        replay = args.output/'readback'
        stage(args.output, 'complete-physical-and-numeric-replay', core+[HERE/'read_record.py',
            '--directory', native, '--output', replay,
            '--expected-report-sha256', sha(native/'report.json'),
            '--expected-reader-sha256', contract['local_inputs']['read_record.py']], 7200, processes)
        replay_report = json.loads((replay/'report.json').read_bytes())
        need(replay_report['status'] == 'PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY'
             and replay_report['source_sha256'] == native_report['source_sha256']
             and replay_report['native_sha256'] == args.expected_native_sha256
             and replay_report['cases'] == 1754 and replay_report['first_backwards'] == 1754
             and replay_report['repeat_backwards'] == 1754 and replay_report['raw_F32_words_exact'] is True
             and replay_report['complete_rng_checks'] == native_report['complete_rng_checks'],
             'all original numeric and physical predicates independently replayed')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE/relative) == digest, 'all qualifier sources unchanged through final readback')
        dump(args.output/'report.json', dict(status='PASS_BOUNDED_RReLU_NATIVE_AND_PURE_REPLAY',
            source_sha256=native_report['source_sha256'], native_sha256=args.expected_native_sha256,
            functions=native_report['functions'], cases=1754, first_backwards=1754,
            repeat_backwards=1754, lifecycle_cases=116, rejection_cases=100, resource_cases=4,
            actual_forward_and_backward_allocation_refusal_recovery=True,
            native_report_sha256=sha(native/'report.json'), readback_report_sha256=sha(replay/'report.json'),
            processes=processes, qualification_of_other_candidates_transferred=False,
            full_pytorch_rewrite_complete=False))
        print((args.output/'report.json').read_text(), flush=True)
    except BaseException:
        dump(args.output/'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
             processes=processes, partial_run_qualified=False, automatic_retry=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'second-build', 'pair-report', 'oracle-python', 'oracle-lock', 'output', 'reference-directory', 'complete-reference-directory'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('expected-pair-report-sha256', 'expected-native-sha256',
                 'expected-source-contract-sha256', 'expected-runner-sha256'):
        parser.add_argument('--'+name, required=True)
    run(parser.parse_args())
