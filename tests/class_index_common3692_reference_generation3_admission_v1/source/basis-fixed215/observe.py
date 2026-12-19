#!/usr/bin/env python3
"""Execute exactly the unchanged original eleven fixed-wheel provenance predicates."""
import sys
AUDIT = dict(process_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('provenance observation cannot launch any process: ' + event)
sys.addaudithook(audit)

import argparse
import importlib.util
import json
import os
from pathlib import Path
import runpy
import traceback

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_observe_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    actual_argv = list(sys.orig_argv)
    original_argv = list(sys.argv)
    flags = {name: getattr(sys.flags, name)
             for name in ('isolated', 'no_site', 'dont_write_bytecode', 'optimize')}
    need(__debug__ and flags == dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0),
         'actual restored physical Python uses real -B and normal site imports')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.fixed215.original-eleven-provenance.actual.v2',
        status='RUNNING', actual_process=dict(pid=os.getpid(), argv=actual_argv,
            cwd=str(Path.cwd().resolve()), flags=flags, python=common.identity(sys.executable)),
        Torch_executed=False, HeptaTorch_native_executed=False, mathematical_cases=0,
        previous_actual_reference_observations_transferred=False)
    try:
        pins = common.load_pins(HERE)
        environment_path = args.environment.resolve(strict=True)
        raw = common.read(environment_path)
        need(common.bytes_pin(raw)['sha256'] == args.environment_sha256, 'entire actual environment configuration')
        environment = json.loads(raw)
        root = Path(environment['root']).resolve(strict=True)
        prefix = Path(environment['private_prefix']).resolve(strict=True)
        repository = Path(environment['reference_repository']).resolve(strict=True)
        need(environment_path == root / 'environment.json'
             and prefix == root / 'private' and repository == root / 'reference-repository'
             and Path.cwd().resolve(strict=True) == repository,
             'actual new source and private-prefix paths')
        need(Path(sys.executable).resolve(strict=True) == prefix / pins['python']['path']
             and Path(sys.prefix).resolve(strict=True) == prefix
             and common.simple(report['actual_process']['python']) == common.simple(pins['python']),
             'actual complete restored CPython executable and private sys.prefix')
        inputs = common.source_manifest(HERE, environment['source_manifest_sha256'])
        inputs[str(environment_path)] = common.identity(environment_path)
        for name, wanted in pins['reference_sources'].items():
            path = repository / common.safe(name)
            common.read(path, common.simple(wanted))
            inputs[str(path)] = common.identity(path)
        install = repository / 'build/pytorch-install.json'
        need(common.simple(common.identity(install)) == common.simple(pins['install_report']),
             'entire real original pip installation report')
        inputs[str(install)] = common.identity(install)
        inputs[str(prefix / pins['python']['path'])] = common.identity(prefix / pins['python']['path'])
        (output / 'temporary').mkdir()
        os.environ['TMPDIR'] = str(output / 'temporary')
        os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
        support = repository / 'tests/pytorch_oracle.py'
        try:
            # This is the unchanged published oracle's documented argv API.
            # The real process argv and flags above are never replaced in evidence.
            sys.argv = [str(support), str(output / 'NO_HEPTATORCH_NATIVE_EXECUTION'),
                        str(output / 'original-oracle-failure-report.json'),
                        str(repository / 'compatibility/pytorch-oracle-lock.json')]
            context = runpy.run_path(str(support), run_name='fixed215_actual_provenance_only')
        finally:
            sys.argv = original_argv
        torch, provenance = context['torch'], context['PROVENANCE']
        need(provenance['status'] == 'PASS' and len(provenance['checks']) == 11
             and all(value is True for value in provenance['checks'].values())
             and provenance['lock_sha256'] == pins['reference_sources']['compatibility/pytorch-oracle-lock.json']['sha256'],
             'all eleven unchanged original fixed-wheel provenance predicates')
        torch_path = Path(torch.__file__).resolve(strict=True)
        need(torch_path == prefix / 'lib/python3.12/site-packages/torch/__init__.py',
             'Torch really imports from the complete new physical private prefix')
        need(torch.backends.cpu.get_cpu_capability() == 'AVX2' and torch.get_num_threads() == 1,
             'actual explicitly requested AVX2 and original one-thread configuration')
        need(list(sys.orig_argv) == actual_argv and list(sys.argv) == original_argv
             and flags == {name: getattr(sys.flags, name) for name in flags},
             'actual process command and flags remain unchanged')
        need(AUDIT == dict(process_attempts=0), 'earliest actual audit saw no process creation attempt')
        common.unchanged(inputs)
        report.update(status='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES',
            Torch_executed=True, oracle_provenance=provenance,
            actual_torch_module=common.identity(torch_path),
            requested_cpu_capability='avx2', actual_cpu_capability='AVX2', torch_threads=1,
            actual_sys_prefix=sys.prefix, environment=common.bytes_pin(raw),
            environment_path=str(environment_path), new_physical_environment=True,
            old_desktop_or_cloud_physical_environment_claimed=False,
            all_complete_source_inputs_unchanged=True, inputs=inputs, audit=AUDIT)
    except BaseException as error:
        report.update(status='FAIL_FIXED_TORCH_PROVENANCE_OBSERVATION',
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
                      audit=AUDIT)
    common.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'audit', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
