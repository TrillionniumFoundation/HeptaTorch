#!/usr/bin/env python3
"""Freeze complete GELU leaf/repeat/lifetime/resource reference observations only."""
import argparse
import fcntl
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd() == ROOT
    import hashlib
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    assert sha(Path(__file__).read_bytes()) == args.expected_checker_sha256
    raw_contract = (HERE / 'reference-input-contract.json').read_bytes()
    assert sha(raw_contract) == args.expected_contract_sha256
    contract = json.loads(raw_contract)
    for name, digest in contract['local_inputs'].items():
        assert sha((HERE / name).read_bytes()) == digest
    spec = importlib.util.spec_from_file_location('gelu_reference_common', HERE / 'common.py')
    common = importlib.util.module_from_spec(spec)
    exec(compile((HERE / 'common.py').read_bytes(), str(HERE / 'common.py'), 'exec', dont_inherit=True, optimize=0), common.__dict__)
    common.runtime_guard()
    assert contract['shared_sources'] == common.FIXED
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'; sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    for name, digest in contract['local_inputs'].items():
        bind(HERE / name, digest)
    bind(HERE / 'reference-input-contract.json', args.expected_contract_sha256)
    local = {name: common.load(HERE / (name + '.py'), 'gelu_complete_reference_' + name,
                              contract['local_inputs'][name + '.py'])
             for name in ('cases', 'gate', 'controls', 'resources')}
    cases, gate, controls, resources = (local[name] for name in ('cases', 'gate', 'controls', 'resources'))
    study = cases.study()
    frozen = {}
    for name, digest in contract['original_reference'].items():
        frozen[name] = json.loads(bind(args.reference_directory / name, digest))
    original = cases.original_specifications()
    assert frozen['cases.json'] == original
    observations = frozen['observations.json']; assert len(observations) == len(original) == 5442
    assert frozen['report.json']['cases'] == 5442
    rows, rejections = cases.cases(), cases.rejection_cases()
    assert cases.summary(rows) == contract['matrix'] and cases.digest(rows) == contract['cases_sha256']
    assert cases.digest(rejections) == contract['rejections_sha256']
    assert cases.digest(controls.specifications()) == contract['lifecycle_specifications_sha256']
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'gelu_complete_reference_strict', common.STRICT)
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'gelu_complete_reference_custody', common.CUSTODY)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'gelu_complete_reference_source_inventory', common.HELPERS)
    bind(ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for path, raw in q.witness.source_inventory([common, strict, custody, q, study,
                *local.values(), *list(sys.modules.values())]).items():
        assert bind(path, sha(raw)) == raw
    common.dump(args.output / 'source-input-manifest.json', sources)
    common.dump(args.output / 'cases-input.json', rows)
    common.dump(args.output / 'rejections-input.json', rejections)
    state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    completed = 0
    try:
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            assert torch.backends.mkldnn.enabled is False
            with (args.output / 'expected-main.jsonl').open('x') as output:
                for spec in rows:
                    observed = gate.observe(torch, strict, spec, study, observations[spec['original_index']])
                    gate.verify_frozen_reference(observed, spec, observations[spec['original_index']])
                    output.write(json.dumps(observed, sort_keys=True, allow_nan=False) + '\n')
                    completed += 1
                    if completed % 256 == 0:
                        output.flush()
                        strict.progress(args.output, 'complete-gelu-reference', completed=completed, total=5430)
            refusal_rows = gate.observe_rejections(torch, strict, rejections, study, observations)
            common.dump(args.output / 'rejection-reference.json', refusal_rows)
            lifetime = controls.observe_lifecycle(torch, strict)
            common.dump(args.output / 'lifecycle-reference.json', lifetime)
            pressure = {}
            for mode in ('none', 'tanh'):
                pressure[mode] = dict(forward=controls.resource_reference(torch, strict, mode),
                                      backward=resources.backward_resource_reference(torch, strict, mode))
            common.dump(args.output / 'resource-references.json', pressure)
            receipt = strict.finish_oracle(state, args.output)
        assert completed == 5430 and len(refusal_rows) == 34 and len(lifetime) == 86
        assert all(bind(HERE / name, digest) == (HERE / name).read_bytes() for name, digest in contract['local_inputs'].items())
        for name, digest in contract['original_reference'].items():
            bind(args.reference_directory / name, digest)
        result = dict(schema='heptatorch.gelu-complete-reference.v1',
            status='PASS_REFERENCE_ONLY_COMPLETE_FROZEN_WORDS_LEAF_REPEAT_LIFETIME_AND_RESOURCE',
            original_frozen_reference_cases=5442, original_success_cases=5430,
            original_invalid_approximation_cases=12, explicit_non_F32_boundaries=22,
            successful_matrix_first_backwards=5430, successful_matrix_repeat_backwards=5430,
            lifecycle_cases=86, resource_reference_cases=4, mkldnn_enabled=False,
            original_full_5442_reference_unchanged=True, exact_raw_F32_words=True,
            all_inputs_unchanged=True, native_executed=False, compiler_executed=False,
            native_numerical_qualification=False, reference_custody=receipt,
            reference_contract_sha256=args.expected_contract_sha256,
            checker_sha256=args.expected_checker_sha256,
            output_sha256={name: sha((args.output / name).read_bytes()) for name in
                ('expected-main.jsonl', 'rejection-reference.json', 'lifecycle-reference.json', 'resource-references.json')})
        common.dump(args.output / 'report.json', result)
        print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException:
        error = traceback.format_exc(); cleanup = None
        if 'wheel' in state:
            try: cleanup = strict.finish_oracle(state, args.output)
            except BaseException: cleanup = traceback.format_exc()
        common.dump(args.output / 'failure.json', dict(status='FAIL_REFERENCE_ONLY', traceback=error,
                    completed_cases=completed, final_custody=cleanup, native_executed=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('reference-directory', 'oracle-lock', 'output'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-checker-sha256', 'expected-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    main(parser.parse_args())
