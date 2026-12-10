#!/usr/bin/env python3
"""Execute the original SELU gates and pure replay on one final combined image."""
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
    need(code == 0 and not timed_out, 'actual required GLU stage failed: ' + name)
    return row


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated CPython3.12 coordinator before any reference import')
    need(sha(Path(__file__)) == args.expected_runner_sha256, 'whole externally pinned coordinator')
    args.output.mkdir(parents=True, exist_ok=False)
    processes = []
    try:
        need(sha(HERE / 'source-contract.json') == args.expected_source_contract_sha256,
             'one complete externally pinned combined-source qualification contract')
        contract = json.loads((HERE / 'source-contract.json').read_bytes())
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE / relative) == digest, 'entire frozen SELU gate input: ' + relative)
        need(sha(args.pair_report) == args.expected_pair_report_sha256, 'whole unique actual cold-pair report')
        pair = json.loads(args.pair_report.read_bytes())
        need(pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY'
             and pair['source_sha256'] == contract['candidate_source_sha256']
             and pair['functions'] == contract['candidate_functions']
             and pair['native_sha256'] == args.expected_native_sha256,
             'the final source, function count and actual common native image')
        build_shas = [sha(args.build / 'build.json'), sha(args.second_build / 'build.json')]
        need(build_shas == pair['build_sha256'], 'both unique actual complete build receipts')
        need(sha(args.build / 'heptatorch') == sha(args.second_build / 'heptatorch') == args.expected_native_sha256,
             'both physical cold executables have the exact final image bytes')
        python = args.oracle_python.absolute()
        need(python.name == 'python' and python.parent.name == 'bin'
             and args.oracle_lock.absolute() == python.parent.parent.parent / 'strict-oracle.lock',
             'logical oracle venv path and its own existing shared lock stay paired')
        dump(args.output / 'admitted-inputs.json', dict(source_sha256=contract['candidate_source_sha256'],
            functions=contract['candidate_functions'], native_sha256=args.expected_native_sha256,
            qualification_contract_sha256=args.expected_source_contract_sha256,
            pair_report_sha256=args.expected_pair_report_sha256, build_sha256=build_shas,
            complete_source_and_physical_cold_admission_still_required=True))
        core = [python, '-I', '-S', '-B']
        worker = [python, '-I', '-B']
        stage(args.output, 'source-controls', core + [HERE / 'source_controls.py',
            '--output', args.output / 'source-controls.json'], 180, processes)
        native = args.output / 'native'
        stage(args.output, 'all-original-selu-native-gates', worker + [HERE / 'qualify_main.py',
            '--build', args.build, '--second-build', args.second_build, '--output', native,
            '--oracle-lock', args.oracle_lock, '--expected-first-build-sha256', build_shas[0],
            '--expected-second-build-sha256', build_shas[1],
            '--expected-qualifier-sha256', contract['local_inputs']['qualify_main.py']], 10800, processes)
        producer = json.loads((native / 'report.json').read_bytes())
        need(producer['status'] == 'PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE'
             and producer['source_sha256'] == contract['candidate_source_sha256']
             and producer['functions'] == contract['candidate_functions']
             and producer['native_sha256'] == args.expected_native_sha256
             and producer['cases'] == 2680 and producer['first_backwards'] == 1344
             and producer['direct_leaf_cases'] == 1232 and producer['lifecycle_cases'] == 26
             and producer['native_processes'] == 170,
             'the original complete SELU matrix, lifetimes and actual resource gate passed on this exact image')
        replay = args.output / 'readback'
        stage(args.output, 'all-original-physical-and-numerical-replay', core + [HERE / 'pure_reader.py',
            '--directory', native, '--output', replay, '--expected-report-sha256', sha(native / 'report.json'),
            '--expected-reader-sha256', contract['local_inputs']['read_record.py'],
            '--expected-source-contract-sha256', args.expected_source_contract_sha256], 7200, processes)
        reader = json.loads((replay / 'report.json').read_bytes())
        need(reader['status'] == 'PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY'
             and reader['source_sha256'] == producer['source_sha256']
             and reader['native_sha256'] == args.expected_native_sha256
             and reader['cases'] == 2680 and reader['first_backwards'] == 1344
             and reader['native_processes'] == 170,
             'all frozen numerical and physical replay predicates completed on this exact image')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE / relative) == digest, 'all gate inputs unchanged after complete pure replay')
        report = dict(status='PASS_COMBINED_SELU_NATIVE_AND_COMPLETE_PURE_REPLAY',
            source_sha256=producer['source_sha256'], native_sha256=args.expected_native_sha256,
            functions=producer['functions'], cases=2680, first_backwards=1344,
            direct_leaf_cases=1232, lifecycle_cases=26, native_processes=170,
            actual_forward_allocation_refusal_recovery=True, original_graph74_expectations_corrected_to76=2,
            native_report_sha256=sha(native / 'report.json'), pure_report_sha256=sha(replay / 'report.json'),
            processes=processes, native_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        dump(args.output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump(args.output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
            processes=processes, automatic_retry=False, partial_run_qualified=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'second-build', 'pair-report', 'oracle-python', 'oracle-lock', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-pair-report-sha256', 'expected-native-sha256',
                 'expected-source-contract-sha256', 'expected-runner-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
