"""Frozen finite F64 mean expectations; independent analytic reference, not Torch.

The reference is the arithmetic mean and its coordinate Jacobian 1/count.
Values are reduced in logical order with binary64 additions, then one division.
This is deliberately bounded to rank <= 4 and <= 256 elements. No dim/dtype
overload, higher-order AD, whole PyTorch, source33, or original35 claim is made.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback


def pin(path):
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    physical = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                          s.st_mtime_ns, s.st_ctime_ns)
    assert physical(before) == physical(after)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                physical=list(physical(before)))


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def packed(values):
    return struct.pack('<' + str(len(values)) + 'd', *values)


def unpacked(raw):
    assert len(raw) % 8 == 0
    return list(struct.unpack('<' + str(len(raw) // 8) + 'd', raw))


def equal_values(actual, expected):
    assert len(actual) == len(expected), (len(actual), len(expected))
    for got, want in zip(actual, expected):
        if math.isnan(want):
            assert math.isnan(got), (got, want)
        elif math.isinf(want):
            assert got == want, (got, want)
        else:
            # Tight binary64 comparison; no float32 round trip is tolerated.
            assert math.isclose(got, want, rel_tol=2e-15, abs_tol=0.0), (got, want)


def average(values):
    value = 0.0
    for element in values:
        value += element
    return value / len(values) if values else math.nan


def specifications():
    out = []

    def add(name, shape=(2, 3), values=None, **options):
        values = list(range(1, math.prod(shape) + 1)) if values is None else values
        out.append(dict(name=name, shape=list(shape), values_hex=packed(values).hex(), **options))

    add('mean-matrix-implicit')
    add('mean-explicit-retained-seed', seed=3.0, retain_output=True)
    add('mean-scalar', (), [-3.25], seed=-2.0, retain_output=True)
    add('mean-two-elements', (2,), [2.25, -0.75], seed=-1.0)
    add('mean-three-elements', (3,), [1.0, 2.0, 4.0], seed=1.0)
    add('mean-rank-four', (1, 2, 1, 3), seed=6.0)
    add('mean-maximum-count', (16, 16), [i - 128.25 for i in range(256)], seed=-7.0)
    add('mean-empty-vector', (0,), [], seed=3.0, retain_output=True)
    add('mean-empty-rank-three', (2, 0, 3), [], seed=-2.0)
    add('mean-no-grad-matrix', requires=False)
    add('mean-no-grad-scalar', (), [-0.125], requires=False)
    add('mean-no-grad-empty', (0, 3), [], requires=False)
    add('mean-nan', (3,), [1.0, math.nan, -2.0])
    add('mean-positive-infinity', (2,), [1.0, math.inf])
    add('mean-negative-infinity', (2,), [-math.inf, 3.0])
    add('mean-mixed-infinities', (2,), [math.inf, -math.inf])
    add('mean-negative-zeros', (3,), [-0.0, -0.0, -0.0])
    add('mean-subnormal-singleton', (1,), [float.fromhex('0x0.0000000000001p-1022')])
    add('mean-f64-fractional-precision', (3,), [1099511627776.25, 0.5, -1099511627776.0])
    add('mean-clone-parent', clones=1, seed=3.0, retain_parent=True)
    add('mean-clone-chain', clones=3, seed=-6.0)
    add('mean-transposed-parent', transform='transpose', seed=3.0)
    add('mean-strided-subset', transform='subset', seed=3.0)
    add('mean-overlapping-view', transform='overlap', seed=2.0)
    add('mean-repeated-retained', seed=3.0, retain_output=True, repetitions=2)
    add('mean-existing-input-gradient', seed=3.0, prebind_leaf=2.0)
    add('mean-existing-output-gradient', seed=3.0, retain_output=True, prebind_output=5.0)
    add('mean-zero-grad-between-retained', seed=3.0, retain_output=True, reset=True, repetitions=2)
    add('mean-released-clone-parent', clones=1, seed=3.0, release_parent=True)
    add('mean-released-leaf', seed=3.0, release_leaf=True, retain_output=True)
    add('mean-nested-scalar', seed=3.0, nested=True)
    add('mean-wrong-seed-shape', refusal='shape')
    add('mean-wrong-seed-dtype', refusal='dtype')
    add('mean-released-public-output', refusal='released')
    add('mean-bound-257', (257,), refusal='bound')
    # Existing sum controls use the identical public wrapper and analytic basis.
    add('sum-control-matrix', operation='sum', seed=3.0, retain_output=True)
    add('sum-control-clone', operation='sum', clones=1, seed=2.0)
    add('sum-control-transpose', operation='sum', transform='transpose', seed=-1.0)
    add('sum-control-empty', (0,), [], operation='sum', seed=3.0, retain_output=True)
    add('sum-control-repeat', operation='sum', seed=3.0, repetitions=2, retain_output=True)
    add('sum-control-prebound-output', operation='sum', seed=3.0, retain_output=True, prebind_output=5.0)
    return out


def verify_transport(directory, expected_binary):
    terminal = json.loads((directory / 'transport.json').read_bytes())
    assert terminal['clean_eof'] and terminal['process_stopped']
    assert terminal['exit_code'] == 0 and not terminal['cleanup_errors'], terminal
    content_pin = {key: expected_binary[key] for key in ('bytes', 'sha256')}
    assert terminal['binary_before'] == terminal['binary_after'] == content_pin
    frames = [json.loads(line) for line in (directory / 'frames.jsonl').read_text().splitlines()]
    assert len(frames) == terminal['completed_frames']
    for kind in ('request', 'response'):
        raw = (directory / (kind + 's.frames.bin')).read_bytes()
        offset = 0
        for frame in frames:
            size = frame[kind]['bytes']
            piece = raw[offset:offset + size]
            assert len(piece) == size
            assert hashlib.sha256(piece).hexdigest() == frame[kind]['sha256']
            assert struct.unpack_from('<Q', piece, 8)[0] + 16 == len(piece)
            offset += size
        assert offset == len(raw)
    return len(frames)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path)
    parser.add_argument('--sha256')
    parser.add_argument('--bindings', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    matrix = specifications()
    if args.freeze:
        with args.output.open('xb') as stream:
            stream.write(encoded(dict(schema='heptatorch.f64.mean.analytic.matrix.v1',
                reference='Independent arithmetic mean and coordinate Jacobian; IEEE binary64 logical-order accumulation',
                torch_executed=False, cases=matrix)))
        return 0
    assert args.binary and args.sha256 and args.bindings
    binary, bindings = args.binary.resolve(), args.bindings.resolve()
    native = pin(binary)
    assert native['sha256'] == args.sha256
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / 'heptatorch/__init__.py'
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((bindings / 'heptatorch').glob('*.py'))}
    sources[str(Path(__file__).resolve())] = pin(Path(__file__).resolve())
    (args.output / 'matrix.json').write_bytes(encoded(matrix))
    captured = args.output / 'executed-sources'
    captured.mkdir()
    for index, name in enumerate(sources):
        (captured / f'{index:02d}-{Path(name).name}').write_bytes(Path(name).read_bytes())
    rows = []

    def run_case(session, spec, observation):
        shape = tuple(spec['shape'])
        values = unpacked(bytes.fromhex(spec['values_hex']))
        needs_grad = spec.get('requires', True)
        leaf = session.from_bytes(packed(values), shape, dtype=ht.float64, requires_grad=needs_grad)
        parent = leaf
        for _ in range(spec.get('clones', 0)):
            parent = parent.clone()
        indices = list(range(len(values)))
        transform = spec.get('transform')
        if transform == 'transpose':
            parent = parent.transpose(0, 1)
            indices = [0, 3, 1, 4, 2, 5]
        elif transform == 'subset':
            parent = parent.as_strided((2,), (2,), 1)
            indices = [1, 3]
        elif transform == 'overlap':
            parent = parent.as_strided((2, 2), (1, 1), 0)
            indices = [0, 1, 1, 2]
        if spec.get('retain_parent'):
            parent.retain_grad()
        before, before_data = parent.metadata(), parent.to_bytes()
        observation['parent_before'] = dict(shape=list(before.shape), requires_grad=before.requires_grad,
            is_leaf=before.is_leaf, data_hex=before_data.hex())
        operation = spec.get('operation', 'mean')
        try:
            result = getattr(parent, operation)()
        except ht.NativeError as error:
            observation['forward_error_status'] = error.status
            observation['refusal_preserved_input'] = parent.metadata() == before and parent.to_bytes() == before_data
            assert observation['refusal_preserved_input'] and session.audit()
            if spec.get('refusal') == 'bound':
                assert error.status == 7
                return
            raise
        assert spec.get('refusal') != 'bound', 'mean accepted count 257 outside the frozen bound'
        logical = [values[index] for index in indices]
        wanted = average(logical) if operation == 'mean' else sum(logical, 0.0)
        meta = result.metadata()
        assert meta.shape == () and meta.dtype is ht.float64
        assert meta.requires_grad == needs_grad and meta.is_leaf == (not needs_grad)
        equal_values(unpacked(result.to_bytes()), [wanted])
        assert parent.metadata() == before and parent.to_bytes() == before_data
        observation['result_before_backward_hex'] = result.to_bytes().hex()
        if not needs_grad:
            assert leaf.grad is None
            return
        if spec.get('nested'):
            result = result.mean()
            equal_values(unpacked(result.to_bytes()), [wanted])
        seed_value = spec.get('seed', 1.0)
        seed = (session.from_bytes(packed([seed_value]), (), dtype=ht.float64)
                if 'seed' in spec else None)
        if spec.get('retain_output'):
            result.retain_grad()
            assert result.retains_grad
        if 'prebind_leaf' in spec:
            leaf.grad = session.from_bytes(packed([spec['prebind_leaf']] * len(values)), shape, dtype=ht.float64)
        if 'prebind_output' in spec:
            result.grad = session.from_bytes(packed([spec['prebind_output']]), (), dtype=ht.float64)
        if spec.get('release_parent'):
            assert parent is not leaf
            parent.release()
        if spec.get('release_leaf'):
            leaf.release()
        refusal = spec.get('refusal')
        if refusal in ('shape', 'dtype'):
            before_result, before_result_data = result.metadata(), result.to_bytes()
            bad_seed = (session.from_bytes(packed([1.0, 2.0]), (2,), dtype=ht.float64)
                        if refusal == 'shape' else session.tensor(1.0, dtype=ht.float32))
            try:
                result.backward(bad_seed)
            except ht.NativeError as error:
                assert error.status == 2, error.status
                observation['backward_refusal_status'] = error.status
            else:
                raise AssertionError('invalid mean seed was accepted')
            assert leaf.grad is None and result.grad is None
            assert result.metadata() == before_result and result.to_bytes() == before_result_data
            assert parent.metadata() == before and parent.to_bytes() == before_data
            result.backward()
            equal_values(unpacked(leaf.grad.to_bytes()), [1.0 / len(logical)] * len(values))
            return
        if refusal == 'released':
            token = result._handle
            result.release()
            try:
                session.native.command(57, token, 0, 0)
            except ht.NativeError as error:
                assert error.status == 1, error.status
                observation['released_refusal_status'] = error.status
            else:
                raise AssertionError('released public output accepted')
            assert leaf.grad is None
            return
        repetitions = spec.get('repetitions', 1)
        contribution = seed_value / len(logical) if operation == 'mean' and logical else seed_value
        expected_input = [spec.get('prebind_leaf', 0.0)] * len(values)
        expected_output = spec.get('prebind_output', 0.0)
        for iteration in range(repetitions):
            result.backward(seed, retain_graph=iteration + 1 < repetitions)
            for index in indices:
                expected_input[index] += contribution
            expected_output += seed_value
            if not spec.get('release_leaf'):
                gradient = leaf.grad
                assert gradient is not None and gradient.dtype is ht.float64 and gradient.shape == shape
                equal_values(unpacked(gradient.to_bytes()), expected_input)
                observation['leaf_gradient_hex'] = gradient.to_bytes().hex()
            if spec.get('retain_output'):
                gradient = result.grad
                assert gradient is not None and gradient.shape == () and gradient.dtype is ht.float64
                equal_values(unpacked(gradient.to_bytes()), [expected_output])
                observation['retained_output_gradient_hex'] = gradient.to_bytes().hex()
            if spec.get('retain_parent'):
                equal_values(unpacked(parent.grad.to_bytes()), [contribution * (iteration + 1)] * len(logical))
            if spec.get('reset') and iteration + 1 < repetitions:
                leaf.zero_grad()
                result.zero_grad()
                assert leaf.grad is None and result.grad is None
                expected_input = [0.0] * len(values)
                expected_output = 0.0
        equal_values(unpacked(result.to_bytes()), [wanted])

    for spec in matrix:
        directory = args.output / spec['name']
        row = dict(name=spec['name'], status='FAIL', observation={})
        try:
            with ht.TensorSession(binary, expected_sha256=args.sha256,
                                  trace_directory=directory) as session:
                try:
                    run_case(session, spec, row['observation'])
                    assert session.audit()
                    row['status'] = 'PASS'
                except BaseException:
                    row['error'] = traceback.format_exc()
                    # Preserve failed assertions while allowing a normal native EOF.
                    try:
                        row['audit_after_failure'] = session.audit()
                    except BaseException:
                        row['audit_after_failure_error'] = traceback.format_exc()
        except BaseException:
            row['error'] = traceback.format_exc()
        try:
            row['frames'] = verify_transport(directory, native)
            row['transport_complete'] = True
        except BaseException:
            row['transport_error'] = traceback.format_exc()
            row['status'] = 'FAIL'
            row['transport_complete'] = False
        rows.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    report = dict(schema='heptatorch.f64.mean.analytic.actual.v1',
        status='PASS' if all(row['status'] == 'PASS' for row in rows) else 'FAIL',
        passed=sum(row['status'] == 'PASS' for row in rows), total=len(rows), cases=rows,
        native=native, sources_before=sources, sources_after={name: pin(Path(name)) for name in sources},
        reference='Independent analytic mean and Jacobian; not an actual Torch observation',
        torch_executed=False, numeric_interoperability_qualified=False, source33_qualified=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    assert report['sources_before'] == report['sources_after'] and pin(binary) == native
    (args.output / 'report.json').write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in ('status', 'passed', 'total')}, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
