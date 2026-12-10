#!/usr/bin/env python3
"""Actual fixed-oracle observations for the additional432 GLU seed cases only."""
import argparse
import fcntl
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('glu_extra_reference_common', HERE / 'common.py')
common = importlib.util.module_from_spec(spec)
exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)


def run(args):
    common.runtime_guard()
    common.need(common.sha(Path(__file__).read_bytes()) == args.expected_reader_sha256,
                'entire additional-reference driver externally pinned')
    frozen = common.input_contract()
    raw = (HERE / 'supplement-contract.json').read_bytes()
    common.need(common.sha(raw) == args.expected_supplement_sha256, 'entire premeasurement supplemental contract')
    supplement = json.loads(raw)
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'
    sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    for relative, digest in frozen['local_inputs'].items():
        bind(HERE / relative, digest)
    bind(HERE / 'input-contract.json', supplement['original_input_contract_sha256'])
    bind(HERE / 'supplement-contract.json', args.expected_supplement_sha256)
    bind(Path(__file__).resolve(), args.expected_reader_sha256)
    strict = common.load(common.ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'glu_extra_reference_strict', common.STRICT)
    custody = common.load(common.ROOT / 'tests/pinned_reference_custody.py', 'glu_extra_reference_custody', common.CUSTODY)
    q = common.load(common.ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'glu_extra_reference_inventory', common.HELPERS)
    cases = common.load(HERE / 'cases.py', 'glu_extra_original_inputs', frozen['local_inputs']['cases.py'])
    gate = common.load(HERE / 'gate.py', 'glu_extra_original_gate', frozen['local_inputs']['gate.py'])
    extra = common.load(HERE / 'extra_gates.py', 'glu_extra_frozen_inputs', supplement['local_inputs']['extra_gates.py'])
    bind(HERE / 'extra_gates.py', supplement['local_inputs']['extra_gates.py'])
    rows = extra.seed_cases(cases)
    common.need(len(rows) == supplement['additional_seed_cases'] == 432
                and cases.digest(rows) == supplement['additional_cases_sha256'], 'all432 additional fixed inputs')
    bind(common.ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(common.ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for path, value in q.witness.source_inventory([common, strict, custody, q, cases, gate, extra, *list(sys.modules.values())]).items():
        common.need(bind(path, common.sha(value)) == value, 'every actual additional-reference repository helper')
    common.dump(args.output / 'source-input-manifest.json', sources)
    state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    try:
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            with (args.output / 'seed-reference.jsonl').open('x') as stream:
                for row in rows:
                    stream.write(json.dumps(gate.observe(torch, strict, row), sort_keys=True, allow_nan=False) + '\n')
            resource = extra.backward_resource_reference(torch, strict)
            common.dump(args.output / 'backward-resource-reference.json', resource)
            receipt = strict.finish_oracle(state, args.output)
        report = dict(schema='heptatorch.glu-f32.additional-reference-only.v1',
            status='PASS_FIXED_ADDITIONAL_REFERENCE_INPUTS_ONLY', supplement_contract_sha256=args.expected_supplement_sha256,
            cases=len(rows), first_backwards=len(rows), backward_resource_reference_cases=1,
            original5914_not_reexecuted_or_modified=True, reference_custody=receipt,
            native_executed=False, native_numeric_qualification=False,
            observations={p.name: dict(bytes=p.stat().st_size, sha256=common.sha(p.read_bytes()))
                          for p in (args.output / 'seed-reference.jsonl', args.output / 'backward-resource-reference.json')})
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
    for name in ('expected-reader-sha256', 'expected-supplement-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
