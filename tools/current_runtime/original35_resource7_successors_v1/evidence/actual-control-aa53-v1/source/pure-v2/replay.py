"""Read the one completed original resource7 run; never launch native or Torch."""
from pathlib import Path
import hashlib
import importlib.util
import json
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
OLD = Path('/var/tmp/HeptaTorch-original-resource7-b689-successors-H-v1')
ACTUAL = OLD / 'actual-v1'
PREPARED = OLD / 'source-preparation-v1'
OUT = HERE.parent / 'actual-v1'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def js(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def module(path, name, bind=None, expected=None):
    raw = bind(path, expected) if bind else path.read_bytes()
    need(expected is None or sha(raw) == expected, 'complete module source identity')
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value

def population(root, physical):
    result = {}
    for path in sorted(root.rglob('*')):
        st = path.lstat()
        need(not stat.S_ISLNK(st.st_mode), 'no symlink in completed original output')
        if stat.S_ISDIR(st.st_mode):
            continue
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'unique regular completed original output')
        result[path.relative_to(root).as_posix()] = physical(st)
    return result

def main():
    OUT.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    inputs = None
    report = dict(schema='heptatorch.original-resource7.completed-actual-pure-replay.v1',
        status='RUNNING', native_executed=False, Torch_executed=False, compiler_executed=False,
        completed_native_execution_replayed=False, original_actual_job='1a29146cdde-774e-a9ed',
        original_actual_job_digest='8a8e2ba06923c1897db70240a69e7cf34740f5382f0c47c48bc0b68de4ff5056',
        original_actual_outer_failure_retained=True, original_native_cases=7,
        original_numeric_or_resource_assertions_modified=False, original_worker_timeout_seconds=900,
        original_supervisor_timeout_seconds=1200, original_RLIMIT_AS_bytes=134217728,
        whole35_status='OPEN', all17_full_subsystems_status='OPEN_HOLD', full_pytorch_rewrite_complete=False)
    try:
        need(__debug__ and sys.version_info[:3] == (3, 12, 16) and sys.flags.isolated
             and sys.flags.no_site and sys.flags.dont_write_bytecode, 'exact isolated original CPython and assertions')
        old_run = module(OLD / 'package/run.py', 'resource7_unchanged_old_wrapper_definitions')
        inputs = old_run.Inputs()
        old_runtime = old_run.load(OLD / 'package/runtime.py', 'resource7_unchanged_old_runtime', inputs)
        report['original_package_lock'] = old_runtime.bind_package(inputs.bind)
        lock_raw = inputs.bind(HERE / 'source-lock.json')
        lock = json.loads(lock_raw)
        need(set(lock['files']) == {p.name for p in HERE.iterdir()} - {'source-lock.json'}, 'closed new replay source set')
        for name, row in lock['files'].items():
            raw = inputs.bind(HERE / name, row['sha256'])
            need(len(raw) == row['bytes'], 'complete new replay source bytes')
        report['replay_source_lock'] = dict(bytes=len(lock_raw), sha256=sha(lock_raw))
        inputs.bind(OLD / 'package/run.py')
        inputs.bind(Path(sys.executable).resolve())
        original_outputs_before = population(ACTUAL, old_run.physical)
        prepared_outputs_before = population(PREPARED, old_run.physical)
        prior_root = Path('/var/tmp/HeptaTorch-original-resource7-b689-pure-replay-H-v1')
        prior_outputs_before = population(prior_root / 'actual-v1', old_run.physical)
        prior_raw = inputs.bind(prior_root / 'actual-v1/report.json', 'bb5c84e65b688795648bdf1af69fb62bf6c8b016751afe21ab5ab9619a3f7aa3')
        prior = json.loads(prior_raw)
        need(len(prior_raw) == 1009822 and prior['status'] == 'FAIL_ORIGINAL_RESOURCE7_PURE_REPLAY'
             and prior['native_executed'] is False and prior['Torch_executed'] is False
             and 'actual enabled graph edges are the unchanged complete original fields' in prior['error'],
             'the exact previous failed pure reader is retained')
        for path, row in prior['inputs'].items():
            raw = inputs.bind(Path(path), row['sha256'])
            need(len(raw) == row['bytes'] and inputs.records[path] == row, 'all previous pure reader physical inputs unchanged')
        replay_inverse = json.loads(inputs.bind(HERE / 'replay-inverse.json'))
        prior_replay = inputs.bind(prior_root / 'package/replay.py', replay_inverse['original_sha256'])
        current_replay = inputs.bind(HERE / 'replay.py', replay_inverse['derived_sha256'])
        restored_replay = current_replay
        for edit in reversed(replay_inverse['edits']):
            before, after = bytes.fromhex(edit['before_hex']), bytes.fromhex(edit['after_hex'])
            need(restored_replay.count(after) == edit['count'] == 1, 'unique pure replay source inverse')
            restored_replay = restored_replay.replace(after, before, 1)
        need(restored_replay == prior_replay, 'complete prior pure replay source recovered')

        old_raw = inputs.bind(ACTUAL / 'report.json', 'bea191b5c9fdf692b35f4882c282d7e5f69577ef932374b6a23e7b7a6c25fb0b')
        old = json.loads(old_raw)
        need(len(old_raw) == 1051265 and old['status'] == 'FAIL_RESOURCE7_SUCCESSOR_SOURCE_OR_ACTUAL'
             and old['native_executed'] is True and old['observed_original_status'] == 'PASS_CURRENT_RESOURCE7'
             and 'state.node(setup[\'leaf_node\'])' in old['error'] and old['error'].endswith('AssertionError\n'),
             'the exact failed supplemental reader result is retained')
        observed_raw = inputs.bind(ACTUAL / 'native/report.json', 'c305f7477fc3ec9fc48dfe65e844ff6653a792da6becd9110ed0163762efee52')
        observed = json.loads(observed_raw)
        need(len(observed_raw) == 629052 and observed['status'] == 'PASS_CURRENT_RESOURCE7'
             and observed['cases'] == 7 and observed['checks'] == 1060 and observed['frames'] == 378,
             'the one original complete native seven-case result')
        receipt = json.loads(inputs.bind(ACTUAL / 'execution/runner.json'))
        need(receipt == old['receipt'] and receipt['started'] is True and receipt['exit_code'] == 0
             and receipt['timeout_seconds'] == 1200 and receipt['stdout_EOF'] and receipt['stderr_EOF']
             and receipt['stderr_bytes'] == 0, 'complete normal original native supervisor receipt')
        need(not any(receipt.get(k) for k in ('timed_out', 'execution_error', 'error', 'forced_cleanup',
            'cleanup_errors', 'running_descendants_after_cleanup', 'terminated_process_groups')), 'no original timeout or abnormal cleanup')
        for channel in ('stdout', 'stderr'):
            raw = inputs.bind(ACTUAL / 'execution' / ('runner.' + channel), receipt[channel + '_sha256'])
            need(len(raw) == receipt[channel + '_bytes'], 'entire original supervisor stream')
        for path, row in old['inputs'].items():
            raw = inputs.bind(Path(path), row['sha256'])
            need(len(raw) == row['bytes'] and inputs.records[path] == row, 'all failed-reader bound physical identities unchanged')

        prepared_raw = inputs.bind(PREPARED / 'report.json', '6022c7ff5b085ccacb0e4427d5f6e0068209b4f4adbe9462ec1c57d53170e94c')
        prepared = json.loads(prepared_raw)
        need(len(prepared_raw) == 777419 and prepared['status'] == 'PASS_ALL3_ORIGINAL_RESOURCE_SOURCE_PREPARATIONS_NO_NATIVE'
             and prepared['source_workers'] == 3 and prepared['native_executed'] is False,
             'the exact successful zero-native source preparation')
        prepared_driver_raw = inputs.bind(PREPARED / 'native/report.json', 'e8e2358f4e48d0b9c5eed30a55b160003f4bcb2f25855cb126cabc1e6d6c5cd8')
        prepared_driver = json.loads(prepared_driver_raw)
        need(len(prepared_driver_raw) == 616848 and prepared_driver['status'] == 'PREPARED_NOT_RUN'
             and prepared_driver['native_executed'] is False and prepared_driver['cases'] == 0,
             'all original source-only workers retained')
        for path, row in prepared['inputs'].items():
            raw = inputs.bind(Path(path), row['sha256'])
            need(len(raw) == row['bytes'] and inputs.records[path] == row, 'all source preparation physical identities unchanged')

        adapter = old_run.load(old_runtime.ORIGINAL / 'adapter.py', 'resource7_unchanged_original_adapter', inputs, old_runtime.PINS['adapter'])
        actual_source = inputs.bind(old_runtime.BUILD / 'runtime.hepta', old_runtime.SOURCE)
        canonical, complete_inverse = adapter.current_admission.restore_canonical(actual_source, inputs.bind)
        source_proof = old_runtime.extended_source(actual_source, canonical, inputs.bind)
        need(sha(js(source_proof)) == '57f9c405b1735d6c747a1c5677d9a9f64394721bce622385a7cc022794f086a2', 'same complete independently reproduced source proof')
        for suite in prepared_driver['suites']:
            need(suite['status'] == 'PREPARED_NOT_RUN' and suite['process']['exit_code'] == 0
                 and suite['process']['timeout_seconds'] == 900, 'original source worker budget and result')
            proof = json.loads(inputs.bind(PREPARED / 'native' / suite['suite'] / 'adaptation/source-bindings.json'))
            need(proof['resource7_extended_source_proof'] == source_proof, 'all three source preparation proofs agree')

        ledger = json.loads(inputs.bind(HERE / 'reader-inverse.json'))
        edge_source = inputs.bind(Path(ledger['edge_decoder']['path']), ledger['edge_decoder']['sha256'])
        need(len(edge_source) == ledger['edge_decoder']['bytes']
             and inputs.bind(HERE / 'original-owner-view05.py') == edge_source
             and edge_source.count(b'        if op == 0:\n            edges = []\n') == 1,
             'whole original snapshot decoder proves the empty leaf-edge encoding')
        old_reader = inputs.bind(Path(ledger['original_path']), ledger['original_sha256'])
        new_reader = inputs.bind(HERE / 'actual-domain.py', ledger['derived_sha256'])
        restored = new_reader
        for edit in reversed(ledger['edits']):
            before, after = bytes.fromhex(edit['before_hex']), bytes.fromhex(edit['after_hex'])
            need(restored.count(after) == edit['count'] == 1, 'one exact reader inverse anchor')
            restored = restored.replace(after, before, 1)
        need(len(old_reader) == ledger['original_bytes'] and len(new_reader) == ledger['derived_bytes']
             and restored == old_reader and ledger['whole_file_inverse_exact'] is True,
             'entire previous reader bytes recovered')
        sys.path.insert(0, str(old_runtime.REPO / 'tests'))
        original = old_run.load(old_runtime.REPO / 'tests/qualify_current_runtime.py', 'resource7_untouched_original_qualifier', inputs,
                               'ec3554a5bfcbeb0269083c9851390a0c682773651d242ba21f26420576be2c9d')
        qualification = original.qualify_resource7(observed, old_runtime.BUILD_SHA, ACTUAL / 'native', inputs)
        domain = old_run.load(HERE / 'actual-domain.py', 'resource7_fixed_supplemental_domain', inputs)
        physical = domain.qualify(observed, ACTUAL / 'native', inputs, source_proof)
        inputs.recheck()
        need(population(ACTUAL, old_run.physical) == original_outputs_before
             and population(PREPARED, old_run.physical) == prepared_outputs_before
             and population(prior_root / 'actual-v1', old_run.physical) == prior_outputs_before,
             'both complete old output file populations and physical identities unchanged')
        (OUT / 'complete-resource7-source-proof.json').write_bytes(js(source_proof))
        (OUT / 'physical-domain-qualification.json').write_bytes(js(physical))
        report.update(status='PASS_ALL_ORIGINAL_RESOURCE7_WITH_COMPLETE_SOURCE_AND_PHYSICAL_DOMAIN',
            original_qualification=qualification, physical_domain=physical, complete_source_inverse=complete_inverse,
            prior_failed_pure_replay=dict(job_id='1a2914ee73a-774e-aa42', report_bytes=len(prior_raw), report_sha256=sha(prior_raw)),
            complete_replay_source_inverse=replay_inverse, original_edge_decoder=ledger['edge_decoder'],
            source_proof_sha256=sha(js(source_proof)), reader_inverse=ledger,
            original_native_execution=dict(job_id='1a29146cdde-774e-a9ed', cases=7, checks=1060, frames=378,
                driver_report_bytes=len(observed_raw), driver_report_sha256=sha(observed_raw), supervisor=receipt,
                failed_supplemental_report_bytes=len(old_raw), failed_supplemental_report_sha256=sha(old_raw)),
            original_source_preparation=dict(job_id='1a2913b921d-774e-a974', report_bytes=len(prepared_raw), report_sha256=sha(prepared_raw)),
            all_inputs_unchanged=True, all_input_physical_identities_unchanged=True,
            all_original_output_populations_unchanged=True, original_output_files=len(original_outputs_before),
            original_source_preparation_output_files=len(prepared_outputs_before),
            original_source_sha256=old_runtime.SOURCE,
            original_native_sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',
            original_cold_build_sha256=old_runtime.BUILD_SHA)
    except BaseException:
        report.update(status='FAIL_ORIGINAL_RESOURCE7_PURE_REPLAY', error=traceback.format_exc())
    finally:
        report['inputs'] = inputs.records if inputs else {}
        report['elapsed_seconds'] = time.monotonic() - started
        (OUT / 'report.json').write_bytes(js(report))
        print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','complete_source_inverse','physical_domain','reader_inverse')}, sort_keys=True), flush=True)
    return 0 if report['status'].startswith('PASS_') else 1

if __name__ == '__main__':
    raise SystemExit(main())
