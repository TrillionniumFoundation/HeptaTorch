#!/usr/bin/env python3
"""Build the entire storagegrowth3845 successor with the original paired native gates."""
import hashlib
import importlib.util
import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1')
PARENT = Path('/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1/actual')
BASIS = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis')
CANONICAL = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta')
SOURCE = dict(bytes=12613081, sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
PARENT_SOURCE = dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated native controller')
    need(HERE == ROOT / 'package', 'fixed fresh production root')
    spec = importlib.util.spec_from_file_location('cumprod_original_supervisor', HERE / 'basis-process.py')
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    parent_source = PARENT / 'source/aggregate.hepta'
    inputs = {}
    for path, expected in [
        (PARENT.parent / 'report.json', dict(bytes=19573, sha256='97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af')),
        (Path('/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1/actual/admission.json'), dict(bytes=9835129, sha256='328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1')),
        (parent_source, PARENT_SOURCE),
        (HERE / 'basis-process.py', dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')),
    ]:
        raw = path.read_bytes()
        need(pin(raw) == expected, 'whole original input: ' + str(path))
        inputs[str(path)] = raw
    out = ROOT / 'actual'
    out.mkdir(exist_ok=False)
    phases = []
    report = dict(schema='heptatorch.storagegrowth3845.paired-native-controller.v1',
                  status='FAIL', full_pytorch_rewrite_complete=False,
                  numerical_qualification_granted=False, original_limits_unchanged=True)
    def run(name, args):
        directory = out / (name + '-control')
        directory.mkdir()
        argv = [sys.executable, '-I', '-S', '-B', *map(str, args)]
        save(directory / 'request-intent.json', dict(argv=argv, timeout_seconds=1200, source=SOURCE))
        receipt = P.execute(argv, directory, 1200, cwd=ROOT, mirror_stderr=False)
        phases.append(dict(name=name, directory=str(directory), receipt=receipt))
        need(receipt.get('exit_code') == 0 and receipt.get('stdout_EOF') and receipt.get('stderr_EOF')
             and not receipt.get('timed_out') and not receipt.get('forced_cleanup')
             and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),
             'complete original supervised phase: ' + name)
    try:
        run('derive', [HERE / 'source-package/derive.py', '--parent', parent_source, '--output', out / 'source'])
        candidate = out / 'source/aggregate.hepta'
        need(pin(candidate.read_bytes()) == SOURCE, 'entire candidate source')
        run('projection-package', [HERE / 'prepare_projection.py', '--package', PARENT / 'projection-package',
            '--parent', parent_source, '--candidate', candidate, '--basis', BASIS,
            '--source-package', HERE / 'source-package', '--output', out / 'projection-package'])
        expected = HERE / 'expected-projection-package'
        generated = out / 'projection-package'
        names = {p.name for p in expected.iterdir() if p.is_file()}
        need(len(names) == 14 and names == {p.name for p in generated.iterdir() if p.is_file()},
             'entire fourteen-file projection package')
        need(all((expected / name).read_bytes() == (generated / name).read_bytes() for name in names),
             'whole published projection package equality')
        run('native', [HERE / 'native-package/build.py', '--source', candidate, '--parent-source', parent_source,
            '--base', BASIS, '--projection-package', generated, '--canonical-source', CANONICAL,
            '--repair-package', HERE / 'repair-package', '--compiler', BASIS / 'inputs/toolchain/stack-module-compiler',
            '--linker', BASIS / 'inputs/toolchain/stack-linker-session', '--output', out / 'native'])
        paired_raw = (out / 'native/paired.json').read_bytes()
        paired = json.loads(paired_raw)
        gate_raw = (out / 'native/complete-source.json').read_bytes()
        gate = json.loads(gate_raw)
        native = out / 'native/native-first/heptatorch'
        need(paired['source'] == SOURCE and paired['products_count'] == 66
             and paired['all_products_whole_bytes_and_modes_identical'] and paired['all_inputs_unchanged']
             and paired['native'] == pin(native.read_bytes()) and native.stat().st_size <= 16777216,
             'entire unchanged paired native gate')
        need(gate['status'] == 'PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR'
             and gate['source'] == SOURCE and gate['unit_count'] == 31 and gate['external_calls'] == 30961,
             'entire repaired full source gate')
        report.update(status='PASS_COMPLETE_3845_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY',
                      source=SOURCE, native=paired['native'], binary=str(native), paired=pin(paired_raw),
                      complete_source_gate=pin(gate_raw), all_66_products_identical=True,
                      unit_count=31, external_calls=30961, original32_partition_preserved=True)
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        report['phases'] = phases
        report['inputs'] = {p: pin(raw) for p, raw in inputs.items()}
        report['all_parent_inputs_unchanged'] = all(Path(p).read_bytes() == raw for p, raw in inputs.items())
        if not report['all_parent_inputs_unchanged']:
            report['status'] = 'FAIL'
        save(ROOT / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'numerical_qualification_granted', 'full_pytorch_rewrite_complete')}, sort_keys=True), flush=True)
    return 0 if report['status'].startswith('PASS_') else 1

if __name__ == '__main__':
    raise SystemExit(main())
