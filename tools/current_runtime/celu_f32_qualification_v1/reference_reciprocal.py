#!/usr/bin/env python3
"""Fixed-oracle CELU semantic study. No native implementation or qualification."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
QUAL = ROOT / 'tools/current_runtime/nan_to_num_f32_qualification'
INPUT_SHA = '9bfc654371141268f52fa2db788399882b0d35deb5f542cdced4ce1876718d04'
LOCK = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def word64(value):
    return struct.unpack('<Q', struct.pack('<d', value))[0]


def value64(word):
    return struct.unpack('<d', struct.pack('<Q', word))[0]


def f32(value):
    try:
        return struct.unpack('<f', struct.pack('<f', value))[0]
    except OverflowError:
        return math.copysign(math.inf, value)


def reciprocal(value):
    if value == 0:
        return math.copysign(math.inf, value)
    return 1.0 / value


def metadata(tensor):
    return dict(shape=list(tensor.shape), strides=list(tensor.stride()),
                offset=tensor.storage_offset(), version=tensor._version,
                dtype=str(tensor.dtype), requires_grad=tensor.requires_grad,
                leaf=tensor.is_leaf)


def capture(torch, tensor):
    return dict(metadata=metadata(tensor), words=[v & 0xffffffff for v in
        tensor.detach().contiguous().reshape(-1).view(torch.int32).tolist()])


def make(torch, shape, strides, offset, pattern, requires=False):
    n = math.prod(shape)
    extent = offset + 1 + (sum((d - 1) * s for d, s in zip(shape, strides)) if n else 0)
    words = [pattern[i % len(pattern)] for i in range(max(1, extent))]
    signed = [x if x < 0x80000000 else x - 0x100000000 for x in words]
    backing = torch.tensor(signed, dtype=torch.int32).view(torch.float32)
    return torch.as_strided(backing, tuple(shape), tuple(strides), offset).detach().requires_grad_(requires)


ALPHAS = [0, 0x8000000000000000, 1, 0x8000000000000001,
          0x0010000000000000, 0x8010000000000000,
          0x3690000000000000, 0xb690000000000000,
          0x380fffffe0000000, 0xb80fffffe0000000,
          0x7fefffffffffffff, 0xffefffffffffffff,
          0x7ff0000000000000, 0xfff0000000000000,
          0x7ff8000000000123, 0xfff8000000000456,
          *[word64(v) for v in (1., -1., 0.5, -0.5, 0.1, -0.1, 1./3, -1./3,
             1.0000000596046448, -1.0000000596046448, 1e-20, -1e-20,
             1e20, -1e20, 3.4028234663852886e38, -3.4028234663852886e38)]]
X_WORDS = [0xff800000, 0xff7fffff, 0xc47a0000, 0xc2c80000, 0xc1a00000,
           0xc0400000, 0xbf800000, 0x80800000, 0x80000001, 0x80000000,
           0, 1, 0x00800000, 0x3dcccccd, 0x3f800000, 0x40400000,
           0x7f7fffff, 0x7f800000, 0x7fc00123, 0xffc00456]
G_WORDS = [0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000,
           0x7fc00123, 0x00800000, 1, 0x80000001]
LAYOUTS = [([], [], 0), ([0], [1], 2), ([1], [17], 2),
    ([2, 3], [3, 1], 1), ([2, 3], [1, 2], 2), ([2, 3], [10, 2], 3),
    ([2, 3], [0, 1], 1), ([2, 1, 3], [3, 3, 1], 2),
    ([2, 1, 3], [1, 100, 2], 1), ([2, 1, 3], [3, 100, 1], 2),
    ([2, 1, 3], [9, 100, 2], 1), ([2, 3, 2, 2], [12, 4, 2, 1], 2),
    ([2, 3, 2, 2], [12, 1, 6, 3], 1), ([2, 3, 2, 2], [1, 2, 6, 12], 3),
    ([2, 3, 2, 2], [0, 1, 0, 3], 2), ([2, 3, 2, 2], [50, 1, 9, 3], 1),
    ([2, 0, 3], [99, 5, 2], 3), ([0, 3, 2, 2], [12, 1, 6, 3], 2),
    ([2, 3, 0, 2], [12, 1, 6, 3], 1)]


def specifications():
    maximum = struct.unpack('<f', struct.pack('<I', 0x7f7fffff))[0]
    low = math.ldexp(1.0, -128)
    threshold = 1.0 / maximum
    midpoint = low + math.ldexp(1.0, -150)
    next_f32 = low + math.ldexp(1.0, -149)
    positive = [('threshold-prev', math.nextafter(threshold, 0.0)),
        ('threshold', threshold), ('threshold-next', math.nextafter(threshold, math.inf)),
        ('2pow-128-prev', math.nextafter(low, 0.0)), ('2pow-128', low),
        ('2pow-128-next', math.nextafter(low, math.inf)),
        ('low-threshold-midpoint', (low + threshold) / 2),
        ('threshold-f32-round-midpoint', (threshold + midpoint) / 2),
        ('f32-round-midpoint-prev', math.nextafter(midpoint, 0.0)),
        ('f32-round-midpoint', midpoint),
        ('f32-round-midpoint-next', math.nextafter(midpoint, math.inf)),
        ('next-f32-prev', math.nextafter(next_f32, 0.0)),
        ('next-f32', next_f32), ('next-f32-next', math.nextafter(next_f32, math.inf))]
    rows = []
    for label, magnitude in positive:
        for sign in (1, -1):
            for shape, strides, offset in (([], [], 0), ([0], [7], 2),
                    ([2, 0, 3], [99, 5, 2], 3), ([0, 3, 2, 2], [12, 1, 6, 3], 2)):
                rows.append(dict(kind='reciprocal-rounding-boundary', label=label,
                    alpha_word=word64(sign * magnitude), shape=shape, strides=strides,
                    offset=offset, seed_strides=strides, seed_offset=1,
                    input_words=X_WORDS, seed_words=G_WORDS))
    return rows


def observe(torch, row):
    x = make(torch, row['shape'], row['strides'], row['offset'], row['input_words'], True)
    g = make(torch, row['shape'], row['seed_strides'], row['seed_offset'], row['seed_words'])
    alpha = value64(row['alpha_word'])
    record = dict(specification=row, input=capture(torch, x), seed=capture(torch, g),
                  forward_reciprocal_raw64=word64(reciprocal(alpha)),
                  backward_reciprocal_raw64=word64(reciprocal(f32(alpha))))
    phase = 'forward'
    try:
        y = torch.nn.functional.celu(x, alpha=alpha)
        record['output'] = capture(torch, y)
        record['grad_fn'] = type(y.grad_fn).__name__
        expected_y = torch.ops.aten.elu.default(x.detach(), alpha, 1., reciprocal(alpha))
        assert capture(torch, y)['words'] == capture(torch, expected_y)['words']
        assert list(y.stride()) == list(expected_y.stride())
        record['explicit_forward_elu_words_and_layout_equal'] = True
        phase = 'backward'
        grad = torch.autograd.grad(y, x, g, retain_graph=True)[0]
        record['direct_gradient'] = capture(torch, grad)
        expected_grad = torch.ops.aten.elu_backward.default(g, alpha, 1., reciprocal(f32(alpha)), False, x.detach())
        assert capture(torch, grad)['words'] == capture(torch, expected_grad)['words']
        assert list(grad.stride()) == list(expected_grad.stride())
        record['explicit_backward_elu_words_and_layout_equal'] = True
        phase = 'leaf_accumulation'
        y.backward(g, retain_graph=True)
        record['leaf_first'] = capture(torch, x.grad)
        y.backward(g)
        record['leaf_second'] = capture(torch, x.grad)
        record['status'] = 'OBSERVED_SUCCESS'
    except AssertionError:
        raise
    except Exception as error:
        record['status'] = 'OBSERVED_REFERENCE_REFUSAL'
        record['error'] = dict(phase=phase, type=type(error).__name__, message=str(error))
        if phase == 'backward':
            try:
                torch.ops.aten.elu_backward.default(g, alpha, 1., reciprocal(f32(alpha)), False, x.detach())
            except Exception as explicit_error:
                record['explicit_backward_refusal'] = dict(type=type(explicit_error).__name__, message=str(explicit_error))
                assert type(explicit_error) is type(error) and str(explicit_error) == str(error)
            else:
                raise AssertionError('autograd refusal differs from explicit target ELU backward')
    if alpha == 0:
        assert record['status'] == 'OBSERVED_REFERENCE_REFUSAL' and record['error']['phase'] == 'forward'
    record['input_after'] = capture(torch, x)
    record['seed_after'] = capture(torch, g)
    record['output_after'] = capture(torch, y) if 'y' in locals() else None
    record['leaf_gradient_after'] = capture(torch, x.grad) if x.grad is not None else None
    return record


def main(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd() == ROOT
    assert sha(Path(__file__).read_bytes()) == args.expected_source_sha256
    assert sha((QUAL / 'input-contract.json').read_bytes()) == INPUT_SHA
    frozen = json.loads((QUAL / 'input-contract.json').read_bytes())
    common_path = QUAL / 'common.py'
    assert sha(common_path.read_bytes()) == frozen['local_inputs']['common.py']
    spec = importlib.util.spec_from_file_location('celu_study_common', common_path)
    common = importlib.util.module_from_spec(spec)
    exec(compile(common_path.read_bytes(), str(common_path), 'exec', dont_inherit=True, optimize=0), common.__dict__)
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'; sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py', 'celu_study_strict', common.STRICT)
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'celu_study_custody', common.CUSTODY)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py', 'celu_study_helpers', common.HELPERS)
    for path, digest in ((Path(__file__), args.expected_source_sha256), (common_path, frozen['local_inputs']['common.py']),
        (QUAL / 'input-contract.json', INPUT_SHA), (ROOT / 'tests/pytorch_oracle.py', strict.ORACLE),
        (ROOT / 'compatibility/pytorch-oracle-lock.json', strict.LOCK)):
        bind(path, digest)
    for path, raw in q.witness.source_inventory([common, strict, custody, q, *list(sys.modules.values())]).items():
        assert bind(path, sha(raw)) == raw
    common.dump(args.output / 'source-input-manifest.json', sources)
    rows = specifications(); common.dump(args.output / 'cases.json', rows)
    state = dict(strict=strict, custody=custody, sources=sources, cache=cache)
    results = []
    try:
        with LOCK.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            for index, row in enumerate(rows):
                results.append(observe(torch, row))
                if (index + 1) % 256 == 0:
                    strict.progress(args.output, 'actual-celu-reference-study', completed=index + 1, total=len(rows))
            receipt = strict.finish_oracle(state, args.output)
        common.dump(args.output / 'observations.json', results)
        counts = {}
        for row in results:
            key = row['status'] + ':' + row.get('error', {}).get('phase', 'complete')
            counts[key] = counts.get(key, 0) + 1
        report = dict(schema='heptatorch.celu-fixed-reference.study.v1', status='PASS_COMPLETE_FIXED_REFERENCE_STUDY_ONLY',
            cases=len(rows), observed_counts=counts, oracle_custody=receipt,
            observations_sha256=sha((args.output / 'observations.json').read_bytes()),
            cases_sha256=sha((args.output / 'cases.json').read_bytes()), source_sha256=args.expected_source_sha256,
            native_executed=False, numerical_native_qualification=False,
            target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457', target_and_oracle_globally_equivalent=False,
            forward_uses_double_reciprocal=True, backward_uses_reciprocal_of_F32_alpha=True,
            all_successful_forward_and_backward_words_and_layouts_compared_to_explicit_target_elu_decomposition=True)
        common.dump(args.output / 'report.json', report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        common.dump(args.output / 'partial-observations.json', results)
        error = traceback.format_exc(); cleanup = None
        if 'wheel' in state:
            try: cleanup = strict.finish_oracle(state, args.output)
            except BaseException: cleanup = traceback.format_exc()
        common.dump(args.output / 'failure.json', dict(status='FAIL_FIXED_REFERENCE_STUDY', traceback=error,
            final_custody=cleanup, native_executed=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-source-sha256', required=True)
    main(parser.parse_args())
