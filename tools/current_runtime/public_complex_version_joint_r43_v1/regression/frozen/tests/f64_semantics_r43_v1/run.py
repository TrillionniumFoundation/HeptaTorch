"""Native low-rank F64 gradient-mode regressions with an exact dyadic oracle.

Recovered from the prior session's source text after its temporary workspace
was lost. Includes actual x*x separately from the square unary operation.
All tensor operations and backward execute in HIA. Fraction is used only for
the fixed dyadic expected values and first derivatives.
"""
import argparse
from dataclasses import asdict
from fractions import Fraction
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import traceback


def require(test, message):
    if not test:
        raise AssertionError(message)


def pin(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def pack(values):
    return b''.join(struct.pack('<d', float(value)) for value in values)


def snapshot(tensor):
    meta = asdict(tensor.metadata())
    meta['dtype'] = str(meta['dtype'])
    return {'metadata': meta, 'data': tensor.to_bytes().hex()}


def expected(operation, xs, ys):
    xs = list(map(Fraction, xs))
    ys = list(map(Fraction, ys))
    if operation == 'add_self': return [2*x for x in xs], [Fraction(2)]*len(xs), None
    if operation == 'add': return [x+y for x, y in zip(xs, ys)], [Fraction(1)]*len(xs), [Fraction(1)]*len(xs)
    if operation == 'scalar_add': return [x+Fraction(2) for x in xs], [Fraction(1)]*len(xs), None
    if operation == 'sub': return [x-y for x, y in zip(xs, ys)], [Fraction(1)]*len(xs), [Fraction(-1)]*len(xs)
    if operation == 'mul': return [x*y for x, y in zip(xs, ys)], ys, xs
    if operation == 'div': return [x/y for x, y in zip(xs, ys)], [1/y for y in ys], [-x/(y*y) for x, y in zip(xs, ys)]
    if operation == 'neg': return [-x for x in xs], [Fraction(-1)]*len(xs), None
    if operation in ('square', 'mul_self'): return [x*x for x in xs], [2*x for x in xs], None
    if operation == 'abs': return [abs(x) for x in xs], [Fraction(-1 if x < 0 else 1 if x > 0 else 0) for x in xs], None
    raise AssertionError(operation)


def apply(operation, x, y):
    if operation == 'add_self': return x+x
    if operation == 'add': return x+y
    if operation == 'scalar_add': return x+2.
    if operation == 'sub': return x-y
    if operation == 'mul': return x*y
    if operation == 'div': return x/y
    if operation == 'neg': return -x
    if operation == 'square': return x.square()
    if operation == 'mul_self': return x*x
    if operation == 'abs': return x.abs()
    raise AssertionError(operation)


def observe(ht, session, case):
    rank = case['rank']
    enabled = case['enabled']
    operation = case['operation']
    shape = () if rank == 0 else (1,)*(rank-1)+(6,)
    xs = [-2.] if rank == 0 else [-2., 4., -1., 2., -4., 8.]
    ys = [2.] if rank == 0 else [2., 4., 2., 4., 2., 4.]
    x = session.from_bytes(pack(xs), shape, dtype=ht.float64, requires_grad=True)
    y = session.from_bytes(pack(ys), shape, dtype=ht.float64, requires_grad=True)
    before_x = snapshot(x)
    before_y = snapshot(y)
    values, dx, dy = expected(operation, xs, ys)
    with ht.set_grad_enabled(enabled):
        result = apply(operation, x, y)
        require(ht.is_grad_enabled() is enabled, 'mode remains selected inside context')
    require(ht.is_grad_enabled(), 'outer mode restored')
    meta = result.metadata()
    require(result.to_bytes() == pack(values), 'exact output value bytes')
    require(result.requires_grad is enabled, 'output gradient flag matches mode')
    require(result.is_leaf is (not enabled), 'output leaf flag matches mode')
    require(result.shape == shape, 'output shape')
    require(result.grad is None, 'fresh result gradient is absent')
    require(meta.storage_id not in (x.metadata().storage_id, y.metadata().storage_id), 'independent output storage')
    require(meta.version_id not in (x.metadata().version_id, y.metadata().version_id), 'independent output version')
    require(snapshot(x) == before_x and snapshot(y) == before_y, 'forward preserves all input state')
    result_before = snapshot(result)
    if enabled:
        seed = session.ones(shape, dtype=ht.float64)
        result.backward(seed)
        gx = x.grad
        require(gx is not None and gx.to_bytes() == pack(dx), 'exact x gradient')
        gy = y.grad
        require((gy is None) if dy is None else (gy is not None and gy.to_bytes() == pack(dy)), 'exact y gradient or None')
    else:
        require(x.grad is None and y.grad is None, 'disabled graph creates no input gradients')
        with ht.no_grad():
            x.fill_(9.)
            y.fill_(11.)
        require(snapshot(result) == result_before, 'untracked output survives input mutation')
        x.release()
        y.release()
        require(snapshot(result) == result_before, 'untracked output survives input release')
        probe = session.tensor([2., 3.], dtype=ht.float64, requires_grad=True)
        positive = probe+probe
        require(positive.requires_grad and not positive.is_leaf, 'gradient mode restored for the next operation')
        positive.backward(session.ones((2,), dtype=ht.float64))
        require(probe.grad.to_bytes() == pack([2., 2.]), 'restored-mode backward')
    return {'output': result_before, 'input_x': before_x, 'input_y': before_y,
            'expected_values': [str(value) for value in values], 'enabled': enabled}


def run_case(ht, args, case):
    directory = args.output/'cases'/case['id']
    directory.mkdir(parents=True)
    row = {'case': case, 'status': 'FAIL'}
    session = ht.TensorSession(args.binary, expected_sha256=args.sha256, trace_directory=directory/'trace')
    owned = []
    original_wrap = session._wrap
    def wrap(response, *, rankn=False):
        prior = session._tensors.get(response.value)
        tensor = original_wrap(response, rankn=rankn)
        if prior is None: owned.append(tensor)
        return tensor
    session._wrap = wrap
    try:
        row['observation'] = observe(ht, session, case)
        row['status'] = 'PASS'
    except Exception as error:
        row['error'] = {'type': type(error).__name__, 'message': str(error), 'traceback': traceback.format_exc()}
    finally:
        try:
            require(session.audit(), 'native audit before release')
            for tensor in reversed(owned):
                if not tensor._released: tensor.release()
            require(session.audit(), 'native audit after release')
            for handle in sorted({tensor._handle for tensor in owned}):
                try: session.native.command(96, handle, 4)
                except ht.NativeError as error: require(error.status == 1, 'released token is stale')
                else: raise AssertionError('public tensor handle remains after release')
            row['lifetime'] = {'status': 'PASS', 'wrappers': len(owned), 'all_handles_revoked': True}
        except Exception as error:
            row['status'] = 'FAIL'
            row['lifetime'] = {'status': 'FAIL', 'error': str(error)}
        ht.set_grad_enabled(True)
        session._wrap = original_wrap
        session.close()
    transport = json.loads((directory/'trace/transport.json').read_text())
    require(transport['clean_eof'] and transport['exit_code'] == 0 and not transport['cleanup_errors'], 'clean native termination')
    require(transport['attempted_frames'] == transport['completed_frames'], 'complete native frames')
    require(transport['binary_before'] == transport['binary_after'], 'unchanged native image')
    row['frames'] = transport['completed_frames']
    (directory/'result.json').write_text(json.dumps(row, indent=2, sort_keys=True)+'\n')
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--binary', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--ops', default='add_self,add,scalar_add,sub,mul,div,neg,square,abs,mul_self')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = {str(path): pin(path) for path in sorted((args.client/'heptatorch').glob('*.py'))}
    inputs[__file__] = pin(Path(__file__))
    binary_before = pin(Path(args.binary))
    require(binary_before['sha256'] == args.sha256, 'selected executable identity')
    sys.path.insert(0, str(args.client))
    ht = importlib.import_module('heptatorch')
    cases = [{'id': f'{op}_r{rank}_{"enabled" if enabled else "disabled"}',
              'operation': op, 'rank': rank, 'enabled': enabled}
             for op in args.ops.split(',') for rank in range(5) for enabled in (False, True)]
    rows = [run_case(ht, args, case) for case in cases]
    require(inputs == {path: pin(Path(path)) for path in inputs}, 'all executed inputs unchanged')
    require(pin(Path(args.binary)) == binary_before, 'native image unchanged')
    passed = sum(row['status'] == 'PASS' for row in rows)
    report = {'schema': 'heptatorch.f64-lowrank-gradmode.recovered.v1', 'status': 'PASS' if passed == len(rows) else 'FAIL',
              'passed': passed, 'total': len(rows), 'native': binary_before, 'inputs': inputs,
              'frames': sum(row['frames'] for row in rows), 'cases': rows,
              'oracle': 'exact rational dyadic values and first derivatives',
              'torch_executed': False, 'full_pytorch_rewrite_complete': False,
              'fresh_execution_after_environment_restart': True}
    (args.output/'report.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key: report[key] for key in ['status', 'passed', 'total', 'frames']}))
    for row in rows:
        if row['status'] != 'PASS': print(row['case']['id'], row.get('error', row.get('lifetime')))
    return 0 if passed == len(rows) else 2


if __name__ == '__main__':
    raise SystemExit(main())
