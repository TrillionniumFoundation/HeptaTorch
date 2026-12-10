#!/usr/bin/env python3
"""Fixed independent RReLU reference, including complete RNG state and Saved noise."""
import argparse
import base64
from collections import Counter
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
DRAFT = BASE / 'rrelu-native-draft-v1'
QUAL = ROOT / 'tools/current_runtime/nan_to_num_f32_qualification'
INPUT_SHA = '9bfc654371141268f52fa2db788399882b0d35deb5f542cdced4ce1876718d04'
LOCK = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, path, digest):
    raw = path.read_bytes(); assert sha(raw) == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def state(generator):
    raw = bytes(generator.get_state().tolist())
    assert len(raw) == 5056
    return dict(bytes=len(raw), sha256=sha(raw), base64=base64.b64encode(raw).decode())


def clone_state(torch, original):
    result = torch.Generator(device='cpu'); result.set_state(original.get_state())
    return result


def observe(torch, row, helper):
    capture = lambda tensor: helper.capture(torch, tensor)
    x = helper.make(torch, row['shape'], row['strides'], row['offset'], row['input_words'], True)
    g = helper.make(torch, row['shape'], row['seed_strides'], row['seed_offset'], row['seed_words'])
    generator = torch.Generator(device='cpu').manual_seed(row['generator_seed'])
    if row['generator_warmup']:
        torch.empty(row['generator_warmup'], dtype=torch.int32).random_(generator=generator)
    if row['generator_normal_cache'] != 'none':
        dtype = getattr(torch, row['generator_normal_cache'])
        torch.empty(1, dtype=dtype).normal_(generator=generator)
    clone = clone_state(torch, generator)
    lower, upper = (struct.unpack('<d', struct.pack('<Q', row[key]))[0] for key in ('lower_word', 'upper_word'))
    result = dict(specification=row, input=capture(x), seed=capture(g), rng_before=state(generator))
    phase = 'forward'; y = None
    try:
        y = torch.ops.aten.rrelu.default(x, lower, upper, row['training'], generator=generator)
        result['output'] = capture(y)
        result['grad_fn'] = type(y.grad_fn).__name__
        result['rng_after_forward'] = state(generator)
        result['saved_noise'] = (capture(y.grad_fn._saved_noise) if row['training'] else
            dict(used_by_backward=False, metadata=helper.metadata(y.grad_fn._saved_noise)))
        noise = torch.full(row['shape'], 13.25, dtype=torch.float32)
        noise_before = capture(noise)
        direct = torch.ops.aten.rrelu_with_noise.default(x.detach(), noise, lower, upper,
            row['training'], generator=clone)
        assert capture(direct)['words'] == result['output']['words']
        assert list(direct.stride()) == result['output']['metadata']['strides']
        assert state(clone) == result['rng_after_forward']
        result['explicit_noise'] = capture(noise)
        if row['training']:
            assert capture(noise)['words'] == result['saved_noise']['words']
        else:
            assert capture(noise)['words'] == noise_before['words']
        result['explicit_forward_and_rng_identical'] = True
        phase = 'backward'
        grad = torch.autograd.grad(y, x, g, retain_graph=True)[0]
        result['direct_gradient'] = capture(grad)
        explicit_grad = torch.ops.aten.rrelu_with_noise_backward.default(g, x.detach(), noise,
            lower, upper, row['training'], False)
        assert capture(explicit_grad)['words'] == result['direct_gradient']['words']
        assert list(explicit_grad.stride()) == list(grad.stride())
        result['explicit_backward_words_and_layout_identical'] = True
        phase = 'leaf_accumulation'
        y.backward(g, retain_graph=True); result['leaf_first'] = capture(x.grad)
        y.backward(g); result['leaf_second'] = capture(x.grad)
        result['rng_after_all_backwards'] = state(generator)
        assert result['rng_after_all_backwards'] == result['rng_after_forward']
        result['status'] = 'OBSERVED_SUCCESS'
    except AssertionError:
        raise
    except Exception as error:
        result['status'] = 'OBSERVED_REFERENCE_REFUSAL'
        result['error'] = dict(phase=phase, type=type(error).__name__, message=str(error))
        result['rng_after_refusal'] = state(generator)
    if row['kind'] != 'parameter-error-priority':
        assert result['status'] == 'OBSERVED_SUCCESS', result
    return result


def main(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd() == ROOT
    assert sha(Path(__file__).read_bytes()) == args.expected_source_sha256
    contract_raw = (DRAFT / 'reference-input-contract.json').read_bytes()
    assert sha(contract_raw) == args.expected_contract_sha256
    contract = json.loads(contract_raw)
    for name, digest in contract['source_files'].items():
        assert sha((DRAFT / name).read_bytes()) == digest, name
    assert sha((QUAL / 'input-contract.json').read_bytes()) == INPUT_SHA
    frozen = json.loads((QUAL / 'input-contract.json').read_bytes())
    common_path = QUAL / 'common.py'
    common = load('rrelu_reference_common', common_path, frozen['local_inputs']['common.py'])
    helper = load('rrelu_tensor_reference_helpers', DRAFT / 'tensor_reference_helpers.py',
        contract['source_files']['tensor_reference_helpers.py'])
    cases = load('rrelu_reference_cases', DRAFT / 'reference_cases.py', contract['source_files']['reference_cases.py'])
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'; sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py', 'rrelu_reference_strict', common.STRICT)
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'rrelu_reference_custody', common.CUSTODY)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py', 'rrelu_reference_helpers', common.HELPERS)
    for name, digest in contract['source_files'].items(): bind(DRAFT / name, digest)
    for path, digest in ((DRAFT / 'reference-input-contract.json', args.expected_contract_sha256),
        (common_path, frozen['local_inputs']['common.py']), (QUAL / 'input-contract.json', INPUT_SHA),
        (ROOT / 'tests/pytorch_oracle.py', strict.ORACLE), (ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)):
        bind(path, digest)
    for path, raw in q.witness.source_inventory([common, strict, custody, q, *list(sys.modules.values())]).items():
        assert bind(path, sha(raw)) == raw
    common.dump(args.output / 'source-input-manifest.json', sources)
    rows = cases.specifications(); common.dump(args.output / 'cases.json', rows)
    custody_state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    observed = []; counts = Counter()
    try:
        with LOCK.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(custody_state, args.output)
            assert torch.backends.mkldnn.enabled is False
            for index, row in enumerate(rows):
                value = observe(torch, row, helper); observed.append(value)
                counts[value['status'] + ':' + value.get('error', {}).get('phase', 'complete')] += 1
                if (index + 1) % 256 == 0:
                    strict.progress(args.output, 'actual-rrelu-reference-study', completed=index+1, total=len(rows))
            receipt = strict.finish_oracle(custody_state, args.output)
        common.dump(args.output / 'observations.json', observed)
        report = dict(status='PASS_COMPLETE_FROZEN_RRELU_REFERENCE_ONLY', cases=len(rows), counts=dict(counts),
            oracle_custody=receipt, observations_sha256=sha((args.output / 'observations.json').read_bytes()),
            cases_sha256=sha((args.output / 'cases.json').read_bytes()), source_sha256=args.expected_source_sha256,
            input_contract_sha256=args.expected_contract_sha256, native_executed=False,
            complete_5056_byte_rng_states=True, forward_saved_noise_recorded=True,
            first_and_repeat_backward_recorded=True, explicit_aten_forward_backward_and_rng_compared=True,
            all_normal_cache_bytes_preserved=True, mkldnn_enabled=False,
            target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457', target_and_oracle_globally_equivalent=False)
        common.dump(args.output / 'report.json', report); print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        common.dump(args.output / 'partial-observations.json', observed)
        error = traceback.format_exc(); cleanup = None
        if 'wheel' in custody_state:
            try: cleanup = strict.finish_oracle(custody_state, args.output)
            except BaseException: cleanup = traceback.format_exc()
        common.dump(args.output / 'failure.json', dict(status='FAIL_RRELU_REFERENCE_STUDY', traceback=error,
            final_custody=cleanup, native_executed=False)); raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-source-sha256', required=True)
    parser.add_argument('--expected-contract-sha256', required=True)
    main(parser.parse_args())
