#!/usr/bin/env python3
"""Execute the original Softmin1576/40/110 and whole pure replay on the final1300 independent image."""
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

HERE = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/softmin_f32_qualification_final1300_v3")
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
    need(code == 0 and not timed_out, 'actual required Softmin stage failed: ' + name)
    return row


def actual_authority(terminal_path, output_path, terminal_pin, output_pin, job_id):
    need(sha(terminal_path) == terminal_pin and sha(output_path) == output_pin,
         'entire original authoritative process state and raw output')
    terminal = json.loads(terminal_path.read_bytes())
    output = json.loads(output_path.read_bytes())
    need(terminal['job_id'] == output['job_id'] == job_id and terminal['state'] == 'succeeded'
         and terminal['exit_code'] == 0, 'one actual successful original task')
    for key in ('output_complete', 'output_durable', 'terminal_publication_confirmed'):
        need(terminal[key] is True, 'original successful terminal ' + key)
    need(terminal['timed_out'] is False and terminal['cancelled'] is False
         and terminal['log_errors'] == dict(stdout=None, stderr=None)
         and terminal['log_synced'] == dict(stdout=True, stderr=True)
         and terminal['log_truncated'] == dict(stdout=False, stderr=False),
         'complete durable untruncated original process streams')
    for channel in ('stdout', 'stderr'):
        row = output[channel]
        raw = bytes.fromhex(row['bytes_hex'])
        need(row['offset'] == 0 and row['eof'] is True
             and row['next_offset'] == row['size'] == len(raw)
             and row['text'].encode() == raw
             and terminal['log_bytes'][channel] == dict(seen=len(raw), stored=len(raw)),
             'complete original process ' + channel)
    need(output['stderr']['size'] == 0, 'original completed prerequisite has empty stderr')
    return terminal, output


def run(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated CPython3.12 coordinator; Torch is confined to the strict worker')
    need(sha(Path(__file__)) == args.expected_runner_sha256, 'whole coordinator externally pinned')
    args.output.mkdir(parents=True, exist_ok=False)
    processes = []
    try:
        need(sha(HERE / 'source-contract.json') == args.expected_source_contract_sha256
             == 'f2680fe2e0cdfc7cd75456e57f63f8407079249e5609a40037468b96696e87c8',
             'complete new externally fixed qualification contract')
        contract = json.loads((HERE / 'source-contract.json').read_bytes())
        need(contract['schema'] == 'heptatorch.softmin-final1300.native-and-pure-inputs.v1'
             and contract['candidate_functions'] == 1300
             and contract['candidate_source_sha256'] == '3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79'
             and contract['independent_cold_builds'] == 1
             and contract['two_cold_qualification_claimed'] is False,
             'one final source and honest independent-cold admission')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE / relative) == digest, 'complete new observer input: ' + relative)
        original = ROOT / 'tools/current_runtime/softmin_f32_qualification_exact1247_v1'
        need(sha(original / 'source-contract.json')
             == contract['original_qualification_contract_sha256']
             == '8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091',
             'whole original17 qualification remains physically available')
        original_contract = json.loads((original / 'source-contract.json').read_bytes())
        need(len(original_contract['local_inputs']) == 17 and contract['scope'] == original_contract['scope'],
             'all original numerical and metadata cases retain their complete original scope')
        for relative, digest in original_contract['local_inputs'].items():
            need(sha(original / relative) == digest, 'complete original17 observer input: ' + relative)
        for spelling, digest in contract['profile_inputs'].items():
            need(sha(Path(spelling)) == digest, 'whole explicit final source/profile derivation input')
        source_root = Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmin1247-native-qualification-draft-v1/full800-source-v1")
        source_report_path = source_root / 'report.json'
        need(sha(source_report_path) == 'f11851a3b7517cc5230bf5c218528e4ef9bb34cb19e638917dbf01bed83434eb',
             'exact completed9aca SOURCE report')
        source_report = json.loads(source_report_path.read_bytes())
        _, source_output = actual_authority(source_root / 'authoritative-terminal.json',
            source_root / 'authoritative-output.json',
            '0d8fe472d6fad61d185b141a272d8583e8d5670294805abaf37f3f1b0b723bac',
            '72d0354ba73d7d08b6e43dbc92583e1324c88217d779b21d2e74b4f99914141a',
            '1a265d927e6-10ced-9aca')
        need(source_report['status'] == 'PASS_COMPLETE_SOURCE_REFERENCES_ACTUAL_CONTROLS_AND_FULL800_ONLY'
             and source_report['source_sha256'] == original_contract['candidate_source_sha256']
             and source_report['source_contract_sha256'] == contract['original_qualification_contract_sha256']
             and source_report['scope'] == original_contract['scope']
             and source_report['functions'] == 1247 and source_report['source_inputs'] == 1670
             and source_report['source_controls_refusals'] == 94
             and source_report['all_complete_inputs_unchanged'] is True
             and source_report['all_original_reference_objects_unchanged'] is True
             and source_report['native_executed'] is source_report['Torch_executed'] is
                 source_report['native_qualification_transferred'] is False,
             'entire original SOURCE scope and explicit absence of numerical qualification')
        need(json.loads(source_output['stdout']['text']) == {key: source_report[key] for key in
             ('status', 'source_sha256', 'functions', 'source_contract_sha256', 'source_inputs')},
             'original9aca actually emitted exactly the admitted SOURCE summary')
        need(sha(source_root / 'source-proof.json') == source_report['source_proof_sha256']
             and sha(source_root / 'source-input-manifest.json') == source_report['source_input_manifest_sha256'],
             'complete original source proof and complete1670-input map')
        controls_root = Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmin-final1300-qualification-draft-v1/source-controls-v3")
        _, controls_output = actual_authority(controls_root / 'authoritative-terminal.json',
            controls_root / 'authoritative-output.json',
            '85143b95b6385c866169bd200e6d180e757c6fd543eb2b6ef5ca731402ded18c',
            'a2e9fd97401d16a0d0e45d7b244ceb3ba3ca4afd9f3ea1edd9e55fcb98a676ec',
            '1a267445304-10ced-aed5')
        need(sha(controls_root / 'report.json')
             == 'bd8a9a1822b34c64bfc52a10aa7093dd069335bd3e2fb7407708b09c9cafd608',
             'whole actual final observer source-control report')
        controls_report = json.loads((controls_root / 'report.json').read_bytes())
        need(controls_report['status'] == 'PASS_FINAL1300_SOURCE_BINDING_CONTROLS_ONLY'
             and controls_report['candidate_source_sha256'] == contract['candidate_source_sha256']
             and controls_report['source_contract_sha256'] == args.expected_source_contract_sha256
             and controls_report['functions'] == 1300 and controls_report['refusals'] == 49
             and controls_report['all_complete_inputs_unchanged'] is True
             and controls_report['original17_source_protocol_executed'] is True
             and controls_report['native_executed'] is controls_report['Torch_executed'] is False
             and controls_report['numerical_qualification_transferred'] is False,
             'all actual49 source refusals and complete observer inverses, no numerical transfer')
        need(json.loads(controls_output['stdout']['text']) == {key:controls_report[key] for key in
             ('status', 'candidate_source_sha256', 'functions', 'refusals')},
             'original source-control task actually emitted the entire admitted summary')
        for spelling, row in controls_report['inputs'].items():
            path = Path(spelling)
            need(path.stat().st_size == row['bytes'] and sha(path) == row['sha256']
                 and path.stat().st_mode & 0o777 == row['mode'], 'all complete source-control inputs unchanged')
        cold = Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1300-draft-v1/native-build-v1")
        _, cold_output = actual_authority(cold / 'authoritative-terminal.json',
            cold / 'authoritative-output.json',
            'ec21e3f8a8090dd130ef0408803e9bb622decb4241f5273b295a9d73858d9f69',
            'd50c67abd8365c0801727c7ca76ebc6067efe0049b147e09c522e2e848cb32c0',
            '1a26730deb3-10ced-ae27')
        need(sha(cold / 'report.json') == '123ab8c281066ecf83679619f451b892be8f5c7767816d39019b6a82a8163972',
             'entire actual independent1300 cold report')
        cold_report = json.loads((cold / 'report.json').read_bytes())
        need(cold_report['status'] == 'PASS_RETAINTRUE_MATH1300_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY'
             and cold_report['source_sha256'] == contract['candidate_source_sha256']
             and cold_report['functions'] == 1300
             and cold_report['native_sha256'] == args.expected_native_sha256
             and cold_report['runtime_executed'] is False
             and cold_report['native_numerical_qualification'] is False,
             'only this complete independently built source and image')
        need(args.expected_native_sha256 == '1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a'
             and args.build.resolve() == cold / 'cold', 'one actual final image, no fallback')
        need(sha(args.build / 'build.json') == args.expected_build_sha256
             == cold_report['actual_build_report_sha256']
             == '584b5f7502248ebc16f076a85db6ba8c71dfd3d5874b8ef9b78a6b372f288ca1',
             'entire exact original cold build receipt')
        need(sha(args.build / 'heptatorch') == args.expected_native_sha256
             and sha(args.build / 'runtime.hepta') == contract['candidate_source_sha256'],
             'whole actual executable and its complete linked HIA')
        emitted = [json.loads(line) for line in cold_output['stdout']['text'].splitlines()]
        need(len(emitted) == 3 and emitted[-1] == {key:cold_report[key] for key in
             ('status', 'source_sha256', 'native_sha256', 'native_bytes', 'runtime_executed', 'seconds')},
             'actual successful cold emitted exactly the complete admitted report summary')
        logical_python = args.oracle_python.absolute()
        need(logical_python == Path("/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/oracle/bin/python")
             and args.oracle_lock.absolute() == logical_python.parent.parent.parent/'strict-oracle.lock',
             'actual original reference venv and its own shared oracle lock remain paired')
        dump(args.output/'admitted-inputs.json', dict(contract_sha256=args.expected_source_contract_sha256,
            original_source_job_id='1a265d927e6-10ced-9aca', original_source_report_sha256=sha(source_report_path),
            original_qualification_contract_sha256=contract['original_qualification_contract_sha256'],
            actual_cold_job_id='1a26730deb3-10ced-ae27', actual_cold_report_sha256=sha(cold/'report.json'),
            build_sha256=args.expected_build_sha256, native_sha256=args.expected_native_sha256,
            source_sha256=contract['candidate_source_sha256'], profile_module=contract['profile_module'],
            independent_cold_builds=1, two_cold_qualification_claimed=False,
            original_source_controls_not_rerun=True, full_fresh800_source_admission_required_in_each_producer_and_reader=True))
        core = [logical_python, '-I', '-S', '-B']
        worker = [logical_python, '-I', '-B']
        native = args.output/'native'
        stage(args.output, 'all-native-gates', worker+[HERE/'qualify.py', '--build', args.build,
            '--output', native, '--oracle-lock', args.oracle_lock,
            '--expected-build-sha256', args.expected_build_sha256,
            '--expected-native-sha256', args.expected_native_sha256,
            '--expected-qualifier-sha256', contract['local_inputs']['qualify.py'],
            '--expected-source-contract-sha256', args.expected_source_contract_sha256], 10800, processes)
        native_report = json.loads((native/'report.json').read_bytes())
        need(native_report['status'] == 'PASS_COMPLETE1576_40_110_NATIVE_PREDICATES'
             and native_report['source_sha256'] == contract['candidate_source_sha256']
             and native_report['native_sha256'] == args.expected_native_sha256
             and native_report['cases'] == 1576 and native_report['alias_cases'] == 40
             and native_report['lifecycle_cases'] == 110
             and native_report['first_leaf_backwards'] == native_report['repeat_leaf_backwards'] == 1296
             and native_report['raw_F32_words_exact'] is True,
             'all actual original1576/40/110 completed on the exact final image')
        replay = args.output/'readback'
        stage(args.output, 'complete-physical-and-numeric-replay', core+[HERE/'read_record.py',
            '--directory', native, '--output', replay,
            '--expected-report-sha256', sha(native/'report.json'),
            '--expected-reader-sha256', contract['local_inputs']['read_record.py'],
            '--expected-source-contract-sha256', args.expected_source_contract_sha256,
            '--expected-native-sha256', args.expected_native_sha256], 7200, processes)
        replay_report = json.loads((replay/'report.json').read_bytes())
        need(replay_report['status'] == 'PASS_COMPLETE1576_40_110_NUMERICAL_AND_PHYSICAL_REPLAY'
             and replay_report['source_sha256'] == native_report['source_sha256']
             and replay_report['native_sha256'] == args.expected_native_sha256
             and replay_report['cases'] == 1576 and replay_report['alias_cases'] == 40
             and replay_report['lifecycle_cases'] == 110
             and replay_report['first_leaf_backwards'] == replay_report['repeat_leaf_backwards'] == 1296
             and replay_report['raw_F32_words_exact'] is True
             and replay_report['complete_numerical_checks'] == native_report['numerical_checks'],
             'all original numeric and physical predicates completely replayed')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE/relative) == digest, 'all new qualifier sources unchanged through final readback')
        dump(args.output/'report.json', dict(status='PASS_SOFTMIN1576_SAVED40_LIFECYCLE110_NATIVE_AND_PURE',
            source_sha256=native_report['source_sha256'], native_sha256=args.expected_native_sha256,
            functions=native_report['functions'], cases=1576, first_backwards=1296,
            repeat_backwards=1296, alias_cases=40, lifecycle_cases=110,
            qualification_source_contract_sha256=args.expected_source_contract_sha256,
            original_qualification_source_contract_sha256=contract['original_qualification_contract_sha256'],
            native_report_sha256=sha(native/'report.json'), readback_report_sha256=sha(replay/'report.json'),
            original_source_job_id='1a265d927e6-10ced-9aca', actual_cold_job_id='1a26730deb3-10ced-ae27',
            independent_cold_builds_checked=1, two_cold_builds_checked=False,
            additional_axis36_native_gate_included=False, additional_axis36_is_separate_qualification=True,
            direct_gradient_return_metadata_independently_observed=False,
            cross_edge_targeted_gradient_API_executed=False, allocation_resource_qualification=False,
            processes=processes, qualification_of_other_candidates_transferred=False,
            full_pytorch_rewrite_complete=False))
        print((args.output/'report.json').read_text(), flush=True)
    except BaseException:
        dump(args.output/'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
             processes=processes, partial_run_qualified=False, automatic_retry=False))
        raise

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'oracle-python', 'oracle-lock', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('expected-build-sha256', 'expected-native-sha256',
                 'expected-source-contract-sha256', 'expected-runner-sha256'):
        parser.add_argument('--'+name, required=True)
    run(parser.parse_args())
