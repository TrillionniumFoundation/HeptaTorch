#!/usr/bin/env python3
"""Observe the frozen PReLU corpus on the fixed oracle; grants no native qualification."""
import argparse
import fcntl
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('prelu_reference_common', HERE / 'common.py')
common = importlib.util.module_from_spec(spec)
exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)


def run(args):
    common.runtime_guard()
    common.need(common.sha(Path(__file__).read_bytes()) == args.expected_reader_sha256,
                'entire reference-only driver externally pinned before import')
    contract = common.input_contract()
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'
    sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    for relative, digest in contract['local_inputs'].items():
        bind(HERE / relative, digest)
    bind(Path(__file__).resolve(), args.expected_reader_sha256)
    bind(HERE / 'input-contract.json', args.expected_input_contract_sha256)
    strict = common.load(common.ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'prelu_reference_strict', common.STRICT)
    custody = common.load(common.ROOT / 'tests/pinned_reference_custody.py', 'prelu_reference_custody', common.CUSTODY)
    q = common.load(common.ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'prelu_reference_helper_inventory', common.HELPERS)
    modules = {name: common.load(HERE / (name + '.py'), 'prelu_reference_' + name,
                                contract['local_inputs'][name + '.py']) for name in ('cases', 'gate', 'controls', 'resources')}
    modules['controls'].configure(modules['cases'], modules['gate'])
    rows, rejected, life = common.verify_frozen_corpus(contract, modules['cases'], modules['gate'], modules['controls'], modules['resources'])
    common.need(modules['cases'].summary(rows) == contract['matrix']
                and modules['cases'].digest(rows) == contract['cases_sha256']
                and modules['cases'].digest(rejected) == contract['rejections_sha256'], 'all fixed corpus bytes')
    bind(common.ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(common.ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for path, raw in q.witness.source_inventory([common, strict, custody, q, *modules.values(), *list(sys.modules.values())]).items():
        common.need(bind(path, common.sha(raw)) == raw, 'every executed reference repository helper')
    common.dump(args.output / 'source-input-manifest.json', sources)
    state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    try:
        strict.progress(args.output, 'waiting-oracle-lock')
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            with (args.output / 'matrix-reference.jsonl').open('x') as stream:
                for index, row in enumerate(rows):
                    common.dump(args.output / 'current-case.json', row)
                    reference = modules['gate'].observe(torch, strict, row)
                    stream.write(json.dumps(reference, sort_keys=True, allow_nan=False) + '\n')
                    if (index + 1) % 128 == 0:
                        stream.flush()
                        strict.progress(args.output, 'actual-reference-only', completed=index + 1, total=len(rows))
            lifecycle = modules['controls'].observe_lifecycle(torch, strict)
            rejections = modules['gate'].observe_rejections(torch, strict, rejected)
            resource = modules['resources'].reference(torch, strict, modules['cases'], modules['gate'], False)
            backward_resource = modules['resources'].reference(torch, strict, modules['cases'], modules['gate'], True)
            common.dump(args.output / 'lifecycle-reference.json', lifecycle)
            common.dump(args.output / 'rejection-reference.json', rejections)
            common.dump(args.output / 'resource-reference.json', resource)
            common.dump(args.output / 'backward-resource-reference.json', backward_resource)
            receipt = strict.finish_oracle(state, args.output)
        report = dict(schema='heptatorch.prelu-f32.reference-only.v1',
            status='PASS_FIXED_REFERENCE_INPUTS_ONLY', input_contract_sha256=args.expected_input_contract_sha256,
            matrix=contract['matrix'], lifecycle_cases=len(lifecycle), rejection_cases=len(rejections),
            reference_custody=receipt, native_executed=False, native_numeric_qualification=False,
            source_sha256=None, native_sha256=None,
            observations={p.name: dict(bytes=p.stat().st_size, sha256=common.sha(p.read_bytes()))
                          for p in args.output.iterdir() if p.name.endswith('-reference.json') or p.name == 'matrix-reference.jsonl'})
        common.dump(args.output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        error = traceback.format_exc()
        cleanup = None
        if 'wheel' in state:
            try:
                cleanup = strict.finish_oracle(state, args.output)
            except BaseException:
                cleanup = traceback.format_exc()
        common.dump(args.output / 'failure.json', dict(status='FAIL_REFERENCE_ONLY', traceback=error,
                    final_custody=cleanup, native_executed=False, native_numeric_qualification=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('output', 'oracle-lock'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-reader-sha256', 'expected-input-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
