#!/usr/bin/env python3
"""Execute the independent original36 axis native and full pure gates on actual9992 only."""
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

HERE = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/softmin_f32_qualification_exact1247_v1")
ROOT = HERE.parents[2]
AXIS = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/softmax_axis36_qualification_exact1247_v1")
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
    need(code == 0 and not timed_out, 'actual required axis36 stage failed: ' + name)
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
             == '8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091',
             'unchanged original17 Softmin qualification contract')
        contract = json.loads((HERE / 'source-contract.json').read_bytes())
        need(contract['candidate_functions'] == 1247
             and contract['candidate_source_sha256'] == '241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6'
             and contract['bridge_project_sha256'] == '7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a'
             and contract['bridge_contract_sha256'] == '03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99',
             'one fixed mathematical candidate and explicit actual-SOURCE compatibility bridge')
        need(len(contract['local_inputs']) == 17, 'all original17 complete inputs')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE / relative) == digest, 'entire frozen qualification input: ' + relative)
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
             and source_report['source_sha256'] == contract['candidate_source_sha256']
             and source_report['source_contract_sha256'] == args.expected_source_contract_sha256
             and source_report['scope'] == contract['scope']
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
        need(sha(AXIS/'source-contract.json') == args.expected_supplement_contract_sha256
             == 'a66c3991791982de11d291d5afb031a5bd28e761456a7edff7c92cd9beca7e6e',
             'whole externally pinned independent axis36 contract')
        supplement = json.loads((AXIS/'source-contract.json').read_bytes())
        need(supplement['schema'] == 'heptatorch.softmax-axis36.native-and-pure-inputs.v1'
             and supplement['parent_contract_sha256'] == args.expected_source_contract_sha256
             and supplement['native_sha256'] is None
             and supplement['external_native_sha256_required'] is True
             and supplement['source_only'] is True
             and supplement['qualification_of_other_candidates_transferred'] is False,
             'source-only supplement does not transfer numerical qualification')
        for key in ('candidate_functions', 'candidate_source_sha256', 'candidate_project_sha256',
                    'candidate_source_contract_sha256', 'bridge_directory',
                    'bridge_project_sha256', 'bridge_contract_sha256', 'shared_sources'):
            need(supplement[key] == contract[key], 'same entire original admission identity: ' + key)
        need(supplement['scope'] == dict(cases=36, softmax_cases=18, softmin_cases=18,
             differentiable_forwards=18, backward_cases=0, resource_cases=0,
             original_reference_job_id='1a264f5d2ec-10ced-8db8')
             and len(supplement['local_inputs']) == 16
             and len(supplement['reference_inputs']) == 58,
             'complete fixed36 forward denominator and all actual inputs')
        axis_source = Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-axis36-native-draft-v1/source-v1")
        need(sha(axis_source/'report.json') == '574cfd5eba09411c9cfb30b3a2ec8cdbdd15fdd45e25a510d1bcd0eedbe1bf4b',
             'actual axis36 source preparation report')
        axis_report = json.loads((axis_source/'report.json').read_bytes())
        _, axis_source_output = actual_authority(axis_source/'authoritative-terminal.json',
            axis_source/'authoritative-output.json',
            'e4bf493f917bc5280e6261d81e5ffbc1b985c611a7dcdfd7d089ee20fcd54233',
            '046007aaa68ccba9c337fa8a6eebf4c2b769e40aff2a1a3ae39471480f99563e',
            '1a266a0cfdf-10ced-a75e')
        need(axis_report['status'] == 'PASS_CREATED_AXIS36_SOURCE_AND_ORIGINAL_REFERENCE_ONLY'
             and axis_report['source_contract_sha256'] == args.expected_supplement_contract_sha256
             and axis_report['source_directory'] == str(AXIS)
             and axis_report['source_sha256'] == contract['candidate_source_sha256']
             and axis_report['functions'] == 1247 and axis_report['local_files'] == 16
             and axis_report['reference_files'] == 58 and axis_report['actual_source_refusals'] == 29
             and axis_report['original17_unchanged'] is axis_report['source800_not_rerun'] is
                 axis_report['source_only'] is True
             and axis_report['native_executed'] is axis_report['Torch_executed'] is False,
             'exact actual source-only supplemental preparation')
        axis_source_lines = [json.loads(line) for line in axis_source_output['stdout']['text'].splitlines()]
        need(axis_source_lines == [
             dict(status='PASS_AXIS36_SOURCE_AND_FIXED_REFERENCE_CONTROLS_ONLY',
                  source_contract_sha256=args.expected_supplement_contract_sha256,
                  local_inputs=16, complete_reference_files=58, actual_source_refusals=29),
             {key:axis_report[key] for key in ('status','source_contract_sha256','local_files',
                                               'actual_source_refusals','reference_files')}],
             'all actual emitted preparation observations, in order')
        need(sha(axis_source/'controls/report.json') == axis_report['controls_report_sha256']
             == '44396be010d9d0456426181ba1667e683678cf7b22db349023f5b7f6a42f6499',
             'complete original29 source refusals report')
        actual_axis_files = {}
        for relative, digest in supplement['local_inputs'].items():
            path = AXIS/relative
            need(sha(path) == digest, 'entire supplemental source: ' + relative)
            actual_axis_files[relative] = dict(bytes=path.stat().st_size, sha256=digest, physical_path=str(path))
        need(actual_axis_files == axis_report['files'], 'all16 complete source preparation rows')
        for spelling, row in supplement['reference_inputs'].items():
            path = Path(spelling)
            need(sha(path) == row['sha256'] and path.stat().st_size == row['bytes']
                 and (path.stat().st_mode & 0o777) == row['mode'],
                 'every original fixed reference byte and physical mode')
        dump(args.output/'axis-admitted-inputs.json', dict(
            source_contract_sha256=args.expected_supplement_contract_sha256,
            actual_source_job_id='1a266a0cfdf-10ced-a75e',
            actual_source_report_sha256=sha(axis_source/'report.json'),
            actual_source_refusals=29, original_reference_job_id='1a264f5d2ec-10ced-8db8',
            original_reference_recomputed=False, original17_source_unchanged=True,
            whole_original_source_and_pair_admission_still_required=True))
        cold = Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-recovery-unique-cold-v2")
        _, cold_output = actual_authority(cold / 'root-actual-terminal-v1.json',
            cold / 'root-actual-output-v1.json',
            '987a49bfb84599115a7c8fca46f1030b5bd05d55c51a5dc0746b9ae2ad0c0304',
            '56974bd2c719cb5233a550773cba8eddbcef1e925cd83adca43db96f614d07ed',
            '1a265c12fe6-10ced-9992')
        need(sha(cold / 'chain.json') == 'ffed345fc4b824d3b5dc43c3a4a4e94c053285e8b80aed161932178054a7fe98',
             'entire actual9992 chain')
        chain = json.loads((cold / 'chain.json').read_bytes())
        emitted = [json.loads(line) for line in cold_output['stdout']['text'].splitlines()]
        need(emitted[-1] == chain and chain['status'] == 'PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY'
             and chain['source_sha256'] == contract['candidate_source_sha256']
             and chain['project_sha256'] == contract['candidate_project_sha256']
             and chain['source_contract_sha256'] == contract['candidate_source_contract_sha256']
             and chain['functions'] == 1247
             and chain['native_sha256'] == args.expected_native_sha256
             and chain['native_runtime_executed'] is chain['numerical_qualification_transferred'] is False
             and chain['all1030_source_controls_executed'] is True and chain['inherited111_executions'] == 1,
             'actual cold-only summary, exact source/count and all inherited controls')
        need(args.expected_native_sha256 == 'f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b',
             'one actual final image; no fallback')
        need(args.pair_report.resolve() == cold / 'two-cold/report.json'
             and args.build.resolve() == cold / 'two-cold/native-1'
             and args.second_build.resolve() == cold / 'two-cold/native-2',
             'only the two original9992 cold build directories')
        need(sha(args.pair_report) == args.expected_pair_report_sha256
             == chain['pair_report_sha256'] == '2f3e7fc763202f228f52b1019de90bb35561d62ca49561a40502d283989dae22',
             'whole unique actual cold-pair report')
        pair = json.loads(args.pair_report.read_bytes())
        need(pair['status'] == 'PASS_TWO_COLD_BUILDS_ONLY'
             and pair['source_sha256'] == contract['candidate_source_sha256']
             and pair['functions'] == contract['candidate_functions']
             and pair['native_sha256'] == args.expected_native_sha256,
             'exact final source and single actual native image')
        build_shas = [sha(args.build/'build.json'), sha(args.second_build/'build.json')]
        need(build_shas == pair['build_sha256'] == chain['build_sha256'],
             'both unique complete actual build receipt hashes')
        need(sha(args.build/'heptatorch') == sha(args.second_build/'heptatorch') == args.expected_native_sha256,
             'byte-identical actual executables from the unique final cold pair')
        logical_python = args.oracle_python.absolute()
        need(logical_python == Path("/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/oracle/bin/python")
             and args.oracle_lock.absolute() == logical_python.parent.parent.parent/'strict-oracle.lock',
             'actual original reference venv and its own shared oracle lock remain paired')
        dump(args.output/'admitted-inputs.json', dict(contract_sha256=args.expected_source_contract_sha256,
            original_source_job_id='1a265d927e6-10ced-9aca', original_source_report_sha256=sha(source_report_path),
            original_cold_job_id='1a265c12fe6-10ced-9992', original_cold_chain_sha256=sha(cold/'chain.json'),
            pair_report_sha256=args.expected_pair_report_sha256, build_sha256=build_shas,
            native_sha256=args.expected_native_sha256, source_sha256=contract['candidate_source_sha256'],
            original_source_controls_not_rerun=True,
            full_cold_and_source_admission_still_required_in_producer=True))
        core = [logical_python, '-I', '-S', '-B']
        worker = [logical_python, '-I', '-B']
        native = args.output/'native'
        stage(args.output, 'all-native-gates', worker+[AXIS/'qualify.py', '--build', args.build,
            '--second-build', args.second_build, '--output', native, '--oracle-lock', args.oracle_lock,
            '--expected-first-build-sha256', build_shas[0], '--expected-second-build-sha256', build_shas[1],
            '--expected-native-sha256', args.expected_native_sha256,
            '--expected-qualifier-sha256', supplement['local_inputs']['qualify.py'],
            '--expected-source-contract-sha256', args.expected_supplement_contract_sha256], 10800, processes)
        native_report = json.loads((native/'report.json').read_bytes())
        need(native_report['status'] == 'PASS_COMPLETE_FIXED36_AXIS_NATIVE_PREDICATES'
             and native_report['source_sha256'] == contract['candidate_source_sha256']
             and native_report['native_sha256'] == args.expected_native_sha256
             and native_report['functions'] == 1247 and native_report['cases'] == 36
             and native_report['softmax_cases'] == native_report['softmin_cases'] == 18
             and native_report['differentiable_forwards'] == native_report['no_autograd_cases'] == 18
             and native_report['graph_checks'] == 36 and native_report['native_processes'] == 3
             and native_report['raw_F32_words_exact'] is native_report['physical_metadata_exact'] is True
             and native_report['complete_public_graph_topology_exact'] is True
             and native_report['whole_input_physical_storage_unchanged'] is True
             and native_report['all_original_reference_fields_unchanged'] is True
             and native_report['backward_matrix_qualification'] is native_report['allocation_resource_qualification'] is False,
             'all actual original36 complete forward predicates on the exact final image')
        replay = args.output/'readback'
        stage(args.output, 'complete-physical-and-numeric-replay', core+[AXIS/'read_record.py',
            '--directory', native, '--output', replay,
            '--expected-report-sha256', sha(native/'report.json'),
            '--expected-reader-sha256', supplement['local_inputs']['read_record.py'],
            '--expected-source-contract-sha256', args.expected_supplement_contract_sha256,
            '--expected-native-sha256', args.expected_native_sha256], 7200, processes)
        replay_report = json.loads((replay/'report.json').read_bytes())
        need(replay_report['status'] == 'PASS_COMPLETE_FIXED36_AXIS_NUMERICAL_AND_PHYSICAL_REPLAY'
             and replay_report['source_sha256'] == native_report['source_sha256']
             and replay_report['native_sha256'] == args.expected_native_sha256
             and replay_report['functions'] == 1247 and replay_report['cases'] == 36
             and replay_report['softmax_cases'] == replay_report['softmin_cases'] == 18
             and replay_report['differentiable_forwards'] == replay_report['no_autograd_cases'] == 18
             and replay_report['graph_checks'] == 36 and replay_report['native_processes'] == 3
             and replay_report['frames'] == native_report['frames']
             and replay_report['raw_F32_words_exact'] is replay_report['physical_metadata_exact'] is True
             and replay_report['all_original_requests_responses_and_owner_bytes_consumed'] is True
             and replay_report['complete_execution_directory_verified'] is True
             and replay_report['process_execution_and_proc_access_refused_by_audit_hook'] is True
             and replay_report['native_executed_by_reader'] is replay_report['Torch_executed_by_reader'] is False
             and replay_report['complete_numerical_checks'] == native_report['numerical_checks'],
             'all36 complete original numerical and physical predicates replayed')
        for relative, digest in contract['local_inputs'].items():
            need(sha(HERE/relative) == digest, 'all17 parent qualifier sources unchanged through readback')
        for relative, digest in supplement['local_inputs'].items():
            need(sha(AXIS/relative) == digest, 'all16 supplement sources unchanged through readback')
        for spelling, row in supplement['reference_inputs'].items():
            path = Path(spelling)
            need(sha(path) == row['sha256'] and path.stat().st_size == row['bytes']
                 and (path.stat().st_mode & 0o777) == row['mode'],
                 'all58 complete original reference files unchanged through readback')
        dump(args.output/'report.json', dict(status='PASS_FIXED36_AXIS_NATIVE_AND_COMPLETE_PURE',
            source_sha256=native_report['source_sha256'], native_sha256=args.expected_native_sha256,
            functions=1247, cases=36, softmax_cases=18, softmin_cases=18,
            differentiable_forwards=18, no_autograd_cases=18, graph_checks=36,
            backward_matrix_executed=False, original1576_40_110_reexecuted=False,
            original_reference_recomputed=False, original_reference_job_id='1a264f5d2ec-10ced-8db8',
            original_qualification_source_contract_sha256=args.expected_source_contract_sha256,
            supplement_source_contract_sha256=args.expected_supplement_contract_sha256,
            native_report_sha256=sha(native/'report.json'), readback_report_sha256=sha(replay/'report.json'),
            original_source_job_id='1a265d927e6-10ced-9aca', supplemental_source_job_id='1a266a0cfdf-10ced-a75e',
            original_cold_job_id='1a265c12fe6-10ced-9992',
            allocation_resource_qualification=False, processes=processes,
            qualification_of_other_candidates_transferred=False, full_pytorch_rewrite_complete=False))
        print((args.output/'report.json').read_text(), flush=True)
    except BaseException:
        dump(args.output/'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
             processes=processes, partial_run_qualified=False, automatic_retry=False))
        raise

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'second-build', 'pair-report', 'oracle-python', 'oracle-lock', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('expected-pair-report-sha256', 'expected-native-sha256',
                 'expected-source-contract-sha256', 'expected-supplement-contract-sha256', 'expected-runner-sha256'):
        parser.add_argument('--'+name, required=True)
    run(parser.parse_args())
