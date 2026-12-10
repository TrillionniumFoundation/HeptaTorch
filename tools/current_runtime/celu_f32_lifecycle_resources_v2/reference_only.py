#!/usr/bin/env python3
"""Freeze the separate 86 CELU lifetimes and four OOM recovery references only."""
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
    assert contract['schema'] == 'heptatorch.celu-lifecycle-resources.reference-inputs.v1'
    for name, digest in contract['local_inputs'].items():
        assert sha((HERE / name).read_bytes()) == digest
    assert Path(sys.executable).absolute() == Path(contract['oracle_python'])
    assert args.oracle_lock == Path(contract['oracle_lock'])
    spec = importlib.util.spec_from_file_location('celu_supplement_reference_common', HERE / 'common.py')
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
    local = {name: common.load(HERE / (name + '.py'), 'celu_supplement_reference_' + name,
                              contract['local_inputs'][name + '.py'])
             for name in ('gate', 'controls', 'resources', 'framework_controls')}
    gate, controls, resources, framework = (local[name] for name in ('gate', 'controls', 'resources', 'framework_controls'))
    rows = common.validate_specifications(controls, contract)
    original_sources, inverse = framework.verify(HERE, ROOT)
    for path, raw in original_sources.items():
        assert bind(path, sha(raw)) == raw
    old = contract['original_celu_1612']
    old_directory = ROOT / old['directory']
    old_contract = json.loads(bind(old_directory / 'input-contract.json', old['input_contract_sha256']))
    assert old_contract['matrix']['frozen_original_cases'] == 1612
    for name, digest in old_contract['local_inputs'].items():
        bind(old_directory / name, digest)
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                         'celu_supplement_reference_strict', common.STRICT)
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'celu_supplement_reference_custody', common.CUSTODY)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                    'celu_supplement_reference_source_inventory', common.HELPERS)
    bind(ROOT / 'tests/pytorch_oracle.py', strict.ORACLE)
    bind(ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)
    for path, raw in q.witness.source_inventory([common, strict, custody, q,
                *local.values(), *list(sys.modules.values())]).items():
        assert bind(path, sha(raw)) == raw
    common.dump(args.output / 'source-input-manifest.json', sources)
    common.dump(args.output / 'lifecycle-input.json', rows)
    common.dump(args.output / 'source-inverse.json', inverse)
    state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    completed = 0
    try:
        strict.progress(args.output, 'waiting-existing-oracle-lock', lifecycle_cases=86, resource_cases=4)
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            assert torch.backends.mkldnn.enabled is False
            lifetime = controls.observe_lifecycle(torch, strict)
            assert len(lifetime) == 86 and [row['spec'] for row in lifetime] == rows
            common.dump(args.output / 'lifecycle-reference.json', lifetime)
            completed = len(lifetime)
            pressure = {}
            for label, alpha_word in common.ALPHAS:
                pressure[label] = dict(forward=controls.resource_reference(torch, strict, alpha_word),
                                       backward=resources.backward_resource_reference(torch, strict, alpha_word))
                assert pressure[label]['forward']['alpha_word'] == pressure[label]['backward']['alpha_word'] == alpha_word
                completed += 2
            common.dump(args.output / 'resource-references.json', pressure)
            receipt = strict.finish_oracle(state, args.output)
        assert completed == 90
        assert sum(len(row['rounds']) for row in lifetime) == 92
        assert sum('saved_version_error' in row for row in lifetime) == 10
        assert sum('old_saved_version_error_after_refresh' in row for row in lifetime) == 10
        assert sum('default_saved_free_refusal' in row for row in lifetime) == 10
        for spelling, row in list(sources.items()):
            assert bind(Path(spelling), row['sha256']) == (args.output / row['snapshot']).read_bytes()
        result = dict(schema='heptatorch.celu-lifecycle-resources.reference.v1',
            status='PASS_REFERENCE_ONLY_86_LIFETIMES_AND_FOUR_RESOURCE_RECOVERIES',
            lifecycle_cases=86, successful_lifecycle_backwards=92, resource_reference_cases=4,
            observed_saved_version_refusals=20, observed_saved_free_refusals=10,
            original_celu_1612_unchanged=True, old_1612_reexecuted=False,
            original_celu_input_contract_sha256=old['input_contract_sha256'],
            alpha_words=[row[1] for row in common.ALPHAS], fixture_input_raw_F32_word=0xbf000000,
            exact_raw_F32_words=True, mkldnn_enabled=False, all_inputs_unchanged=True,
            native_executed=False, compiler_executed=False, real_OOM_executed=False,
            native_numerical_qualification=False, reference_custody=receipt,
            reference_contract_sha256=args.expected_contract_sha256,
            checker_sha256=args.expected_checker_sha256,
            source_input_manifest_sha256=sha((args.output / 'source-input-manifest.json').read_bytes()),
            output_sha256={name: sha((args.output / name).read_bytes()) for name in
                ('lifecycle-reference.json', 'resource-references.json', 'lifecycle-input.json', 'source-inverse.json')})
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
    for name in ('oracle-lock', 'output'):
        parser.add_argument('--' + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ('expected-checker-sha256', 'expected-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    main(parser.parse_args())
