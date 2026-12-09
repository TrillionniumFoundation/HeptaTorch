#!/usr/bin/env python3
"""Observe binary64 threshold/value semantics in the locked CPU Torch wheel.

This records actual Torch results, including the independent threshold-only
backward operator.  It performs no HeptaTorch execution or native qualification.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import signal
import struct
import sys
import time

PRODUCT = '63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5'
PARAMETERS = '53728c49bddd456f5db87e58bd6eb8981e3cf6d371f48cfecacdb6dd78b0f8fe'
EXPECTED_CASES = 7776


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, digest, name):
    raw = path.read_bytes()
    assert sha(raw) == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def f64(word):
    return struct.unpack('<d', struct.pack('<Q', word))[0]


def geometry(name, shape, strides, offset=0):
    return dict(name=name, shape=list(shape), strides=list(strides), offset=offset)


def cases(parameters):
    values = parameters.slope_cases()
    words = dict(values)
    grid = [geometry('empty', (0,), (97,)), geometry('scalar', (), ()),
            geometry('vector37', (37,), (1,))]
    for threshold_name, threshold in values:
        for value_name, value in values:
            for layout in grid:
                yield dict(family='parameter-grid', threshold_name=threshold_name,
                           value_name=value_name, threshold=threshold, value=value,
                           layout=layout, pattern='mixed', seed_layout='contiguous')
    layouts = [geometry('length' + str(n), (n,), (1,))
               for n in (1, 7, 8, 15, 16, 17, 31, 32, 33)]
    layouts += [
        geometry('transpose', (2, 17), (1, 2)),
        geometry('gapped', (2, 17), (40, 2), 1),
        geometry('zero-stride', (2, 17), (0, 1)),
        geometry('dense-huge-singleton', (2, 1, 17), (17, 1 << 59, 1)),
        geometry('gapped-huge-singleton', (1, 2, 17), (1 << 59, 32, 1), 1),
        geometry('all-singleton', (1, 1, 1, 1), (123, 0, 1 << 59, 7), 1),
        geometry('rank4-transpose', (2, 1, 2, 9), (9, 1 << 59, 18, 1)),
    ]
    pairs = [
        ('positive-zero', 'negative-zero'), ('negative-zero', 'positive-zero'),
        ('positive-one', 'positive-qnan-payload'),
        ('negative-one', 'positive-snan-payload'),
        ('positive-qnan-payload', 'negative-snan-payload'),
        ('positive-snan-payload', 'positive-one'),
        ('positive-inf', 'negative-inf'), ('negative-inf', 'positive-inf'),
    ]
    for pair_index, (threshold_name, value_name) in enumerate(pairs):
        for layout_index, layout in enumerate(layouts):
            for pattern in parameters.patterns():
                yield dict(family='layout-and-special-values', threshold_name=threshold_name,
                           value_name=value_name, threshold=words[threshold_name], value=words[value_name],
                           layout=layout, pattern=pattern,
                           seed_layout='same' if (layout_index + pair_index) % 2 else 'contiguous')
    empty = geometry('empty-huge-singletons', (1, 0, 1, 17), (1 << 59, 137, 1 << 58, 1), 1)
    for name, word in values:
        yield dict(family='empty-huge-threshold', threshold_name=name, value_name='positive-zero',
                   threshold=word, value=words['positive-zero'], layout=empty,
                   pattern='mixed', seed_layout='same')
        yield dict(family='empty-huge-value', threshold_name='positive-zero', value_name=name,
                   threshold=words['positive-zero'], value=word, layout=empty,
                   pattern='mixed', seed_layout='same')


def dense_strides(shape):
    stride, result = 1, []
    for extent in reversed(shape):
        result.append(stride)
        stride *= max(extent, 1)
    return list(reversed(result))


def tensor(torch, shape, strides, offset, pattern, requires):
    count = math.prod(shape)
    storage = offset + 1 + sum((extent - 1) * stride for extent, stride in zip(shape, strides)) if count else offset + 1
    assert 0 < storage <= 256
    raw = struct.pack('<' + 'I' * storage, *(pattern[i % len(pattern)] for i in range(storage)))
    root = torch.frombuffer(bytearray(raw), dtype=torch.float32)
    result = root.as_strided(shape, strides, offset).detach().requires_grad_(requires)
    assert result.is_leaf and list(result.shape) == shape and list(result.stride()) == strides
    return result, raw


def snapshot(tensor):
    logical = tensor.detach().contiguous().clone()
    return dict(shape=list(tensor.shape), strides=list(tensor.stride()),
                storage_offset=tensor.storage_offset(), version=tensor._version,
                storage_hex=bytes(tensor.untyped_storage()).hex(),
                logical_hex=bytes(logical.untyped_storage()).hex())


def error(error):
    return dict(status='ERROR', error_type=type(error).__name__, message=str(error))


def observe(args):
    started = time.monotonic()
    args.output.mkdir(parents=True, exist_ok=False)
    parameter_path = args.repository / 'tools/current_runtime/parameterized_leaky_relu_f32/probe_slope.py'
    parameters = load(parameter_path, PARAMETERS, 'threshold_reference_parameter_words')
    product_path = args.repository / 'tools/current_runtime/opt_in_integral_prod/qualify.py'
    product = load(product_path, PRODUCT, 'threshold_probe_pinned_torch_identity')
    oracle_dir = args.output / 'oracle'
    oracle_dir.mkdir()
    _, checks = product.observe(args.repository, oracle_dir, args.install_report, [])
    assert len(checks) == 11 and all(value is True for value in checks.values())
    import torch
    assert torch.__version__ == '2.15.0+cpu'
    assert torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == 'AVX2'
    patterns = parameters.patterns()
    seed_pattern = (0x7f800042, 0xff8000ef, 0, 0x80000000, 0x3f800000, 0xbf800000,
                    0x7fc6f56d, 0xffc000ef, 0x7f800000, 0xff800000, 1, 0x80000001)
    declarations = list(cases(parameters))
    assert len(declarations) == EXPECTED_CASES
    rows = []
    for index, case in enumerate(declarations):
        layout = case['layout']
        shape, strides, offset = layout['shape'], layout['strides'], layout['offset']
        px, input_raw = tensor(torch, shape, strides, offset, patterns[case['pattern']], True)
        seed_strides = strides if case['seed_layout'] == 'same' else dense_strides(shape)
        seed_offset = offset if case['seed_layout'] == 'same' else 0
        pg, seed_raw = tensor(torch, shape, seed_strides, seed_offset, seed_pattern, False)
        row = dict(index=index, family=case['family'], threshold_name=case['threshold_name'],
                   value_name=case['value_name'], threshold_binary64=f"{case['threshold']:016x}",
                   value_binary64=f"{case['value']:016x}", layout=layout,
                   pattern=case['pattern'], seed_layout=case['seed_layout'],
                   input=snapshot(px), seed=snapshot(pg))
        try:
            py = torch.nn.functional.threshold(px, f64(case['threshold']), f64(case['value']))
            row['forward'] = dict(status='SUCCESS', tensor=snapshot(py))
            try:
                py.backward(pg)
                row['autograd'] = dict(status='SUCCESS', gradient=snapshot(px.grad))
            except Exception as exc:
                row['autograd'] = error(exc)
        except Exception as exc:
            row['forward'] = error(exc)
        try:
            direct = torch.ops.aten.threshold_backward.default(pg, px, f64(case['threshold']))
            row['threshold_only_backward'] = dict(status='SUCCESS', gradient=snapshot(direct))
            if row.get('autograd', {}).get('status') == 'SUCCESS':
                assert row['autograd']['gradient']['logical_hex'] == row['threshold_only_backward']['gradient']['logical_hex']
        except Exception as exc:
            if isinstance(exc, AssertionError):
                raise
            row['threshold_only_backward'] = error(exc)
        assert bytes(px.untyped_storage()) == input_raw and px._version == 0
        assert bytes(pg.untyped_storage()) == seed_raw and pg._version == 0
        rows.append(row)
        if (index + 1) % 1024 == 0:
            progress = dict(completed=index + 1, declared=EXPECTED_CASES,
                            elapsed_seconds=time.monotonic() - started, native_executed=False)
            (args.output / 'progress.json').write_text(json.dumps(progress, sort_keys=True) + '\n')
            print(json.dumps(progress, sort_keys=True), flush=True)
    assert sha(parameter_path.read_bytes()) == PARAMETERS and sha(product_path.read_bytes()) == PRODUCT
    report = dict(schema='heptatorch.parameterized-threshold-binary64-probe.v1',
                  status='OBSERVED_NOT_NATIVE_QUALIFICATION', cases=len(rows), parameter_words=48,
                  parameter_pairs=48 * 48, rows=rows, oracle_checks=checks,
                  source_sha256=sha(Path(__file__).read_bytes()),
                  parameter_source_sha256=PARAMETERS, oracle_source_sha256=PRODUCT,
                  elapsed_seconds=time.monotonic() - started,
                  native_executed=False, pytorch_executed=True,
                  torch=torch.__version__, torch_git=torch.version.git_version,
                  torch_cpu=torch.backends.cpu.get_cpu_capability(), torch_threads=torch.get_num_threads(),
                  canonical_credit=False, full_pytorch_rewrite_complete=False)
    report_path = args.output / 'report.json'
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    summary = dict(status=report['status'], cases=len(rows),
                   forward_errors=sum(row['forward']['status'] == 'ERROR' for row in rows),
                   autograd_errors=sum(row.get('autograd', {}).get('status') == 'ERROR' for row in rows),
                   threshold_only_backward_errors=sum(row['threshold_only_backward']['status'] == 'ERROR' for row in rows),
                   forward_error_but_backward_success=sum(row['forward']['status'] == 'ERROR' and
                       row['threshold_only_backward']['status'] == 'SUCCESS' for row in rows),
                   elapsed_seconds=report['elapsed_seconds'],
                   report_bytes=report_path.stat().st_size, report_sha256=sha(report_path.read_bytes()))
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'install-report', 'output', 'oracle-lock'):
        parser.add_argument('--' + name, type=lambda value: Path(value).absolute(), required=True)
    arguments = parser.parse_args()
    assert not sys.flags.optimize
    def deadline(signum, frame):
        raise TimeoutError('the threshold Torch observation exceeded its180-second held-lock budget')
    signal.signal(signal.SIGALRM, deadline)
    print(json.dumps(dict(status='WAITING_FOR_ORACLE_LOCK', native_executed=False)), flush=True)
    with arguments.oracle_lock.open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        print(json.dumps(dict(status='OBSERVING_LOCKED_TORCH', native_executed=False)), flush=True)
        signal.alarm(180)
        try:
            observe(arguments)
        except BaseException as exc:
            if arguments.output.is_dir():
                (arguments.output / 'failure.json').write_text(json.dumps(dict(
                    status='FAIL_TORCH_PROBE', error_type=type(exc).__name__, message=str(exc),
                    native_executed=False, numerical_qualification_transferred=False),
                    indent=2, sort_keys=True) + '\n')
            raise
        finally:
            signal.alarm(0)
