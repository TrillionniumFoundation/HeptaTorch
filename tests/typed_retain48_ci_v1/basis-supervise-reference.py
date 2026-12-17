#!/usr/bin/env python3
"""Run all48 actual typed retained-clone observations with whole private before/after custody."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

VERIFIER = Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v5/repository/tests/rankn_float_copysign_v1/reference_environment.py')
VERIFIER_SHA = '04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
POPULATION = None


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--prefix', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'supervisor runs isolated and unoptimized without site imports')
    args.output.mkdir(parents=True, exist_ok=False)
    package = args.source / 'tests/typed_retain48_v1'
    spec = importlib.util.spec_from_file_location('clone_chain_probe_supervisor_inputs', package / 'cases.py')
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    global POPULATION
    POPULATION = cases.digest(cases.cases())
    paths = sorted(p for p in args.source.rglob('*') if p.is_file())
    need(all(not p.is_symlink() for p in paths), 'only complete regular fixed source files')
    need(pin(VERIFIER)['sha256'] == VERIFIER_SHA, 'exact unchanged full environment verifier')
    paths += [VERIFIER, args.manifest, Path(__file__).resolve(), cases.ORIGINAL]
    original = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source')
    paths += [original / name for name in ('tests/rankn_clone_retain_grad_v1/cases.py',
        'tests/rankn_expand_v1/reference.py', 'tests/rankn_triangle_autograd_v1/reference_rows.py',
        'compatibility/pytorch-oracle-lock.json', 'compatibility/pytorch-official-wheel-members.json')]
    inputs = {str(p.resolve()): pin(p) for p in paths}
    save(args.output / 'inputs-before.json', inputs)
    env = dict(os.environ, ATEN_CPU_CAPABILITY='avx2', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    processes = {}
    report = dict(schema='heptatorch.typed-retained-clone48.private-reference.v1', status='RUNNING',
        actual_torch_executed=False, native_executed=False, population_sha256=POPULATION,
        inputs=inputs, exclusive_lock=str(args.prefix / 'strict-oracle.lock'))

    def run(name, argv):
        start = time.monotonic()
        with (args.output / (name + '.stdout')).open('xb') as stdout, (args.output / (name + '.stderr')).open('xb') as stderr:
            child = subprocess.Popen(argv, stdout=stdout, stderr=stderr, env=env)
            code = child.wait()
        record = dict(argv=argv, exit_code=code, duration_seconds=time.monotonic() - start,
            stdout_EOF=True, stderr_EOF=True, stdout=pin(args.output / (name + '.stdout')),
            stderr=pin(args.output / (name + '.stderr')))
        save(args.output / (name + '-process.json'), record)
        processes[name] = record
        return code

    python = str(args.prefix / 'bin/python3.12')
    verification = [python, '-I', '-B', str(VERIFIER), '--prefix', str(args.prefix),
        '--wheel', str(args.prefix / 'pytorch-reference-wheel.whl'), '--copied-manifest', str(args.manifest), '--output']
    try:
        with (args.prefix / 'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            need(run('private-before', verification + [str(args.output / 'private-before.json')]) == 0,
                 'full original private environment before actual execution')
            try:
                collector_code = run('collector', [python, '-I', '-B', str(package / 'actual_probe.py'),
                    '--wheel', str(args.prefix / 'pytorch-reference-wheel.whl'), '--output', str(args.output / 'actual')])
                reader_code = run('reader', [sys.executable, '-I', '-S', '-B', str(package / 'read_actual.py'),
                    '--actual', str(args.output / 'actual'), '--output', str(args.output / 'reference-readback.json')])
            finally:
                after_code = run('private-after', verification + [str(args.output / 'private-after.json')])
            need(after_code == 0, 'full original private environment after actual execution')
            before = json.loads((args.output / 'private-before.json').read_bytes())
            after = json.loads((args.output / 'private-after.json').read_bytes())
            need(before == after and before['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
                 and before['wheel_members'] == 12567 and before['installation_files'] == 17482,
                 'whole fixed wheel and private Python installation unchanged')
            need(collector_code == reader_code == 0, 'both actual collection and independent complete reader terminated successfully')
            actual = json.loads((args.output / 'actual/report.json').read_bytes())
            pure = json.loads((args.output / 'reference-readback.json').read_bytes())
            need(actual['counts']['cases'] == pure['counts']['cases'] == 48 and actual['population_sha256'] == pure['population_sha256'] == POPULATION,
                 'all fixed48 original clone-chain recipes and observations retained')
            need(actual['actual_torch_executed'] is True and actual['native_executed'] is False
                 and actual['counts'] == pure['counts'], 'literal actual outcome counts independently reconstructed')
            need(all(v['stderr']['bytes'] == 0 for v in processes.values()), 'original complete process stderr empty')
            need({p: pin(p) for p in inputs} == inputs, 'all source, supervisor, verifier and manifest bytes unchanged')
            report.update(status='PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_RETAINED_CLONE48', actual_torch_executed=True,
                actual_reference=actual, complete_reference_readback=pure, private_before=before, private_after=after,
                expected_tensor_arithmetic_computed=False, all_actual_outcomes_preserved=True)
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_PRIVATE_ACTUAL_TYPED_RETAINED_CLONE48',
            exception_type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report['processes'] = processes
        report['inputs_after'] = {p: pin(p) for p in inputs}
        save(args.output / 'report.json', report)
    print(json.dumps(dict(status=report['status'], cases=actual['counts']['cases'], counts=actual['counts']), sort_keys=True))


if __name__ == '__main__':
    main()
