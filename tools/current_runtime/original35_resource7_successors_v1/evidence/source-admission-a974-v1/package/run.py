"""Supervise the unchanged original resource7 workers and independently qualify."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def js(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def physical(value):
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink, value.st_size, value.st_mtime_ns, value.st_ctime_ns]

class Inputs:
    def __init__(self):
        self.records = {}
    def bind(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'unique regular original input')
        raw = path.read_bytes()
        need(physical(before) == physical(path.lstat()), 'original input changed during complete read')
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode), physical=physical(before))
        need(expected is None or row['sha256'] == expected, 'whole original input SHA: ' + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row, 'original input changed: ' + str(path))
        self.records[str(path)] = row
        return raw
    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, row['sha256'])

def load(path, name, inputs, expected=None):
    raw = inputs.bind(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), mod.__dict__)
    return mod

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    start, inputs = time.monotonic(), Inputs()
    report = dict(schema='heptatorch.original-resource7.explicit-successor-execution.v1', status='RUNNING',
        prepare_only=args.prepare_only, native_executed=False, Torch_executed=False, compiler_executed=False,
        original_cases=7, original_worker_timeout_seconds=900, original_outer_timeout_seconds=1200,
        old_failed_original_execution_retained=True, original_numeric_or_resource_assertions_modified=False,
        whole35_status='OPEN', all17_full_subsystems_status='OPEN_HOLD', full_pytorch_rewrite_complete=False)
    try:
        need(__debug__ and sys.version_info[:3] == (3, 12, 16) and sys.flags.isolated and sys.flags.no_site
             and sys.flags.dont_write_bytecode, 'exact isolated original CPython3.12.16 and assertions')
        runtime = load(HERE / 'runtime.py', 'resource7_execution_runtime', inputs)
        report['source_package_lock'] = runtime.bind_package(inputs.bind)
        original_baseline = Path('/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native/resource7/report.json')
        baseline = inputs.bind(original_baseline, 'c0cef9bd22ea4a1e4c4d147ee97906d30b3e2664b1d05a02a02c86985013bb27')
        need(len(baseline) == 617064 and json.loads(baseline)['status'] == 'FAIL', 'entire original failed baseline retained')
        original_r3 = original_baseline.parent / 'r3/actual/report.json'
        r3_baseline = inputs.bind(original_r3, '93302acdf0d0085c20cc1238b2d4159b4ddb501c1e05d6f0babfab022ab5748d')
        need(len(r3_baseline) == 689695 and json.loads(r3_baseline)['status'] == 'FAIL', 'entire original failed R3 baseline retained')
        supervisor = load(runtime.REPO / 'tests/current_runtime_process.py', 'resource7_original_supervisor', inputs,
                          '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
        execution = out / 'execution'
        execution.mkdir()
        native = out / 'native'
        command = [sys.executable, '-I', '-S', '-B', str(HERE / 'qualify.py'), '--repository', str(runtime.REPO),
            '--build-directory', str(runtime.BUILD), '--expected-build-sha256', runtime.BUILD_SHA, '--output', str(native)]
        if args.prepare_only:
            command.append('--prepare-only')
        report['command'] = command
        receipt = None
        try:
            receipt = supervisor.execute(command, execution, 1200, cwd=runtime.REPO, mirror_stderr=True)
        finally:
            original_report_path = native / 'report.json'
            if original_report_path.exists():
                raw = inputs.bind(original_report_path)
                observed = json.loads(raw)
                report['original_driver_report'] = dict(path=str(original_report_path), bytes=len(raw), sha256=sha(raw))
                report['native_executed'] = observed['native_executed']
                report['observed_original_status'] = observed['status']
            else:
                report['native_executed'] = None
        report['receipt'] = receipt
        need(receipt['started'] is True and receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
            and receipt['stderr_bytes'] == 0 and receipt['timeout_seconds'] == 1200, 'complete original outer receipt')
        need(not any(receipt.get(key) for key in ('timed_out', 'execution_error', 'error', 'forced_cleanup',
            'cleanup_errors', 'running_descendants_after_cleanup', 'terminated_process_groups')), 'normal original process completion')
        for channel in ('stdout', 'stderr'):
            stream = inputs.bind(execution / ('runner.' + channel), receipt[channel + '_sha256'])
            need(len(stream) == receipt[channel + '_bytes'], 'complete original outer stream')
        adapter = load(runtime.ORIGINAL / 'adapter.py', 'resource7_independent_original_adapter', inputs, runtime.PINS['adapter'])
        actual_source = inputs.bind(runtime.BUILD / 'runtime.hepta', runtime.SOURCE)
        canonical, complete_inverse = adapter.current_admission.restore_canonical(actual_source, inputs.bind)
        extended = runtime.extended_source(actual_source, canonical, inputs.bind)
        (out / 'complete-resource7-source-proof.json').write_bytes(js(extended))
        report['complete_source_inverse'] = complete_inverse
        report['source_successor_proof_sha256'] = sha(js(extended))
        if args.prepare_only:
            need(observed['status'] == 'PREPARED_NOT_RUN' and observed['native_executed'] is False
                 and observed['cases'] == 0 and observed['prepare_only'] is True,
                 'source preparation executes zero native recipes')
            need([row['suite'] for row in observed['suites']] == ['r4', 'backward', 'r3'], 'all original source readers')
            for row in observed['suites']:
                need(row['status'] == 'PREPARED_NOT_RUN' and row['process']['exit_code'] == 0
                     and row['process']['timeout_seconds'] == 900, 'all original source workers under unchanged budget')
                proof = json.loads(inputs.bind(native / row['suite'] / 'adaptation/source-bindings.json'))
                need(proof['resource7_extended_source_proof'] == extended, 'same independently reproduced complete source proof')
            report.update(status='PASS_ALL3_ORIGINAL_RESOURCE_SOURCE_PREPARATIONS_NO_NATIVE', source_workers=3, native_executed=False)
        else:
            sys.path.insert(0, str(runtime.REPO / 'tests'))
            original = load(runtime.REPO / 'tests/qualify_current_runtime.py', 'resource7_complete_original_qualifier', inputs,
                            'ec3554a5bfcbeb0269083c9851390a0c682773651d242ba21f26420576be2c9d')
            qualification = original.qualify_resource7(observed, runtime.BUILD_SHA, native, inputs)
            domain = load(HERE / 'actual-domain.py', 'resource7_independent_actual_domain', inputs)
            physical_domain = domain.qualify(observed, native, inputs, extended)
            (out / 'physical-domain-qualification.json').write_bytes(js(physical_domain))
            report.update(status='PASS_ALL_ORIGINAL_RESOURCE7_WITH_COMPLETE_SOURCE_AND_PHYSICAL_DOMAIN',
                original_qualification=qualification, physical_domain=physical_domain, native_executed=True,
                original_native_sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',
                original_source_sha256=runtime.SOURCE, same_cold_build_receipt_sha256=runtime.BUILD_SHA)
        inputs.recheck()
        report.update(all_inputs_unchanged=True, all_input_physical_identities_unchanged=True, inputs=inputs.records)
    except BaseException:
        report.update(status='FAIL_RESOURCE7_SUCCESSOR_SOURCE_OR_ACTUAL', error=traceback.format_exc(), inputs=inputs.records)
    finally:
        report['elapsed_seconds'] = time.monotonic() - start
        (out / 'report.json').write_bytes(js(report))
        print(json.dumps({key: value for key, value in report.items()
            if key not in ('inputs', 'complete_source_inverse', 'physical_domain')}, sort_keys=True), flush=True)
    return 0 if report['status'].startswith('PASS_') else 1

if __name__ == '__main__':
    raise SystemExit(main())
