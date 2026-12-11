#!/usr/bin/env python3
"""Fixed-oracle GELU and math observations; no native execution or qualification."""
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


def word32(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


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


SPECIAL = [0xff800000, 0xff7fffff, 0xc47a0000, 0xc2c80000, 0xc1a00000,
    0xc1102cb3, 0xc07ad444, 0xc0400000, 0xbf800000, 0x80800000,
    0x807fffff, 0x80000001, 0x80000000, 0, 1, 0x007fffff, 0x00800000,
    0x3dcccccd, 0x3ee00000, 0x3f800000, 0x40200000, 0x40400000,
    0x407ad444, 0x41102cb3, 0x7f7fffff, 0x7f800000, 0x7fc00123,
    0xffc00456, 0x7f800001, 0xff800001, 0x7fffffff, 0xffffffff]
SEEDS = [0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7fc00123, 0xffc00456, 0x00800000, 1, 0x80000001]
LAYOUTS = [([], [], 0), ([0], [1], 2), ([1], [17], 2),
    ([2, 3], [3, 1], 1), ([2, 3], [1, 2], 2), ([2, 3], [10, 2], 3),
    ([2, 3], [0, 1], 1), ([2, 1, 3], [3, 3, 1], 2),
    ([2, 1, 3], [1, 100, 2], 1), ([2, 1, 3], [3, 100, 1], 2),
    ([2, 1, 3], [9, 100, 2], 1), ([2, 3, 2, 2], [12, 4, 2, 1], 2),
    ([2, 3, 2, 2], [12, 1, 6, 3], 1), ([2, 3, 2, 2], [1, 2, 6, 12], 3),
    ([2, 3, 2, 2], [0, 1, 0, 3], 2), ([2, 3, 2, 2], [50, 1, 9, 3], 1),
    ([2, 0, 3], [99, 5, 2], 3), ([0, 3, 2, 2], [12, 1, 6, 3], 2),
    ([2, 3, 0, 2], [12, 1, 6, 3], 1)]


def bank():
    words = list(SPECIAL)
    words.extend(word32(n / 64) for n in range(-512, 513))
    for value in [2 ** -25, 2 ** -12, 0.4375, 2.5, 3.91921, 6., 9.0109,
                  0.7517915247, *[i / 16 for i in range(1, 64)],
                  *[i / 16 / math.sqrt(0.5) for i in range(1, 64)]]:
        for sign in (1, -1):
            center = word32(sign * value)
            words.extend(center + delta for delta in (-2, -1, 0, 1, 2))
    return list(dict.fromkeys(words))


def specifications():
    words = bank()
    rows = []
    def case(kind, approximate, shape, strides, offset, x, g, seed_strides=None, seed_offset=0):
        rows.append(dict(kind=kind, approximate=approximate, shape=shape,
            strides=strides, offset=offset, input_words=x, seed_words=g,
            seed_strides=strides if seed_strides is None else seed_strides, seed_offset=seed_offset))
    for approximate in ('none', 'tanh'):
        for index, word in enumerate(words):
            case('scalar-bank', approximate, [], [], 0, [word], [SEEDS[index % len(SEEDS)]])
        for word in SPECIAL:
            for seed in SEEDS:
                case('scalar-special-cross', approximate, [], [], 0, [word], [seed])
        for n in (1, 7, 8, 9, 15, 16, 17, 20, 31, 32, 33):
            for shift in range(5):
                case('vector-tail', approximate, [n], [1], 0,
                     SPECIAL[shift:] + SPECIAL[:shift], SEEDS[shift:] + SEEDS[:shift])
        for tail in (0, 1, 7):
            for shift in (0, 1, 7):
                case('complete-bank-vector', approximate, [len(words) + tail], [1], 0,
                     words[shift:] + words[:shift], SEEDS)
        for shape, strides, offset in LAYOUTS:
            contiguous = []
            total = 1
            for dim in reversed(shape):
                contiguous.insert(0, total)
                total *= max(dim, 1)
            for seed_strides in (contiguous, strides, [0] * len(shape)):
                case('layout', approximate, shape, strides, offset, SPECIAL, SEEDS,
                     seed_strides=seed_strides, seed_offset=1)
    for approximate in ('', 'NONE', 'TANH', 'bogus'):
        for shape, strides, offset in LAYOUTS[:3]:
            case('invalid-approximation', approximate, shape, strides, offset, SPECIAL, SEEDS)
    return rows


def observe(torch, row):
    x = make(torch, row['shape'], row['strides'], row['offset'], row['input_words'], True)
    g = make(torch, row['shape'], row['seed_strides'], row['seed_offset'], row['seed_words'])
    approximate = row['approximate']
    record = dict(specification=row, input=capture(torch, x), seed=capture(torch, g))
    phase = 'forward'
    try:
        y = torch.nn.functional.gelu(x, approximate=approximate)
        record['output'] = capture(torch, y)
        record['grad_fn'] = type(y.grad_fn).__name__
        direct = torch.ops.aten.gelu.default(x.detach(), approximate=approximate)
        assert capture(torch, y)['words'] == capture(torch, direct)['words']
        assert list(y.stride()) == list(direct.stride())
        record['explicit_forward_words_and_layout_equal'] = True
        phase = 'backward'
        grad = torch.autograd.grad(y, x, g, retain_graph=True)[0]
        record['direct_gradient'] = capture(torch, grad)
        direct_grad = torch.ops.aten.gelu_backward.default(g, x.detach(), approximate=approximate)
        assert capture(torch, grad)['words'] == capture(torch, direct_grad)['words']
        assert list(grad.stride()) == list(direct_grad.stride())
        record['explicit_backward_words_and_layout_equal'] = True
        phase = 'leaf_accumulation'
        y.backward(g, retain_graph=True)
        record['leaf_first'] = capture(torch, x.grad)
        y.backward(g)
        record['leaf_second'] = capture(torch, x.grad)
        record['erf_primitive'] = capture(torch, torch.erf(x.detach()))
        record['tanh_primitive'] = capture(torch, torch.tanh(x.detach()))
        record['status'] = 'OBSERVED_SUCCESS'
    except AssertionError:
        raise
    except Exception as error:
        record['status'] = 'OBSERVED_REFERENCE_REFUSAL'
        record['error'] = dict(phase=phase, type=type(error).__name__, message=str(error))
    if approximate in ('none', 'tanh'):
        assert record['status'] == 'OBSERVED_SUCCESS', record
    else:
        assert record['status'] == 'OBSERVED_REFERENCE_REFUSAL' and record['error']['phase'] == 'forward'
    return record


def main(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd() == ROOT
    assert sha(Path(__file__).read_bytes()) == args.expected_source_sha256
    assert sha((QUAL / 'input-contract.json').read_bytes()) == INPUT_SHA
    frozen = json.loads((QUAL / 'input-contract.json').read_bytes())
    common_path = QUAL / 'common.py'
    assert sha(common_path.read_bytes()) == frozen['local_inputs']['common.py']
    spec = importlib.util.spec_from_file_location('gelu_study_common', common_path)
    common = importlib.util.module_from_spec(spec)
    exec(compile(common_path.read_bytes(), str(common_path), 'exec', dont_inherit=True, optimize=0), common.__dict__)
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / 'NO_BYTECODE_CACHE'; sys.pycache_prefix = str(cache)
    bind, sources = common.source_capture(args.output)
    strict = common.load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py', 'gelu_study_strict', common.STRICT)
    custody = common.load(ROOT / 'tests/pinned_reference_custody.py', 'gelu_study_custody', common.CUSTODY)
    q = common.load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py', 'gelu_study_helpers', common.HELPERS)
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
                    strict.progress(args.output, 'actual-gelu-reference-study', completed=index + 1, total=len(rows))
            receipt = strict.finish_oracle(state, args.output)
        common.dump(args.output / 'observations.json', results)
        counts = {}
        for row in results:
            key = row['status'] + ':' + row.get('error', {}).get('phase', 'complete')
            counts[key] = counts.get(key, 0) + 1
        report = dict(schema='heptatorch.gelu-fixed-reference.study.v1', status='PASS_COMPLETE_FIXED_REFERENCE_STUDY_ONLY',
            cases=len(rows), observed_counts=counts, oracle_custody=receipt,
            observations_sha256=sha((args.output / 'observations.json').read_bytes()),
            cases_sha256=sha((args.output / 'cases.json').read_bytes()), source_sha256=args.expected_source_sha256,
            native_executed=False, numerical_native_qualification=False,
            target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457', target_and_oracle_globally_equivalent=False,
            forward_and_backward_words_and_layouts_compared_to_explicit_aten_entrypoints=True,
            primitive_erf_and_tanh_observations_recorded=True, approximate_modes=['none', 'tanh'])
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
